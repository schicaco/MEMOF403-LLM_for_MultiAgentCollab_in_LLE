#!/usr/bin/env python3
"""Analyse the agents' messages: do they describe what the agents did, and do the agents keep their plans?

Usage (from the repository root):
    .env/bin/python tests/analysis/analyse_results_message.py
    .env/bin/python tests/analysis/analyse_results_message.py --results tests/results --output tests/analysis/output

A reply counts as a claim when the agent's message says, about itself, that it moves to or stays at a given
cell ("I'm moving EAST to (3,5)", "Moving to (2,5)", "Staying at (7,10)").

1. Coordinate check. The claim is checked against the agent's position at the next round. Replies with no
   next round (last round, death) are left out. The script also reports how often a move action leaves the
   agent in place (blocked move), over every LLM move, with or without a claim.

2. Plan consistency. For every pair of consecutive rounds in which the same agent makes a claim, the second
   claim is compared with the first. The direction of a claim is the main direction from the agent's
   position to the named cell (STAY for a stay claim or for its own cell). Each pair falls in one category
   (they add up to 1 per run):
   - ``moving_kept``: same target cell, or the same direction, while moving;
   - ``waiting_kept``: staying at the same cell in both rounds;
   - ``target_kept_mixed``: same cell, once as a move and once as a stay (usually: moved there, then stays);
   - ``reversal``: moves announced in opposite directions (announced A -> B -> A);
   - ``turn``: moves announced in perpendicular directions;
   - ``switch``: from moving to staying or the other way, with another cell;
   - ``stay_elsewhere``: staying in both rounds, at different cells.
   ``plan_kept`` = moving_kept + waiting_kept + target_kept_mixed. Splitting it into moving and waiting shows
   whether a gain in consistency comes from keeping productive plans or from keeping waiting plans. For the
   history-rounds verification batches, effect sizes (history >= 1 minus 0, slope per past round) come from
   the cluster bootstrap of ``analyse_results_history.py``.

Run selection is the one of ``analyse_results.py`` (loading and cleaning are imported from it):
completed runs only, models never pooled, communication configurations only. Main batches and
history-rounds verification batches are reported separately. Memory batches are left out, as in every
section of ``analyse_results.py`` except the memory one.

Notes:
- ``agent_pos`` in prompt_history.csv is LLE's 0-indexed position when the agent is prompted (before it
  moves). Prompts and messages use 1-indexed positions, so 1 is added before comparing.
- Replies of an agent standing on an exit are a canned message (no LLM call) and are skipped.
- The claim patterns are conservative: a missed claim is not counted, so ``claim_share`` is a lower bound,
  and plan pairs only cover rounds where both claims were detected. Coordinate misses are split into
  categories, because most of them are not lies (see ``classify_miss``).

Outputs in ``<output>/messages/``:``message_consistency.csv``, ``plan_consistency_runs.csv``,
``plan_consistency.csv``, ``plan_effects.csv``, ``plan_<family>_<model>.png`` and ``message_report.md``.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyse_results import (CONFIG_LABELS, DEFAULT_OUTPUT, DEFAULT_RESULTS, PAIR_COLORS,  # noqa: E402
                             POOLED_COLOR, clean_runs, describe, facet_grid, family_label, finish, load_runs,
                             md_table, model_label, plt, slug, sort_frame)
from matplotlib.lines import Line2D  # noqa: E402

EXIT_MESSAGE_PREFIX = "I reach an  exit cell"
_SELF = r"(?:^\s*['\"“]?\s*|\bI\b\s*(?:'m|am|'ll|will|'ve)?\s*|\bI've\s*)"
_CELL = r"\(\s*(\d+)\s*,\s*(\d+)\s*\)"
MOVE_CLAIM = re.compile(rf"{_SELF}(?:now\s+)?(?:moving|move|moved|heading|stepping|step|going|shifting)\b"
                        rf"[^.;!?(]{{0,25}}?\b(?:to|onto|into)\s*{_CELL}", re.I)
STAY_CLAIM = re.compile(rf"{_SELF}(?:staying|stay|remain|remaining|holding|hold)\b[^.;!?(]{{0,15}}?\b(?:at|on)\s*"
                        rf"{_CELL}", re.I)
ACTION_RE = re.compile(r"Action selection\s*:\s*\**\s*(?:move\s+)?\**\s*(NORTH|SOUTH|EAST|WEST|STAY)", re.I)
MESSAGE_RE = re.compile(r"Message to Team\s*:(.*)", re.I | re.S)
INT_RE = re.compile(r"-?\d+")

MISS_KINDS = {
    "blocked_move": "the announced move was taken, but the agent did not move (e.g. collision)",
    "stayed_named_other_cell": "the agent stayed and the cell was a plan for later (parser false positive)",
    "moved_toward_target": "the agent moved closer to a target several steps away",
    "other": "the agent ended somewhere else (possible real mismatch)",
}
PLAN_KINDS = ["moving_kept", "waiting_kept", "target_kept_mixed", "reversal", "turn", "switch", "stay_elsewhere"]
PLAN_METRICS = {
    "plan_kept": "Plan kept (any)",
    "moving_kept": "Moving plan kept",
    "waiting_kept": "Waiting plan kept",
    "reversal": "Announced reversal",
}
OPPOSITE = {"NORTH": "SOUTH", "SOUTH": "NORTH", "EAST": "WEST", "WEST": "EAST"}
BATCH_ORDER = {"main": 0, "history verification": 1}
POOLED = "All configs"
RUN_KEYS = ["batch_kind", "family", "world", "model", "config", "past_rounds", "repetition"]


def run_path(row) -> Path:
    """Run folder rebuilt from the layout (same rule as load_runs in analyse_results.py)."""
    base = Path(row.batch_dir)
    if row.history_verification:
        base = base / f"history-{int(row.history_rounds)}"
    config = (f"actions-{int(bool(row.show_available_actions))}_cot-{int(bool(row.chain_of_thoughts))}"
              f"_communication-{int(bool(row.communication))}")
    return base / config / f"run-{int(row.repetition):02d}"


def _cell(text) -> tuple[int, int] | None:
    nums = INT_RE.findall(str(text))
    return (int(nums[0]), int(nums[1])) if len(nums) >= 2 else None


def message_claims(run_dir: Path) -> list[dict]:
    """One row per LLM reply of a run, with its claim (if any) and the agent's position now and next round."""
    path = run_dir / "prompt_history.csv"
    if not path.is_file():
        return []
    ph = pd.read_csv(path, sep=";")
    pos = {}
    for r in ph.itertuples():
        cell = _cell(r.agent_pos)
        if cell is not None:
            pos[(r.agent_name, int(r.round))] = (cell[0] + 1, cell[1] + 1)
    rows = []
    for r in ph.itertuples():
        reply = str(r.agent_raw_response)
        if reply.startswith(EXIT_MESSAGE_PREFIX):
            continue
        action = ACTION_RE.search(reply)
        if action is None:  # parse failure: the episode ended on this reply
            continue
        action = action.group(1).upper()
        cur, nxt = pos.get((r.agent_name, int(r.round))), pos.get((r.agent_name, int(r.round) + 1))
        message = MESSAGE_RE.search(reply)
        message = message.group(1).replace("’", "'") if message else ""
        kind, claim = "move", MOVE_CLAIM.search(message)
        if claim is None:
            kind, claim = "stay", STAY_CLAIM.search(message)
        target = (int(claim.group(1)), int(claim.group(2))) if claim else None
        rows.append({"agent": r.agent_name, "round": int(r.round), "action": action, "cur": cur, "nxt": nxt,
                     "has_next": nxt is not None, "blocked": nxt is not None and action != "STAY" and nxt == cur,
                     "claim": kind if claim else None, "target": target,
                     "reached": target is not None and target == nxt})
    return rows


