#!/usr/bin/env python3
"""Analyse the LLE experiment results for the thesis.

Usage (from the repository root):
    .env/bin/python tests/analysis/analyse_results.py
    .env/bin/python tests/analysis/analyse_results.py --results tests/results --output tests/analysis/output

Reads every ``run_results.csv`` under the results directory, plus each run's
``chat_log.csv`` for the API metrics. It writes CSV tables, PNG figures and a
``report.md`` to the output directory.

Data decisions (agreed with the author):
- Runs with ``status == failed`` (Ollama server errors, no result) are excluded
  from every statistic and only counted in the data-quality table.
- Results from different LLM models are never pooled; every statistic is per model.
- Runs with different round limits inside the same family+model are pooled
  (this concerns gpt-oss:20b on 2A1L1G_cooperative: limit 30 on world0-2, 20 on world3-9).
- Runs affected by the old parse-failure loop bug (``parse_failure`` and
  ``hit_round_limit`` both True) are corrected: ``hit_round_limit`` is set to
  False and their ``n_rounds`` and API metrics are excluded (set to NaN).
  Score, gems, exits and deaths are kept, as is the parse-failure rate.
- History-rounds verification batches are analysed only in the history-rounds
  section; all other sections use the main batches (history_rounds = 5, i.e. 4 past rounds
  shown, because those runs predate the ChatAgent history fix). The verification
  batches were renumbered on disk so that history-k / history_rounds = k is the
  real number of past rounds shown.
- Cross-episode memory batches (``memory-<id>-<train|eval>-<time>`` directories,
  written by ``tests_runs.py --memory-id``) are analysed only in the memory section
  (output ``memory/``); every other section ignores them. The memory conditions are
  compared only on evaluation batches (frozen memory), never against the main batches,
  which were run with older code and other settings (use ``--memory-id none`` for the
  no-memory baseline). Training batches are only used for the learning curves.
"""

from __future__ import annotations

import argparse
import math
import re
from datetime import datetime
from itertools import combinations, product
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from scipy import stats  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RESULTS = REPO_ROOT / "tests" / "results"
DEFAULT_OUTPUT = Path(__file__).resolve().parent / "output"

# --------------------------------------------------------------------------- #
# Domain constants
# --------------------------------------------------------------------------- #

FAMILY_ORDER = [
    "2A1L_independent",
    "2A2L1G_independent",
    "2A1L_cooperative",
    "2A1L1G_cooperative",
    "2A2L1G_interdependent",
    "4A3L4G_interdependent",
]

MODEL_ORDER = [
    "gpt-oss:20b-cloud",
    "gpt-oss:120b-cloud",
    "deepseek-v4.1-flash:1214-cloud",
]
MODEL_LABELS = {
    "gpt-oss:20b-cloud": "gpt-oss 20b",
    "gpt-oss:120b-cloud": "gpt-oss 120b",
    "deepseek-v4.1-flash:1214-cloud": "deepseek-v4.1-flash",
}

# Reference categorical palette (light mode, white surface), used in fixed slot order.
SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
# Models take the first three slots: that set is validated for all pairs.
MODEL_COLORS = {m: SLOTS[i] for i, m in enumerate(MODEL_ORDER)}
# Two-group colours (comparison families, history configurations): adjacent slots 6-7.
PAIR_COLORS = [SLOTS[5], SLOTS[6]]
POOLED_COLOR = "#4d4d4d"

TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e5e5e5"
BLUE_RAMP = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

FACTORS = {
    "show_available_actions": "Available actions",
    "chain_of_thoughts": "Chain of thought",
    "communication": "Communication",
}
# Same order as the runner's directories: actions-a_cot-c_communication-m.
CONFIGS = list(product((False, True), repeat=3))


def config_label(actions: bool, cot: bool, comm: bool) -> str:
    parts = [name for flag, name in ((actions, "Act"), (cot, "CoT"), (comm, "Com")) if flag]
    return "+".join(parts) if parts else "Base"


CONFIG_LABELS = [config_label(*c) for c in CONFIGS]

OUTCOMES = ["success", "round limit", "parse failure", "invalid action", "other", "agent died"]
# Consecutive slots 3-8 so every pair that touches in a stack is validated.
OUTCOME_COLORS = dict(zip(OUTCOMES, SLOTS[2:8]))

METRICS = {
    # name: (label, binary?)
    "exit_rate": ("Exit rate", False),
    "score": ("Team score", False),
    "score_ratio": ("Score / max score", False),
    "n_agents_dead": ("Agents dead per episode", False),
    "death_rate": ("Share of agents that died", False),
    "any_death": ("Episodes with at least one death", True),
    "gems_collected": ("Gems collected", False),
    "parse_failure": ("Parse-failure rate", True),
    "invalid_action_taken": ("Invalid-action rate", True),
    "hit_round_limit": ("Round-limit rate", True),
    "success": ("Success rate (all exited, none dead)", True),
    "max_score_reached": ("Episodes reaching the max score", True),
    "n_rounds": ("Rounds played", False),
    "api_calls": ("API calls per episode", False),
    "total_duration_min": ("Total API time per episode (min)", False),
    "mean_call_duration_s": ("Mean duration per API call (s)", False),
    "mean_prompt_eval_count": ("Mean prompt tokens per call", False),
    "mean_eval_count": ("Mean output tokens per call", False),
}
MIN_N_FOR_CI = 3
ALL_PAST = 99  # sentinel in "past_rounds": the model saw every past round (old history_rounds = 0)
RATE_METRICS = {m for m, (_, b) in METRICS.items() if b} | {"exit_rate", "score_ratio", "death_rate"}

API_METRICS = ["total_duration_min", "mean_call_duration_s", "api_calls", "mean_prompt_eval_count", "mean_eval_count"]
OUTCOME_METRICS = ["exit_rate", "score", "n_agents_dead", "gems_collected", "parse_failure",
                   "invalid_action_taken", "hit_round_limit"]
OVERALL_METRICS = ["success", "score_ratio", "exit_rate", "death_rate", "hit_round_limit",
                   "invalid_action_taken", "parse_failure"]
EFFECT_METRICS = ["score_ratio", "success", "exit_rate", "death_rate", "gems_collected", "hit_round_limit"]
HISTORY_METRICS = ["score_ratio", "success", "exit_rate", "death_rate", "gems_collected", "hit_round_limit",
                   "mean_prompt_eval_count", "total_duration_min"]

COMPARISONS = [
    {
        "key": "comparison_1_no_gem_vs_gem",
        "title": "Comparison 1: 2A1L cooperative (no gem) vs 2A1L1G cooperative (one gem)",
        "families": ("2A1L_cooperative", "2A1L1G_cooperative"),
        "metrics": ["max_score_reached", "score_ratio", "n_agents_dead", "any_death"],
        "questions": "Is the maximum score reached more easily without a gem? Are there fewer deaths without a gem?",
    },
    {
        "key": "comparison_2_independent_vs_interdependent",
        "title": "Comparison 2: 2A2L1G independent vs 2A2L1G interdependent",
        "families": ("2A2L1G_independent", "2A2L1G_interdependent"),
        "metrics": ["exit_rate", "gems_collected", "score", "hit_round_limit", "n_agents_dead"],
        "questions": "Exit rate, gems, score, round-limit rate and deaths.",
    },
    {
        "key": "comparison_3_cooperative_vs_interdependent",
        "title": "Comparison 3: 2A1L1G cooperative vs 2A2L1G interdependent",
        "families": ("2A1L1G_cooperative", "2A2L1G_interdependent"),
        "metrics": ["exit_rate", "gems_collected", "score", "hit_round_limit", "n_agents_dead"],
        "questions": "Exit rate, gems, score, round-limit rate and deaths.",
    },
]

BOOL_COLUMNS = ["show_available_actions", "chain_of_thoughts", "communication", "hit_round_limit",
                "success", "parse_failure", "invalid_action_taken"]
NUMERIC_COLUMNS = ["repetition", "history_rounds", "n_agents", "n_gems", "n_lasers", "max_score", "round_limit",
                   "n_rounds", "gems_collected", "gems_total", "n_agents_exited", "n_agents_dead", "exit_rate", "score",
                   "memory_version", "n_lessons"]
MEMORY_DIR = re.compile(r"^memory-(?P<id>.+)-(?P<phase>train|eval)-(?P<time>\d{8}T[\d.]+)$")
MEMORY_METRICS = ["score_ratio", "success", "exit_rate", "death_rate", "gems_collected", "hit_round_limit"]
NO_MEMORY_COLOR = "#a6a6a6"


def family_label(family: str) -> str:
    return family.replace("_", " ")


def model_label(model: str) -> str:
    return MODEL_LABELS.get(model, model)


def model_color(model: str) -> str:
    if model in MODEL_COLORS:
        return MODEL_COLORS[model]
    # A new model takes the next free slot (fixed order, never cycled).
    extra = [m for m in MODEL_COLORS if m not in MODEL_ORDER]
    MODEL_COLORS[model] = SLOTS[len(MODEL_ORDER) + len(extra)]
    return MODEL_COLORS[model]


def world_sort_key(world: str):
    match = re.search(r"(\d+)$", world)
    return (0 if world.startswith("world") else 1, int(match.group(1)) if match else 0, world)


# --------------------------------------------------------------------------- #
# Loading and cleaning
# --------------------------------------------------------------------------- #

def to_bool(series: pd.Series) -> pd.Series:
    mapping = {"true": True, "false": False, "1": True, "0": False}
    return series.map(lambda v: v if isinstance(v, (bool, np.bool_)) else mapping.get(str(v).strip().lower(), np.nan))


