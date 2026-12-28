#!/usr/bin/env python3
"""Detailed analysis of the frozen-memory evaluation batches: corrected score, per-map results, behaviour.

Usage (from the repository root):
    .env/bin/python tests/analysis/analyse_results_memory.py
    .env/bin/python tests/analysis/analyse_results_memory.py --results tests/results --output tests/analysis/output

Complements the memory section of ``analyse_results.py`` (same run selection: memory **eval** batches only,
completed runs only, models never pooled; loading and cleaning are imported from it). What it adds:

1. Corrected score. ``run_experiment`` adds LLE's ``World.gems_collected``, which misses a gem collected on a
   beam of the collector's colour, so the recorded ``score`` can be one point too low. Here the score is
   recomputed as gems_collected + agents exited + 1 if all exited - dead agents, and ``score_ratio`` uses it.
   ``score_ratio_recorded`` keeps the old value for comparison.

2. Effects with the map as the unit. The runs of one map are not independent, so every difference
   (condition B minus condition A, same family and model) gets a 95 % cluster-bootstrap interval that
   resamples maps (worlds), with both conditions of a resampled map kept together. ``p_boot`` is the
   two-sided bootstrap p-value, ``p_holm`` its Holm correction over every test of this script for the model.
   The per-map table gives each condition's mean on each map, how many maps favour B, and a Wilcoxon
   signed-rank test over the per-map differences (with 5 maps its smallest possible two-sided p is 0.0625).

3. Behaviour, from each run's history.csv: the process metrics of ``analyse_results_history.py``
   (STAY share, longest STAY streak, blocked moves, oscillation), the share of messages that wait for or ask
   for confirmation (keyword proxy, see ``WAIT_RE``), the round of the first exit, the round the gem was
   collected, and the outcome breakdown (all exited with/without every gem, round limit, death, invalid action,
   parse failure, other).
   Replies of an agent standing on an exit are a canned message (no LLM call) and are skipped.

5. Amount of training. When a family has the no-memory batch and at least two versions of an online-learned
   memory (e.g. snapshots v5 and v10 next to the final v19), the outcome is shown by memory version (0 = no
   memory), with a world-bootstrap interval per version and the OLS slope per 10 reflections. The rules-only
   memory is drawn as a reference line. Memories trained offline are not part of this series.

6. History check. Conditions are only comparable if their agents saw the same number of past rounds. A
   comparison whose conditions differ is flagged ``history_confounded`` in every table and in the report.

7. In-domain against transferred. In a family where a memory trained on that family (in-domain) and one
   trained on another family (transferred) were both evaluated, B = in-domain, A = transferred. Both are
   compared on the maps they share only (as every pair), so the in-domain memory is never scored on its own
   training maps when its eval maps are disjoint from them. The training family is in ``MEMORY_TRAINED_ON``
   (``analyse_results.py``).

Outputs in ``<output>/memory_details/``: ``memory_runs_detail.csv``, ``memory_history_check.csv``,
``memory_effects.csv``, ``memory_per_world.csv``, ``memory_outcome_breakdown.csv``,
``memory_versions.csv``, ``memory_version_trends.csv``, figures
``memory_effects_<family>_<model>_vs-<reference>.png``, ``memory_per_world_<family>_<model>.png``,
``memory_outcomes_<family>_<model>.png``, ``memory_versions_<family>_<model>.png`` and
``memory_details_report.md``.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyse_results import (DEFAULT_OUTPUT, DEFAULT_RESULTS, MEMORY_TRAINED_ON, SLOTS, TEXT_2,  # noqa: E402
                             add_training_sources,
                             clean_runs, facet_grid, family_label, finish, finish_legend_below, holm, load_runs, md_table, memory_colors,
                             memory_condition_label, memory_conditions, model_label, patches, plt, slug,
                             world_sort_key)
from analyse_results_history import EXIT_MESSAGE_PREFIX, process_metrics  # noqa: E402

N_BOOT = 5000
SEED = 20261227

# Messages that wait for a teammate or ask for / give a confirmation. A keyword proxy, not a classifier.
WAIT_RE = re.compile(r"\b(?:wait|waiting|confirm|confirmed|confirmation|let me know|tell me when|once you|until you)\b",
                     re.I)

# name: (label, binary?)
OUTCOMES = {
    "score_ratio": ("Score / max score (corrected)", False),
    "success": ("Success rate", True),
    "exit_rate": ("Exit rate", False),
    "gem_rate": ("Share of gems collected", False),
    "death_rate": ("Share of agents that died", False),
    "hit_round_limit": ("Round-limit rate", True),
    "n_rounds": ("Rounds played", False),
}
BEHAVIOUR = {
    "stay_share": ("STAY share", False),
    "longest_stay_streak": ("Longest STAY streak (rounds)", False),
    "blocked_rate": ("Blocked moves", False),
    "oscillation_rate": ("Oscillation (A→B→A)", False),
    "wait_message_share": ("Messages that wait / ask to confirm", False),
    "first_exit_round": ("Round of the first exit", False),
    "gem_round": ("Round the last gem was collected", False),
}
METRICS = {**OUTCOMES, **BEHAVIOUR}
# Metrics in [0, 1], drawn on the left panel of the effect figure; the others are counts of rounds.
SHARE_METRICS = [m for m in METRICS if m not in {"n_rounds", "longest_stay_streak", "first_exit_round", "gem_round"}]

# Metrics of the memory-version figure (outcome as a function of the amount of training).
VERSION_METRICS = ["success", "score_ratio", "hit_round_limit", "stay_share"]

BREAKDOWN = ["all exited, every gem", "all exited, gem missed", "round limit", "agent died", "invalid action",
             "parse failure", "other"]
BREAKDOWN_COLORS = dict(zip(BREAKDOWN, [SLOTS[2], SLOTS[3], SLOTS[1], SLOTS[7], SLOTS[6], SLOTS[4], "#a6a6a6"]))


# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #

def run_dir(row) -> Path:
    """The run's folder, rebuilt from the layout (the path columns of run_results.csv are stale)."""
    slug_ = (f"actions-{int(bool(row.show_available_actions))}_cot-{int(bool(row.chain_of_thoughts))}"
             f"_communication-{int(bool(row.communication))}")
    return Path(row.batch_dir) / slug_ / f"run-{int(row.repetition):02d}"