# --------------------------------------------------------------------------- #
# Coordinate check
# --------------------------------------------------------------------------- #

def classify_miss(r) -> str:
    if r.action == "STAY" and r.nxt == r.cur:
        return "stayed_named_other_cell"
    if r.blocked:
        return "blocked_move"
    if r.cur is not None:
        dist = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1])  # noqa: E731
        if dist(r.nxt, r.target) < dist(r.cur, r.target):
            return "moved_toward_target"
    return "other"


def summarise_claims(g: pd.DataFrame) -> pd.Series:
    cl = g[g.claim.notna()]
    mv, st = cl[cl.claim == "move"], cl[cl.claim == "stay"]
    moves = g[g.action != "STAY"]
    row = {
        "llm_replies": len(g),
        "claim_share": len(cl) / len(g),
        "move_claims": len(mv),
        "move_target_reached": mv.reached.mean() if len(mv) else np.nan,
        "stay_claims": len(st),
        "stay_claim_correct": st.reached.mean() if len(st) else np.nan,
        "claims_reached": cl.reached.mean() if len(cl) else np.nan,
    }
    for k in MISS_KINDS:
        row[f"miss_{k}"] = int((cl.miss == k).sum())
    row["other_miss_rate"] = row["miss_other"] / len(cl) if len(cl) else np.nan
    row["moves"] = len(moves)
    row["blocked_move_rate"] = moves.blocked.mean() if len(moves) else np.nan
    return pd.Series(row)