def read_chat_log(path: Path) -> dict[str, float]:
    empty = {k: np.nan for k in ["api_calls", "total_duration_min", "mean_call_duration_s",
                                 "mean_prompt_eval_count", "mean_eval_count"]}
    if not path.is_file():
        return empty
    log = pd.read_csv(path)
    if log.empty:
        return {**empty, "api_calls": 0}
    duration = pd.to_numeric(log["total_duration"], errors="coerce")  # nanoseconds
    return {
        "api_calls": len(log),
        "total_duration_min": duration.sum() / 60e9,
        "mean_call_duration_s": duration.mean() / 1e9,
        "mean_prompt_eval_count": pd.to_numeric(log["prompt_eval_count"], errors="coerce").mean(),
        "mean_eval_count": pd.to_numeric(log["eval_count"], errors="coerce").mean(),
    }


def load_runs(results_root: Path) -> pd.DataFrame:
    frames = []
    for csv_path in sorted(results_root.rglob("run_results.csv")):
        rel = csv_path.relative_to(results_root).parts
        if len(rel) < 4:
            continue
        df = pd.read_csv(csv_path)
        df["family"] = rel[0]
        df["world"] = rel[1]
        df["history_verification"] = any(p.startswith("history-rounds-verification") for p in rel[3:-1])
        memory_match = next((MEMORY_DIR.match(p) for p in rel[3:-1] if MEMORY_DIR.match(p)), None)
        df["memory_batch"] = memory_match is not None
        df["memory_phase"] = memory_match["phase"] if memory_match else ""
        df["memory_time"] = memory_match["time"] if memory_match else ""
        df["row_in_batch"] = range(len(df))  # runs are appended in the order they were played
        if memory_match:
            # memory_id is in the CSV unslugged; the directory name is only a fallback
            ids = df["memory_id"] if "memory_id" in df else pd.Series(np.nan, index=df.index)
            df["memory_id"] = ids.fillna(memory_match["id"]).astype(str)
        df["batch_dir"] = str(csv_path.parent)
        frames.append(df)
    if not frames:
        raise FileNotFoundError(f"No run_results.csv found under {results_root}")
    runs = pd.concat(frames, ignore_index=True)
    for col in ["memory_id", "memory_origin", "reflection_status"]:
        runs[col] = runs[col].fillna("").astype(str) if col in runs else ""
    for col in ["memory_version", "n_lessons"]:
        if col not in runs:
            runs[col] = np.nan
    # Path columns written by the runner are stale absolute paths; "api_calls" would also clash with the metric.
    runs = runs.drop(columns=["run_directory", "history", "prompt_history", "api_calls", "run_results",
                              "api_metrics"], errors="ignore")

    for col in BOOL_COLUMNS:
        runs[col] = to_bool(runs[col])
    for col in NUMERIC_COLUMNS:
        runs[col] = pd.to_numeric(runs[col], errors="coerce")

    # The run_directory column holds stale absolute paths: rebuild it from the layout.
    def run_dir(row) -> Path:
        base = Path(row.batch_dir)
        if row.history_verification:
            base = base / f"history-{int(row.history_rounds)}"
        slug = (f"actions-{int(bool(row.show_available_actions))}_cot-{int(bool(row.chain_of_thoughts))}"
                f"_communication-{int(bool(row.communication))}")
        return base / slug / f"run-{int(row.repetition):02d}"

    api = [read_chat_log(run_dir(row) / "chat_log.csv") for row in runs.itertuples()]
    runs = pd.concat([runs, pd.DataFrame(api, index=runs.index)], axis=1)
    runs["chat_log_found"] = runs["api_calls"].notna()
    return runs


def clean_runs(runs: pd.DataFrame) -> pd.DataFrame:
    runs = runs.copy()
    runs["completed"] = runs["status"].eq("completed")
    runs["config"] = [config_label(bool(a), bool(c), bool(m)) if r else None for a, c, m, r in
                      zip(runs.show_available_actions, runs.chain_of_thoughts, runs.communication, runs.completed)]

    # Old parse-failure loop bug: the episode kept going until the round limit.
    affected = runs["completed"] & runs["parse_failure"].eq(True) & runs["hit_round_limit"].eq(True)
    runs["parse_bug_corrected"] = affected
    runs.loc[affected, "hit_round_limit"] = False
    runs.loc[affected, ["n_rounds", *API_METRICS]] = np.nan

    # Past rounds the model actually saw. Runs made before the ChatAgent history fix have no
    # past_rounds_shown column: there, setting k showed k-1 past rounds (main batches: 5 -> 4).
    # The verification batches were renumbered on disk to the real count (old history-1 merged into
    # history-0, history-k renamed history-(k-1)), so their history_rounds is used as is.
    hist = runs["history_rounds"]
    legacy = hist.where(runs["history_verification"], hist - 1)
    if "past_rounds_shown" in runs:
        runs["past_rounds"] = pd.to_numeric(runs["past_rounds_shown"], errors="coerce").fillna(legacy)
    else:
        runs["past_rounds"] = legacy

    runs["score_ratio"] = runs["score"] / runs["max_score"]
    runs["death_rate"] = runs["n_agents_dead"] / runs["n_agents"]
    runs["any_death"] = runs["n_agents_dead"] > 0
    runs["max_score_reached"] = runs["score"] >= runs["max_score"]

    def outcome(r) -> str:
        if r.parse_failure:
            return "parse failure"
        if r.invalid_action_taken:
            return "invalid action"
        if r.n_agents_dead > 0:
            return "agent died"
        if r.success:
            return "success"
        if r.hit_round_limit:
            return "round limit"
        return "other"

    runs["outcome"] = [outcome(r) if r.completed else None for r in runs.itertuples()]
    return runs


def data_quality(runs: pd.DataFrame) -> pd.DataFrame:
    runs = runs[~runs.memory_batch]  # memory batches have their own table (memory/memory_data_quality.csv)
    g = runs.groupby(["family", "model", "history_verification"], sort=False)
    table = g.agg(
        rows=("run_id", "size"),
        failed_server_error=("completed", lambda s: int((~s).sum())),
        completed=("completed", "sum"),
        worlds=("world", "nunique"),
        round_limits=("round_limit", lambda s: ", ".join(str(int(v)) for v in sorted(s.dropna().unique()))),
        history_rounds=("history_rounds", lambda s: ", ".join(str(int(v)) for v in sorted(s.dropna().unique()))),
        repetitions_max=("repetition", "max"),
        parse_bug_corrected=("parse_bug_corrected", "sum"),
    ).reset_index()
    missing = runs[runs.completed & ~runs.chat_log_found].groupby(["family", "model", "history_verification"]).size()
    table = table.merge(missing.rename("completed_without_chat_log").reset_index(), how="left",
                        on=["family", "model", "history_verification"])
    table["completed_without_chat_log"] = table["completed_without_chat_log"].fillna(0).astype(int)
    inval = runs[runs.completed & runs.invalid_action_taken.eq(True) & runs.hit_round_limit.eq(True)]
    counts = inval.groupby(["family", "model", "history_verification"]).size().rename("invalid_action_and_round_limit")
    table = table.merge(counts.reset_index(), how="left", on=["family", "model", "history_verification"])
    table["invalid_action_and_round_limit"] = table["invalid_action_and_round_limit"].fillna(0).astype(int)
    return sort_frame(table)


def sort_frame(df: pd.DataFrame) -> pd.DataFrame:
    keys = []
    if "family" in df:
        keys.append(df["family"].map(lambda f: FAMILY_ORDER.index(f) if f in FAMILY_ORDER else 99))
    if "model" in df:
        keys.append(df["model"].map(lambda m: MODEL_ORDER.index(m) if m in MODEL_ORDER else 99))
    if "config" in df:
        keys.append(df["config"].map(lambda c: CONFIG_LABELS.index(c) if c in CONFIG_LABELS else -1))
    if not keys:
        return df
    order = pd.DataFrame({f"k{i}": k for i, k in enumerate(keys)}, index=df.index)
    return df.loc[order.sort_values(list(order.columns), kind="stable").index].reset_index(drop=True)


# --------------------------------------------------------------------------- #
# Statistics helpers
# --------------------------------------------------------------------------- #