def history_metrics(path: Path) -> dict[str, float]:
    """Behaviour metrics of one run that analyse_results_history.process_metrics does not give."""
    empty = {"wait_message_share": np.nan, "first_exit_round": np.nan, "gem_round": np.nan}
    hist_file = path / "history.csv"
    if not hist_file.is_file():
        return empty
    h = pd.read_csv(hist_file, sep=";")
    if h.empty:
        return empty
    canned = h["message"].astype(str).str.startswith(EXIT_MESSAGE_PREFIX)
    llm_messages = h.loc[~canned, "message"].fillna("").astype(str)
    llm_messages = llm_messages[llm_messages.str.strip() != ""]
    wait = llm_messages.str.contains(WAIT_RE).mean() if len(llm_messages) else np.nan
    # An agent's first canned reply is in the round after it stepped on the exit.
    first_exit = h.loc[canned, "round"].min() - 1 if canned.any() else np.nan
    # gems_collected holds, per row, one boolean per gem: the state when the agent is prompted.
    all_gems = h["gems_collected"].astype(str).map(lambda s: "False" not in s and "True" in s)
    gem_round = h.loc[all_gems, "round"].min() - 1 if all_gems.any() else np.nan
    return {"wait_message_share": wait, "first_exit_round": first_exit, "gem_round": gem_round}


def outcome_category(row) -> str:
    if row.n_agents_dead > 0:
        return "agent died"
    if row.n_agents_exited == row.n_agents:
        return "all exited, every gem" if row.gems_collected >= row.gems_total else "all exited, gem missed"
    if row.hit_round_limit:
        return "round limit"
    if row.invalid_action_taken:
        return "invalid action"
    if row.parse_failure:
        return "parse failure"
    return "other"


def load_eval_runs(results: Path) -> tuple[pd.DataFrame, int]:
    runs = clean_runs(load_runs(results))
    ev = runs[runs.memory_batch & (runs.memory_phase == "eval")].copy()
    n_failed = int((~ev.completed).sum())
    ev = ev[ev.completed].copy()

    ev["score_recorded"] = ev["score"]
    ev["score"] = (ev.gems_collected + ev.n_agents_exited + (ev.n_agents_exited == ev.n_agents).astype(int)
                   - ev.n_agents_dead)
    ev["score_ratio_recorded"] = ev["score_recorded"] / ev["max_score"]
    ev["score_ratio"] = ev["score"] / ev["max_score"]
    ev["gem_rate"] = ev["gems_collected"] / ev["gems_total"]
    ev["death_rate"] = ev["n_agents_dead"] / ev["n_agents"]
    for col in ["success", "hit_round_limit"]:
        ev[col] = ev[col].astype(float)

    paths = [run_dir(r) for r in ev.itertuples()]
    behaviour = pd.DataFrame([{**process_metrics(p), **history_metrics(p)} for p in paths], index=ev.index)
    ev = pd.concat([ev, behaviour], axis=1)
    ev["outcome"] = [outcome_category(r) for r in ev.itertuples()]
    ev["condition"] = [memory_condition_label(ev, c) for c in ev.memory_id]
    return ev, n_failed