def message_consistency(calls: pd.DataFrame) -> pd.DataFrame:
    keys = ["batch_kind", "family", "model", "config"]
    calls = calls[calls.has_next].copy()
    calls["miss"] = ""
    miss = calls.claim.notna() & ~calls.reached
    calls.loc[miss, "miss"] = calls[miss].apply(classify_miss, axis=1)
    data = pd.concat([calls, calls.assign(config=POOLED)], ignore_index=True)
    table = data.groupby(keys, sort=False)[data.columns.difference(keys)].apply(summarise_claims).reset_index()
    int_cols = ["llm_replies", "move_claims", "stay_claims", "moves"] + [f"miss_{k}" for k in MISS_KINDS]
    table[int_cols] = table[int_cols].astype(int)
    return _order(table)


def _order(table: pd.DataFrame) -> pd.DataFrame:
    table = sort_frame(table)
    order = table.batch_kind.map(BATCH_ORDER).to_numpy().argsort(kind="stable")
    return table.iloc[order].reset_index(drop=True)


# --------------------------------------------------------------------------- #
# Plan consistency
# --------------------------------------------------------------------------- #

def claim_direction(cur, target, kind) -> str | None:
    if target is None or cur is None:
        return None
    if kind == "stay" or target == cur:
        return "STAY"
    dr, dc = target[0] - cur[0], target[1] - cur[1]
    if abs(dr) >= abs(dc):
        return "SOUTH" if dr > 0 else "NORTH"
    return "EAST" if dc > 0 else "WEST"


def plan_category(a, b) -> str:
    """Category of the claim pair (a at round t, b at round t+1) of the same agent."""
    da, db = a["direction"], b["direction"]
    if a["target"] == b["target"]:
        if da == "STAY" and db == "STAY":
            return "waiting_kept"
        if da != "STAY" and db != "STAY":
            return "moving_kept"
        return "target_kept_mixed"
    if da != "STAY" and db != "STAY":
        if da == db:
            return "moving_kept"
        return "reversal" if OPPOSITE[da] == db else "turn"
    if da == "STAY" and db == "STAY":
        return "stay_elsewhere"
    return "switch"


def plan_metrics(run_calls: list[dict]) -> dict[str, float]:
    claims = {}
    for c in run_calls:
        direction = claim_direction(c["cur"], c["target"], c["claim"])
        if direction is not None:
            claims[(c["agent"], c["round"])] = {**c, "direction": direction}
    counts = dict.fromkeys(PLAN_KINDS, 0)
    for (agent, rnd), a in claims.items():
        b = claims.get((agent, rnd + 1))
        if b is not None:
            counts[plan_category(a, b)] += 1
    pairs = sum(counts.values())
    out = {"plan_pairs": pairs}
    for k in PLAN_KINDS:
        out[k] = counts[k] / pairs if pairs else np.nan
    out["plan_kept"] = (out["moving_kept"] + out["waiting_kept"] + out["target_kept_mixed"]) if pairs else np.nan
    return out


def plan_summary(plan_runs: pd.DataFrame) -> pd.DataFrame:
    keys = ["batch_kind", "family", "model", "config", "past_rounds"]
    data = pd.concat([plan_runs, plan_runs.assign(config=POOLED)], ignore_index=True)
    rows = []
    for k, g in data.groupby(keys, sort=False):
        base = {**dict(zip(keys, k)), "runs_with_pairs": int(g.plan_pairs.gt(0).sum()),
                "plan_pairs": int(g.plan_pairs.sum())}
        for metric in ["plan_kept", *PLAN_KINDS]:
            d = describe(g[metric], False)
            rows.append({**base, "metric": metric, "mean": d["mean"], "ci_low": d["ci_low"],
                         "ci_high": min(d["ci_high"], 1.0) if pd.notna(d["ci_high"]) else np.nan})
    return _order(pd.DataFrame(rows).sort_values(["metric", "past_rounds"], kind="stable"))