def wilson(k: float, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def describe(values: pd.Series, binary: bool) -> dict[str, float]:
    x = values.dropna().astype(float)
    n = len(x)
    if n == 0:
        return {"n": 0, "mean": np.nan, "sd": np.nan, "median": np.nan, "ci_low": np.nan, "ci_high": np.nan}
    mean = x.mean()
    sd = x.std(ddof=1) if n > 1 else 0.0
    if n < MIN_N_FOR_CI:
        lo = hi = np.nan  # an interval from 1-2 episodes is not informative
    elif binary:
        lo, hi = wilson(x.sum(), n)
    elif sd > 0:
        half = stats.t.ppf(0.975, n - 1) * sd / math.sqrt(n)
        lo, hi = mean - half, mean + half
    else:
        lo = hi = mean
    if not binary and (x >= 0).all():
        lo = max(lo, 0.0)  # counts, durations and rates cannot be negative
    return {"n": n, "mean": mean, "sd": sd, "median": x.median(), "ci_low": lo, "ci_high": hi}


def summarise(df: pd.DataFrame, by: list[str], metrics: list[str]) -> pd.DataFrame:
    rows = []
    for keys, g in df.groupby(by, sort=False):
        keys = keys if isinstance(keys, tuple) else (keys,)
        for m in metrics:
            d = describe(g[m], METRICS[m][1])
            if m in RATE_METRICS and pd.notna(d["ci_high"]):
                d["ci_high"] = min(d["ci_high"], 1.0)
            rows.append({**dict(zip(by, keys)), "metric": m, **d})
    return sort_frame(pd.DataFrame(rows))


def with_pooled_config(df: pd.DataFrame) -> pd.DataFrame:
    """Duplicate rows with config='All' so summaries include the pooled value."""
    return pd.concat([df, df.assign(config="All")], ignore_index=True)


def two_group_test(a: pd.Series, b: pd.Series, binary: bool) -> dict[str, float]:
    a, b = a.dropna().astype(float), b.dropna().astype(float)
    out = {"n_a": len(a), "n_b": len(b), "mean_a": a.mean() if len(a) else np.nan,
           "mean_b": b.mean() if len(b) else np.nan}
    out["difference_b_minus_a"] = out["mean_b"] - out["mean_a"]
    if len(a) == 0 or len(b) == 0:
        return {**out, "test": "", "statistic": np.nan, "p_value": np.nan}
    if binary:
        table = [[a.sum(), len(a) - a.sum()], [b.sum(), len(b) - b.sum()]]
        stat, p = stats.fisher_exact(table)
        return {**out, "test": "Fisher exact", "statistic": stat, "p_value": p}
    if a.nunique() == 1 and b.nunique() == 1 and a.iloc[0] == b.iloc[0]:
        return {**out, "test": "Mann-Whitney U", "statistic": np.nan, "p_value": 1.0}
    stat, p = stats.mannwhitneyu(a, b, alternative="two-sided")
    return {**out, "test": "Mann-Whitney U", "statistic": stat, "p_value": p}


def holm(p_values: pd.Series) -> pd.Series:
    p = p_values.astype(float)
    valid = p.dropna().sort_values()
    m = len(valid)
    adjusted = pd.Series(np.nan, index=p.index)
    running = 0.0
    for rank, (idx, value) in enumerate(valid.items()):
        running = max(running, min(1.0, (m - rank) * value))
        adjusted[idx] = running
    return adjusted


def welch_ci(a: pd.Series, b: pd.Series) -> tuple[float, float]:
    """95% CI for mean(b) - mean(a)."""
    a, b = a.dropna().astype(float), b.dropna().astype(float)
    if len(a) < 2 or len(b) < 2:
        return (np.nan, np.nan)
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    diff = b.mean() - a.mean()
    se = math.sqrt(va + vb)
    if se == 0:
        return (diff, diff)
    dof = (va + vb) ** 2 / ((va ** 2) / (len(a) - 1) + (vb ** 2) / (len(b) - 1))
    half = stats.t.ppf(0.975, dof) * se
    return (diff - half, diff + half)


# --------------------------------------------------------------------------- #
# Plot helpers
# --------------------------------------------------------------------------- #

plt.rcParams.update({
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.labelcolor": TEXT_2,
    "axes.edgecolor": "#bfbfbf",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.grid.axis": "y",
    "axes.axisbelow": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "xtick.color": TEXT_2,
    "ytick.color": TEXT_2,
    "text.color": TEXT,
    "legend.frameon": False,
    "savefig.dpi": 200,
    "savefig.facecolor": "white",
})


def facet_grid(n: int, ncols: int = 3, width: float = 5.0, height: float = 3.4):
    ncols = max(1, min(ncols, n))
    nrows = math.ceil(n / ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(width * ncols, height * nrows), squeeze=False)
    for ax in axes.flat[n:]:
        ax.set_visible(False)
    return fig, list(axes.flat[:n])


def finish(fig, path: Path, title: str, handles: list, subtitle: str | None = None) -> None:
    header_in = 0.75 if subtitle else 0.55
    top = 1 - header_in / fig.get_figheight()
    fig.suptitle(title, x=0.01, y=0.995, ha="left", va="top", fontsize=12, fontweight="bold")
    if subtitle:
        fig.text(0.01, 1 - 0.38 / fig.get_figheight(), subtitle, ha="left", va="top", fontsize=8.5, color=TEXT_2)
    if handles:
        fig.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.995, 0.995), ncol=min(len(handles), 6),
                   fontsize=8.5, handlelength=1.2)
    fig.tight_layout(rect=(0, 0, 1, top))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def finish_legend_below(fig, path: Path, title: str, handles: list, subtitle: str, ncol: int = 2) -> None:
    """Like finish(), but the legend goes under the panels: the memory labels are too long for the header."""
    rows = -(-len(handles) // ncol)
    bottom = (0.3 + 0.24 * rows) / fig.get_figheight()
    fig.suptitle(title, x=0.01, y=0.995, ha="left", va="top", fontsize=12, fontweight="bold")
    fig.text(0.01, 1 - 0.38 / fig.get_figheight(), subtitle, ha="left", va="top", fontsize=8.5, color=TEXT_2)
    fig.tight_layout(rect=(0, bottom, 1, 1 - 0.75 / fig.get_figheight()))
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.005), ncol=ncol, fontsize=8.5,
               frameon=False, handlelength=1.2)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def patches(items: list[tuple[str, str]]) -> list:
    return [Patch(facecolor=color, label=label) for label, color in items]


def model_handles(models) -> list:
    return patches([(model_label(m), model_color(m)) for m in models])


def grouped_bars(ax, x_values, x_labels, groups, colors, lookup, annotate_n=False, rotate=35):
    """Draw grouped bars. lookup(x, group) -> dict(mean, ci_low, ci_high, n) or None."""
    present = [g for g in groups if any(_valid(lookup(x, g)) for x in x_values)]
    k = len(present)
    width = min(0.8 / k, 0.3) if k else 0.8
    for i, g in enumerate(present):
        offset = (i - (k - 1) / 2) * width
        xs, ys, lo, hi, ns = [], [], [], [], []
        for j, x in enumerate(x_values):
            r = lookup(x, g)
            if not _valid(r):
                continue
            xs.append(j + offset)
            ys.append(r["mean"])
            lo.append(r["ci_low"] if pd.notna(r.get("ci_low")) else r["mean"])
            hi.append(r["ci_high"] if pd.notna(r.get("ci_high")) else r["mean"])
            ns.append(r["n"])
        ys, lo, hi = map(np.asarray, (ys, lo, hi))
        ax.bar(xs, ys, width * 0.9, color=colors[g], zorder=2, linewidth=0)
        zero = [x for x, y in zip(xs, ys) if y == 0]
        if zero:  # a measured zero stays visible, unlike a missing bar
            ax.plot(zero, [0] * len(zero), linestyle="none", marker="_", markersize=width * 40,
                    markeredgewidth=2.5, color=colors[g], zorder=4, clip_on=False)
        ax.errorbar(xs, ys, yerr=[np.clip(ys - lo, 0, None), np.clip(hi - ys, 0, None)], fmt="none",
                    ecolor=POOLED_COLOR, elinewidth=0.8, capsize=1.5, zorder=3)
        if annotate_n:
            for x, y, n in zip(xs, hi, ns):
                ax.text(x, y, f"n={int(n)}", ha="center", va="bottom", fontsize=5.5, color=TEXT_2)
    ax.set_xticks(range(len(x_values)))
    ax.set_xticklabels(x_labels, rotation=rotate, ha="right" if rotate else "center")
    ax.axhline(0, color="#bfbfbf", linewidth=0.8, zorder=1)
    return present


def _valid(r) -> bool:
    return r is not None and pd.notna(r.get("mean"))


def make_lookup(summary: pd.DataFrame, x_col: str, group_col: str, **filters):
    sub = summary
    for col, val in filters.items():
        sub = sub[sub[col] == val]
    index = {(row[x_col], row[group_col]): row for row in sub.to_dict("records")}
    return lambda x, g: index.get((x, g))


def set_rate_axis(ax, metric: str) -> None:
    if metric in RATE_METRICS:
        ax.set_ylim(0, 1.08)


def models_in(df: pd.DataFrame) -> list[str]:
    present = list(dict.fromkeys(df["model"]))
    return [m for m in MODEL_ORDER if m in present] + [m for m in present if m not in MODEL_ORDER]


def families_in(df: pd.DataFrame) -> list[str]:
    present = set(df["family"])
    return [f for f in FAMILY_ORDER if f in present] + sorted(present - set(FAMILY_ORDER))


def round_limit_note(main: pd.DataFrame, families) -> str:
    parts = []
    for fam in families:
        sub = main[main.family == fam]
        per_model = []
        for m in models_in(sub):
            limits = sorted(int(v) for v in sub[sub.model == m].round_limit.dropna().unique())
            per_model.append(f"{model_label(m)} {'/'.join(map(str, limits))}")
        parts.append(f"{family_label(fam)}: {', '.join(per_model)}")
    return "Round limit · " + " | ".join(parts)


# --------------------------------------------------------------------------- #
# Sections
# --------------------------------------------------------------------------- #

def plot_metric_by_configuration(summary, main, metric, path, title, families=None):
    families = families or families_in(main)
    fig, axes = facet_grid(len(families))
    all_models = models_in(main)
    for ax, fam in zip(axes, families):
        lookup = make_lookup(summary, "config", "model", family=fam, metric=metric)
        grouped_bars(ax, CONFIG_LABELS, CONFIG_LABELS, all_models, {m: model_color(m) for m in all_models}, lookup)
        ax.set_title(family_label(fam))
        ax.set_ylabel(METRICS[metric][0])
        set_rate_axis(ax, metric)
        sub = main[main.family == fam]
        if metric == "score":
            ax.axhline(sub.max_score.max(), color=TEXT_2, linestyle="--", linewidth=0.8)
            ax.text(7.45, sub.max_score.max(), "max", ha="right", va="bottom", fontsize=7, color=TEXT_2)
            low = min(0, summary[(summary.family == fam) & (summary.metric == "score")]["mean"].min())
            ax.set_ylim(low - 0.1 * abs(low) if low < 0 else 0, sub.max_score.max() * 1.12)
        if metric == "gems_collected":
            ax.set_ylim(0, max(1, sub.n_gems.max()) * 1.1)
    finish(fig, path, title, model_handles(all_models),
           "Bars: mean per configuration, error bars: 95% CI (none when n < 3). Act = available actions shown, "
           "CoT = chain of thought, Com = communication.")


