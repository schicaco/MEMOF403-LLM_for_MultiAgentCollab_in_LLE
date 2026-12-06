"""Reusable statistics and plots for raw LLE experiment JSONL results."""

from __future__ import annotations

import importlib
import re
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats


REQUIRED_COLUMNS = {
    "model",
    "size_class",
    "map_label",
    "comm",
    "show_actions",
    "cot",
    "seed",
    "n_agents",
    "world_width",
    "world_height",
    "round_limit",
    "n_rounds",
    "hit_round_limit",
    "gems_collected",
    "gems_total",
    "n_agents_exited",
    "n_agents_dead",
    "success",
    "exit_rate",
    "score",
    "n_invalid_actions",
    "n_parse_failures",
    "n_messages",
    "n_llm_calls",
    "prompt_tokens",
    "completion_tokens",
    "wall_time_s",
    "status",
    "error_msg",
}
DEFAULT_GROUPS = ["model", "map_label", "comm", "show_actions", "cot"]
NUMERIC_METRICS = [
    "score",
    "exit_rate",
    "gems_collected",
    "gems_total",
    "n_agents_exited",
    "n_agents_dead",
    "n_rounds",
    "n_invalid_actions",
    "n_parse_failures",
    "n_messages",
    "n_llm_calls",
    "prompt_tokens",
    "completion_tokens",
    "wall_time_s",
]
CONDITION_COLUMNS = [
    "model",
    "size_class",
    "map_label",
    "comm",
    "show_actions",
    "cot",
]


def _validate_columns(df: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Results are missing required columns: {sorted(missing)}")


def _valid_runs(df: pd.DataFrame) -> pd.DataFrame:
    """Return only successful executions; errored runs remain in the input."""
    _validate_columns(df)
    return df.loc[df["status"].eq("ok")].copy()


def _groups(
    df: pd.DataFrame, by: Sequence[str]
) -> Iterable[tuple[tuple[Any, ...], pd.DataFrame]]:
    if not by:
        yield (), df
        return
    grouper: str | list[str] = by[0] if len(by) == 1 else list(by)
    for key, group in df.groupby(grouper, dropna=False, sort=False):
        key_tuple = key if isinstance(key, tuple) else (key,)
        yield key_tuple, group


def _with_key(key: tuple[Any, ...], by: Sequence[str]) -> dict[str, Any]:
    return dict(zip(by, key))


def _level_sort_key(value: Any) -> tuple[int, Any]:
    match = re.fullmatch(r"level(\d+)", str(value), flags=re.IGNORECASE)
    if match:
        return (0, int(match.group(1)))
    return (1, str(value).casefold())


def _write_table(table: pd.DataFrame, base_path: Path) -> None:
    base_path.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(base_path.with_suffix(".csv"), index=False)
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }

    def escape_cell(value: Any) -> str:
        if value is None or pd.isna(value):
            return ""
        return "".join(replacements.get(character, character) for character in str(value))

    columns = list(table.columns)
    lines = [r"\begin{tabular}{" + "l" * len(columns) + "}", r"\toprule"]
    lines.append(" & ".join(escape_cell(column) for column in columns) + r" \\")
    lines.append(r"\midrule")
    for row in table.itertuples(index=False, name=None):
        lines.append(" & ".join(escape_cell(value) for value in row) + r" \\")
    lines.extend([r"\bottomrule", r"\end{tabular}", ""])
    base_path.with_suffix(".tex").write_text("\n".join(lines), encoding="utf-8")


def load_results(path: str | Path) -> pd.DataFrame:
    """Load and validate JSONL, reporting error and capped-run counts explicitly.

    Error runs are retained in the returned frame and summarized in ``attrs``;
    performance functions exclude them. Counts do not establish why a run failed.
    """
    df = pd.read_json(path, lines=True)
    _validate_columns(df)
    status_counts = df["status"].value_counts(dropna=False)
    n_ok = int(status_counts.get("ok", 0))
    n_error = int(status_counts.get("error", 0))
    n_capped = int(
        (df["status"].eq("ok") & df["hit_round_limit"].fillna(False).astype(bool)).sum()
    )
    print(f"Runs: ok={n_ok}, error={n_error}, capped_ok={n_capped}")
    df.attrs["run_counts"] = {
        "ok": n_ok,
        "error": n_error,
        "capped_ok": n_capped,
    }
    return df