def plan_effects(plan_runs: pd.DataFrame) -> pd.DataFrame:
    from analyse_results_history import SEED, effect_sizes  # imported here: that script imports this one

    hist = plan_runs[plan_runs.batch_kind == "history verification"]
    if hist.empty:
        return pd.DataFrame()
    rng = np.random.default_rng(SEED)
    rows = []
    data = pd.concat([hist, hist.assign(config=POOLED)], ignore_index=True)
    for (fam, model, config), g in data.groupby(["family", "model", "config"], sort=False):
        for metric in ["plan_kept", *PLAN_KINDS]:
            rows.append({"family": fam, "model": model, "config": config, "metric": metric,
                         **effect_sizes(g, metric, rng)})
    return sort_frame(pd.DataFrame(rows))


def plot_plan(summary: pd.DataFrame, out: Path) -> None:
    hist = summary[summary.batch_kind == "history verification"]
    for (fam, model), g in hist.groupby(["family", "model"], sort=False):
        configs = [c for c in CONFIG_LABELS if c in set(g.config)]
        colors = {c: PAIR_COLORS[i % 2] for i, c in enumerate(configs)}
        colors[POOLED] = POOLED_COLOR
        metrics = list(PLAN_METRICS)
        fig, axes = facet_grid(len(metrics), ncols=len(metrics), width=3.6, height=3.2)
        for ax, metric in zip(axes, metrics):
            for c in configs + [POOLED]:
                line = g[(g.config == c) & (g.metric == metric)].sort_values("past_rounds")
                if line.empty:
                    continue
                dashed = c == POOLED
                ax.plot(line.past_rounds, line["mean"], color=colors[c], linewidth=2, marker="o", markersize=4,
                        linestyle="--" if dashed else "-", zorder=3)
                if not dashed:
                    ax.fill_between(line.past_rounds, line.ci_low, line.ci_high, color=colors[c], alpha=0.12,
                                    linewidth=0, zorder=2)
            ax.set_title(PLAN_METRICS[metric])
            ax.set_xlabel("Past rounds shown in the prompt")
            ax.set_xticks(sorted(g.past_rounds.unique()))
            ax.set_ylim(0, 1)
        handles = [Line2D([0], [0], color=colors[c], linewidth=2, linestyle="--" if c == POOLED else "-", label=c)
                   for c in configs + [POOLED]]
        n = g[(g.config != POOLED) & (g.metric == "plan_kept")].runs_with_pairs
        n_text = str(int(n.min())) if n.min() == n.max() else f"{int(n.min())}–{int(n.max())}"
        finish(fig, out / f"plan_{fam}_{slug(model)}.png",
               f"Plan consistency by history length · {family_label(fam)} · {model_label(model)}", handles,
               f"Share of consecutive claim pairs, mean per episode with 95% CI. n = {n_text} episodes per "
               "configuration and value.")


# --------------------------------------------------------------------------- #
# Report
# --------------------------------------------------------------------------- #