def section_api(main: pd.DataFrame, out: Path) -> pd.DataFrame:
    summary = summarise(main, ["family", "model", "config"], API_METRICS)
    summary.to_csv(out / "api_usage_by_configuration.csv", index=False)
    titles = {
        "total_duration_min": ("api_duration_total_minutes_by_configuration.png", "Total API time per episode (minutes)"),
        "mean_call_duration_s": ("api_duration_per_call_seconds_by_configuration.png", "Mean duration of one API call (seconds)"),
        "api_calls": ("api_calls_by_configuration.png", "API calls per episode"),
        "mean_prompt_eval_count": ("prompt_eval_count_by_configuration.png", "Mean prompt (input) tokens per API call"),
        "mean_eval_count": ("eval_count_by_configuration.png", "Mean output tokens per API call"),
    }
    for metric, (file, title) in titles.items():
        plot_metric_by_configuration(summary, main, metric, out / file, title)
    return summary


def section_outcomes(main: pd.DataFrame, out: Path) -> pd.DataFrame:
    metrics = OUTCOME_METRICS + ["success", "score_ratio", "death_rate", "n_rounds"]
    summary = summarise(main, ["family", "model", "config"], metrics)
    summary.to_csv(out / "lle_outcomes_by_configuration.csv", index=False)
    for metric in OUTCOME_METRICS:
        families = families_in(main)
        if metric == "gems_collected":
            families = [f for f in families if main[main.family == f].n_gems.max() > 0]
        plot_metric_by_configuration(summary, main, metric, out / f"{metric}_by_configuration.png",
                                     f"{METRICS[metric][0]} by configuration", families)
    return summary


def plot_conditional(main, out_path, title, x_col, x_max_col, metric, families, subtitle):
    fig, axes = facet_grid(len(families))
    all_models = models_in(main)
    rows = []
    for ax, fam in zip(axes, families):
        sub = main[main.family == fam]
        x_values = list(range(int(sub[x_max_col].max()) + 1))
        summary = summarise(sub, ["model", x_col], [metric])
        rows.append(summary.assign(family=fam))
        lookup = make_lookup(summary, x_col, "model")
        grouped_bars(ax, x_values, [str(x) for x in x_values], all_models,
                     {m: model_color(m) for m in all_models}, lookup, annotate_n=True, rotate=0)
        ax.set_title(family_label(fam))
        ax.set_xlabel(METRICS.get(x_col, (x_col.replace("_", " "),))[0] if x_col in METRICS else x_col.replace("_", " "))
        ax.set_ylabel(METRICS[metric][0])
        ax.set_ylim(0, 1.15)
    finish(fig, out_path, title, model_handles(all_models), subtitle)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def plot_stacked_share(ax, x_labels, shares: pd.DataFrame, categories, colors, label_min=0.08):
    bottom = np.zeros(len(shares))
    for cat in categories:
        values = shares[cat].to_numpy() if cat in shares else np.zeros(len(shares))
        ax.bar(range(len(shares)), values, 0.7, bottom=bottom, color=colors[cat], edgecolor="white",
               linewidth=1.0, zorder=2)
        for i, (v, b) in enumerate(zip(values, bottom)):
            if v >= label_min:
                ax.text(i, b + v / 2, f"{v:.0%}", ha="center", va="center", fontsize=6.5, color=TEXT)
        bottom += values
    ax.set_xticks(range(len(shares)))
    ax.set_xticklabels(x_labels, rotation=35, ha="right")
    ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))


def section_gems_deaths_and_round_limit(main: pd.DataFrame, out: Path, tests: list) -> dict[str, pd.DataFrame]:
    gem_families = [f for f in families_in(main) if main[main.family == f].n_gems.max() > 0]
    tables = {}
    tables["gems_vs_death"] = plot_conditional(
        main, out / "death_by_gems_collected.png", "Are there more deaths when gems are collected?",
        "gems_collected", "n_gems", "any_death", gem_families,
        "Share of episodes with at least one agent death, by number of gems collected (95% Wilson CI, n per bar). "
        "Gem collection also means more steps near lasers: this shows association, not cause.")
    tables["gems_vs_death"].to_csv(out / "death_by_gems_collected.csv", index=False)

    for fam in gem_families:
        sub = main[main.family == fam]
        for m in models_in(sub):
            s = sub[sub.model == m]
            r = two_group_test(s[s.gems_collected == 0].any_death, s[s.gems_collected > 0].any_death, True)
            tests.append({"analysis": "deaths vs gems collected", "family": fam, "model": m,
                          "metric": "any_death", "group_a": "no gem collected", "group_b": "at least one gem", **r})

    families = families_in(main)
    tables["hit_vs_exits"] = plot_conditional(
        main, out / "round_limit_by_agents_exited.png", "Is the round limit hit when some agents already exited?",
        "n_agents_exited", "n_agents", "hit_round_limit", families,
        "Share of episodes that hit the round limit, by number of agents on an exit at the end (95% Wilson CI, n per bar).")
    tables["hit_vs_exits"].to_csv(out / "round_limit_by_agents_exited.csv", index=False)
    tables["hit_vs_gems"] = plot_conditional(
        main, out / "round_limit_by_gems_collected.png", "Is the round limit hit when gems are collected?",
        "gems_collected", "n_gems", "hit_round_limit", gem_families,
        "Share of episodes that hit the round limit, by number of gems collected (95% Wilson CI, n per bar).")
    tables["hit_vs_gems"].to_csv(out / "round_limit_by_gems_collected.csv", index=False)

    # Composition of the episodes that hit the round limit.
    hit = main[main.hit_round_limit.eq(True)].copy()
    hit["exits_state"] = np.where(hit.n_agents_exited > 0, "some agents exited", "no agent exited")
    hit["gems_state"] = np.select(
        [hit.n_gems == 0, hit.gems_collected == 0, hit.gems_collected < hit.n_gems],
        ["no gem in world", "no gem collected", "some gems collected"], "all gems collected")
    rows = []
    for (fam, m), g in hit.groupby(["family", "model"]):
        row = {"family": fam, "model": m, "n_round_limit_episodes": len(g)}
        for col in ("exits_state", "gems_state"):
            for state, count in g[col].value_counts().items():
                row[state] = count
        rows.append(row)
    composition = sort_frame(pd.DataFrame(rows)).fillna(0)
    composition.to_csv(out / "round_limit_episode_composition.csv", index=False)
    tables["hit_composition"] = composition

    if not composition.empty:
        labels = [f"{family_label(f)}\n{model_label(m)} (n={int(n)})" for f, m, n in
                  zip(composition.family, composition.model, composition.n_round_limit_episodes)]
        panels = [
            ("exits", "Were agents already on an exit when the round limit was hit?",
             ["no agent exited", "some agents exited"]),
            ("gems", "Were gems collected when the round limit was hit?",
             ["no gem collected", "some gems collected", "all gems collected", "no gem in world"]),
        ]
        for name, title, cats in panels:
            colors = dict(zip(cats, SLOTS[2:2 + len(cats)]))
            shares = composition.reindex(columns=cats, fill_value=0).div(composition.n_round_limit_episodes, axis=0)
            fig, ax = plt.subplots(figsize=(max(8, 0.95 * len(labels)), 4.6))
            plot_stacked_share(ax, labels, shares, cats, colors)
            finish(fig, out / f"round_limit_composition_{name}.png", title,
                   patches([(c, colors[c]) for c in cats]),
                   "Only episodes that hit the round limit; share of those episodes in each state.")
    return tables


def section_outcome_breakdown(main: pd.DataFrame, out: Path) -> pd.DataFrame:
    counts = main.groupby(["family", "model", "config", "outcome"]).size().rename("n").reset_index()
    totals = counts.groupby(["family", "model", "config"]).n.transform("sum")
    counts["share"] = counts.n / totals
    counts = sort_frame(counts)
    counts.to_csv(out / "outcome_breakdown_by_configuration.csv", index=False)
    present_outcomes = [o for o in OUTCOMES if o in set(counts.outcome)]
    handles = patches([(o, OUTCOME_COLORS[o]) for o in present_outcomes])

    for m in models_in(main):
        sub = counts[counts.model == m]
        families = families_in(sub)
        fig, axes = facet_grid(len(families))
        for ax, fam in zip(axes, families):
            shares = (sub[sub.family == fam].pivot(index="config", columns="outcome", values="share")
                      .reindex([c for c in CONFIG_LABELS if c in set(sub[sub.family == fam].config)]).fillna(0))
            plot_stacked_share(ax, list(shares.index), shares, present_outcomes, OUTCOME_COLORS)
            ax.set_title(family_label(fam))
        finish(fig, out / f"outcome_breakdown_by_configuration_{slug(m)}.png",
               f"How episodes ended, by configuration ({model_label(m)})", handles,
               "Share of episodes per outcome. Precedence: parse failure > invalid action > agent died > success > "
               "round limit > other.")

    by_family = main.groupby(["model", "family", "outcome"]).size().rename("n").reset_index()
    by_family["share"] = by_family.n / by_family.groupby(["model", "family"]).n.transform("sum")
    by_family = sort_frame(by_family)
    by_family.to_csv(out / "outcome_breakdown_by_world_type.csv", index=False)
    models = models_in(main)
    fig, axes = facet_grid(len(models))
    for ax, m in zip(axes, models):
        sub = by_family[by_family.model == m]
        shares = sub.pivot(index="family", columns="outcome", values="share").reindex(families_in(sub)).fillna(0)
        plot_stacked_share(ax, [family_label(f) for f in shares.index], shares, present_outcomes, OUTCOME_COLORS)
        ax.set_title(model_label(m))
    finish(fig, out / "outcome_breakdown_by_world_type.png", "How episodes ended, by world type", handles,
           "Share of episodes per outcome, all configurations pooled.")
    return counts


def slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", text).strip("_")