def describe(
    df: pd.DataFrame, by: Sequence[str] | None = None
) -> pd.DataFrame:
    """Summarize numeric performance metrics by groups using six descriptive stats.

    Statistics use ``status='ok'`` rows only. A mean or spread describes this
    sample and is not evidence of causation or generalization to other runs.
    """
    by = list(DEFAULT_GROUPS if by is None else by)
    data = _valid_runs(df)
    absent = set(by) - set(data.columns)
    if absent:
        raise ValueError(f"Grouping columns not found: {sorted(absent)}")
    metrics = [column for column in NUMERIC_METRICS if column in data]
    rows = []
    for key, group in _groups(data, by):
        for metric in metrics:
            values = pd.to_numeric(group[metric], errors="coerce").dropna()
            if values.empty:
                continue
            rows.append(
                {
                    **_with_key(key, by),
                    "metric": metric,
                    "n": int(values.size),
                    "mean": float(values.mean()),
                    "std": float(values.std(ddof=1)) if values.size > 1 else np.nan,
                    "median": float(values.median()),
                    "min": float(values.min()),
                    "max": float(values.max()),
                }
            )
    return pd.DataFrame(rows)


def proportion_ci(
    df: pd.DataFrame,
    metric: str,
    by: Sequence[str] | None = None,
    method: str = "wilson",
) -> pd.DataFrame:
    """Return proportions and 95% Wilson intervals for a binary metric.

    Only valid runs are used. The interval quantifies binomial sampling
    uncertainty under independent runs; it is not a guarantee of replication.
    """
    if method.lower() != "wilson":
        raise ValueError("Only method='wilson' is currently supported.")
    if metric not in {"success", "hit_round_limit"}:
        raise ValueError("proportion_ci requires 'success' or 'hit_round_limit'.")
    by = list(DEFAULT_GROUPS if by is None else by)
    data = _valid_runs(df).dropna(subset=[metric])
    rows = []
    z = stats.norm.ppf(0.975)
    for key, group in _groups(data, by):
        values = group[metric].astype(bool)
        n = len(values)
        if n == 0:
            continue
        k = int(values.sum())
        p = k / n
        denom = 1 + z**2 / n
        center = (p + z**2 / (2 * n)) / denom
        half = z * np.sqrt((p * (1 - p) + z**2 / (4 * n)) / n) / denom
        rows.append(
            {
                **_with_key(key, by),
                "metric": metric,
                "k": k,
                "n": n,
                "proportion": p,
                "ci_low": max(0.0, center - half),
                "ci_high": min(1.0, center + half),
                "method": "wilson",
            }
        )
    return pd.DataFrame(rows)


def bootstrap_ci(
    df: pd.DataFrame,
    metric: str,
    by: Sequence[str] | None = None,
    n_boot: int = 10_000,
    seed: int = 0,
) -> pd.DataFrame:
    """Estimate the mean and percentile bootstrap 95% CI for a continuous metric.

    Error runs are excluded and resampling occurs independently within groups.
    The interval assumes the observed runs represent independent draws; it does
    not correct confounding or seed dependence.
    """
    if n_boot < 1:
        raise ValueError("n_boot must be positive.")
    by = list(DEFAULT_GROUPS if by is None else by)
    data = _valid_runs(df)
    if metric not in data:
        raise ValueError(f"Metric {metric!r} is not present.")
    rng = np.random.default_rng(seed)
    rows = []
    for key, group in _groups(data, by):
        values = pd.to_numeric(group[metric], errors="coerce").dropna().to_numpy(float)
        if values.size == 0:
            continue
        means = np.empty(n_boot)
        for index in range(n_boot):
            means[index] = rng.choice(values, size=values.size, replace=True).mean()
        rows.append(
            {
                **_with_key(key, by),
                "metric": metric,
                "n": int(values.size),
                "mean": float(values.mean()),
                "ci_low": float(np.quantile(means, 0.025)),
                "ci_high": float(np.quantile(means, 0.975)),
                "method": "percentile bootstrap",
                "n_boot": n_boot,
                "seed": seed,
            }
        )
    return pd.DataFrame(rows)