def write_report(table: pd.DataFrame, plan_sum: pd.DataFrame, plan_eff: pd.DataFrame, path: Path) -> None:
    lines = [
        "# Agents' messages",
        "",
        f"Generated {datetime.now():%Y-%m-%d %H:%M} by `tests/analysis/analyse_results_message.py`.",
        "",
        "A **claim** is a message in which the agent says, about itself, that it moves to or stays at a given "
        "cell. Only configurations with communication, completed runs, memory batches excluded. Models are never "
        "pooled.",
        "",
        "# 1. Do messages describe what the agents did?",
        "",
        "Each claim is checked against the agent's position at the next round.",
        "",
        "Columns: `claim_share` = share of LLM replies with a claim (lower bound, the patterns are conservative); "
        "`move_target_reached` / `stay_claim_correct` = share of move / stay claims where the agent is at the named "
        "cell the next round; `other_miss_rate` = share of claims that end somewhere else for no visible reason "
        "(upper bound on real say/do mismatches); `blocked_move_rate` = share of all LLM move actions that left the "
        "agent in place.",
        "",
        "Misses (claim not reached) are split into:",
        "",
        *[f"- `miss_{k}`: {v}." for k, v in MISS_KINDS.items()],
        "",
    ]
    cols = ["family", "model", "config", "llm_replies", "claim_share", "move_claims", "move_target_reached",
            "stay_claims", "stay_claim_correct", "other_miss_rate", "blocked_move_rate"]
    for kind, g in table.groupby("batch_kind", sort=False):
        lines += [f"## {kind.capitalize()} batches", "", md_table(g[cols].assign(model=g.model.map(model_label)),
                                                                   ".3f"), ""]
        miss_cols = ["family", "model", "config"] + [f"miss_{k}" for k in MISS_KINDS]
        pooled = g[g.config == POOLED]
        lines += ["Misses by category (all configurations pooled):", "",
                  md_table(pooled[miss_cols].assign(model=pooled.model.map(model_label))), ""]

    lines += [
        "# 2. Do the agents keep their plans?",
        "",
        "Pairs of consecutive rounds in which the same agent makes a claim. Each pair falls in one category "
        "(shares add up to 1 per episode): `moving_kept` (same cell or same direction while moving), "
        "`waiting_kept` (staying at the same cell), `target_kept_mixed` (same cell, once moving and once staying), "
        "`reversal` (opposite directions), `turn` (perpendicular), `switch` (moving <-> staying, other cell), "
        "`stay_elsewhere` (staying at different cells). `plan_kept` = moving_kept + waiting_kept + "
        "target_kept_mixed. Values are means over episodes.",
        "",
    ]
    wide = plan_sum.pivot_table(index=["batch_kind", "family", "model", "config", "past_rounds"], columns="metric",
                                values="mean", sort=False).reset_index()
    pairs = plan_sum.drop_duplicates(["batch_kind", "family", "model", "config", "past_rounds"])
    wide = wide.merge(pairs[["batch_kind", "family", "model", "config", "past_rounds", "runs_with_pairs",
                             "plan_pairs"]], on=["batch_kind", "family", "model", "config", "past_rounds"])
    wide = _order(wide.sort_values("past_rounds", kind="stable"))  # stable sorts: past_rounds stays ordered
    pcols = ["family", "model", "config", "past_rounds", "runs_with_pairs", "plan_pairs", "plan_kept", *PLAN_KINDS]
    for kind, g in wide.groupby("batch_kind", sort=False):
        note = (" All main batches showed 4 past rounds." if kind == "main" else
                " Figures: `plan_<family>_<model>.png`.")
        lines += [f"## {kind.capitalize()} batches", "", note.strip(), "",
                  md_table(g[pcols].assign(model=g.model.map(model_label)), ".3f"), ""]
    if not plan_eff.empty:
        lines += ["## Effect of history on plan consistency (verification batches)", "",
                  "`diff` = mean with history (>= 1 past round) − mean without (0); `slope` = change per extra past "
                  "round. 95% CIs from a bootstrap over worlds (over runs within each history value when there is "
                  "a single world), as in `analyse_results_history.py`. Full table: `plan_effects.csv`.", ""]
        e = plan_eff[plan_eff.metric.isin(["plan_kept", "moving_kept", "waiting_kept", "reversal", "switch"])]
        ecols = ["family", "model", "config", "metric", "n", "mean_h0", "mean_h1plus", "diff", "diff_ci_low",
                 "diff_ci_high", "slope", "slope_ci_low", "slope_ci_high"]
        lines += [md_table(e[ecols].assign(model=e.model.map(model_label)), ".3f"), ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS, help=f"results root (default: {DEFAULT_RESULTS})")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help=f"output directory (default: {DEFAULT_OUTPUT})")
    args = parser.parse_args()

    out = args.output.expanduser().resolve() / "messages"
    out.mkdir(parents=True, exist_ok=True)

    print(f"Loading results from {args.results} ...")
    runs = clean_runs(load_runs(args.results.expanduser().resolve()))
    runs = runs[runs.completed & ~runs.memory_batch & runs.communication.eq(True)].copy()
    runs["batch_kind"] = np.where(runs.history_verification, "history verification", "main")
    print(f"{len(runs)} completed runs with communication. Reading prompt histories ...")

    call_rows, plan_rows = [], []
    for r in runs.itertuples():
        calls = message_claims(run_path(r))
        meta = {k: getattr(r, k) for k in RUN_KEYS}
        call_rows += [{**meta, **c} for c in calls]
        plan_rows.append({**meta, **plan_metrics(calls)})
    if not call_rows:
        print("No prompt_history.csv found.")
        return
    calls = pd.DataFrame(call_rows)
    plan_runs = pd.DataFrame(plan_rows)

    table = message_consistency(calls)
    table.to_csv(out / "message_consistency.csv", index=False)
    plan_runs.to_csv(out / "plan_consistency_runs.csv", index=False)
    plan_sum = plan_summary(plan_runs)
    plan_sum.to_csv(out / "plan_consistency.csv", index=False)
    print("Bootstrapping plan-consistency effects ...")
    plan_eff = plan_effects(plan_runs)
    plan_eff.to_csv(out / "plan_effects.csv", index=False)
    plot_plan(plan_sum, out)
    write_report(table, plan_sum, plan_eff, out / "message_report.md")
    print(f"Done. Report: {out / 'message_report.md'}")


if __name__ == "__main__":
    main()