def section_overall(main: pd.DataFrame, out: Path) -> pd.DataFrame:
    summary = summarise(main, ["model", "family"], OVERALL_METRICS + ["score", "gems_collected", "n_rounds"])
    summary.to_csv(out / "world_type_summary.csv", index=False)
    families = families_in(main)
    labels = [family_label(f) for f in families]
    fig, axes = facet_grid(len(OVERALL_METRICS), ncols=3, width=5.2, height=3.6)
    models = models_in(main)
    for ax, metric in zip(axes, OVERALL_METRICS):
        lookup = make_lookup(summary, "family", "model", metric=metric)
        grouped_bars(ax, families, labels, models, {m: model_color(m) for m in models}, lookup)
        ax.set_title(METRICS[metric][0])
        set_rate_axis(ax, metric)
    finish(fig, out / "world_type_comparison.png", "Comparison of the world types", model_handles(models),
           "All configurations pooled (history rounds = 5). Mean with 95% CI. Round limits differ between world types; "
           "see report.md.")
    return summary


def section_comparisons(main: pd.DataFrame, out: Path, tests: list) -> pd.DataFrame:
    pooled = with_pooled_config(main)
    x_values = ["All"] + CONFIG_LABELS
    all_rows = []
    for comp in COMPARISONS:
        fam_a, fam_b = comp["families"]
        data = pooled[pooled.family.isin(comp["families"])]
        summary = summarise(data, ["model", "family", "config"], comp["metrics"])
        summary.insert(0, "comparison", comp["key"])
        all_rows.append(summary)
        colors = {fam_a: PAIR_COLORS[0], fam_b: PAIR_COLORS[1]}
        for m in models_in(data):
            sm = data[data.model == m]
            if set(sm.family) != {fam_a, fam_b}:
                continue  # this model was not run on both world types
            fig, axes = facet_grid(len(comp["metrics"]), ncols=2, width=7.0, height=3.4)
            for ax, metric in zip(axes, comp["metrics"]):
                lookup = make_lookup(summary, "config", "family", model=m, metric=metric)
                grouped_bars(ax, x_values, x_values, [fam_a, fam_b], colors, lookup)
                ax.axvline(0.5, color="#bfbfbf", linewidth=0.8)
                ax.set_title(METRICS[metric][0])
                set_rate_axis(ax, metric)
                if metric == "score":
                    ax.axhline(sm.max_score.max(), color=TEXT_2, linestyle="--", linewidth=0.8)
            finish(fig, out / f"{comp['key']}_{slug(m)}.png", f"{comp['title']} · {model_label(m)}",
                   patches([(family_label(fam_a), colors[fam_a]), (family_label(fam_b), colors[fam_b])]),
                   f"'All' = configurations pooled. Mean with 95% CI. {round_limit_note(main[main.model == m], comp['families'])}")
            for config in x_values:
                sc = sm[sm.config == config]
                for metric in comp["metrics"]:
                    r = two_group_test(sc[sc.family == fam_a][metric], sc[sc.family == fam_b][metric], METRICS[metric][1])
                    tests.append({"analysis": comp["key"], "family": f"{fam_a} vs {fam_b}", "model": m,
                                  "config": config, "metric": metric, "group_a": fam_a, "group_b": fam_b, **r})
    summary = pd.concat(all_rows, ignore_index=True)
    summary.to_csv(out / "comparisons_summary.csv", index=False)
    return summary


def section_factor_effects(main: pd.DataFrame, out: Path, tests: list) -> pd.DataFrame:
    rows = []
    for (fam, m), g in main.groupby(["family", "model"]):
        for factor in FACTORS:
            on, off = g[g[factor].eq(True)], g[g[factor].eq(False)]
            for metric in EFFECT_METRICS:
                if metric == "gems_collected" and g.n_gems.max() == 0:
                    continue
                r = two_group_test(off[metric], on[metric], METRICS[metric][1])
                lo, hi = welch_ci(off[metric], on[metric])
                row = {"family": fam, "model": m, "factor": factor, "metric": metric,
                       "mean_off": r["mean_a"], "mean_on": r["mean_b"], "effect_on_minus_off": r["difference_b_minus_a"],
                       "ci_low": lo, "ci_high": hi, "n_off": r["n_a"], "n_on": r["n_b"], "test": r["test"],
                       "p_value": r["p_value"]}
                rows.append(row)
                tests.append({"analysis": "factor main effect", "family": fam, "model": m, "config": factor,
                              "metric": metric, "group_a": f"{factor}=False", "group_b": f"{factor}=True", **r})
    effects = sort_frame(pd.DataFrame(rows))
    effects["p_holm"] = np.nan
    for _, idx in effects.groupby(["family", "model"]).groups.items():
        effects.loc[idx, "p_holm"] = holm(effects.loc[idx, "p_value"])
    effects.to_csv(out / "factor_main_effects.csv", index=False)

    families = families_in(main)
    models = models_in(main)
    for metric in EFFECT_METRICS:
        sub = effects[effects.metric == metric].rename(columns={"effect_on_minus_off": "mean"})
        sub = sub.assign(n=sub.n_on + sub.n_off)
        fams = [f for f in families if f in set(sub.family)]
        fig, axes = facet_grid(3, ncols=3, width=5.2, height=3.6)
        for ax, factor in zip(axes, FACTORS):
            lookup = make_lookup(sub, "family", "model", factor=factor)
            grouped_bars(ax, fams, [family_label(f) for f in fams], models, {m: model_color(m) for m in models}, lookup)
            ax.set_title(FACTORS[factor])
            ax.set_ylabel("Difference (on − off)")
            ax.axhline(0, color=TEXT_2, linewidth=0.9)
        finish(fig, out / f"factor_effect_{metric}.png", f"Effect of each option on: {METRICS[metric][0]}",
               model_handles(models),
               "Mean with the option on minus mean with it off, averaged over the other two options. 95% Welch CI. "
               "p-values in factor_main_effects.csv.")
    return effects


def section_per_world(main: pd.DataFrame, out: Path) -> pd.DataFrame:
    summary = summarise(main, ["model", "family", "world"], ["success", "score_ratio"])
    summary.to_csv(out / "per_world_summary.csv", index=False)
    cmap = LinearSegmentedColormap.from_list("blue", BLUE_RAMP)
    for m in models_in(main):
        sub = summary[summary.model == m]
        families = families_in(sub)
        worlds = sorted(set(sub.world), key=world_sort_key)
        for metric in ("success", "score_ratio"):
            grid = (sub[sub.metric == metric].pivot(index="family", columns="world", values="mean")
                    .reindex(index=families, columns=worlds))
            ns = (sub[sub.metric == metric].pivot(index="family", columns="world", values="n")
                  .reindex(index=families, columns=worlds))
            fig, ax = plt.subplots(figsize=(1.0 * len(worlds) + 3, 0.65 * len(families) + 1.8))
            masked = np.ma.masked_invalid(grid.to_numpy(dtype=float))
            ax.imshow(masked, cmap=cmap, vmin=min(0, np.nanmin(grid.to_numpy(dtype=float))), vmax=1, aspect="auto")
            ax.grid(False)
            for i in range(len(families)):
                for j in range(len(worlds)):
                    v = grid.iat[i, j]
                    if pd.notna(v):
                        ax.text(j, i, f"{v:.2f}\nn={int(ns.iat[i, j])}", ha="center", va="center", fontsize=7,
                                color="white" if v > 0.55 else TEXT)
            ax.set_xticks(range(len(worlds)))
            ax.set_xticklabels(worlds, rotation=35, ha="right")
            ax.set_yticks(range(len(families)))
            ax.set_yticklabels([family_label(f) for f in families])
            for spine in ax.spines.values():
                spine.set_visible(False)
            finish(fig, out / f"per_world_{metric}_{slug(m)}.png",
                   f"{METRICS[metric][0]} per world ({model_label(m)})", [],
                   "All configurations pooled. Darker = higher. Empty cell = no runs.")
    return summary


def past_tick(v: float) -> str:
    return "all" if v == ALL_PAST else str(int(v))