# --------------------------------------------------------------------------- #
# Comparisons
# --------------------------------------------------------------------------- #

def comparisons(g: pd.DataFrame) -> list[tuple[str, str]]:
    """(A, B) pairs of memory ids, within one family and model:

    - every memory against no memory, and every learned memory against rules-only;
    - in-domain against transferred: B is a memory trained on this family, A one trained on another family
      (MEMORY_TRAINED_ON), so B - A is what learning on the right kind of map adds.
    """
    conds = memory_conditions(g)
    origin = g.groupby("memory_id").memory_origin.first()
    none = [c for c in conds if origin[c] == ""]
    rules = [c for c in conds if origin[c] == "rules-only"]
    learned = [c for c in conds if origin[c] not in ("", "rules-only")]  # learned online, offline or from pairs
    pairs = [(a, b) for a in none for b in conds if b != a]
    pairs += [(a, b) for a in rules for b in learned]
    family = g.family.iloc[0]
    in_domain = [c for c in learned if MEMORY_TRAINED_ON.get(c) == family]
    transferred = [c for c in learned if MEMORY_TRAINED_ON.get(c) not in (None, family)]
    pairs += [(a, b) for a in transferred for b in in_domain]
    return pairs


def history_check(ev: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (fam, model, mem), g in ev.groupby(["family", "model", "memory_id"]):
        rows.append({"family": fam, "model": model, "memory_id": mem,
                     "past_rounds": ", ".join(str(int(v)) for v in sorted(g.past_rounds.dropna().unique())),
                     "round_limit": ", ".join(str(int(v)) for v in sorted(g.round_limit.dropna().unique())),
                     "config": ", ".join(sorted(g.config.dropna().unique())),
                     "worlds": g.world.nunique(), "runs": len(g)})
    return pd.DataFrame(rows)


def confounded(g: pd.DataFrame, a: str, b: str) -> str:
    """'' if A and B saw the same past rounds, else a short description of the difference."""
    pa = sorted(g.loc[g.memory_id == a, "past_rounds"].dropna().unique())
    pb = sorted(g.loc[g.memory_id == b, "past_rounds"].dropna().unique())
    if pa == pb:
        return ""
    show = lambda v: "/".join(str(int(x)) for x in v)  # noqa: E731
    return f"past rounds {show(pa)} vs {show(pb)}"


def cluster_bootstrap(g: pd.DataFrame, a: str, b: str, metric: str, rng: np.random.Generator) -> dict:
    """Difference of run means (B - A) with a bootstrap over the maps run in both conditions."""
    x = g.loc[g.memory_id.isin([a, b]), ["world", "memory_id", metric]].dropna()
    worlds = sorted(set(x.world[x.memory_id == a]) & set(x.world[x.memory_id == b]), key=world_sort_key)
    x = x[x.world.isin(worlds)]
    out = {"n_a": int((x.memory_id == a).sum()), "n_b": int((x.memory_id == b).sum()), "n_worlds": len(worlds),
           "mean_a": x.loc[x.memory_id == a, metric].mean(), "mean_b": x.loc[x.memory_id == b, metric].mean()}
    out["diff"] = out["mean_b"] - out["mean_a"]
    if len(worlds) < 2:
        return out
    # Per map: (n_a, sum_a, n_b, sum_b), so a bootstrap sample is a weighted sum over maps.
    s = np.array([[(gw.memory_id == a).sum(), gw.loc[gw.memory_id == a, metric].sum(),
                   (gw.memory_id == b).sum(), gw.loc[gw.memory_id == b, metric].sum()]
                  for _, gw in x.groupby("world")], dtype=float)
    w = rng.multinomial(len(worlds), np.full(len(worlds), 1 / len(worlds)), size=N_BOOT)
    t = w @ s
    with np.errstate(divide="ignore", invalid="ignore"):
        boot = t[:, 3] / t[:, 2] - t[:, 1] / t[:, 0]
    boot = boot[np.isfinite(boot)]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    out.update({"ci_low": lo, "ci_high": hi,
                "p_boot": min(1.0, 2 * min((boot <= 0).mean(), (boot >= 0).mean()))})
    return out


def per_world(g: pd.DataFrame, a: str, b: str, metric: str) -> tuple[pd.DataFrame, dict]:
    m = g[g.memory_id.isin([a, b])].groupby(["world", "memory_id"])[metric].mean().unstack()
    m = m.dropna(subset=[c for c in (a, b) if c in m]).reindex(columns=[a, b])
    m = m.loc[sorted(m.index, key=world_sort_key)]
    d = (m[b] - m[a]).to_numpy()
    summary = {"worlds_b_better": int((d > 1e-12).sum()), "worlds_equal": int((np.abs(d) <= 1e-12).sum()),
               "worlds_b_worse": int((d < -1e-12).sum()), "wilcoxon_p": np.nan}
    if len(d) and np.any(np.abs(d) > 1e-12):
        try:
            summary["wilcoxon_p"] = stats.wilcoxon(d, zero_method="wilcox").pvalue
        except ValueError:
            pass
    elif len(d):
        summary["wilcoxon_p"] = 1.0
    return m, summary


def analyse(ev: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(SEED)
    effects, worlds = [], []
    for (fam, model), g in ev.groupby(["family", "model"]):
        for a, b in comparisons(g):
            flag = confounded(g, a, b)
            for metric, (label, _) in METRICS.items():
                eff = cluster_bootstrap(g, a, b, metric, rng)
                table, summary = per_world(g, a, b, metric)
                effects.append({"family": fam, "model": model, "condition_a": a, "condition_b": b,
                                "metric": metric, "kind": "outcome" if metric in OUTCOMES else "behaviour",
                                **eff, **summary, "history_confounded": flag})
                for world, r in table.iterrows():
                    worlds.append({"family": fam, "model": model, "condition_a": a, "condition_b": b,
                                   "metric": metric, "world": world, "mean_a": r[a], "mean_b": r[b],
                                   "diff": r[b] - r[a], "history_confounded": flag})
    effects = pd.DataFrame(effects)
    effects["p_holm"] = np.nan
    for _, idx in effects.groupby("model").groups.items():
        effects.loc[idx, "p_holm"] = holm(effects.loc[idx, "p_boot"])
    return effects, pd.DataFrame(worlds)


def outcome_breakdown(ev: pd.DataFrame) -> pd.DataFrame:
    t = (ev.groupby(["family", "model", "memory_id"]).outcome.value_counts(normalize=True)
         .rename("share").reset_index())
    n = ev.groupby(["family", "model", "memory_id"]).size().rename("n").reset_index()
    return t.merge(n, on=["family", "model", "memory_id"])


# --------------------------------------------------------------------------- #
# Figures
# --------------------------------------------------------------------------- #

def pair_label(g: pd.DataFrame, a: str, b: str) -> str:
    return f"{memory_condition_label(g, b)} − {memory_condition_label(g, a)}"


def plot_effects(ev: pd.DataFrame, effects: pd.DataFrame, out: Path) -> None:
    """One figure per family, model and reference A (no memory, rules-only); each B memory keeps its colour."""
    for (fam, model, a), e in effects.groupby(["family", "model", "condition_a"], sort=False):
        g = ev[(ev.family == fam) & (ev.model == model)]
        colors = memory_colors(g)
        pairs = list(dict.fromkeys(zip(e.condition_a, e.condition_b)))
        panels = [("Rates and shares", SHARE_METRICS), ("Rounds", [m for m in METRICS if m not in SHARE_METRICS])]
        fig, axes = plt.subplots(1, 2, figsize=(12, 0.42 * len(SHARE_METRICS) * len(pairs) ** 0.5 + 2.2),
                                 gridspec_kw={"width_ratios": [3, 2]})
        for ax, (title, metrics) in zip(axes, panels):
            step = 0.8 / len(pairs)
            for k, p in enumerate(pairs):
                sub = e[e.condition_b == p[1]].set_index("metric")
                for i, m in enumerate(metrics):
                    if m not in sub.index:
                        continue
                    r = sub.loc[m]
                    y = i - 0.4 + step * (k + 0.5)
                    ax.plot([r.ci_low, r.ci_high], [y, y], color=colors[p[1]], lw=2, alpha=0.85)
                    ax.plot(r["diff"], y, "o", color=colors[p[1]], ms=5,
                            mfc="white" if r.history_confounded else colors[p[1]])
            ax.axvline(0, color=TEXT_2, lw=0.8)
            ax.set_yticks(range(len(metrics)))
            ax.set_yticklabels([METRICS[m][0] for m in metrics])
            ax.invert_yaxis()
            ax.set_title(title, fontsize=10, loc="left")
            ax.set_xlabel("difference (B − A), 95 % CI, maps resampled")
        handles = patches([(pair_label(g, *p) + ("  [history differs]" if e[e.condition_b == p[1]]
                                                  .history_confounded.iloc[0] else ""), colors[p[1]]) for p in pairs])
        finish_legend_below(fig, out / f"memory_effects_{slug(fam)}_{slug(model_label(model))}_vs-{slug(a)}.png",
               f"Memory effects against {memory_condition_label(g, a)} · {family_label(fam)} · "
               f"{model_label(model)}", handles,
               "Hollow marker: the two conditions saw a different number of past rounds (not comparable).")


def plot_per_world(ev: pd.DataFrame, out: Path) -> None:
    for (fam, model), g in ev.groupby(["family", "model"]):
        conds = memory_conditions(g)
        colors = memory_colors(g)
        metrics = ["success", "score_ratio", "hit_round_limit", "stay_share"]
        fig, axes = facet_grid(len(metrics), ncols=2, width=6.0, height=3.2)
        worlds = sorted(g.world.unique(), key=world_sort_key)
        for ax, m in zip(axes, metrics):
            means = g.groupby(["world", "memory_id"])[m].mean().unstack()
            step = 0.7 / len(conds)
            for k, c in enumerate(conds):
                if c not in means:
                    continue
                xs = np.arange(len(worlds)) - 0.35 + step * (k + 0.5)
                ax.bar(xs, means.reindex(worlds)[c], width=step * 0.95, color=colors[c])
            ax.set_xticks(range(len(worlds)))
            ax.set_xticklabels(worlds, rotation=35, ha="right")
            ax.set_ylim(0, 1)
            ax.set_title(METRICS[m][0], fontsize=10, loc="left")
        handles = patches([(memory_condition_label(g, c), colors[c]) for c in conds])
        finish_legend_below(fig, out / f"memory_per_world_{slug(fam)}_{slug(model_label(model))}.png",
               f"Per map · {family_label(fam)} · {model_label(model)}", handles,
               "Mean over the runs of each map (4 runs per map and condition in most batches).")


def plot_outcomes(ev: pd.DataFrame, breakdown: pd.DataFrame, out: Path) -> None:
    for (fam, model), b in breakdown.groupby(["family", "model"]):
        g = ev[(ev.family == fam) & (ev.model == model)]
        conds = memory_conditions(g)
        shares = b.pivot(index="memory_id", columns="outcome", values="share").reindex(conds).fillna(0)
        n = b.groupby("memory_id").n.first().reindex(conds)
        fig, ax = plt.subplots(figsize=(7.5, 0.7 * len(conds) + 2.6))
        left = np.zeros(len(conds))
        for cat in BREAKDOWN:
            v = shares[cat].to_numpy() if cat in shares else np.zeros(len(conds))
            ax.barh(range(len(conds)), v, left=left, color=BREAKDOWN_COLORS[cat], height=0.6)
            for i, (l, w) in enumerate(zip(left, v)):
                if w >= 0.08:
                    ax.text(l + w / 2, i, f"{w:.0%}", ha="center", va="center", fontsize=8, color="white")
            left += v
        ax.set_yticks(range(len(conds)))
        ax.set_yticklabels([f"{memory_condition_label(g, c)} (n={n[c]})" for c in conds])
        ax.invert_yaxis()
        ax.set_xlim(0, 1)
        ax.set_xlabel("share of runs")
        present = [c for c in BREAKDOWN if c in shares and shares[c].sum() > 0]
        ax.legend(handles=patches([(c, BREAKDOWN_COLORS[c]) for c in present]), loc="upper center",
                  bbox_to_anchor=(0.5, -0.22), ncol=min(len(present), 3), fontsize=8.5, frameon=False)
        finish(fig, out / f"memory_outcomes_{slug(fam)}_{slug(model_label(model))}.png",
               f"How the runs ended · {family_label(fam)} · {model_label(model)}", [],
               "Share of runs per ending. Invalid action and parse failure end the episode at once.")


# --------------------------------------------------------------------------- #
# Memory version (amount of training)
# --------------------------------------------------------------------------- #

def _world_bootstrap(x: pd.DataFrame, metric: str, rng: np.random.Generator, slope: bool = False) -> tuple:
    """Mean of `metric` over the runs of x (or, with slope=True, the OLS slope of `metric` on `version`, per 10
    versions), with a 95 % interval and a two-sided p-value from resampling worlds. Returns (est, lo, hi, p).

    Each world is reduced to sums (n, Σx, Σy, Σxy, Σx²), so a bootstrap sample is a weighted sum over worlds.
    """
    x = x.dropna(subset=[metric])
    s = np.array([[len(g), g.version.sum(), g[metric].sum(), (g.version * g[metric]).sum(), (g.version ** 2).sum()]
                  for _, g in x.groupby("world")], dtype=float)

    def estimate(t):  # t: (..., 5) summed statistics
        with np.errstate(divide="ignore", invalid="ignore"):
            if not slope:
                return t[..., 2] / t[..., 0]
            n, sx, sy, sxy, sxx = (t[..., i] for i in range(5))
            return 10 * (n * sxy - sx * sy) / (n * sxx - sx * sx)

    est = float(estimate(s.sum(axis=0)))
    if len(s) < 2:
        return est, np.nan, np.nan, np.nan
    w = rng.multinomial(len(s), np.full(len(s), 1 / len(s)), size=N_BOOT)
    boot = estimate(w @ s)
    boot = boot[np.isfinite(boot)]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return est, lo, hi, min(1.0, 2 * min((boot <= 0).mean(), (boot >= 0).mean()))


# The version series follows ONE memory lineage: learned_2A1L1G_coop (v5, v10, v19) and its continuation
# learned_2A1L1G_coop_all (v39). Other online memories (trained elsewhere) are compared as conditions, never
# put on this axis: their version numbers mean something else. run_results.csv has no lineage column.
VERSION_SERIES_EXCLUDE = {"learned-inter"}


def version_series(ev: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Outcome by memory version: no memory = version 0, then the online-learned memories by version.

    Only families with at least 3 versions are kept. Returns (per-version table, trend table).
    The trend is the OLS slope of the run outcome on the version (per 10 reflections), with an interval from
    resampling worlds (each world keeps its runs of every version).
    """
    rng = np.random.default_rng(SEED + 1)
    rows, trends = [], []
    for (fam, model), g in ev.groupby(["family", "model"]):
        s = g[g.memory_origin.isin(["", "learned"]) & ~g.memory_id.isin(VERSION_SERIES_EXCLUDE)].copy()
        s["version"] = pd.to_numeric(s.memory_version, errors="coerce").where(s.memory_origin != "", 0)
        s = s.dropna(subset=["version"])
        if s.version.nunique() < 3:
            continue
        rules = g[g.memory_origin == "rules-only"]
        history = "/".join(str(int(v)) for v in sorted(s.past_rounds.dropna().unique()))
        for metric in VERSION_METRICS:
            for v, gv in s.groupby("version"):
                mean, lo, hi, _ = _world_bootstrap(gv, metric, rng)
                rows.append({"family": fam, "model": model, "metric": metric, "version": int(v),
                             "memory_ids": ", ".join(sorted(gv.memory_id.unique())), "n": len(gv),
                             "n_worlds": gv.world.nunique(), "mean": mean, "ci_low": lo, "ci_high": hi,
                             "rules_only_mean": rules[metric].mean() if len(rules) else np.nan,
                             "past_rounds": history})
            est, lo, hi, p = _world_bootstrap(s, metric, rng, slope=True)
            spearman = stats.spearmanr(s.version, s[metric], nan_policy="omit")
            trends.append({"family": fam, "model": model, "metric": metric,
                           "versions": ", ".join(str(int(v)) for v in sorted(s.version.unique())), "n": len(s),
                           "slope_per_10": est, "ci_low": lo, "ci_high": hi, "p_boot": p,
                           "spearman_rho": spearman.statistic, "spearman_p": spearman.pvalue,
                           "past_rounds": history})
    return pd.DataFrame(rows), pd.DataFrame(trends)


def plot_versions(versions: pd.DataFrame, trends: pd.DataFrame, out: Path) -> None:
    if versions.empty:  # no family has 3 versions yet
        return
    for (fam, model), v in versions.groupby(["family", "model"]):
        fig, axes = facet_grid(len(VERSION_METRICS), ncols=2, width=5.2, height=3.3)
        for ax, metric in zip(axes, VERSION_METRICS):
            d = v[v.metric == metric].sort_values("version")
            ax.plot(d.version, d["mean"], color=SLOTS[0], lw=1.5, zorder=2)
            ax.errorbar(d.version, d["mean"], yerr=[d["mean"] - d.ci_low, d.ci_high - d["mean"]], fmt="o",
                        color=SLOTS[0], ms=6, capsize=3, lw=1.2, zorder=3)
            for r in d.itertuples():
                ax.annotate(f"n={r.n}", (r.version, r.ci_high), textcoords="offset points", xytext=(0, 4),
                            ha="center", fontsize=7.5, color=TEXT_2)
            rules = d.rules_only_mean.dropna()
            if len(rules):
                ax.axhline(rules.iloc[0], color=SLOTS[1], ls="--", lw=1.2, zorder=1)
            t = trends[(trends.family == fam) & (trends.model == model) & (trends.metric == metric)].iloc[0]
            ax.set_title(f"{METRICS[metric][0]}   (slope/10 = {t.slope_per_10:+.2f} "
                         f"[{t.ci_low:+.2f}, {t.ci_high:+.2f}])", fontsize=9.5, loc="left")
            ax.set_xticks(sorted(d.version.unique()))
            ax.set_xlabel("memory version (reflections applied; 0 = no memory)")
            ax.set_ylim(-0.02, 1.08)
        handles = patches([("learned memory by version", SLOTS[0]), ("rules-only (reference)", SLOTS[1])])
        finish(fig, out / f"memory_versions_{slug(fam)}_{slug(model_label(model))}.png",
               f"Memory version · {family_label(fam)} · {model_label(model)}", handles,
               f"Mean with 95 % CI (maps resampled). Same eval maps and settings for every version "
               f"(past rounds: {v.past_rounds.iloc[0]}).")


# --------------------------------------------------------------------------- #
# Report
# --------------------------------------------------------------------------- #

def effect_table(effects: pd.DataFrame, kind: str) -> pd.DataFrame:
    e = effects[effects.kind == kind].copy()
    e["family"] = e.family.map(family_label)
    e["model"] = e.model.map(model_label)
    e["metric"] = e.metric.map(lambda m: METRICS[m][0])
    e["maps B>A / = / <"] = [f"{r.worlds_b_better} / {r.worlds_equal} / {r.worlds_b_worse}"
                             for r in e.itertuples()]
    e["history"] = e.history_confounded.replace("", "same")
    cols = ["family", "model", "condition_a", "condition_b", "metric", "n_a", "n_b", "mean_a", "mean_b", "diff",
            "ci_low", "ci_high", "p_boot", "p_holm", "maps B>A / = / <", "wilcoxon_p", "history"]
    return e[cols]


def write_report(ev, n_failed, check, effects, breakdown, versions, trends, path: Path) -> None:
    lines = [
        "# Memory evaluation: details",
        "",
        f"Generated {datetime.now():%Y-%m-%d %H:%M} by `tests/analysis/analyse_results_memory.py`. "
        f"{len(ev)} completed eval runs ({n_failed} failed runs excluded). See the script's docstring for the "
        "definitions.",
        "",
        "## History check",
        "",
        "Conditions can only be compared if their agents saw the same number of past rounds.",
        "",
        md_table(check.assign(family=check.family.map(family_label), model=check.model.map(model_label))),
    ]
    flagged = effects[effects.history_confounded != ""][["family", "model", "condition_a", "condition_b",
                                                          "history_confounded"]].drop_duplicates()
    if not flagged.empty:
        lines += ["**Warning: these comparisons are confounded by the history setting and should not be "
                  "interpreted as memory effects until the conditions are rerun with the same setting:**", ""]
        lines += [f"- {family_label(r.family)} · {model_label(r.model)}: {r.condition_b} vs {r.condition_a} "
                  f"({r.history_confounded})" for r in flagged.itertuples()]
        lines.append("")

    score = (ev.groupby(["family", "memory_id"])
             .agg(runs=("score", "size"), runs_corrected=("score", lambda s: int((s != ev.loc[s.index,
                  "score_recorded"]).sum())), score_ratio_recorded=("score_ratio_recorded", "mean"),
                  score_ratio_corrected=("score_ratio", "mean")).reset_index())
    score["family"] = score.family.map(family_label)
    lines += ["## Corrected score", "",
              "Runs whose recorded score was one point too low (gem collected on a beam of the collector's "
              "colour), and the mean score ratio before and after the correction.", "",
              md_table(score, ".3f"),
              "## Outcomes", "",
              "Difference B − A with a 95 % cluster-bootstrap interval (maps resampled). `p_holm`: Holm over every "
              "test of this script for the model. `maps B>A / = / <`: on how many maps B's mean is higher, equal, "
              "lower. `wilcoxon_p`: signed-rank test over the per-map differences. Rows whose A is a memory trained "
              "on another family and B one trained on this family are the in-domain vs transferred comparison.", "",
              md_table(effect_table(effects, "outcome"), ".3f"),
              "## Behaviour", "",
              "From history.csv, over the LLM decisions only (canned exit replies skipped). "
              "`Messages that wait / ask to confirm` is a keyword proxy (`WAIT_RE` in the script).", "",
              md_table(effect_table(effects, "behaviour"), ".3f"),
              "## How the runs ended", ""]
    b = breakdown.pivot_table(index=["family", "model", "memory_id", "n"], columns="outcome", values="share",
                              fill_value=0).reset_index()
    b = b[["family", "model", "memory_id", "n", *[c for c in BREAKDOWN if c in b]]]
    b["family"], b["model"] = b.family.map(family_label), b.model.map(model_label)
    lines += [md_table(b), ""]
    lines += ["## Amount of training (memory version)", ""]
    if versions.empty:
        lines += ["_Needs the no-memory batch and at least two versions of an online-learned memory on the same "
                  "family (e.g. snapshots evaluated with `--memory tests/memories/snapshots/<name>_v005.json`)._", ""]
    else:
        v = versions.copy()
        v["family"], v["model"] = v.family.map(family_label), v.model.map(model_label)
        v["metric"] = v.metric.map(lambda m: METRICS[m][0])
        t = trends.copy()
        t["family"], t["model"] = t.family.map(family_label), t.model.map(model_label)
        t["metric"] = t.metric.map(lambda m: METRICS[m][0])
        lines += ["Version 0 = no memory. Mean with a 95 % interval from resampling maps; `rules_only_mean` for "
                  "reference.", "",
                  md_table(v[["family", "model", "metric", "version", "memory_ids", "n", "mean", "ci_low", "ci_high",
                              "rules_only_mean", "past_rounds"]], ".3f"),
                  "Trend: OLS slope of the run outcome on the version, per 10 reflections, with a 95 % interval "
                  "from resampling maps (each map keeps its runs of every version); Spearman over runs.", "",
                  md_table(t[["family", "model", "metric", "versions", "n", "slope_per_10", "ci_low", "ci_high",
                              "p_boot", "spearman_rho", "spearman_p", "past_rounds"]], ".3f")]
    lines += ["Figures: `memory_effects_*.png` (effects), `memory_per_world_*.png` (per map), "
              "`memory_outcomes_*.png` (how the runs ended), `memory_versions_*.png` (amount of training).", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    out = args.output / "memory_details"
    out.mkdir(parents=True, exist_ok=True)

    add_training_sources(args.results)
    print("Loading memory eval runs ...")
    ev, n_failed = load_eval_runs(args.results)
    if ev.empty:
        sys.exit("No completed memory eval runs found.")
    check = history_check(ev)
    print("Effects (cluster bootstrap over maps) ...")
    effects, worlds = analyse(ev)
    breakdown = outcome_breakdown(ev)
    versions, trends = version_series(ev)

    keep = ["family", "world", "model", "memory_id", "condition", "memory_origin", "memory_version", "n_lessons", "config",
            "past_rounds", "round_limit", "repetition", "score_recorded", "score", "max_score",
            "score_ratio_recorded", *METRICS, "outcome"]
    ev[keep].to_csv(out / "memory_runs_detail.csv", index=False)
    check.to_csv(out / "memory_history_check.csv", index=False)
    effects.to_csv(out / "memory_effects.csv", index=False)
    worlds.to_csv(out / "memory_per_world.csv", index=False)
    breakdown.to_csv(out / "memory_outcome_breakdown.csv", index=False)
    versions.to_csv(out / "memory_versions.csv", index=False)
    trends.to_csv(out / "memory_version_trends.csv", index=False)

    print("Figures ...")
    plot_effects(ev, effects, out)
    plot_per_world(ev, out)
    plot_outcomes(ev, breakdown, out)
    plot_versions(versions, trends, out)
    write_report(ev, n_failed, check, effects, breakdown, versions, trends, out / "memory_details_report.md")
    for r in effects[effects.history_confounded != ""][["family", "condition_a", "condition_b",
                                                         "history_confounded"]].drop_duplicates().itertuples():
        print(f"  Warning: {family_label(r.family)}: {r.condition_b} vs {r.condition_a} is confounded "
              f"({r.history_confounded})")
    print(f"Done: {out}")


if __name__ == "__main__":
    main()
