#!/usr/bin/env python3
"""History rounds: effect sizes with confidence intervals, and process metrics.

Usage (from the repository root):
    .env/bin/python tests/analysis/analyse_results_history.py
    .env/bin/python tests/analysis/analyse_results_history.py --results tests/results --output tests/analysis/output
    .env/bin/python tests/analysis/analyse_results_history.py --until 2026-12-24   # first batch only (thesis figure)

Complements the history section of ``analyse_results.py`` (Spearman / Kruskal-Wallis per metric), which can
only say "significant or not". This script estimates *how large* the effect of showing past rounds is,
so that a null result can be bounded ("if there is an effect, it lies within ±X").

Data: history-rounds verification batches only, completed runs, models never pooled (same loading and
cleaning as ``analyse_results.py``). ``past_rounds`` is the real number of past rounds shown. The score is
recomputed (gems + agents exited + 1 if all exited - dead agents), because the recorded one misses a gem
collected on a beam of the collector's colour. ``--until`` leaves out the batches started after that day; the
confirmation batch of 25-26 December (0 against 2 past rounds) is reported separately in the thesis.

1. Effect sizes. For every family, model, configuration (+ all configurations pooled) and metric:
   - ``diff``: mean with history (past_rounds >= 1) minus mean without (past_rounds = 0);
   - ``slope``: OLS slope of the metric on past_rounds (change per extra past round).
   95% CIs come from a cluster bootstrap over worlds (maps): runs on the same map are not independent.
   With a single world (4A3L4G_interdependent) the bootstrap resamples runs within each history value
   instead, and the CI only describes that map. ``bound`` = max(|ci_low|, |ci_high|): effects larger than
   ±bound are excluded at the 95% level.
2. Sensitivity. History 0 mixes two sources (new runs made after the history fix, and the old history-1
   runs, which also showed 0 past rounds), and the largest history value was run on another day. The run
   date is read from each run's chat_log.csv (``created_at`` of the first call). ``history0_sources.csv``
   compares the two sources of history 0, and the effect sizes are recomputed on the runs of the main batch
   day only (within one day of the most common run date of the family+model).
3. Process metrics, computed per run from history.csv (LLM-controlled rounds only, agents standing on an
   exit excluded), pooled over the agents of the run:
   - ``stay_share``: share of LLM actions that are STAY;
   - ``blocked_rate``: share of move actions after which the agent is still on the same cell;
   - ``oscillation_rate``: share of steps (consecutive duplicates removed) that go back to the cell of two
     steps before (A -> B -> A);
   - ``revisit_rate``: share of steps that enter a cell the agent already visited in the episode;
   - ``longest_stay_streak``: longest run of consecutive STAY actions of any agent (rounds).
   These are more sensitive than success: if history helps against loops, they should move first.

Outputs in ``<output>/history_effects/``:``effect_sizes.csv``, ``history0_sources.csv``,
``process_metrics_runs.csv``, ``process_summary.csv``, ``effects_<family>_<model>.png``,
``process_<family>_<model>.png`` and ``history_effects_report.md``.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyse_results import (CONFIG_LABELS, DEFAULT_OUTPUT, DEFAULT_RESULTS, PAIR_COLORS, POOLED_COLOR,  # noqa: E402
                             TEXT_2, clean_runs, describe, facet_grid, family_label, finish, load_runs, md_table,
                             model_label, plt, slug, sort_frame, two_group_test)
from analyse_results_message import EXIT_MESSAGE_PREFIX, run_path  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

N_BOOT = 5000
SEED = 20261225
POOLED = "All configs"

# name: (label, binary?, shown in the effect-size figure?)
OUTCOMES = {
    "score_ratio": ("Score / max score", False, True),
    "success": ("Success rate", True, True),
    "exit_rate": ("Exit rate", False, True),
    "death_rate": ("Share of agents that died", False, True),
    "gem_rate": ("Share of gems collected", False, True),
    "hit_round_limit": ("Round-limit rate", True, True),
}
PROCESS = {
    "stay_share": ("STAY share", False, True),
    "blocked_rate": ("Blocked moves", False, True),
    "oscillation_rate": ("Oscillation (A→B→A)", False, True),
    "revisit_rate": ("Revisited cells", False, True),
    "longest_stay_streak": ("Longest STAY streak (rounds)", False, False),
}
ALL_METRICS = {**OUTCOMES, **PROCESS}


# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #

def run_date(path: Path) -> pd.Timestamp | None:
    """Time of the run's first API call (``created_at`` in chat_log.csv, UTC), or None if unknown."""
    log = path / "chat_log.csv"
    if not log.is_file():
        return None
    first = pd.read_csv(log, nrows=1)
    if first.empty or "created_at" not in first:
        return None
    return pd.to_datetime(str(first.created_at.iloc[0])[:19])