def section_history(history: pd.DataFrame, out: Path, tests: list) -> pd.DataFrame:
    """Effect of the number of past rounds the model actually saw (column past_rounds)."""
    if history.empty:
        return pd.DataFrame()
    pooled = history.assign(config="All configs")
    data = pd.concat([history, pooled], ignore_index=True)
    summary = summarise(data, ["family", "model", "config", "past_rounds"], HISTORY_METRICS)
    summary.assign(past_rounds=summary.past_rounds.map(past_tick)).to_csv(out / "history_rounds_summary.csv",
                                                                           index=False)

    for (fam, m), g in history.groupby(["family", "model"]):
        configs = [c for c in CONFIG_LABELS if c in set(g.config)]
        colors = {c: PAIR_COLORS[i] if i < 2 else SLOTS[i] for i, c in enumerate(configs)}
        colors["All configs"] = POOLED_COLOR
        metrics = [mt for mt in HISTORY_METRICS if not (mt == "gems_collected" and g.n_gems.max() == 0)]
        values = sorted(g.past_rounds.dropna().unique())
        numeric = [v for v in values if v != ALL_PAST]
        # "all" sits one step to the right of the largest number and is not joined to the line.
        position = {v: (max(numeric, default=-1) + 1.4 if v == ALL_PAST else v) for v in values}
        fig, axes = facet_grid(len(metrics), ncols=4, width=4.2, height=3.2)
        s = summary[(summary.family == fam) & (summary.model == m)]
        for ax, metric in zip(axes, metrics):
            for c in configs + ["All configs"]:
                line = s[(s.config == c) & (s.metric == metric)].sort_values("past_rounds")
                if line.empty:
                    continue
                dashed = c == "All configs"
                style = dict(color=colors[c], linewidth=2, linestyle="--" if dashed else "-", marker="o",
                             markersize=4.5, zorder=3)
                main_part = line[line.past_rounds != ALL_PAST]
                xs = main_part.past_rounds.map(position)
                ax.plot(xs, main_part["mean"], **style)
                if not dashed:
                    ax.fill_between(xs, main_part.ci_low, main_part.ci_high, color=colors[c], alpha=0.12,
                                    linewidth=0, zorder=2)
                all_part = line[line.past_rounds == ALL_PAST]
                if not all_part.empty:
                    x_all = position[ALL_PAST]
                    ax.plot([x_all], all_part["mean"], color=colors[c], marker="D" if not dashed else "o",
                            markersize=5, linestyle="none", zorder=3)
                    if not dashed:
                        ax.errorbar([x_all], all_part["mean"],
                                    yerr=[all_part["mean"] - all_part.ci_low, all_part.ci_high - all_part["mean"]],
                                    fmt="none", ecolor=colors[c], elinewidth=1, capsize=2, zorder=2)
            if ALL_PAST in position:
                ax.axvline((max(numeric, default=-1) + position[ALL_PAST]) / 2, color="#bfbfbf", linewidth=0.8)
            ax.set_title(METRICS[metric][0])
            ax.set_xlabel("Past rounds shown in the prompt")
            ax.set_xticks([position[v] for v in values])
            ax.set_xticklabels([past_tick(v) for v in values])
            set_rate_axis(ax, metric)
        handles = [Line2D([0], [0], color=colors[c], linewidth=2, linestyle="--" if c == "All configs" else "-",
                          label=c) for c in configs + ["All configs"]]
        n_cell = g.groupby(["config", "past_rounds"]).size()
        n_text = str(n_cell.min()) if n_cell.min() == n_cell.max() else f"{n_cell.min()}–{n_cell.max()}"
        note = (" 'all' = every past round (old history_rounds = 0, from before the ChatAgent fix)."
                if ALL_PAST in position else "")
        finish(fig, out / f"history_rounds_{fam}_{slug(m)}.png",
               f"Does more history help? {family_label(fam)} · {model_label(m)}", handles,
               f"Mean with 95% CI. n = {n_text} episodes per configuration and value. Round limit "
               f"{', '.join(str(int(v)) for v in sorted(g.round_limit.dropna().unique()))}.{note}")

        for c in configs + ["All configs"]:
            gc = g if c == "All configs" else g[g.config == c]
            for metric in metrics:
                x = gc[["past_rounds", metric]].dropna().astype(float)
                ordered = x[x.past_rounds != ALL_PAST]  # "all" has no position on the numeric scale
                rho = p_s = h = p_k = np.nan
                if ordered[metric].nunique() > 1:
                    rho, p_s = stats.spearmanr(ordered.past_rounds, ordered[metric])
                if x[metric].nunique() > 1:  # constant values: Kruskal-Wallis is undefined
                    groups = [v[metric].to_numpy() for _, v in x.groupby("past_rounds")]
                    if len(groups) > 1:
                        h, p_k = stats.kruskal(*groups)
                tests.append({"analysis": "history rounds", "family": fam, "model": m, "config": c, "metric": metric,
                              "test": "Spearman rho / Kruskal-Wallis", "statistic": rho, "p_value": p_s,
                              "kruskal_H": h, "kruskal_p": p_k, "n_a": len(x)})
    return summary


# --------------------------------------------------------------------------- #
# Cross-episode memory
# --------------------------------------------------------------------------- #

MEMORY_ORIGIN_RANK = {"": 0, "rules-only": 1, "learned": 2}


def memory_conditions(df: pd.DataFrame) -> list[str]:
    """Memory ids ordered: no memory first, then rules-only, then learned, then by name."""
    origin = df.groupby("memory_id").memory_origin.first()
    return sorted(origin.index, key=lambda c: (MEMORY_ORIGIN_RANK.get(origin[c], 3), c))


# Memory figures that pool families can show more conditions than SLOTS has colours: extra, darker hues.
MEMORY_SLOTS = SLOTS + ["#7a4a00", "#0f6e7a", "#8c2d6e", "#4d5b00"]


def memory_colors(df: pd.DataFrame) -> dict[str, str]:
    origin = df.groupby("memory_id").memory_origin.first()
    colors, i = {}, 0
    for c in memory_conditions(df):
        if origin[c] == "":
            colors[c] = NO_MEMORY_COLOR
        else:
            colors[c] = MEMORY_SLOTS[i % len(MEMORY_SLOTS)]
            i += 1
    return colors


# Where each memory's lessons come from: run_results.csv does not record it, so it is written here. Memory ids
# not listed get it from their training batches (memory-<id>-train-*), if any; otherwise only their origin.
MEMORY_SOURCES = {
    "learned": "online, 2A1L1G coop world0-4",
    "learned-v5": "online, 2A1L1G coop world0-4",
    "learned-v10": "online, 2A1L1G coop world0-4",
    "learned-v19": "online, 2A1L1G coop world0-4",
    "learned-coop-all": "online, 2A1L1G coop world0-9",  # learned (v19) trained further on world5-9
    "offline-pairs-coop": "offline pairs, 2A1L1G coop world0-4",
    "offline-single-coop": "offline, 2A1L1G coop world0-4",
    "rules-only": "rules only",
    "rules-only-coop-all": "rules only",
}
FAMILY_SHORT = {"cooperative": "coop", "interdependent": "inter", "independent": "indep"}
# Map family each memory was trained on (None for rules-only): tells in-domain from transferred memories.
# Filled for the listed memories here, and from the training batches by add_training_sources() for the others.
MEMORY_TRAINED_ON = {c: "2A1L1G_cooperative" for c in [
    "learned", "learned-v5", "learned-v10", "learned-v19", "learned-coop-all", "offline-pairs-coop",
    "offline-single-coop"]}


def add_training_sources(results: Path) -> None:
    """Fill MEMORY_SOURCES for online memories that are not listed, from their training batches."""
    found: dict[str, set] = {}
    for batch in results.glob("*/*/*/memory-*-train-*"):
        memory_id = batch.name.removeprefix("memory-").rsplit("-train-", 1)[0]
        found.setdefault(memory_id, set()).add((batch.parts[-4], batch.parts[-3]))
    for memory_id, places in found.items():
        if memory_id in MEMORY_SOURCES:
            continue
        families = sorted({f for f, _ in places})
        if len(families) == 1:
            MEMORY_TRAINED_ON[memory_id] = families[0]
        worlds = sorted({w for _, w in places}, key=world_sort_key)
        fam = " + ".join(f.split("_")[0] + " " + FAMILY_SHORT.get(f.split("_")[-1], f.split("_")[-1])
                         for f in families)
        nums = [int(w.removeprefix("world")) for w in worlds]
        span = (f"world{nums[0]}-{nums[-1]}" if nums == list(range(nums[0], nums[-1] + 1))
                else ",".join(worlds))
        MEMORY_SOURCES[memory_id] = f"online, {fam} {span}"


def memory_condition_label(df: pd.DataFrame, condition: str) -> str:
    """Memory id and where its lessons come from, e.g. 'learned-v19 (online, 2A1L1G coop world0-4)'."""
    if condition in MEMORY_SOURCES:
        return f"{condition} ({MEMORY_SOURCES[condition]})"
    origin = df[df.memory_id == condition].memory_origin.iloc[0] or "no memory"
    return condition if condition == origin else f"{condition} ({origin})"


def memory_data_quality(runs: pd.DataFrame) -> pd.DataFrame:
    mem = runs[runs.memory_batch]
    if mem.empty:
        return pd.DataFrame()
    keys = ["memory_phase", "memory_id", "memory_origin", "model", "family"]
    table = mem.groupby(keys, sort=False).agg(
        rows=("run_id", "size"),
        failed_server_error=("completed", lambda s: int((~s).sum())),
        completed=("completed", "sum"),
        worlds=("world", "nunique"),
        configs=("config", "nunique"),
        round_limits=("round_limit", lambda s: ", ".join(str(int(v)) for v in sorted(s.dropna().unique()))),
        past_rounds=("past_rounds", lambda s: ", ".join(str(int(v)) for v in sorted(s.dropna().unique()))),
        memory_versions=("memory_version", lambda s: "" if s.dropna().empty
                         else f"{int(s.min())}–{int(s.max())}"),
        n_lessons=("n_lessons", lambda s: "" if s.dropna().empty else f"{int(s.min())}–{int(s.max())}"),
        reflections_completed=("reflection_status", lambda s: int(s.eq("completed").sum())),
        reflections_failed=("reflection_status", lambda s: int(s.eq("failed").sum())),
        reflections_skipped=("reflection_status", lambda s: int(s.eq("skipped").sum())),
    ).reset_index()
    table["_phase"] = table.memory_phase.map({"train": 0, "eval": 1})
    table["_origin"] = table.memory_origin.map(lambda o: MEMORY_ORIGIN_RANK.get(o, 3))
    table = table.sort_values(["_phase", "_origin", "memory_id"], kind="stable").drop(columns=["_phase", "_origin"])
    table.insert(table.columns.get_loc("memory_origin") + 1, "lessons_from",
                 table.memory_id.map(lambda c: MEMORY_SOURCES.get(c, "")))
    return sort_frame(table)


def memory_balance_warnings(ev: pd.DataFrame) -> list[str]:
    """Conditions are only comparable if they were run on the same worlds and configurations."""
    warnings = []
    for (fam, m), g in ev.groupby(["family", "model"]):
        cells = {c: set(zip(gc.world, gc.config)) for c, gc in g.groupby("memory_id")}
        if len(set(map(frozenset, cells.values()))) > 1:
            detail = ", ".join(f"{c}: {len(v)} cells" for c, v in cells.items())
            warnings.append(f"{family_label(fam)} · {model_label(m)}: the memory conditions were not run on the same "
                            f"worlds × configurations ({detail}).")
    return warnings