def marginal_effects(
    df: pd.DataFrame,
    metric: str,
    factors: Sequence[str] = ("comm", "show_actions", "cot", "size_class"),
    n_boot: int = 10_000,
    seed: int = 0,
) -> pd.DataFrame:
    """Report each factor level's mean and bootstrap difference from its baseline.

    Means average observations over all other conditions, so unbalanced cells
    receive more weight. Differences are associational; they do not isolate
    causal effects when conditions or seeds are dependent.
    """
    if n_boot < 1:
        raise ValueError("n_boot must be positive.")
    data = _valid_runs(df)
    if metric not in data:
        raise ValueError(f"Metric {metric!r} is not present.")
    rng = np.random.default_rng(seed)
    rows = []
    for factor in factors:
        if factor not in data:
            continue
        level_data = []
        for level, group in data.groupby(factor, dropna=False, sort=False):
            values = pd.to_numeric(group[metric], errors="coerce").dropna().to_numpy(float)
            if values.size:
                level_data.append((level, values))
        level_data.sort(key=lambda item: _level_sort_key(item[0]))
        if not level_data:
            continue
        base_level, base_values = level_data[0]
        for level, values in level_data:
            bootstrap_diffs = np.empty(n_boot)
            if level == base_level:
                bootstrap_diffs.fill(0.0)
            else:
                for index in range(n_boot):
                    a_mean = rng.choice(values, size=len(values), replace=True).mean()
                    b_mean = rng.choice(base_values, size=len(base_values), replace=True).mean()
                    bootstrap_diffs[index] = a_mean - b_mean
            rows.append(
                {
                    "factor": factor,
                    "level": level,
                    "reference_level": base_level,
                    "n": int(len(values)),
                    "mean": float(values.mean()),
                    "difference_from_reference": (
                        float(values.mean() - base_values.mean())
                    ),
                    "difference_ci_low": float(np.quantile(bootstrap_diffs, 0.025)),
                    "difference_ci_high": float(np.quantile(bootstrap_diffs, 0.975)),
                    "n_boot": n_boot,
                    "seed": seed,
                }
            )
    return pd.DataFrame(rows)


def interaction_table(
    df: pd.DataFrame,
    metric: str,
    f1: str,
    f2: str,
    by_map: bool = False,
    n_boot: int = 10_000,
    seed: int = 0,
) -> pd.DataFrame:
    """Summarize observed cell means and bootstrap CIs for a two-factor table.

    Cells use only successful runs. Means and CIs describe cells, not a causal
    interaction; small or empty cells can make estimates unstable.
    """
    grouping = [f1, f2] + (["map_label"] if by_map else [])
    return bootstrap_ci(
        df,
        metric,
        by=grouping,
        n_boot=n_boot,
        seed=seed,
    ).rename(columns={"mean": "cell_mean"})