def process_metrics(path: Path) -> dict[str, float]:
    """Process metrics of one run from its history.csv (see module docstring)."""
    empty = {k: np.nan for k in PROCESS}
    hist_file = path / "history.csv"
    if not hist_file.is_file():
        return empty
    h = pd.read_csv(hist_file, sep=";")
    if h.empty:
        return empty
    llm_actions = stays = moves = blocked = steps = osc_den = osc = revisits = 0
    longest = 0
    for _, a in h.sort_values("round").groupby("agent_id"):
        pos = list(a["agent position"].astype(str))
        acts = list(a["action"].astype(str))
        llm = [not str(m).startswith(EXIT_MESSAGE_PREFIX) for m in a["message"]]
        streak = 0
        for t, (act, is_llm) in enumerate(zip(acts, llm)):
            if not is_llm:
                streak = 0
                continue
            llm_actions += 1
            if act == "STAY":
                stays += 1
                streak += 1
                longest = max(longest, streak)
            else:
                streak = 0
                if t + 1 < len(pos):
                    moves += 1
                    blocked += pos[t + 1] == pos[t]
        path_cells = [p for i, p in enumerate(pos) if i == 0 or p != pos[i - 1]]
        for i in range(1, len(path_cells)):
            steps += 1
            revisits += path_cells[i] in path_cells[:i]
            if i >= 2:
                osc_den += 1
                osc += path_cells[i] == path_cells[i - 2]
    ratio = lambda k, n: k / n if n else np.nan  # noqa: E731
    return {"stay_share": ratio(stays, llm_actions), "blocked_rate": ratio(blocked, moves),
            "oscillation_rate": ratio(osc, osc_den), "revisit_rate": ratio(revisits, steps),
            "longest_stay_streak": float(longest) if llm_actions else np.nan}


def load_history_runs(results: Path, until: pd.Timestamp | None = None) -> pd.DataFrame:
    runs = clean_runs(load_runs(results))
    runs = runs[runs.completed & runs.history_verification & ~runs.memory_batch].copy()
    runs["run_date"] = [run_date(run_path(r)) for r in runs.itertuples()]
    paths = [run_path(r) for r in runs.itertuples()]
    proc = pd.DataFrame([process_metrics(p) for p in paths], index=runs.index)
    runs = pd.concat([runs, proc], axis=1)
    if until is not None:
        runs = runs[runs.run_date.dt.tz_localize(None) < until + pd.Timedelta(days=1)].copy()
    exited = runs["n_agents_exited"]
    runs["score"] = runs["gems_collected"] + exited + (exited == runs["n_agents"]) - runs["n_agents_dead"]
    runs["score_ratio"] = runs["score"] / runs["max_score"]
    gems = runs["n_gems"].where(runs["n_gems"] > 0)
    runs["gem_rate"] = runs["gems_collected"] / gems
    # History 0 has two sources; label every run by its day relative to the family+model main batch day.
    runs["day"] = runs.run_date.dt.normalize()
    mode_day = runs.groupby(["family", "model"]).day.transform(lambda s: s.mode().iloc[0] if s.notna().any() else pd.NaT)
    runs["main_batch_day"] = (runs.day - mode_day).abs() <= pd.Timedelta(days=1)
    return runs


# --------------------------------------------------------------------------- #
# Effect sizes (cluster bootstrap on sufficient statistics)
# --------------------------------------------------------------------------- #