def section_memory_eval(ev: pd.DataFrame, out: Path, tests: list) -> pd.DataFrame:
    """Frozen-memory evaluation: compare the memory conditions per family and model."""
    if ev.empty:
        return pd.DataFrame()
    summary = summarise(with_pooled_config(ev), ["family", "model", "config", "memory_id"], MEMORY_METRICS)
    summary.insert(summary.columns.get_loc("memory_id") + 1, "lessons_from",
                   summary.memory_id.map(lambda c: MEMORY_SOURCES.get(c, "")))
    summary.to_csv(out / "memory_eval_summary.csv", index=False)

    for m in models_in(ev):
        g = ev[ev.model == m]
        conditions = memory_conditions(g)
        colors = memory_colors(g)
        families = families_in(g)
        metrics = [mt for mt in MEMORY_METRICS if not (mt == "gems_collected" and g.n_gems.max() == 0)]
        s = summary[(summary.model == m) & (summary.config == "All")]
        # Width grows with the number of bars but is capped: with many conditions, 2 panels per row instead of 3.
        fig, axes = facet_grid(len(metrics), ncols=2 if len(conditions) > 6 else 3,
                               width=max(4.2, min(8.0, 0.4 * len(families) * len(conditions))), height=3.6)
        for ax, metric in zip(axes, metrics):
            lookup = make_lookup(s, "family", "memory_id", metric=metric)
            grouped_bars(ax, families, [family_label(f) for f in families], conditions, colors, lookup,
                         annotate_n=True, rotate=20 if len(families) > 1 else 0)
            ax.set_title(METRICS[metric][0])
            set_rate_axis(ax, metric)
            if metric == "gems_collected":
                ax.set_ylim(0, max(1, g.n_gems.max()) * 1.15)
        handles = patches([(memory_condition_label(g, c), colors[c]) for c in conditions])
        limits = ", ".join(str(int(v)) for v in sorted(g.round_limit.dropna().unique()))
        finish_legend_below(fig, out / f"memory_eval_{slug(m)}.png",
               f"Does the lesson memory help? Frozen memory · {model_label(m)}", handles,
               f"{configs_text(g.config)}. Mean with 95% CI, n = episodes. Round limit {limits}.")

        for fam in families:
            gf = g[g.family == fam]
            present = [c for c in conditions if c in set(gf.memory_id)]
            for a, b in combinations(present, 2):
                for metric in metrics:
                    r = two_group_test(gf.loc[gf.memory_id == a, metric], gf.loc[gf.memory_id == b, metric],
                                       METRICS[metric][1])
                    tests.append({"analysis": "memory evaluation", "family": fam, "model": m, "config": "All",
                                  "metric": metric, "condition_a": a, "condition_b": b, **r})
    return summary