def compare_two(
    df: pd.DataFrame,
    metric: str,
    factor: str,
    a: Any,
    b: Any,
    within: Mapping[str, Any] | None = None,
    binary: bool = False,
    n_boot: int = 10_000,
    seed: int = 0,
) -> dict[str, Any]:
    """Compare two levels using Fisher/Mann–Whitney tests and a bootstrap CI.

    Binary comparisons report risk difference and odds ratio; continuous
    comparisons report mean difference and Cohen's d. P-values are unadjusted.
    With n=10 per cell, power is low and non-significance is not evidence of
    equivalence.
    """
    if n_boot < 1:
        raise ValueError("n_boot must be positive.")
    data = _valid_runs(df)
    if factor not in data or metric not in data:
        raise ValueError(f"Unknown factor {factor!r} or metric {metric!r}.")
    if within:
        for key, value in within.items():
            if key not in data:
                raise ValueError(f"Unknown conditioning column {key!r}.")
            data = data.loc[data[key].eq(value)]
    values_a = data.loc[data[factor].eq(a), metric].dropna()
    values_b = data.loc[data[factor].eq(b), metric].dropna()
    if values_a.empty or values_b.empty:
        raise ValueError("Both comparison levels must contain at least one valid run.")

    rng = np.random.default_rng(seed)
    if binary:
        x_a = values_a.astype(bool).to_numpy()
        x_b = values_b.astype(bool).to_numpy()
        k_a, k_b = int(x_a.sum()), int(x_b.sum())
        p_a, p_b = k_a / len(x_a), k_b / len(x_b)
        effect = p_a - p_b
        odds_ratio, p_value = stats.fisher_exact(
            [[k_a, len(x_a) - k_a], [k_b, len(x_b) - k_b]]
        )
        bootstrap_diffs = np.empty(n_boot)
        for index in range(n_boot):
            bootstrap_diffs[index] = (
                rng.choice(x_a, size=len(x_a), replace=True).mean()
                - rng.choice(x_b, size=len(x_b), replace=True).mean()
            )
        return {
            "metric": metric,
            "factor": factor,
            "a": a,
            "b": b,
            "n_a": len(x_a),
            "n_b": len(x_b),
            "effect": float(effect),
            "risk_difference": float(effect),
            "odds_ratio": float(odds_ratio),
            "ci_low": float(np.quantile(bootstrap_diffs, 0.025)),
            "ci_high": float(np.quantile(bootstrap_diffs, 0.975)),
            "test": "Fisher exact",
            "p_value": float(p_value),
            "p_value_adjustment": "none; call adjust_pvalues for multiplicity correction",
            "power_note": "With n=10 per cell, power is low.",
            "binary": True,
            "seed": seed,
            "n_boot": n_boot,
        }

    x_a = pd.to_numeric(values_a, errors="coerce").dropna().to_numpy(float)
    x_b = pd.to_numeric(values_b, errors="coerce").dropna().to_numpy(float)
    if not x_a.size or not x_b.size:
        raise ValueError("Both comparison levels need numeric observations.")
    effect = float(x_a.mean() - x_b.mean())
    pooled_var = (
        ((len(x_a) - 1) * x_a.var(ddof=1) + (len(x_b) - 1) * x_b.var(ddof=1))
        / (len(x_a) + len(x_b) - 2)
        if len(x_a) + len(x_b) > 2
        else np.nan
    )
    pooled_sd = float(np.sqrt(pooled_var)) if np.isfinite(pooled_var) else np.nan
    cohen_d = effect / pooled_sd if pooled_sd > 0 else np.nan
    test_result = stats.mannwhitneyu(x_a, x_b, alternative="two-sided")
    bootstrap_diffs = np.empty(n_boot)
    for index in range(n_boot):
        bootstrap_diffs[index] = (
            rng.choice(x_a, size=len(x_a), replace=True).mean()
            - rng.choice(x_b, size=len(x_b), replace=True).mean()
        )
    return {
        "metric": metric,
        "factor": factor,
        "a": a,
        "b": b,
        "n_a": int(len(x_a)),
        "n_b": int(len(x_b)),
        "effect": effect,
        "mean_difference": effect,
        "cohen_d": float(cohen_d),
        "ci_low": float(np.quantile(bootstrap_diffs, 0.025)),
        "ci_high": float(np.quantile(bootstrap_diffs, 0.975)),
        "test": "Mann–Whitney U",
        "statistic": float(test_result.statistic),
        "p_value": float(test_result.pvalue),
        "p_value_adjustment": "none; call adjust_pvalues for multiplicity correction",
        "power_note": "With n=10 per cell, power is low.",
        "binary": False,
        "seed": seed,
        "n_boot": n_boot,
    }


def adjust_pvalues(
    pvals: Sequence[float], method: str = "holm"
) -> np.ndarray:
    """Adjust a family of p-values; Holm controls family-wise error under dependence.

    This function applies correction only to the supplied family; other
    comparisons remain unadjusted unless explicitly passed here.
    """
    values = np.asarray(pvals, dtype=float)
    if values.ndim != 1 or np.any(~np.isfinite(values)) or np.any((values < 0) | (values > 1)):
        raise ValueError("pvals must be a one-dimensional sequence in [0, 1].")
    if method.lower() != "holm":
        raise ValueError("Only method='holm' is currently supported.")
    n = len(values)
    order = np.argsort(values)
    adjusted = np.empty(n, dtype=float)
    running_max = 0.0
    for rank, index in enumerate(order):
        running_max = max(running_max, (n - rank) * values[index])
        adjusted[index] = min(1.0, running_max)
    return adjusted