def _stats(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Sufficient statistics of one cluster: diff (n0, s0, n1, s1) and OLS slope (n, Σx, Σy, Σxy, Σx²)."""
    h0, h1 = x == 0, x >= 1
    return np.array([h0.sum(), y[h0].sum(), h1.sum(), y[h1].sum(),
                     len(x), x.sum(), y.sum(), (x * y).sum(), (x * x).sum()], dtype=float)


def _estimates(t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """diff and slope from summed statistics; t has shape (..., 9)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        diff = t[..., 3] / t[..., 2] - t[..., 1] / t[..., 0]
        n, sx, sy, sxy, sxx = (t[..., i] for i in range(4, 9))
        slope = (n * sxy - sx * sy) / (n * sxx - sx * sx)
    return diff, slope


def effect_sizes(df: pd.DataFrame, metric: str, rng: np.random.Generator) -> dict:
    x = df[["world", "past_rounds", metric]].dropna()
    out = {"n": len(x), "n_worlds": x.world.nunique(), "n_h0": int((x.past_rounds == 0).sum()),
           "n_h1plus": int((x.past_rounds >= 1).sum()),
           "mean_h0": x.loc[x.past_rounds == 0, metric].mean(),
           "mean_h1plus": x.loc[x.past_rounds >= 1, metric].mean()}
    if out["n_h0"] == 0 or out["n_h1plus"] == 0:
        return out
    if out["n_worlds"] >= 2:
        out["bootstrap"] = "clusters = worlds"
        clusters = [g for _, g in x.groupby("world")]
        strata = [np.arange(len(clusters))]
    else:
        out["bootstrap"] = "runs within history value (1 world)"
        clusters = [x.iloc[[i]] for i in range(len(x))]
        strata = [np.flatnonzero(x.past_rounds.to_numpy() == v) for v in sorted(x.past_rounds.unique())]
    s = np.stack([_stats(c.past_rounds.to_numpy(float), c[metric].to_numpy(float)) for c in clusters])
    diff, slope = _estimates(s.sum(axis=0))
    weights = np.zeros((N_BOOT, len(clusters)))
    for idx in strata:
        weights[:, idx] = rng.multinomial(len(idx), np.full(len(idx), 1 / len(idx)), size=N_BOOT)
    b_diff, b_slope = _estimates(weights @ s)
    for name, est, boot in [("diff", diff, b_diff), ("slope", slope, b_slope)]:
        boot = boot[np.isfinite(boot)]
        lo, hi = (np.percentile(boot, [2.5, 97.5]) if len(boot) else (np.nan, np.nan))
        p = min(1.0, 2 * min((boot <= 0).mean(), (boot >= 0).mean())) if len(boot) else np.nan
        out.update({name: est, f"{name}_ci_low": lo, f"{name}_ci_high": hi,
                    f"{name}_bound": max(abs(lo), abs(hi)), f"{name}_p_boot": p})
    return out


def all_effects(runs: pd.DataFrame, analysis: str, rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    data = pd.concat([runs, runs.assign(config=POOLED)], ignore_index=True)
    for (fam, model, config), g in data.groupby(["family", "model", "config"], sort=False):
        for metric in ALL_METRICS:
            if g[metric].notna().sum() == 0:
                continue
            rows.append({"analysis": analysis, "family": fam, "model": model, "config": config, "metric": metric,
                         **effect_sizes(g, metric, rng)})
    return sort_frame(pd.DataFrame(rows))


# --------------------------------------------------------------------------- #
# History-0 sources and process summaries
# --------------------------------------------------------------------------- #

def history0_sources(runs: pd.DataFrame) -> pd.DataFrame:
    h0 = runs[runs.past_rounds == 0]
    rows = []
    data = pd.concat([h0, h0.assign(config=POOLED)], ignore_index=True)
    for (fam, model, config), g in data.groupby(["family", "model", "config"], sort=False):
        a, b = g[g.main_batch_day], g[~g.main_batch_day]
        if a.empty or b.empty:
            continue
        for metric, (_, binary, _) in OUTCOMES.items():
            t = two_group_test(a[metric], b[metric], binary)
            rows.append({"family": fam, "model": model, "config": config, "metric": metric,
                         "main_day_dates": ", ".join(sorted({str(d.date()) for d in a.day.dropna()})),
                         "other_dates": ", ".join(sorted({str(d.date()) for d in b.day.dropna()})),
                         "n_main_day": t["n_a"], "mean_main_day": t["mean_a"],
                         "n_other": t["n_b"], "mean_other": t["mean_b"],
                         "difference_other_minus_main": t["difference_b_minus_a"],
                         "test": t["test"], "p_value": t["p_value"]})
    return sort_frame(pd.DataFrame(rows))


def process_summary(runs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    data = pd.concat([runs, runs.assign(config=POOLED)], ignore_index=True)
    for (fam, model, config, past), g in data.groupby(["family", "model", "config", "past_rounds"], sort=False):
        for metric, (_, binary, _) in PROCESS.items():
            d = describe(g[metric], binary)
            if metric != "longest_stay_streak" and pd.notna(d["ci_high"]):
                d["ci_high"] = min(d["ci_high"], 1.0)
            rows.append({"family": fam, "model": model, "config": config, "past_rounds": past, "metric": metric, **d})
    return sort_frame(pd.DataFrame(rows)).sort_values(["family", "model", "config", "metric", "past_rounds"],
                                                      kind="stable")


# --------------------------------------------------------------------------- #
# Figures
# --------------------------------------------------------------------------- #

def _config_colors(configs: list[str]) -> dict[str, str]:
    colors = {c: PAIR_COLORS[i % 2] for i, c in enumerate(configs)}
    colors[POOLED] = POOLED_COLOR
    return colors


def plot_effects(eff: pd.DataFrame, out: Path) -> None:
    metrics = [m for m, (_, _, shown) in ALL_METRICS.items() if shown]
    for (fam, model), g in eff[eff.analysis == "all runs"].groupby(["family", "model"], sort=False):
        configs = [c for c in CONFIG_LABELS if c in set(g.config)]
        colors = _config_colors(configs)
        groups = configs + [POOLED]
        present = [m for m in metrics if m in set(g.metric)]
        fig, axes = plt.subplots(1, 2, figsize=(11, 0.42 * len(present) + 1.6), sharey=True)
        for ax, (name, title) in zip(axes, [("diff", "With history (≥ 1 past round) − without (0)"),
                                            ("slope", "Change per extra past round")]):
            for j, c in enumerate(groups):
                rows = g[g.config == c].set_index("metric")
                offset = (j - (len(groups) - 1) / 2) * 0.22
                for i, m in enumerate(present):
                    if m not in rows.index or pd.isna(rows.at[m, name]):
                        continue
                    r = rows.loc[m]
                    y = i + offset
                    ax.plot([r[f"{name}_ci_low"], r[f"{name}_ci_high"]], [y, y], color=colors[c], linewidth=1.6,
                            solid_capstyle="round", zorder=2)
                    ax.plot([r[name]], [y], marker="o", markersize=4.5, color=colors[c], zorder=3,
                            markerfacecolor="white" if c == POOLED else colors[c])
            ax.axvline(0, color="#999999", linewidth=0.9, zorder=1)
            ax.set_title(title)
            ax.grid(axis="x")
            ax.grid(axis="y", visible=False)
            ax.set_xlabel("Difference in share (−1 to 1)" if name == "diff" else "Change in share per round")
        axes[0].set_yticks(range(len(present)))
        axes[0].set_yticklabels([ALL_METRICS[m][0] for m in present])
        axes[0].invert_yaxis()
        handles = [Line2D([0], [0], color=colors[c], marker="o", linewidth=1.6, label=c,
                          markerfacecolor="white" if c == POOLED else colors[c]) for c in groups]
        method = g.bootstrap.dropna().iloc[0] if g.bootstrap.notna().any() else ""
        finish(fig, out / f"effects_{fam}_{slug(model)}.png",
               f"Effect of history · {family_label(fam)} · {model_label(model)}", handles,
               f"Estimate with 95% bootstrap CI ({method}). Outcomes on top, process metrics below.")


def plot_process(summary: pd.DataFrame, out: Path) -> None:
    for (fam, model), g in summary.groupby(["family", "model"], sort=False):
        configs = [c for c in CONFIG_LABELS if c in set(g.config)]
        colors = _config_colors(configs)
        metrics = [m for m in PROCESS if m in set(g.metric)]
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
            ax.set_title(PROCESS[metric][0])
            ax.set_xlabel("Past rounds shown in the prompt")
            ax.set_xticks(sorted(line.past_rounds.unique()))
            if metric != "longest_stay_streak":
                ax.set_ylim(0, max(0.05, min(1.0, g[g.metric == metric].ci_high.max() * 1.1)))
            else:
                ax.set_ylim(bottom=0)
        handles = [Line2D([0], [0], color=colors[c], linewidth=2, linestyle="--" if c == POOLED else "-", label=c)
                   for c in configs + [POOLED]]
        n = g[g.config != POOLED].groupby(["config", "past_rounds"]).n.max()
        n_text = str(int(n.min())) if n.min() == n.max() else f"{int(n.min())}–{int(n.max())}"
        finish(fig, out / f"process_{fam}_{slug(model)}.png",
               f"Process metrics by history length · {family_label(fam)} · {model_label(model)}", handles,
               f"Mean per episode with 95% CI. n = {n_text} episodes per configuration and value.")


# --------------------------------------------------------------------------- #
# Report
# --------------------------------------------------------------------------- #

def _effect_table(eff: pd.DataFrame, analysis: str) -> pd.DataFrame:
    e = eff[eff.analysis == analysis]
    t = e[["family", "model", "config", "metric", "n", "n_worlds", "mean_h0", "mean_h1plus", "diff", "diff_ci_low",
           "diff_ci_high", "diff_bound", "slope", "slope_ci_low", "slope_ci_high"]].copy()
    t["model"] = t.model.map(model_label)
    return t


def write_report(runs, eff, sources, summary, path: Path) -> None:
    lines = [
        "# History rounds: effect sizes and process metrics",
        "",
        f"Generated {datetime.now():%Y-%m-%d %H:%M} by `tests/analysis/analyse_results_history.py`.",
        "",
        "History-rounds verification batches, completed runs. `diff` = mean with history (≥ 1 past round) − mean "
        "without (0 past rounds). `slope` = change per extra past round (OLS). 95% CIs from a bootstrap "
        f"({N_BOOT} resamples) over worlds; with a single world, over runs within each history value. `diff_bound`: "
        "differences larger than ±bound are excluded at the 95% level. Rates are shares between 0 and 1.",
        "",
        "## Coverage",
        "",
    ]
    cov = runs.groupby(["family", "model", "config", "past_rounds"]).size().unstack(fill_value=0).reset_index()
    cov.columns = [str(c) if not isinstance(c, float) else f"past={int(c)}" for c in cov.columns]
    cov["model"] = cov.model.map(model_label)
    days = runs.groupby(["family", "model", "past_rounds"]).day.agg(
        lambda s: ", ".join(sorted({str(d.date()) for d in s.dropna()}))).reset_index()
    days["model"] = days.model.map(model_label)
    lines += [md_table(cov), "", "Run dates (from chat_log.csv) per history value:", "", md_table(days), ""]

    lines += ["## Effect sizes, all runs", "",
              "Figures: `effects_<family>_<model>.png`.", "", md_table(_effect_table(eff, "all runs"), ".3f"), ""]
    lines += ["## Sensitivity: main batch day only", "",
              "Same analysis without the runs made on another day than the main batch (the new history-0 runs "
              "and, for 2A1L1G cooperative, the history-5 runs). Here history 0 is only the old history-1 runs, "
              "which also showed 0 past rounds.", "",
              md_table(_effect_table(eff, "main batch day only"), ".3f"), ""]
    lines += ["## History 0: the two sources", "",
              "History 0 merges runs from the main batch day (old history-1, 0 past rounds) and runs made later "
              "(after the history fix). A clear difference between them would mean that the history-0 point, and "
              "trends that depend on it, partly reflect the run date.", ""]
    if not sources.empty:
        s = sources.assign(model=sources.model.map(model_label))
        lines += [md_table(s, ".3f"), ""]
    lines += ["## Process metrics by number of past rounds (all configurations pooled)", "",
              "Figures: `process_<family>_<model>.png`. Full table: `process_summary.csv`.", ""]
    pooled = summary[summary.config == POOLED].pivot_table(index=["family", "model", "past_rounds"], columns="metric",
                                                           values="mean", sort=False).reset_index()
    pooled["model"] = pooled.model.map(model_label)
    lines += [md_table(pooled[["family", "model", "past_rounds"] + [m for m in PROCESS if m in pooled]], ".3f"), ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS, help=f"results root (default: {DEFAULT_RESULTS})")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help=f"output directory (default: {DEFAULT_OUTPUT})")
    parser.add_argument("--until", type=pd.Timestamp, help="leave out the runs made after this day (YYYY-MM-DD)")
    args = parser.parse_args()
    out = args.output.expanduser().resolve() / "history_effects"
    out.mkdir(parents=True, exist_ok=True)

    print(f"Loading results from {args.results} ...")
    runs = load_history_runs(args.results.expanduser().resolve(), args.until)
    if runs.empty:
        print("No history-rounds verification runs found.")
        return
    print(f"{len(runs)} completed history-verification runs. Bootstrapping ...")
    rng = np.random.default_rng(SEED)
    eff = pd.concat([all_effects(runs, "all runs", rng),
                     all_effects(runs[runs.main_batch_day], "main batch day only", rng)], ignore_index=True)
    sources = history0_sources(runs)
    summary = process_summary(runs)

    keep = ["family", "world", "model", "config", "past_rounds", "repetition", "run_date", "main_batch_day",
            *OUTCOMES, *PROCESS]
    runs[keep].sort_values(["family", "world", "config", "past_rounds", "repetition"]).to_csv(
        out / "process_metrics_runs.csv", index=False)
    eff.to_csv(out / "effect_sizes.csv", index=False)
    sources.to_csv(out / "history0_sources.csv", index=False)
    summary.to_csv(out / "process_summary.csv", index=False)
    plot_effects(eff, out)
    plot_process(summary, out)
    write_report(runs, eff, sources, summary, out / "history_effects_report.md")
    print(f"Done. Report: {out / 'history_effects_report.md'}")


if __name__ == "__main__":
    main()