def section_memory_training(tr: pd.DataFrame, out: Path, tests: list) -> pd.DataFrame:
    """Learning curves of the training batches, in the order the episodes were played."""
    if tr.empty:
        return pd.DataFrame()
    rows = []
    for (m, mid), g in tr.groupby(["model", "memory_id"], sort=False):
        # memory_version is the version the run saw; ties (skipped or failed reflections) keep their play order.
        g = g.sort_values(["memory_version", "memory_time", "row_in_batch"], kind="stable").reset_index(drop=True)
        g["episode"] = np.arange(1, len(g) + 1)
        rows.append(g[["model", "memory_id", "episode", "family", "world", "config", "memory_version", "n_lessons",
                       "reflection_status", *MEMORY_METRICS]])
        window = int(min(10, max(3, len(g) // 5)))
        families = families_in(g)
        fam_colors = {f: SLOTS[i % len(SLOTS)] for i, f in enumerate(families)}

        fig, axes = facet_grid(3, ncols=3, width=4.6, height=3.4)
        for ax, metric in zip(axes[:2], ["score_ratio", "success"]):
            y = g[metric].astype(float)
            for fam in families:
                sel = g.family == fam
                ax.scatter(g.episode[sel], y[sel], s=12, color=fam_colors[fam], alpha=0.6, linewidth=0, zorder=2)
            ax.plot(g.episode, y.rolling(window, min_periods=1).mean(), color=POOLED_COLOR, linewidth=2, zorder=3)
            ax.set_title(METRICS[metric][0])
            ax.set_xlabel("Training episode (play order)")
            set_rate_axis(ax, metric)
        ax = axes[2]
        ax.step(g.episode, g.n_lessons, where="post", color=POOLED_COLOR, linewidth=2)
        ax.set_title("Lessons in the memory")
        ax.set_xlabel("Training episode (play order)")
        ax.set_ylim(0, max(1, g.n_lessons.max()) * 1.15)
        handles = patches([(family_label(f), fam_colors[f]) for f in families])
        handles.append(Line2D([0], [0], color=POOLED_COLOR, linewidth=2, label=f"rolling mean ({window})"))
        finish(fig, out / f"memory_training_{slug(mid)}_{slug(m)}.png",
               f"Training curve · memory {mid} · {model_label(m)}", handles,
               "Points: episodes, coloured by world type. The play order also changes the map and the configuration, "
               "so a trend is not caused by the memory alone.")

        for metric in ["score_ratio", "success"]:
            x = g[["episode", metric]].dropna().astype(float)
            rho = p = np.nan
            if x[metric].nunique() > 1:
                rho, p = stats.spearmanr(x.episode, x[metric])
            tests.append({"analysis": "memory training", "family": ", ".join(families), "model": m,
                          "config": "All", "metric": metric, "condition_a": mid, "test": "Spearman rho (episode)",
                          "statistic": rho, "p_value": p, "n_a": len(x)})
    curves = pd.concat(rows, ignore_index=True)
    curves.to_csv(out / "memory_training_episodes.csv", index=False)
    return curves


def configs_text(config: pd.Series) -> str:
    """'Configuration: Act+Com' when one configuration is present, else the list of pooled ones."""
    configs = [c for c in CONFIG_LABELS if c in set(config)]
    if len(configs) == 1:
        return f"Configuration: {configs[0]}"
    return f"Configurations pooled: {', '.join(configs)}"


def memory_report_lines(mem_quality: pd.DataFrame, tests_df: pd.DataFrame, warnings: list[str],
                        eval_config: pd.Series) -> list[str]:
    lines = ["## Cross-episode memory", ""]
    if mem_quality.empty:
        return lines + ["_No memory batches found (run `tests_runs.py --memory-id ...`)._", ""]
    lines += ["Memory batches (`memory-<id>-<train|eval>-<time>`) are analysed only here. Conditions are compared on "
              "the **eval** batches, where the memory is frozen. They are never compared with the main batches, "
              "which used older code and settings: the no-memory baseline is a `--memory-id none` batch.", "",
              "### Coverage", "",
              md_table(mem_quality.assign(model=mem_quality.model.map(model_label))), ""]
    if warnings:
        lines += ["**Unbalanced comparisons:**", "", *[f"- {w}" for w in warnings], ""]

    ev = tests_df[tests_df.analysis == "memory evaluation"] if "analysis" in tests_df else pd.DataFrame()
    heading = f" ({configs_text(eval_config)})" if not eval_config.empty else ""
    lines += [f"### Frozen-memory evaluation{heading}", ""]
    if ev.empty:
        lines += ["_Fewer than two memory conditions on the same family and model: nothing to compare._", ""]
    else:
        cols = ["family", "model", "condition_a", "condition_b", "metric", "n_a", "n_b", "mean_a", "mean_b",
                "difference_b_minus_a", "test", "p_value", "p_holm"]
        ev = ev.assign(model=ev.model.map(model_label), n_a=ev.n_a.astype(int), n_b=ev.n_b.astype(int))
        lines += [md_table(ev[cols], ".3f"), "",
                  "`p_holm`: Holm correction across every memory-evaluation test of the same model. Figures: "
                  "`memory/memory_eval_<model>.png`, numbers per configuration in `memory/memory_eval_summary.csv`.",
                  ""]

    tr = tests_df[tests_df.analysis == "memory training"] if "analysis" in tests_df else pd.DataFrame()
    lines += ["### Training curves", ""]
    if tr.empty:
        lines += ["_No training batches._", ""]
    else:
        tt = tr[["condition_a", "model", "family", "metric", "n_a", "statistic", "p_value"]].rename(
            columns={"condition_a": "memory_id", "n_a": "episodes", "statistic": "spearman_rho"})
        lines += [md_table(tt.assign(model=tt.model.map(model_label)), ".3f"), "",
                  "Spearman ρ between the play order and the outcome. The order also changes the map and the "
                  "configuration, so this is descriptive only. Figures: `memory/memory_training_<id>_<model>.png`.",
                  ""]
    return lines


# --------------------------------------------------------------------------- #
# Report
# --------------------------------------------------------------------------- #

def md_table(df: pd.DataFrame, floatfmt: str = ".2f") -> str:
    if df.empty:
        return "_(no data)_\n"
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return "" if pd.isna(v) else format(v, floatfmt)
        return str(v)
    header = "| " + " | ".join(map(str, df.columns)) + " |"
    sep = "| " + " | ".join("---" for _ in df.columns) + " |"
    body = ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join([header, sep, *body]) + "\n"


def write_report(out: Path, quality, overall, tests_df, effects, best, history_tests, main,
                 memory_lines: list[str]) -> None:
    lines = [
        "# LLE experiment analysis",
        "",
        f"Generated {datetime.now():%Y-%m-%d %H:%M} by `tests/analysis/analyse_results.py`.",
        "",
        "Configurations: **Act** = available actions shown, **CoT** = chain of thought, **Com** = communication, "
        "**Base** = none of them. Models are never pooled. Error bars and intervals are 95% CIs (t-interval for means, "
        "Wilson for rates).",
        "",
        "## Data coverage and cleaning",
        "",
        md_table(quality.assign(model=quality.model.map(model_label))),
        "- `failed_server_error` runs (Ollama server errors, no result) are excluded from every statistic.",
        "- `parse_bug_corrected`: runs affected by the old parse-failure loop bug. `hit_round_limit` was set to False, and "
        "their `n_rounds` and API metrics are excluded. Score, gems, exits, deaths and the parse-failure rate are kept.",
        "- `invalid_action_and_round_limit`: runs recorded with both an invalid action and the round limit. They are kept "
        "as recorded; before the fix, an invalid action let the episode continue for extra rounds.",
        "- gpt-oss 20b on 2A1L1G cooperative pools round limit 30 (world0-2, 8 reps) and 20 (world3-9, 4 reps).",
        "- `prompt_eval_duration` and `eval_duration` are empty in every chat log, so only `total_duration` is analysed.",
        "- Round limits differ between world types, which affects round-limit rates when comparing world types.",
        "- 4A3L4G interdependent has a single world (level6), so its results describe one map only.",
        "",
        "## Overall comparison of world types",
        "",
        "Figures: `overall/world_type_comparison.png`, `overall/outcome_breakdown_by_world_type.png`.",
        "",
    ]
    wide = overall[overall.metric.isin(["success", "score_ratio", "exit_rate", "death_rate", "hit_round_limit"])]
    wide = wide.pivot_table(index=["model", "family"], columns="metric", values="mean", sort=False).reset_index()
    wide = sort_frame(wide)
    n = overall[overall.metric == "success"].set_index(["model", "family"]).n
    wide.insert(2, "n", [int(n.get((m, f), 0)) for m, f in zip(wide.model, wide.family)])
    wide["model"] = wide.model.map(model_label)
    lines += [md_table(wide), ""]

    lines += ["## Best configuration per world type (mean score / max score)", "", md_table(best), ""]

    lines += ["## Comparisons 1–3 (all configurations pooled)", ""]
    for comp in COMPARISONS:
        lines += [f"### {comp['title']}", "", comp["questions"], ""]
        t = tests_df[(tests_df.analysis == comp["key"]) & (tests_df.config == "All")]
        if t.empty:
            lines += ["_No model was run on both world types._", ""]
            continue
        cols = ["model", "metric", "mean_a", "mean_b", "difference_b_minus_a", "test", "p_value", "p_holm"]
        tt = t[cols].assign(model=t.model.map(model_label)).rename(
            columns={"mean_a": comp["families"][0], "mean_b": comp["families"][1]})
        lines += [md_table(tt, ".3f"),
                  f"{round_limit_note(main, comp['families'])}", "",
                  "`p_holm`: Holm correction across every test of this comparison and model (pooled + 8 "
                  "configurations × metrics), so it is conservative.", "",
                  f"Figures: `comparisons/{comp['key']}_<model>.png`. Per-configuration tests are in "
                  "`stats/statistical_tests.csv`.", ""]

    lines += ["## Factor main effects with Holm-adjusted p < 0.05", "",
              "Effect = mean with the option on − mean with it off (other options pooled). Full table: "
              "`factor_effects/factor_main_effects.csv`.", ""]
    sig = effects[effects.p_holm < 0.05][["family", "model", "factor", "metric", "mean_off", "mean_on",
                                          "effect_on_minus_off", "p_holm"]]
    lines += [md_table(sig.assign(model=sig.model.map(model_label)), ".3f"), ""]

    lines += ["## History rounds (verification batches)", "",
              "Only configurations Act+Com and Act+CoT+Com were run with 0–5 history rounds. Spearman ρ between history "
              "rounds and the metric, and Kruskal-Wallis across the six history values.", "",
              "**What the history values mean.** The analysis uses the number of past rounds the model actually "
              "saw. Before the ChatAgent history fix, setting k showed k−1 past rounds and setting 0 showed *all* "
              "of them (`list[-0:]`), so old setting 0 is plotted as 'all' and old setting k as k−1. Runs made after "
              "the fix record `past_rounds_shown`, which is used directly. Spearman ρ uses the numeric values only "
              "('all' excluded). Kruskal-Wallis uses every group. Main batches (old setting 5) saw 4 past rounds.", ""]
    if not history_tests.empty:
        ht = history_tests[["family", "model", "config", "metric", "n_a", "statistic", "p_value", "kruskal_p"]].rename(
            columns={"statistic": "spearman_rho", "p_value": "spearman_p", "n_a": "n"})
        lines += [md_table(ht.assign(model=ht.model.map(model_label)), ".3f"), ""]

    lines += memory_lines
    lines += ["## Output files", "",
              "- `api_usage/`: API time, calls and tokens by configuration (+ CSV).",
              "- `lle_outcomes/`: outcome metrics by configuration, deaths vs gems, round-limit analyses, outcome breakdowns.",
              "- `overall/`: world-type comparison.",
              "- `comparisons/`: comparisons 1–3.",
              "- `history_rounds/`: effect of the number of history rounds.",
              "- `factor_effects/`: main effect of each option.",
              "- `per_world/`: per-world difficulty heatmaps.",
              "- `memory/`: cross-episode memory (coverage, frozen-memory evaluation, training curves).",
              "- `stats/statistical_tests.csv`: every test, with Holm-adjusted p-values per analysis × model.",
              "- `data/runs_clean.csv`: one row per run after cleaning (input to everything above).", ""]
    (out / "report.md").write_text("\n".join(lines), encoding="utf-8")


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS, help=f"results root (default: {DEFAULT_RESULTS})")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help=f"output directory (default: {DEFAULT_OUTPUT})")
    args = parser.parse_args()

    out = args.output.expanduser().resolve()
    dirs = {name: out / name for name in ["data", "api_usage", "lle_outcomes", "overall", "comparisons",
                                          "history_rounds", "factor_effects", "per_world", "stats", "memory"]}
    for d in dirs.values():
        d.mkdir(parents=True, exist_ok=True)

    print(f"Loading results from {args.results} ...")
    add_training_sources(args.results.expanduser().resolve())
    runs = clean_runs(load_runs(args.results.expanduser().resolve()))
    runs.drop(columns=["batch_dir"]).to_csv(dirs["data"] / "runs_clean.csv", index=False)
    quality = data_quality(runs)
    quality.to_csv(dirs["data"] / "data_quality.csv", index=False)

    completed = runs[runs.completed]
    memory_runs = completed[completed.memory_batch]
    completed = completed[~completed.memory_batch]
    main_runs = completed[~completed.history_verification]
    history = completed[completed.history_verification]
    print(f"{len(runs)} runs ({len(main_runs)} main, {len(history)} history verification, "
          f"{len(memory_runs)} memory, {int((~runs.completed).sum())} failed and excluded)")

    tests: list[dict] = []
    print("API usage ...")
    section_api(main_runs, dirs["api_usage"])
    print("LLE outcomes ...")
    outcomes = section_outcomes(main_runs, dirs["lle_outcomes"])
    section_gems_deaths_and_round_limit(main_runs, dirs["lle_outcomes"], tests)
    section_outcome_breakdown(main_runs, dirs["lle_outcomes"])
    print("World types and comparisons ...")
    overall = section_overall(main_runs, dirs["overall"])
    section_outcome_breakdown_overall_copy(dirs)
    section_comparisons(main_runs, dirs["comparisons"], tests)
    print("Factor effects, per-world and history ...")
    effects = section_factor_effects(main_runs, dirs["factor_effects"], tests)
    section_per_world(main_runs, dirs["per_world"])
    section_history(history, dirs["history_rounds"], tests)
    print("Cross-episode memory ...")
    mem_quality = memory_data_quality(runs)
    if not mem_quality.empty:
        mem_quality.to_csv(dirs["memory"] / "memory_data_quality.csv", index=False)
    mem_eval = memory_runs[memory_runs.memory_phase == "eval"]
    warnings = memory_balance_warnings(mem_eval)
    for w in warnings:
        print(f"  Warning: {w}")
    section_memory_eval(mem_eval, dirs["memory"], tests)
    section_memory_training(memory_runs[memory_runs.memory_phase == "train"], dirs["memory"], tests)

    tests_df = pd.DataFrame(tests)
    tests_df["p_holm"] = np.nan
    for _, idx in tests_df.groupby(["analysis", "model"]).groups.items():
        tests_df.loc[idx, "p_holm"] = holm(tests_df.loc[idx, "p_value"])
    tests_df.to_csv(dirs["stats"] / "statistical_tests.csv", index=False)

    ratio = outcomes[(outcomes.metric == "score_ratio")]
    best = (ratio.sort_values("mean", ascending=False).groupby(["family", "model"], sort=False).head(1))
    worst = (ratio.sort_values("mean").groupby(["family", "model"], sort=False).head(1))
    best_table = sort_frame(best[["family", "model", "config", "mean", "n"]].rename(
        columns={"config": "best_config", "mean": "best_mean"}).merge(
        worst[["family", "model", "config", "mean"]].rename(columns={"config": "worst_config", "mean": "worst_mean"}),
        on=["family", "model"]))
    best_table["model"] = best_table.model.map(model_label)
    history_tests = tests_df[tests_df.analysis == "history rounds"]
    write_report(out, quality, overall, tests_df, effects, best_table, history_tests, main_runs,
                 memory_report_lines(mem_quality, tests_df, warnings, mem_eval.config))
    print(f"Done. Report: {out / 'report.md'}")


def section_outcome_breakdown_overall_copy(dirs: dict[str, Path]) -> None:
    """The world-type outcome breakdown is drawn in lle_outcomes/; copy it next to the overall figures."""
    src = dirs["lle_outcomes"] / "outcome_breakdown_by_world_type.png"
    if src.is_file():
        (dirs["overall"] / src.name).write_bytes(src.read_bytes())


if __name__ == "__main__":
    main()