def effect_model(df: pd.DataFrame, metric: str) -> pd.DataFrame:
    """Fit an optional logistic/OLS model with requested factors and interactions.

    The model assumes independent runs and correctly specified mean structure.
    Seed independence, omitted map/run dependencies, and linear-model residual
    assumptions are not checked. Without statsmodels, pairwise nonparametric test
    summaries are returned instead; those are not a regression adjustment.
    """
    data = _valid_runs(df)
    if metric not in data:
        raise ValueError(f"Metric {metric!r} is not present.")
    try:
        smf = importlib.import_module("statsmodels.formula.api")
    except ModuleNotFoundError as exc:
        if exc.name not in {"statsmodels", "statsmodels.formula"}:
            raise
        binary = metric in {"success", "hit_round_limit"}
        fallback_rows = []
        for factor in ("comm", "show_actions", "cot", "size_class", "map_label"):
            if factor not in data:
                continue
            levels = list(data[factor].dropna().unique())
            levels.sort(key=_level_sort_key)
            if len(levels) < 2:
                continue
            comparison = compare_two(
                data,
                metric,
                factor,
                levels[0],
                levels[1],
                binary=binary,
            )
            comparison["fallback_method"] = (
                "Fisher exact" if binary else "Mann–Whitney U"
            )
            fallback_rows.append(comparison)
        fallback = pd.DataFrame(fallback_rows)
        if not fallback.empty:
            fallback["p_value_holm"] = adjust_pvalues(
                fallback["p_value"].to_numpy(), method="holm"
            )
            fallback["p_value_adjustment"] = "Holm across available factor contrasts"
        fallback.attrs["model_note"] = (
            "statsmodels is not installed; no regression was fit. Returning pairwise "
            "Fisher exact (binary) or Mann–Whitney U (continuous) contrasts, with Holm "
            "adjustment across available factors. These tests do not adjust for the "
            "other model terms."
            if not fallback.empty
            else "statsmodels is not installed; no regression was fit and no factor "
            "had two levels for a pairwise fallback test."
        )
        return fallback

    formula = (
        f"{metric} ~ C(comm) * C(cot) + C(comm) * C(size_class) "
        "+ C(map_label)"
    )
    if metric in {"success", "hit_round_limit"}:
        fitted = smf.logit(formula, data=data).fit(disp=False)
    else:
        fitted = smf.ols(formula, data=data).fit()
    ci = fitted.conf_int()
    output = pd.DataFrame(
        {
            "term": fitted.params.index,
            "coefficient": fitted.params.values,
            "std_error": fitted.bse.values,
            "p_value": fitted.pvalues.values,
            "ci_low": ci.iloc[:, 0].values,
            "ci_high": ci.iloc[:, 1].values,
        }
    )
    output.attrs["formula"] = formula
    output.attrs["assumptions"] = (
        "Independent runs and correctly specified model; seed dependence and "
        "residual/distributional assumptions were not checked."
    )
    return output


def failure_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Count cap, death, invalid-action, parse, and execution-error runs by condition.

    An invalid-action run means at least one illegal action was replaced with
    STAY; parse failures are separate. Error rows contribute only to the explicit
    error count, never to successful-run performance/failure classifications.
    """
    _validate_columns(df)
    grouping = [column for column in CONDITION_COLUMNS if column in df]
    rows = []
    for key, group in _groups(df, grouping):
        valid = group.loc[group["status"].eq("ok")]
        rows.append(
            {
                **_with_key(key, grouping),
                "n_runs": len(group),
                "n_ok_runs": len(valid),
                "n_error_runs": int(group["status"].eq("error").sum()),
                "n_hit_round_limit": int(valid["hit_round_limit"].fillna(False).astype(bool).sum()),
                "n_runs_with_death": int((pd.to_numeric(valid["n_agents_dead"], errors="coerce") > 0).sum()),
                "n_runs_with_invalid_actions": int((pd.to_numeric(valid["n_invalid_actions"], errors="coerce") > 0).sum()),
                "n_runs_with_parse_failures": int((pd.to_numeric(valid["n_parse_failures"], errors="coerce") > 0).sum()),
            }
        )
    return pd.DataFrame(rows)


def level_trend(
    df: pd.DataFrame, metric: str, by: Sequence[str] | None = None
) -> pd.DataFrame:
    """Return metric means and sample counts by map, sorted by standard level ID.

    Custom maps sort alphabetically after numbered levels. This ordering is a
    label convention only and does not establish a difficulty gradient.
    """
    by = list(by or [])
    data = _valid_runs(df)
    if "map_label" not in data or metric not in data:
        raise ValueError("map_label and the requested metric must be present.")
    grouping = ["map_label"] + by
    absent = set(grouping) - set(data.columns)
    if absent:
        raise ValueError(f"Grouping columns not found: {sorted(absent)}")
    rows = []
    for key, group in _groups(data, grouping):
        values = pd.to_numeric(group[metric], errors="coerce").dropna()
        if not values.empty:
            rows.append(
                {
                    **_with_key(key, grouping),
                    "metric": metric,
                    "n": len(values),
                    "mean": float(values.mean()),
                    "std": float(values.std(ddof=1)) if len(values) > 1 else np.nan,
                }
            )
    result = pd.DataFrame(rows)
    if not result.empty:
        result["_order"] = result["map_label"].map(_level_sort_key)
        result = result.sort_values("_order", kind="stable").drop(columns="_order")
    return result.reset_index(drop=True)


def export_tables(
    df: pd.DataFrame, out_dir: str | Path
) -> dict[str, pd.DataFrame]:
    """Export descriptive, binary, bootstrap, interaction, and failure tables.

    Every table excludes errored runs from performance estimates; the failure
    table keeps a separate error count. CSV and booktabs LaTeX are both written.
    """
    destination = Path(out_dir)
    destination.mkdir(parents=True, exist_ok=True)
    tables: dict[str, pd.DataFrame] = {
        "describe": describe(df),
        "success_proportions": proportion_ci(df, "success"),
        "round_limit_proportions": proportion_ci(df, "hit_round_limit"),
        "score_bootstrap": bootstrap_ci(df, "score"),
        "exit_rate_bootstrap": bootstrap_ci(df, "exit_rate"),
        "gems_bootstrap": bootstrap_ci(df, "gems_collected"),
        "failures": failure_analysis(df),
        "score_level_trend": level_trend(df, "score", by=["model"]),
        "exit_rate_level_trend": level_trend(df, "exit_rate", by=["model"]),
    }
    if {"comm", "cot"}.issubset(df.columns):
        tables["comm_cot_interaction"] = interaction_table(
            df, "score", "comm", "cot"
        )
    if {"comm", "size_class"}.issubset(df.columns):
        tables["comm_size_interaction"] = interaction_table(
            df, "score", "comm", "size_class"
        )
    factors = [
        factor
        for factor in ("comm", "show_actions", "cot", "size_class")
        if factor in df
    ]
    tables["score_marginal_effects"] = marginal_effects(
        df, "score", factors=factors
    )
    tables["success_marginal_effects"] = marginal_effects(
        df, "success", factors=factors
    )

    comparisons = []
    for factor in factors:
        levels = list(_valid_runs(df)[factor].dropna().unique())
        levels.sort(key=_level_sort_key)
        if len(levels) < 2:
            continue
        for metric, is_binary in (("score", False), ("success", True)):
            comparison = compare_two(
                df,
                metric,
                factor,
                levels[0],
                levels[1],
                binary=is_binary,
            )
            comparison["p_value_holm"] = np.nan
            comparisons.append(comparison)
    comparison_table = pd.DataFrame(comparisons)
    if not comparison_table.empty:
        for metric, indices in comparison_table.groupby("metric").groups.items():
            comparison_table.loc[indices, "p_value_holm"] = adjust_pvalues(
                comparison_table.loc[indices, "p_value"].to_numpy(),
                method="holm",
            )
        comparison_table["p_value_adjustment"] = (
            "Holm within metric family in this table"
        )
    tables["pairwise_comparisons"] = comparison_table
    for name, table in tables.items():
        _write_table(table, destination / name)
    return tables


def plot_metric_by_map(
    df: pd.DataFrame,
    metric: str,
    out_dir: str | Path,
    n_boot: int = 10_000,
    seed: int = 0,
):
    """Plot success rate or exit rate by map with 95% intervals per condition.

    Success uses Wilson intervals and exit rate uses percentile bootstrap
    intervals. Overlapping intervals are not a formal test of condition equality.
    """
    if metric not in {"success", "exit_rate"}:
        raise ValueError("Supported plotted metrics are 'success' and 'exit_rate'.")
    data = _valid_runs(df)
    conditions = [
        column
        for column in ("model", "comm", "show_actions", "cot")
        if column in data
    ]
    output_dir = Path(out_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    fig, axis = plt.subplots(figsize=(10, 6))

    map_labels = sorted(data["map_label"].dropna().unique(), key=_level_sort_key)
    map_positions = {label: index for index, label in enumerate(map_labels)}
    axis.set_xticks(np.arange(len(map_labels)), [str(label) for label in map_labels])
    combos = list(_groups(data, conditions))
    for combo_index, (key, group) in enumerate(combos):
        condition_label = ", ".join(
            f"{factor}={value}" for factor, value in zip(conditions, key)
        ) or "all"
        if metric == "success":
            summary = proportion_ci(group, metric, by=["map_label"])
            y_column = "proportion"
        else:
            summary = bootstrap_ci(
                group,
                metric,
                by=["map_label"],
                n_boot=n_boot,
                seed=seed + combo_index,
            )
            y_column = "mean"
        if summary.empty:
            continue
        summary = summary.sort_values(
            "map_label",
            key=lambda values: values.map(map_positions.__getitem__),
            kind="stable",
        )
        x_values = summary["map_label"].map(map_positions).to_numpy(int)
        means = summary[y_column].to_numpy(float)
        low = summary["ci_low"].to_numpy(float)
        high = summary["ci_high"].to_numpy(float)
        axis.errorbar(
            x_values,
            means,
            yerr=np.maximum(np.vstack([means - low, high - means]), 0),
            marker="o",
            capsize=3,
            label=condition_label,
        )

    axis.set_xlabel("Map")
    axis.set_ylabel("Success proportion" if metric == "success" else "Mean exit rate")
    axis.set_title(f"{metric.replace('_', ' ').title()} by map and condition")
    axis.set_ylim(0, 1) if metric in {"success", "exit_rate"} else None
    if combos:
        axis.legend(bbox_to_anchor=(1.02, 1), loc="upper left", fontsize="small")
    fig.tight_layout()
    fig.savefig(output_dir / f"{metric}_by_map.png", dpi=300, bbox_inches="tight")
    fig.savefig(output_dir / f"{metric}_by_map.pdf", bbox_inches="tight")
    return fig


def plot_success_by_map(df: pd.DataFrame, out_dir: str | Path):
    """Plot success proportions with Wilson intervals; interval overlap is not a test."""
    return plot_metric_by_map(df, "success", out_dir)


def plot_exit_rate_by_map(df: pd.DataFrame, out_dir: str | Path):
    """Plot mean exit rates with bootstrap intervals; overlap is not a test."""
    return plot_metric_by_map(df, "exit_rate", out_dir)


def run_all(path: str | Path, out_dir: str | Path) -> dict[str, Any]:
    """Load raw results, export tables, fit/fallback model summaries, and plot.

    Run errors are retained and counted; all performance analysis uses only
    status-ok rows. This workflow does not produce substantive interpretation.
    """
    df = load_results(path)
    destination = Path(out_dir)
    destination.mkdir(parents=True, exist_ok=True)
    tables = export_tables(df, destination / "tables")
    model_summary = effect_model(df, "success")
    _write_table(model_summary, destination / "effect_model")
    if model_summary.attrs.get("model_note"):
        (destination / "effect_model_note.txt").write_text(
            model_summary.attrs["model_note"] + "\n", encoding="utf-8"
        )
    figures = {
        "success": plot_success_by_map(df, destination / "plots"),
        "exit_rate": plot_exit_rate_by_map(df, destination / "plots"),
    }
    return {
        "data": df,
        "tables": tables,
        "effect_model": model_summary,
        "figures": figures,
    }
