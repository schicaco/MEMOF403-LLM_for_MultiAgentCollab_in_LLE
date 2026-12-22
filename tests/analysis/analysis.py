"""Summarize experiment results and generate method-comparison plots.

Run ``python3 analysis.py`` to analyze the default result set, or
pass another result directory with ``--input``.
"""

from __future__ import annotations

import argparse
import csv
import math
import re
import statistics
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
DEFAULT_INPUT = ROOT.parent / "results"
DEFAULT_HISTORY_ROUNDS = 5
COMPARISONS = (
    (
        "comparison_1_no_gem_vs_one_gem",
        ("2A1L_cooperative", "2A1L1G_cooperative"),
        ("max_score_attainment", "n_agents_dead"),
    ),
    (
        "comparison_2_independent_vs_interdependent",
        ("2A2L1G_independent", "2A2L1G_interdependent"),
        ("exit_rate", "gems_collected", "score", "hit_round_limit", "n_agents_dead"),
    ),
    (
        "comparison_3_cooperative_vs_interdependent",
        ("2A1L1G_cooperative", "2A2L1G_interdependent"),
        ("exit_rate", "gems_collected", "score", "hit_round_limit", "n_agents_dead"),
    ),
)

BOOLEAN_FIELDS = (
    "show_available_actions",
    "chain_of_thoughts",
    "communication",
)
RESULT_METRICS = (
    "n_agents",
    "n_gems",
    "n_lasers",
    "max_score",
    "score",
    "gems_collected",
    "gems_total",
    "exit_rate",
    "n_rounds",
    "n_agents_exited",
    "n_agents_dead",
    "success",
    "hit_round_limit",
    "parse_failure",
    "invalid_action_taken",
)
API_METRICS = (
    "api_call_count",
    "mean_total_duration",
    "mean_prompt_eval_count",
    "mean_eval_count",
)
NANOSECONDS_PER_SECOND = 1_000_000_000
NANOSECONDS_PER_MINUTE = 60 * NANOSECONDS_PER_SECOND


def _read_csv(path: Path, required_fields: set[str]) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise ValueError(f"{path} has no CSV header.")
        missing = required_fields.difference(reader.fieldnames)
        if missing:
            raise ValueError(
                f"{path} is missing required CSV columns: {', '.join(sorted(missing))}."
            )
        return [
            {key: value or "" for key, value in row.items() if key is not None}
            for row in reader
        ]


def _parse_bool(value: str, field: str, path: Path, row_number: int) -> bool | None:
    normalized = value.strip().lower()
    if not normalized:
        return None
    if normalized in {"true", "1", "yes"}:
        return True
    if normalized in {"false", "0", "no"}:
        return False
    raise ValueError(
        f"Invalid {field} value in {path} at row {row_number}: {value!r}."
    )


def _parse_number(
    value: str, field: str, path: Path, row_number: int
) -> float | None:
    if not value.strip():
        return None
    try:
        number = float(value)
    except ValueError as exc:
        raise ValueError(
            f"Invalid {field} value in {path} at row {row_number}: {value!r}."
        ) from exc
    if not math.isfinite(number):
        raise ValueError(
            f"Non-finite {field} value in {path} at row {row_number}: {value!r}."
        )
    return number


def _load_records(input_root: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    result_files = sorted(input_root.rglob("run_results.csv"))
    if not result_files:
        raise FileNotFoundError(f"No run_results.csv files found under {input_root}.")

    records: list[dict[str, Any]] = []
    sources: list[dict[str, Any]] = []
    required_result_fields = {
        "run_id",
        "status",
        "model",
        "repetition",
        *BOOLEAN_FIELDS,
    }

    for result_path in result_files:
        relative_path = result_path.relative_to(input_root)
        world_match = next(
            (part for part in relative_path.parts if re.fullmatch(r"world\d+", part)),
            "unknown",
        )
        api_path = result_path.with_name("api_metrics.csv")
        api_by_run: dict[str, tuple[dict[str, str], int]] = {}
        if api_path.is_file():
            for row_number, row in enumerate(
                _read_csv(api_path, {"run_id"}), start=2
            ):
                run_id = row["run_id"].strip()
                if run_id in api_by_run:
                    raise ValueError(
                        f"Duplicate run_id {run_id!r} in {api_path} at row {row_number}."
                    )
                api_by_run[run_id] = (row, row_number)

        result_rows = _read_csv(result_path, required_result_fields)
        sources.append(
            {
                "source_file": relative_path.as_posix(),
                "world": world_match,
                "records": len(result_rows),
                "completed_runs": sum(
                    row.get("status", "").strip().lower() == "completed"
                    for row in result_rows
                ),
                "failed_runs": sum(
                    row.get("status", "").strip().lower() == "failed"
                    for row in result_rows
                ),
                "model": result_rows[0].get("model", "unknown")
                if result_rows
                else "unknown",
                "api_metrics_found": api_path.is_file(),
            }
        )
        for row_number, row in enumerate(result_rows, start=2):
            run_id = row["run_id"].strip()
            if not run_id:
                raise ValueError(
                    f"Missing run_id in {result_path} at row {row_number}."
                )
            api_row, api_row_number = api_by_run.get(run_id, ({}, 0))
            record: dict[str, Any] = {
                "source_file": relative_path.as_posix(),
                "world": world_match,
                "run_id": run_id,
                "status": row["status"].strip().lower(),
                "model": row["model"].strip() or "unknown",
                "repetition": _parse_number(
                    row.get("repetition", ""), "repetition", result_path, row_number
                ),
                "history_rounds": _parse_number(
                    row.get("history_rounds", ""),
                    "history_rounds",
                    result_path,
                    row_number,
                ),
            }
            if record["status"] not in {"completed", "failed"}:
                raise ValueError(
                    f"Unexpected status {record['status']!r} in {result_path} "
                    f"at row {row_number}."
                )
            for field in BOOLEAN_FIELDS:
                value = _parse_bool(row[field], field, result_path, row_number)
                if value is None:
                    raise ValueError(
                        f"Missing {field} value in {result_path} at row {row_number}."
                    )
                record[field] = value
            for field in RESULT_METRICS:
                if field in {
                    "success",
                    "hit_round_limit",
                    "parse_failure",
                    "invalid_action_taken",
                }:
                    record[field] = _parse_bool(
                        row.get(field, ""), field, result_path, row_number
                    )
                else:
                    record[field] = _parse_number(
                        row.get(field, ""), field, result_path, row_number
                    )
            for field in ("failure_type", "failure_message"):
                record[field] = row.get(field, "").strip()
            for field in API_METRICS:
                record[field] = _parse_number(
                    api_row.get(field, ""), field, api_path, api_row_number
                )
            record["duration_units"] = api_row.get("duration_units", "")
            records.append(record)

    return records, sources


def _method_label(record: dict[str, Any], include_model: bool = False) -> str:
    label = " | ".join(
        f"{prefix}{int(record[field])}"
        for prefix, field in (
            ("A", "show_available_actions"),
            ("C", "chain_of_thoughts"),
            ("M", "communication"),
        )
    )
    if include_model:
        return f"{record['model']} | {label}"
    return label


def _mean(values: list[float]) -> float | None:
    return statistics.fmean(values) if values else None


def _stddev(values: list[float]) -> float | None:
    return statistics.stdev(values) if len(values) > 1 else (0.0 if values else None)


def _summarize(
    records: list[dict[str, Any]],
    group_fields: tuple[str, ...] | None = None,
) -> list[dict[str, Any]]:
    if group_fields is None:
        group_fields = ("model", *BOOLEAN_FIELDS)
    grouped: dict[tuple[Any, ...], list[dict[str, Any]]] = {}
    for record in records:
        key = tuple(record[field] for field in group_fields)
        grouped.setdefault(key, []).append(record)

    summaries: list[dict[str, Any]] = []
    for group in grouped.values():
        first = group[0]
        completed = [record for record in group if record["status"] == "completed"]
        failed_runs = len(group) - len(completed)
        includes_method = all(field in group_fields for field in BOOLEAN_FIELDS)
        summary: dict[str, Any] = {
            **{field: first[field] for field in group_fields},
            "method": _method_label(first) if includes_method else "All configurations",
            "total_runs": len(group),
            "completed_runs": len(completed),
            "failed_runs": failed_runs,
            "failure_rate": failed_runs / len(group) if group else None,
        }

        for metric in (
            "success",
            "hit_round_limit",
            "parse_failure",
            "invalid_action_taken",
        ):
            values = [
                record[metric]
                for record in completed
                if record[metric] is not None
            ]
            summary[f"{metric}_rate"] = _mean(
                [float(value) for value in values]
            )
            summary[f"{metric}_n"] = len(values)
            summary[f"{metric}_count"] = sum(values)

        max_score_runs = [
            record
            for record in completed
            if record["score"] is not None
            and record["max_score"] is not None
        ]
        max_score_hits = sum(
            record["score"] == record["max_score"] for record in max_score_runs
        )
        summary["max_score_attainment_n"] = len(max_score_runs)
        summary["max_score_attainment_count"] = max_score_hits
        summary["max_score_attainment_rate"] = (
            max_score_hits / len(max_score_runs) if max_score_runs else None
        )

        for metric in (
            "score",
            "gems_collected",
            "exit_rate",
            "n_rounds",
            "n_agents_dead",
        ):
            values = [
                record[metric]
                for record in completed
                if record[metric] is not None
            ]
            summary[f"{metric}_n"] = len(values)
            summary[f"{metric}_mean"] = _mean(values)
            summary[f"{metric}_std"] = _stddev(values)
            summary[f"{metric}_median"] = (
                statistics.median(values) if values else None
            )
            summary[f"{metric}_min"] = min(values) if values else None
            summary[f"{metric}_max"] = max(values) if values else None
        score_fractions = [
            record["score"] / record["max_score"]
            for record in completed
            if record["score"] is not None
            and record["max_score"] is not None
            and record["max_score"] > 0
        ]
        summary["score_over_max_mean"] = _mean(score_fractions)

        gem_fractions = [
            record["gems_collected"] / record["gems_total"]
            for record in completed
            if record["gems_collected"] is not None
            and record["gems_total"] is not None
            and record["gems_total"] > 0
        ]
        summary["gem_collection_rate_mean"] = _mean(gem_fractions)

        for metric in API_METRICS:
            values = [
                record[metric] for record in group if record[metric] is not None
            ]
            summary[f"{metric}_mean"] = _mean(values)
            summary[f"{metric}_n"] = len(values)
        for metric in API_METRICS[1:]:
            weighted_samples = [
                (record[metric], record["api_call_count"])
                for record in group
                if record[metric] is not None
                and record["api_call_count"] is not None
                and record["api_call_count"] > 0
            ]
            total_calls = sum(weight for _, weight in weighted_samples)
            summary[f"{metric}_weighted_mean"] = (
                sum(value * weight for value, weight in weighted_samples)
                / total_calls
                if total_calls
                else None
            )
            summary[f"{metric}_weighted_api_calls"] = total_calls
            if metric == "mean_total_duration":
                weighted_duration = summary[f"{metric}_weighted_mean"]
                summary["mean_total_duration_seconds_per_call"] = (
                    weighted_duration / NANOSECONDS_PER_SECOND
                    if weighted_duration is not None
                    else None
                )
                summary["mean_total_duration_minutes_per_call"] = (
                    weighted_duration / NANOSECONDS_PER_MINUTE
                    if weighted_duration is not None
                    else None
                )
        summaries.append(summary)

    return summaries


def _parse_failure_summary(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for record in records:
        grouped.setdefault(record["model"], []).append(record)

    summaries = []
    for model, group in sorted(grouped.items()):
        completed = [record for record in group if record["status"] == "completed"]
        known = [
            record["parse_failure"]
            for record in completed
            if record["parse_failure"] is not None
        ]
        failures = sum(known)
        total_attempts = len(group)
        summaries.append(
            {
                "model": model,
                "total_attempts": total_attempts,
                "completed_runs": len(completed),
                "parse_failure_denominator": len(known),
                "parse_failure_count": failures,
                "parse_failure_percentage": (
                    100 * failures / len(known) if known else None
                ),
                "runs_without_parse_result": len(completed) - len(known),
            }
        )
    return summaries


def _round_limit_summary(
    method_summaries: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    rows = []
    for summary in method_summaries:
        hits = summary["hit_round_limit_count"]
        denominator = summary["hit_round_limit_n"]
        rows.append(
            {
                "model": summary["model"],
                **{field: summary[field] for field in BOOLEAN_FIELDS},
                "method": summary["method"],
                "total_attempts": summary["total_runs"],
                "round_limit_denominator": denominator,
                "round_limit_hits": hits,
                "round_limit_not_hit": denominator - hits,
                "round_limit_percentage": (
                    100 * hits / denominator if denominator else None
                ),
            }
        )
    return rows


def _failure_summary(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[Any, ...], int] = {}
    group_fields = ("world", "model", *BOOLEAN_FIELDS, "failure_type")
    for record in records:
        if record["status"] != "failed":
            continue
        key = tuple(
            record[field] or "unspecified" if field == "failure_type"
            else record[field]
            for field in group_fields
        )
        grouped[key] = grouped.get(key, 0) + 1

    fields_without_failure_type = group_fields[:-1]
    attempt_counts: dict[tuple[Any, ...], int] = {}
    for record in records:
        key = tuple(record[field] for field in fields_without_failure_type)
        attempt_counts[key] = attempt_counts.get(key, 0) + 1

    rows = []
    for key, count in sorted(grouped.items(), key=lambda item: tuple(map(str, item[0]))):
        dimensions = dict(zip(group_fields, key))
        attempt_key = tuple(dimensions[field] for field in fields_without_failure_type)
        rows.append(
            {
                **dimensions,
                "method": _method_label(dimensions),
                "failed_runs": count,
                "total_runs": attempt_counts[attempt_key],
                "failure_rate": count / attempt_counts[attempt_key],
            }
        )
    return rows


def _write_csv(
    path: Path,
    rows: list[dict[str, Any]],
    fieldnames: list[str] | None = None,
) -> None:
    if fieldnames is None:
        if not rows:
            return
        fieldnames = list(dict.fromkeys(field for row in rows for field in row))
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _format_number(value: Any, digits: int = 2) -> str:
    if value is None:
        return "n/a"
    return f"{value:.{digits}f}"


def _ranked(
    summaries: list[dict[str, Any]], metric: str, reverse: bool
) -> list[dict[str, Any]]:
    available = [row for row in summaries if row[metric] is not None]
    return sorted(available, key=lambda row: row[metric], reverse=reverse)


def _rank_lines(
    summaries: list[dict[str, Any]],
    metric: str,
    reverse: bool,
    as_percent: bool = False,
) -> list[str]:
    ranked = _ranked(summaries, metric, reverse)
    if not ranked:
        return ["- No completed runs have this metric."]
    best_value = ranked[0][metric]
    tied = [row for row in ranked if row[metric] == best_value]
    lines = []
    for row in tied:
        value = best_value * 100 if as_percent else best_value
        suffix = "%" if as_percent else ""
        lines.append(
            f"- **{row['model']} — {row['method']}**: "
            f"{_format_number(value)}{suffix} ({row['completed_runs']} completed/"
            f"{row['total_runs']} attempts)"
        )
    return lines


def _write_report(
    path: Path,
    input_root: Path,
    records: list[dict[str, Any]],
    summaries: list[dict[str, Any]],
    model_summaries: list[dict[str, Any]],
    sources: list[dict[str, Any]],
) -> None:
    completed = sum(record["status"] == "completed" for record in records)
    failed = len(records) - completed
    missing_api = sum(record["api_call_count"] is None for record in records)
    failure_counts: dict[str, int] = {}
    for record in records:
        if record["status"] == "failed":
            failure_type = record["failure_type"] or "unspecified"
            failure_counts[failure_type] = failure_counts.get(failure_type, 0) + 1
    lines = [
        f"# Experiment analysis: {input_root.name}",
        "",
        f"- Input: `{input_root}`",
        f"- Attempts: {len(records)} ({completed} completed, {failed} failed)",
        f"- Model/configuration methods: {len(summaries)}",
        f"- Attempts without API metrics: {missing_api}",
        "",
        "Performance rates and numeric game statistics use completed runs only. "
        "Failed attempts are included in run counts and excluded from game "
        "performance averages. API summaries include per-run averages and "
        "call-weighted per-call averages. "
        "Raw total-duration metrics remain in source units; derived mean API-call "
        "durations convert nanoseconds to seconds. "
        "Model-wide averages pool the available configurations and are descriptive, "
        "not significance tests.",
        "",
        "## Best mean score",
        *_rank_lines(summaries, "score_mean", reverse=True),
        "",
        "## Worst mean score",
        *_rank_lines(summaries, "score_mean", reverse=False),
        "",
        "## Best success rate",
        *_rank_lines(summaries, "success_rate", reverse=True, as_percent=True),
        "",
        "## Worst success rate",
        *_rank_lines(summaries, "success_rate", reverse=False, as_percent=True),
        "",
        "## Model-wide comparison",
        "",
        "| Model | Completed / attempts | Mean score | Success rate | Failure rate |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for row in sorted(model_summaries, key=lambda item: item["model"]):
        success = (
            f"{row['success_rate'] * 100:.2f}%"
            if row["success_rate"] is not None
            else "n/a"
        )
        lines.append(
            f"| {row['model']} | {row['completed_runs']} / {row['total_runs']} | "
            f"{_format_number(row['score_mean'])} | {success} | "
            f"{row['failure_rate'] * 100:.2f}% |"
        )
    parse_failures = _parse_failure_summary(records)
    lines.extend(
        [
            "",
            "## Parse failures by model",
            "",
            "Percentages use completed runs with a recorded parse flag as the denominator; "
            "attempts that failed before a parse result are listed separately.",
            "",
            "| Model | Parse failures / recorded | Parse-failure rate | Completed without parse result | All attempts |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for row in parse_failures:
        rate = (
            f"{row['parse_failure_percentage']:.2f}%"
            if row["parse_failure_percentage"] is not None
            else "n/a"
        )
        lines.append(
            f"| {row['model']} | {row['parse_failure_count']} / "
            f"{row['parse_failure_denominator']} | {rate} | "
            f"{row['runs_without_parse_result']} | {row['total_attempts']} |"
        )
    lines.extend(
        [
            "",
            "## Failure types",
            "",
            "| Failure type | Attempts |",
            "| --- | ---: |",
        ]
    )
    if failure_counts:
        lines.extend(
            f"| {failure_type} | {count} |"
            for failure_type, count in sorted(
                failure_counts.items(), key=lambda item: (-item[1], item[0])
            )
        )
    else:
        lines.append("| None | 0 |")
    lines.extend(
        [
            "",
            "## Input coverage",
            "",
            "| World | Model | Results file | Attempts | Completed | Failed | API metrics file |",
            "| --- | --- | --- | ---: | ---: | ---: | :---: |",
        ]
    )
    for source in sources:
        lines.append(
            f"| {source['world']} | {source['model']} | `{source['source_file']}` | "
            f"{source['records']} | {source['completed_runs']} | "
            f"{source['failed_runs']} | "
            f"{'yes' if source['api_metrics_found'] else 'no'} |"
        )
    lines.extend(
        [
            "",
            "## Generated files",
            "",
            "- `method_summary.csv`: model/configuration statistics across worlds.",
            "- `world_method_summary.csv`: the same statistics split by world.",
            "- `model_summary.csv`: model-level totals pooled across configurations.",
            "- `world_model_summary.csv`: per-world model comparison.",
            "- `failure_summary.csv`: failure counts/rates by world, model, and configuration.",
            "- `source_summary.csv`: record coverage for every input CSV.",
            "- `run_level_results.csv`: normalized individual results.",
            "- `parse_failure_by_model.csv` and `parse_failure_by_model.png`.",
            "- `invalid_action_by_configuration.png`, `configuration_outcomes.png`, "
            "and `round_limit_by_configuration.csv` / `.png`.",
            "- `api_usage.png` and `api_duration_by_configuration.png`.",
            "- `api_efficiency_by_run.csv` and `api_efficiency_by_model_*.png`: "
            "completed-run API usage versus score, success, and exit rate, "
            "separated by model.",
            "- `method_performance.png`, `world_variation.png`, and `failure_types.png`.",
            "",
            "Configuration comparison plots show all models together with consistent "
            "model colors; configurations use A/C/M binary labels. API response "
            "durations are call-weighted and converted from "
            "nanoseconds to minutes. Per-run API efficiency totals are derived from "
            "the per-call means and API call count. Summary CSVs retain sample sizes; "
            "partial batches are included.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_plots(
    output_dir: Path,
    method_summaries: list[dict[str, Any]],
    model_summaries: list[dict[str, Any]],
    world_model_summaries: list[dict[str, Any]],
    failures: list[dict[str, Any]],
) -> None:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError(
            "Plot generation requires matplotlib. Install it with "
            "`python3 -m pip install matplotlib`."
        ) from exc

    models = sorted({row["model"] for row in method_summaries})
    methods = sorted(
        {
            tuple(bool(row[field]) for field in BOOLEAN_FIELDS)
            for row in method_summaries
        }
    )
    method_lookup = {
        (
            row["model"],
            *(bool(row[field]) for field in BOOLEAN_FIELDS),
        ): row
        for row in method_summaries
    }
    positions = list(range(len(methods)))
    width = 0.8 / max(len(models), 1)
    labels = [
        f"A{int(actions)} C{int(cot)} M{int(communication)}"
        for actions, cot, communication in methods
    ]
    fig, axes = plt.subplots(1, 3, figsize=(max(15, len(methods) * 1.5), 6))
    for model_index, model in enumerate(models):
        offset = (model_index - (len(models) - 1) / 2) * width
        rows = [
            method_lookup.get((model, *method))
            for method in methods
        ]
        score_values = [
            row["score_mean"] if row is not None else None for row in rows
        ]
        axes[0].bar(
            [position + offset for position in positions],
            [value if value is not None else 0 for value in score_values],
            width=width,
            yerr=[
                row["score_std"] or 0 if row is not None else 0
                for row in rows
            ],
            capsize=2,
            label=model,
        )
        for axis, key in (
            (axes[1], "success_rate"),
            (axes[2], "gem_collection_rate_mean"),
        ):
            axis.bar(
                [position + offset for position in positions],
                [
                    row[key] * 100
                    if row is not None and row[key] is not None
                    else 0
                    for row in rows
                ],
                width=width,
                label=model,
            )
    axes[0].set_title("Mean team score")
    axes[0].set_ylabel("Score (error bars: standard deviation)")
    axes[1].set_title("Success rate")
    axes[2].set_title("Mean gem collection rate")
    for axis in axes[1:]:
        axis.set_ylabel("Percent")
        axis.set_ylim(0, 100)
    for axis in axes:
        axis.set_xticks(positions, labels, rotation=45, ha="right")
        axis.grid(axis="y", alpha=0.25)
        axis.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(output_dir / "method_performance.png", dpi=160)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(12, max(6, len(models) * 1.4)))
    worlds = sorted(
        {row["world"] for row in world_model_summaries},
        key=lambda value: (
            0,
            int(value[5:]),
        )
        if value.startswith("world") and value[5:].isdigit()
        else (1, value),
    )
    world_lookup = {
        (row["world"], row["model"]): row for row in world_model_summaries
    }
    for axis, metric, title, percent in (
        (axes[0], "score_mean", "Mean score by world and model", False),
        (axes[1], "failure_rate", "Failed-attempt rate by world and model", True),
    ):
        matrix = [
            [
                (
                    world_lookup[(world, model)][metric]
                    if (world, model) in world_lookup
                    else float("nan")
                )
                for model in models
            ]
            for world in worlds
        ]
        if percent:
            matrix = [
                [value * 100 if not math.isnan(value) else value for value in row]
                for row in matrix
            ]
        image = axis.imshow(matrix, aspect="auto", cmap="viridis")
        axis.set_title(title)
        axis.set_xticks(range(len(models)), models, rotation=35, ha="right")
        axis.set_yticks(range(len(worlds)), worlds)
        for y, world in enumerate(worlds):
            for x, model in enumerate(models):
                summary = world_lookup.get((world, model))
                if summary is None:
                    continue
                value = summary[metric]
                label = "n/a" if value is None else (
                    f"{value * 100:.0f}%" if percent else f"{value:.2f}"
                )
                if metric == "score_mean":
                    label += f"\nn={summary['score_n']}"
                axis.text(x, y, label, ha="center", va="center", fontsize=8)
        fig.colorbar(image, ax=axis, label="Percent" if percent else "Score")
    fig.tight_layout()
    fig.savefig(output_dir / "world_variation.png", dpi=160)
    plt.close(fig)

    fig, axes = plt.subplots(1, 3, figsize=(max(16, len(models) * 2), 5))
    model_labels = [row["model"] for row in model_summaries]
    axes[0].bar(
        model_labels,
        [row["api_call_count_mean"] or 0 for row in model_summaries],
        color="#ED7D31",
    )
    axes[0].set_title("Mean API calls per attempt")
    axes[0].set_ylabel("Calls")
    axes[0].set_xticks(
        range(len(model_summaries)), model_labels, rotation=35, ha="right"
    )
    axes[1].bar(
        [position - 0.2 for position in range(len(model_summaries))],
        [row["mean_prompt_eval_count_weighted_mean"] or 0 for row in model_summaries],
        width=0.4,
        label="Prompt tokens",
        color="#5B9BD5",
    )
    axes[1].bar(
        [position + 0.2 for position in range(len(model_summaries))],
        [row["mean_eval_count_weighted_mean"] or 0 for row in model_summaries],
        width=0.4,
        label="Completion tokens",
        color="#A5A5A5",
    )
    axes[1].set_title("Call-weighted mean tokens per API call")
    axes[1].set_ylabel("Tokens")
    axes[1].set_xticks(range(len(model_summaries)), model_labels, rotation=35, ha="right")
    axes[1].legend()
    axes[2].bar(
        model_labels,
        [
            row["mean_total_duration_seconds_per_call"] or 0
            for row in model_summaries
        ],
        color="#70AD47",
    )
    axes[2].set_title("Mean API-call duration")
    axes[2].set_ylabel("Seconds per call")
    axes[2].set_xticks(
        range(len(model_summaries)), model_labels, rotation=35, ha="right"
    )
    for axis in axes:
        axis.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_dir / "api_usage.png", dpi=160)
    plt.close(fig)

    failure_counts: dict[tuple[str, str], int] = {}
    for row in failures:
        key = (row["model"], row["failure_type"])
        failure_counts[key] = failure_counts.get(key, 0) + row["failed_runs"]
    failure_items = sorted(
        failure_counts.items(), key=lambda item: (-item[1], item[0])
    )
    fig, axis = plt.subplots(figsize=(10, max(4, len(failure_items) * 0.45)))
    if failure_items:
        failure_labels = [
            f"{model} — {failure_type}"
            for (model, failure_type), _ in failure_items
        ]
        axis.barh(
            failure_labels[::-1],
            [count for _, count in failure_items][::-1],
            color="#C00000",
        )
    else:
        axis.text(0.5, 0.5, "No failed attempts", ha="center", va="center")
    axis.set_title("Failed attempts by model and failure type")
    axis.set_xlabel("Failed runs")
    axis.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_dir / "failure_types.png", dpi=160)
    plt.close(fig)


def _write_requested_plots(
    output_dir: Path,
    records: list[dict[str, Any]],
    method_summaries: list[dict[str, Any]],
    parse_failures: list[dict[str, Any]],
    round_limits: list[dict[str, Any]],
) -> None:
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    models = sorted({row["model"] for row in method_summaries})
    methods = sorted(
        {
            tuple(bool(row[field]) for field in BOOLEAN_FIELDS)
            for row in method_summaries
        }
    )
    labels = [
        f"A{int(actions)} C{int(cot)} M{int(communication)}"
        for actions, cot, communication in methods
    ]
    method_lookup = {
        (row["model"], *(bool(row[field]) for field in BOOLEAN_FIELDS)): row
        for row in method_summaries
    }
    limit_lookup = {
        (row["model"], *(bool(row[field]) for field in BOOLEAN_FIELDS)): row
        for row in round_limits
    }
    colors = list(plt.get_cmap("tab10").colors)
    model_colors = {
        model: colors[index % len(colors)] for index, model in enumerate(models)
    }
    positions = list(range(len(methods)))
    width = 0.8 / max(len(models), 1)

    fig, axis = plt.subplots(figsize=(max(8, len(models) * 2), 5))
    parse_rows = sorted(parse_failures, key=lambda row: row["model"])
    parse_positions = list(range(len(parse_rows)))
    parse_rates = [
        row["parse_failure_percentage"] or 0 for row in parse_rows
    ]
    axis.bar(
        parse_positions,
        parse_rates,
        color=[model_colors[row["model"]] for row in parse_rows],
    )
    axis.set_xticks(
        parse_positions,
        [
            f"{row['model']}\n{row['parse_failure_count']}/"
            f"{row['parse_failure_denominator']} runs"
            for row in parse_rows
        ],
    )
    axis.set_ylabel("Parse failures (%)")
    axis.set_ylim(0, 100)
    axis.set_title("Parse-failure percentage by model")
    axis.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_dir / "parse_failure_by_model.png", dpi=160)
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(max(14, len(methods) * 1.5), 6))
    for model_index, model in enumerate(models):
        offset = (model_index - (len(models) - 1) / 2) * width
        rows = [method_lookup.get((model, *method)) for method in methods]
        values = [
            row["invalid_action_taken_rate"] * 100
            if row is not None and row["invalid_action_taken_rate"] is not None
            else 0
            for row in rows
        ]
        axis.bar(
            [position + offset for position in positions],
            values,
            width=width,
            label=model,
            color=model_colors[model],
        )
    axis.set_xticks(positions, labels, rotation=45, ha="right")
    axis.set_ylabel("Completed runs with invalid action (%)")
    axis.set_ylim(0, 100)
    axis.set_title("Invalid-action rate by configuration and model")
    axis.legend()
    axis.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_dir / "invalid_action_by_configuration.png", dpi=160)
    plt.close(fig)

    completed_records = [
        record for record in records if record["status"] == "completed"
    ]
    run_groups: dict[tuple[Any, ...], list[dict[str, Any]]] = {}
    for record in completed_records:
        key = (
            record["model"],
            *(bool(record[field]) for field in BOOLEAN_FIELDS),
        )
        run_groups.setdefault(key, []).append(record)

    fig, axes = plt.subplots(2, 3, figsize=(20, 11))
    outcome_metrics = (
        ("n_agents_dead", "Agents dead per run", "Dead agents"),
        ("score", "Score per run", "Team score"),
        ("gems_collected", "Gems collected per run", "Gems"),
        ("exit_rate", "Agent exit rate per run", "Exit rate"),
    )
    for axis, (metric, title, ylabel) in zip(axes.flat, outcome_metrics):
        data: list[list[float]] = []
        box_positions: list[float] = []
        box_models: list[str] = []
        for method_index, method in enumerate(methods):
            for model_index, model in enumerate(models):
                samples = [
                    record[metric]
                    for record in run_groups.get((model, *method), [])
                    if record[metric] is not None
                ]
                if samples:
                    data.append(samples)
                    box_positions.append(
                        method_index
                        + (model_index - (len(models) - 1) / 2) * width
                    )
                    box_models.append(model)
        if data:
            boxplot = axis.boxplot(
                data,
                positions=box_positions,
                widths=width * 0.8,
                patch_artist=True,
                showfliers=False,
                showmeans=True,
                manage_ticks=False,
            )
            for patch, model in zip(boxplot["boxes"], box_models):
                patch.set_facecolor(model_colors[model])
                patch.set_alpha(0.75)
        axis.set_xticks(positions, labels, rotation=45, ha="right")
        axis.set_title(title)
        axis.set_ylabel(ylabel)
        axis.grid(axis="y", alpha=0.25)
        if metric == "exit_rate":
            axis.set_ylim(0, 1)

    success_axis = axes.flat[4]
    for model_index, model in enumerate(models):
        offset = (model_index - (len(models) - 1) / 2) * width
        rows = [method_lookup.get((model, *method)) for method in methods]
        success_axis.bar(
            [position + offset for position in positions],
            [
                row["success_rate"] * 100
                if row is not None and row["success_rate"] is not None
                else 0
                for row in rows
            ],
            width=width,
            color=model_colors[model],
            label=model,
        )
    success_axis.set_xticks(positions, labels, rotation=45, ha="right")
    success_axis.set_title("Successful runs by configuration")
    success_axis.set_ylabel("Success rate (%)")
    success_axis.set_ylim(0, 100)
    success_axis.grid(axis="y", alpha=0.25)
    axes.flat[5].axis("off")
    legend = [
        Patch(facecolor=model_colors[model], label=model) for model in models
    ]
    fig.legend(handles=legend, loc="lower right")
    fig.tight_layout(rect=(0, 0.02, 0.98, 1))
    fig.savefig(output_dir / "configuration_outcomes.png", dpi=160)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(max(14, len(methods) * 1.5), 6))
    for model_index, model in enumerate(models):
        offset = (model_index - (len(models) - 1) / 2) * width
        rows = [limit_lookup.get((model, *method)) for method in methods]
        axes[0].bar(
            [position + offset for position in positions],
            [row["round_limit_hits"] if row is not None else 0 for row in rows],
            width=width,
            color=model_colors[model],
            label=model,
        )
        axes[1].bar(
            [position + offset for position in positions],
            [
                row["round_limit_percentage"] or 0 if row is not None else 0
                for row in rows
            ],
            width=width,
            color=model_colors[model],
            label=model,
        )
    axes[0].set_title("Runs that hit the round limit")
    axes[0].set_ylabel("Number of completed runs")
    axes[1].set_title("Share of completed runs that hit the limit")
    axes[1].set_ylabel("Percentage")
    axes[1].set_ylim(0, 100)
    for axis in axes:
        axis.set_xticks(positions, labels, rotation=45, ha="right")
        axis.grid(axis="y", alpha=0.25)
        axis.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "round_limit_by_configuration.png", dpi=160)
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(max(14, len(methods) * 1.5), 6))
    for model_index, model in enumerate(models):
        offset = (model_index - (len(models) - 1) / 2) * width
        rows = [method_lookup.get((model, *method)) for method in methods]
        axis.bar(
            [position + offset for position in positions],
            [
                row["mean_total_duration_seconds_per_call"] or 0
                if row is not None
                else 0
                for row in rows
            ],
            width=width,
            color=model_colors[model],
            label=model,
        )
    axis.set_xticks(positions, labels, rotation=45, ha="right")
    axis.set_ylabel("Mean API-call duration (seconds)")
    axis.set_title("Call-weighted mean API duration by configuration and model")
    axis.legend()
    axis.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_dir / "api_duration_by_configuration.png", dpi=160)
    plt.close(fig)


def _configuration_key(record: dict[str, Any]) -> tuple[bool, bool, bool]:
    return tuple(bool(record[field]) for field in BOOLEAN_FIELDS)


def _configuration_label(configuration: tuple[bool, bool, bool]) -> str:
    return " | ".join(
        f"{prefix}{int(value)}"
        for prefix, value in zip(("A", "C", "M"), configuration)
    )


def _configuration_groups(
    records: list[dict[str, Any]],
) -> list[tuple[bool, bool, bool]]:
    return sorted({_configuration_key(record) for record in records})


def _plot_configuration_values(
    output_dir: Path,
    records: list[dict[str, Any]],
    metric: str,
    filename: str,
    title: str,
    xlabel: str,
    *,
    percent: bool = False,
    completed_only: bool = True,
) -> None:
    import matplotlib.pyplot as plt

    observed = [
        row
        for row in records
        if row.get(metric) is not None
        and (not completed_only or row["status"] == "completed")
    ]
    models = sorted({row["model"] for row in records})
    configurations = _configuration_groups(records)
    fig, axis = plt.subplots(
        figsize=(max(12, len(configurations) * 1.8), 6)
    )
    model_palette = list(plt.get_cmap("tab10").colors)
    model_colors = {
        model: model_palette[index % len(model_palette)]
        for index, model in enumerate(models)
    }
    bar_width = 0.8 / max(len(models), 1)
    positions = list(range(len(configurations)))
    for model_index, model in enumerate(models):
        model_records = [row for row in observed if row["model"] == model]
        values_by_configuration: list[tuple[float | None, int, int]] = []
        for configuration in configurations:
            samples = [
                row for row in model_records
                if _configuration_key(row) == configuration
            ]
            values = [row[metric] for row in samples]
            if metric == "mean_total_duration":
                weighted = [
                    (row[metric], row["api_call_count"])
                    for row in samples
                    if row["api_call_count"] is not None and row["api_call_count"] > 0
                ]
                denominator = sum(weight for _, weight in weighted)
                value = (
                    sum(sample * weight for sample, weight in weighted) / denominator
                    if denominator
                    else None
                )
                count = denominator
                if value is not None and metric == "mean_total_duration":
                    value /= NANOSECONDS_PER_MINUTE
            elif metric in {"mean_prompt_eval_count", "mean_eval_count"}:
                weighted = [
                    (row[metric], row["api_call_count"])
                    for row in samples
                    if row["api_call_count"] is not None and row["api_call_count"] > 0
                ]
                denominator = sum(weight for _, weight in weighted)
                value = (
                    sum(sample * weight for sample, weight in weighted) / denominator
                    if denominator
                    else None
                )
                count = denominator
            else:
                value = _mean(values)
                count = len(values)
            values_by_configuration.append(
                (
                    value * 100 if value is not None and percent else value,
                    len(samples),
                    count,
                )
            )
        offset = (model_index - (len(models) - 1) / 2) * bar_width
        rows_to_plot = [
            (position, row)
            for position, row in zip(positions, values_by_configuration)
            if row[0] is not None
        ]
        bars = axis.bar(
            [position + offset for position, _ in rows_to_plot],
            [row[0] for _, row in rows_to_plot],
            width=bar_width * 0.85,
            color=model_colors[model],
            label=model,
        )
        for bar, (_, (value, _, _)) in zip(bars, rows_to_plot):
            axis.annotate(
                f"{value:.2f}",
                (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=8,
            )
    if not observed:
        axis.text(0.5, 0.5, "No recorded data", ha="center", va="center")
    axis.set_xticks(
        positions,
        [_configuration_label(config) for config in configurations],
        rotation=35,
        ha="right",
    )
    axis.set_xlabel("Configuration")
    axis.set_ylabel(xlabel)
    axis.margins(y=0.15)
    axis.grid(axis="y", alpha=0.25)
    if models:
        axis.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=8)
    fig.suptitle(title)
    fig.tight_layout(rect=(0, 0.05, 0.78, 0.96))
    fig.savefig(output_dir / filename, dpi=160, bbox_inches="tight")
    plt.close(fig)


def _plot_outcome_distribution(
    output_dir: Path,
    records: list[dict[str, Any]],
    metric: str,
    title: str,
    xlabel: str,
) -> None:
    import matplotlib.pyplot as plt

    completed = [
        row for row in records
        if row["status"] == "completed" and row.get(metric) is not None
    ]
    models = sorted({row["model"] for row in records})
    configurations = _configuration_groups(records)
    fig, axis = plt.subplots(figsize=(max(12, len(configurations) * 1.8), 6))
    model_palette = list(plt.get_cmap("tab10").colors)
    model_colors = {
        model: model_palette[index % len(model_palette)]
        for index, model in enumerate(models)
    }
    box_width = 0.8 / max(len(models), 1)
    positions = list(range(len(configurations)))
    plotted_models: set[str] = set()
    for model_index, model in enumerate(models):
        offset = (model_index - (len(models) - 1) / 2) * box_width
        data: list[list[float]] = []
        box_positions: list[float] = []
        box_models: list[str] = []
        for configuration_index, configuration in enumerate(configurations):
            values = [
                row[metric]
                for row in completed
                if row["model"] == model and _configuration_key(row) == configuration
            ]
            if values:
                data.append(values)
                box_positions.append(configuration_index + offset)
                box_models.append(model)
        if data:
            boxplot = axis.boxplot(
                data,
                positions=box_positions,
                widths=box_width * 0.85,
                vert=True,
                patch_artist=True,
                showmeans=True,
                showfliers=False,
                manage_ticks=False,
            )
            for patch, box_model in zip(boxplot["boxes"], box_models):
                patch.set_facecolor(model_colors[box_model])
                patch.set_alpha(0.75)
            plotted_models.add(model)
    if not completed:
        axis.text(0.5, 0.5, "No completed data", ha="center", va="center")
    axis.set_xticks(
        positions,
        [_configuration_label(config) for config in configurations],
        rotation=35,
        ha="right",
    )
    axis.set_xlabel("Configuration")
    axis.set_ylabel(xlabel)
    axis.set_title(f"{title} and model")
    axis.grid(axis="y", alpha=0.25)
    if plotted_models:
        from matplotlib.patches import Patch

        axis.legend(
            handles=[
                Patch(facecolor=model_colors[model], label=model)
                for model in sorted(plotted_models)
            ],
            loc="center left",
            bbox_to_anchor=(1.01, 0.5),
            fontsize=8,
        )
    if metric == "exit_rate":
        axis.set_ylim(0, 1)
    fig.tight_layout(rect=(0, 0.12, 0.78, 1))
    fig.savefig(
        output_dir / f"{metric}_by_configuration.png",
        dpi=160,
        bbox_inches="tight",
    )
    plt.close(fig)


def _plot_binary_outcome(
    output_dir: Path,
    records: list[dict[str, Any]],
    metric: str,
    title: str,
) -> None:
    _plot_configuration_values(
        output_dir,
        records,
        metric,
        f"{metric}_by_configuration.png",
        title,
        "Completed runs (%)",
        percent=True,
    )


def _api_plot_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Keep attempts with API metrics; game completion is not required for API use."""
    return [
        record
        for record in records
        if record["history_rounds"] == DEFAULT_HISTORY_ROUNDS
        and record["api_call_count"] is not None
    ]


def _api_efficiency_rows(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for record in records:
        if (
            record["history_rounds"] != DEFAULT_HISTORY_ROUNDS
            or record["status"] != "completed"
        ):
            continue

        calls = record["api_call_count"]
        row = {
            "world": record["world"],
            "run_id": record["run_id"],
            "model": record["model"],
            "repetition": record["repetition"],
            **{field: record[field] for field in BOOLEAN_FIELDS},
            "score": record["score"],
            "success": record["success"],
            "exit_rate": record["exit_rate"],
            "api_call_count": calls,
        }
        for source, target, conversion in (
            (
                "mean_total_duration",
                "total_api_duration_minutes",
                1 / NANOSECONDS_PER_MINUTE,
            ),
            ("mean_prompt_eval_count", "total_prompt_tokens", 1),
            ("mean_eval_count", "total_generated_tokens", 1),
        ):
            value = record[source]
            row[target] = (
                value * calls * conversion
                if value is not None and calls is not None
                else None
            )
        rows.append(row)
    return rows


def _write_api_efficiency_analysis(
    output_dir: Path, records: list[dict[str, Any]]
) -> None:
    import matplotlib.pyplot as plt

    rows = _api_efficiency_rows(records)
    _write_csv(output_dir / "api_efficiency_by_run.csv", rows)
    metric_labels = (
        ("api_call_count", "API calls per run"),
        ("total_api_duration_minutes", "Total response time (minutes)"),
        ("total_prompt_tokens", "Input tokens per run"),
        ("total_generated_tokens", "Generated tokens per run"),
    )
    outcomes = (
        ("score", "Score"),
        ("success", "Success"),
        ("exit_rate", "Exit rate"),
    )
    for model in sorted({row["model"] for row in rows}):
        model_rows = [row for row in rows if row["model"] == model]
        fig, axes = plt.subplots(3, 4, figsize=(18, 12), squeeze=False)
        for column, (metric, label) in enumerate(metric_labels):
            axes[0, column].set_title(label)
            for row_index, (outcome, outcome_label) in enumerate(outcomes):
                axis = axes[row_index, column]
                available = [
                    record for record in model_rows
                    if record[metric] is not None and record[outcome] is not None
                ]
                if outcome == "success":
                    groups = [
                        (success, [
                            record[metric]
                            for record in available
                            if record[outcome] is success
                        ])
                        for success in (False, True)
                    ]
                    groups = [(success, values) for success, values in groups if values]
                    if groups:
                        axis.boxplot(
                            [values for _, values in groups],
                            labels=[
                                "Success" if success else "Failure"
                                for success, _ in groups
                            ],
                            showmeans=True,
                            showfliers=False,
                        )
                        axis.set_xlabel("Run outcome")
                        axis.grid(axis="y", alpha=0.25)
                    else:
                        axis.text(0.5, 0.5, "No data", ha="center", va="center")
                    if column == 0:
                        axis.set_ylabel("API usage")
                elif available:
                    axis.scatter(
                        [record[metric] for record in available],
                        [record[outcome] for record in available],
                        alpha=0.35,
                        s=16,
                    )
                    axis.set_xlabel(label)
                    axis.set_ylabel(outcome_label)
                    axis.grid(alpha=0.25)
                else:
                    axis.text(0.5, 0.5, "No data", ha="center", va="center")
                    axis.set_xlabel(label)
                    axis.set_ylabel(outcome_label)
        fig.suptitle(f"Per-run API usage and outcomes: {model}")
        fig.tight_layout()
        model_filename = re.sub(r"[^A-Za-z0-9._-]+", "_", model)
        fig.savefig(
            output_dir / f"api_efficiency_by_model_{model_filename}.png",
            dpi=160,
            bbox_inches="tight",
        )
        plt.close(fig)


def _write_api_plots(output_dir: Path, records: list[dict[str, Any]]) -> None:
    api_records = _api_plot_records(records)
    _plot_configuration_values(
        output_dir,
        api_records,
        "mean_total_duration",
        "api_duration_by_configuration.png",
        "Call-weighted mean API response duration by configuration",
        "Mean response duration (minutes)",
        completed_only=False,
    )
    _plot_configuration_values(
        output_dir,
        api_records,
        "api_call_count",
        "mean_api_call_by_configuration.png",
        "Mean API calls per run by configuration",
        "Mean calls per run",
        completed_only=False,
    )
    _plot_configuration_values(
        output_dir,
        api_records,
        "mean_prompt_eval_count",
        "mean_prompt_eval_count_by_configuration.png",
        "Call-weighted mean prompt tokens by configuration",
        "Mean prompt tokens per API response",
        completed_only=False,
    )
    _plot_configuration_values(
        output_dir,
        api_records,
        "mean_eval_count",
        "mean_eval_count_by_configuration.png",
        "Call-weighted mean generated tokens by configuration",
        "Mean generated tokens per API response",
        completed_only=False,
    )


def _write_configuration_outcome_plots(
    output_dir: Path, records: list[dict[str, Any]]
) -> None:
    _plot_outcome_distribution(
        output_dir, records, "exit_rate", "Exit rate by configuration", "Exit rate"
    )
    _plot_outcome_distribution(
        output_dir, records, "score", "Score by configuration", "Team score"
    )
    _plot_outcome_distribution(
        output_dir,
        records,
        "n_agents_dead",
        "Agents dead by configuration",
        "Agents dead per run",
    )
    _plot_outcome_distribution(
        output_dir,
        records,
        "gems_collected",
        "Gems collected by configuration",
        "Gems collected per run",
    )
    _plot_binary_outcome(
        output_dir,
        records,
        "parse_failure",
        "Parse-failure rate by configuration and model",
    )
    _plot_binary_outcome(
        output_dir,
        records,
        "invalid_action_taken",
        "Invalid-action rate by configuration and model",
    )
    _plot_binary_outcome(
        output_dir,
        records,
        "hit_round_limit",
        "Round-limit rate by configuration and model",
    )


def _conditional_round_limit_rows(
    records: list[dict[str, Any]], outcome_field: str
) -> list[dict[str, Any]]:
    groups: dict[tuple[Any, ...], list[dict[str, Any]]] = {}
    for record in records:
        if (
            record["status"] != "completed"
            or record["hit_round_limit"] is None
            or record[outcome_field] is None
        ):
            continue
        key = (
            record["model"],
            *_configuration_key(record),
            record[outcome_field],
        )
        groups.setdefault(key, []).append(record)
    rows = []
    for key, group in sorted(groups.items(), key=lambda item: tuple(map(str, item[0]))):
        model, *rest = key
        configuration = tuple(rest[:3])
        outcome_value = rest[3]
        hits = sum(record["hit_round_limit"] for record in group)
        rows.append(
            {
                "model": model,
                **dict(zip(BOOLEAN_FIELDS, configuration)),
                "configuration": _configuration_label(configuration),
                "condition": outcome_field,
                "condition_value": outcome_value,
                "runs": len(group),
                "round_limit_hits": hits,
                "round_limit_percentage": 100 * hits / len(group),
            }
        )
    return rows


def _write_conditional_round_limit_plots(
    output_dir: Path, records: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    import matplotlib.pyplot as plt

    all_rows: list[dict[str, Any]] = []
    for field, title in (
        ("exit_rate", "Round-limit hits by final exit rate"),
        ("gems_collected", "Round-limit hits by gems collected"),
    ):
        rows = _conditional_round_limit_rows(records, field)
        all_rows.extend(rows)
        models = sorted({row["model"] for row in rows})
        configurations = sorted(
            {tuple(row[name] for name in BOOLEAN_FIELDS) for row in rows}
        )
        fig, axes = plt.subplots(
            1,
            max(len(models), 1),
            figsize=(max(8, 8 * len(models)), 6),
            squeeze=False,
        )
        for axis, model in zip(axes.flat, models):
            model_rows = [row for row in rows if row["model"] == model]
            for config in configurations:
                selected = [
                    row for row in model_rows
                    if tuple(row[name] for name in BOOLEAN_FIELDS) == config
                ]
                selected.sort(key=lambda row: float(row["condition_value"]))
                if not selected:
                    continue
                label = _configuration_label(config)
                axis.plot(
                    [float(row["condition_value"]) for row in selected],
                    [row["round_limit_percentage"] for row in selected],
                    marker="o",
                    label=label,
                )
                for row in selected:
                    axis.annotate(
                        f"n={row['runs']}",
                        (float(row["condition_value"]), row["round_limit_percentage"]),
                        fontsize=7,
                    )
            axis.set_title(model)
            axis.set_xlabel("Final exit rate" if field == "exit_rate" else "Gems collected")
            axis.set_ylabel("Runs hitting round limit (%)")
            axis.set_ylim(0, 100)
            axis.grid(alpha=0.25)
            axis.legend(fontsize=7)
        fig.suptitle(title)
        fig.tight_layout()
        fig.savefig(
            output_dir / f"round_limit_by_{field}.png",
            dpi=160,
            bbox_inches="tight",
        )
        plt.close(fig)

    _write_csv(
        output_dir / "round_limit_by_outcome.csv",
        all_rows,
        [
            "model",
            *BOOLEAN_FIELDS,
            "configuration",
            "condition",
            "condition_value",
            "runs",
            "round_limit_hits",
            "round_limit_percentage",
        ],
    )
    return all_rows


def _write_gems_vs_deaths(
    output_dir: Path, records: list[dict[str, Any]]
) -> None:
    import matplotlib.pyplot as plt

    grouped: dict[tuple[Any, ...], list[dict[str, Any]]] = {}
    for record in records:
        if (
            record["status"] != "completed"
            or record["gems_collected"] is None
            or record["n_agents_dead"] is None
        ):
            continue
        key = (
            record["model"],
            *_configuration_key(record),
            record["gems_collected"],
        )
        grouped.setdefault(key, []).append(record)
    rows = []
    for key, samples in sorted(grouped.items(), key=lambda item: tuple(map(str, item[0]))):
        model, *rest = key
        configuration = tuple(rest[:3])
        gems = rest[3]
        dead_counts = [sample["n_agents_dead"] for sample in samples]
        rows.append(
            {
                "model": model,
                **dict(zip(BOOLEAN_FIELDS, configuration)),
                "configuration": _configuration_label(configuration),
                "gems_collected": gems,
                "runs": len(samples),
                "mean_agents_dead": _mean(dead_counts),
                "runs_with_death": sum(value > 0 for value in dead_counts),
                "death_run_percentage": 100
                * sum(value > 0 for value in dead_counts)
                / len(samples),
            }
        )
    _write_csv(
        output_dir / "gems_collected_vs_deaths.csv",
        rows,
        [
            "model",
            *BOOLEAN_FIELDS,
            "configuration",
            "gems_collected",
            "runs",
            "mean_agents_dead",
            "runs_with_death",
            "death_run_percentage",
        ],
    )

    models = sorted({row["model"] for row in rows})
    configs = sorted(
        {tuple(row[field] for field in BOOLEAN_FIELDS) for row in rows}
    )
    fig, axes = plt.subplots(
        1, max(len(models), 1), figsize=(max(8, 8 * len(models)), 6), squeeze=False
    )
    for axis, model in zip(axes.flat, models):
        for config in configs:
            selected = [
                row for row in rows
                if row["model"] == model
                and tuple(row[field] for field in BOOLEAN_FIELDS) == config
            ]
            selected.sort(key=lambda row: float(row["gems_collected"]))
            if selected:
                axis.plot(
                    [row["gems_collected"] for row in selected],
                    [row["mean_agents_dead"] for row in selected],
                    marker="o",
                    label=_configuration_label(config),
                )
        axis.set_title(model)
        axis.set_xlabel("Gems collected")
        axis.set_ylabel("Mean agents dead per run")
        axis.grid(alpha=0.25)
        axis.legend(fontsize=7)
    fig.suptitle("Agent deaths by gems collected, configuration, and model")
    fig.tight_layout()
    fig.savefig(output_dir / "gems_collected_vs_deaths.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def _write_history_round_analysis(
    output_dir: Path, records: list[dict[str, Any]]
) -> None:
    import matplotlib.pyplot as plt

    special = [
        row for row in records
        if row["history_rounds"] is not None
        and row["history_rounds"] != DEFAULT_HISTORY_ROUNDS
    ]
    if not special:
        return
    metrics = ("score", "exit_rate", "n_agents_dead", "gems_collected")
    groups: dict[tuple[Any, ...], list[dict[str, Any]]] = {}
    for record in special:
        if record["status"] != "completed":
            continue
        key = (
            record["model"],
            record["history_rounds"],
            *_configuration_key(record),
        )
        groups.setdefault(key, []).append(record)
    rows = []
    for key, samples in sorted(groups.items(), key=lambda item: tuple(map(str, item[0]))):
        model, history_rounds, *config = key
        row: dict[str, Any] = {
            "model": model,
            "history_rounds": history_rounds,
            **dict(zip(BOOLEAN_FIELDS, config)),
            "configuration": _configuration_label(tuple(config)),
            "runs": len(samples),
        }
        for metric in metrics:
            values = [
                sample[metric] for sample in samples if sample[metric] is not None
            ]
            row[f"{metric}_mean"] = _mean(values)
        rows.append(row)
    _write_csv(output_dir / "history_rounds_comparison.csv", rows)
    _write_csv(output_dir / "history_rounds_runs.csv", special)

    models = sorted({row["model"] for row in rows})
    configurations = sorted(
        {tuple(row[field] for field in BOOLEAN_FIELDS) for row in rows}
    )
    fig, axes = plt.subplots(
        len(models),
        len(metrics),
        figsize=(5 * len(metrics), max(4, 3.5 * len(models))),
        squeeze=False,
    )
    for row_index, model in enumerate(models):
        for column_index, metric in enumerate(metrics):
            axis = axes[row_index][column_index]
            for config in configurations:
                selected = [
                    row for row in rows
                    if row["model"] == model
                    and tuple(row[field] for field in BOOLEAN_FIELDS) == config
                    and row[f"{metric}_mean"] is not None
                ]
                selected.sort(key=lambda row: row["history_rounds"])
                if selected:
                    axis.plot(
                        [row["history_rounds"] for row in selected],
                        [row[f"{metric}_mean"] for row in selected],
                        marker="o",
                        label=_configuration_label(config),
                    )
            axis.set_title(f"{metric} — {model}")
            axis.set_xlabel("history_rounds")
            axis.set_ylabel(f"Mean {metric}")
            axis.grid(alpha=0.25)
            if metric == "exit_rate":
                axis.set_ylim(0, 1)
            if row_index == 0 and column_index == 0:
                axis.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(
        output_dir / "history_rounds_comparison.png",
        dpi=160,
        bbox_inches="tight",
    )
    plt.close(fig)


def _write_dataset_report(
    path: Path,
    dataset: str,
    all_records: list[dict[str, Any]],
    regular_records: list[dict[str, Any]],
    special_records: list[dict[str, Any]],
) -> None:
    total = len(all_records)
    regular_runs = len(regular_records)
    models = sorted({row["model"] for row in regular_records})
    history_values = sorted(
        {
            row["history_rounds"]
            for row in special_records
            if row["history_rounds"] is not None
        }
    )
    lines = [
        f"# Results analysis: {dataset}",
        "",
        f"- Total input attempts: {total}",
        f"- Standard comparisons (`history_rounds={DEFAULT_HISTORY_ROUNDS}`): {regular_runs}",
        f"- Separate history-round attempts: {len(special_records)}",
        f"- Models analyzed separately: {', '.join(models) if models else 'none'}",
        f"- Non-default history_rounds values: {', '.join(map(str, history_values)) if history_values else 'none'}",
        "",
        "Standard outcome and API plots use only runs with history_rounds=5. "
        "Runs with other history_rounds values are excluded from those plots and "
        "summarized separately. Configuration labels use A/C/M binary codes, and "
        "comparison charts show models together with distinct colors without pooling "
        "their results. Outcome distributions remain boxplots.",
        "",
        "API plots use run-level API summaries from `api_metrics.csv`. API duration "
        "is the call-weighted mean `total_duration`, converted from nanoseconds to "
        "minutes per response. Mean API calls are averaged per run; token counts "
        "are weighted by API call count. `prompt_eval_duration` and `eval_duration` "
        "are not populated in the existing API logs and therefore cannot be plotted.",
        "",
        "API calls are not estimated as rounds multiplied by agents: agents that "
        "have reached an exit no longer make API requests.",
        "",
        "## Generated outputs",
        "",
        "- `api_duration_by_configuration.png`",
        "- `mean_api_call_by_configuration.png`",
        "- `mean_prompt_eval_count_by_configuration.png`",
        "- `mean_eval_count_by_configuration.png`",
        "- `exit_rate_by_configuration.png`, `score_by_configuration.png`, "
        "`n_agents_dead_by_configuration.png`, and `gems_collected_by_configuration.png`.",
        "- `parse_failure_by_configuration.png`, `invalid_action_taken_by_configuration.png`, "
        "and `hit_round_limit_by_configuration.png`.",
        "- `round_limit_by_outcome.csv`, `round_limit_by_exit_rate.png`, and `round_limit_by_gems_collected.png`.",
        "- `gems_collected_vs_deaths.csv` and `gems_collected_vs_deaths.png`.",
        "- For non-default history runs: `history_rounds_comparison.csv`, `history_rounds_runs.csv`, and `history_rounds_comparison.png`.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def _analyze_dataset(
    dataset_root: Path,
    output_dir: Path,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    records, sources = _load_records(dataset_root)
    regular_records = [
        row for row in records
        if row["history_rounds"] == DEFAULT_HISTORY_ROUNDS
    ]
    special_records = [
        row for row in records
        if row["history_rounds"] is not None
        and row["history_rounds"] != DEFAULT_HISTORY_ROUNDS
    ]
    output_dir.mkdir(parents=True, exist_ok=True)

    method_summaries = _summarize(regular_records)
    model_summaries = _summarize(regular_records, ("model",))
    world_model_summaries = _summarize(
        regular_records, ("world", "model")
    )
    parse_failures = _parse_failure_summary(regular_records)
    round_limits = _round_limit_summary(method_summaries)
    failures = _failure_summary(regular_records)

    _write_csv(output_dir / "run_level_results.csv", regular_records)
    _write_csv(output_dir / "method_summary.csv", method_summaries)
    _write_csv(output_dir / "model_summary.csv", model_summaries)
    _write_csv(output_dir / "world_model_summary.csv", world_model_summaries)
    _write_csv(output_dir / "parse_failure_by_model.csv", parse_failures)
    _write_csv(output_dir / "round_limit_by_configuration.csv", round_limits)
    _write_csv(
        output_dir / "failure_summary.csv",
        failures,
        [
            "world",
            "model",
            *BOOLEAN_FIELDS,
            "failure_type",
            "method",
            "failed_runs",
            "total_runs",
            "failure_rate",
        ],
    )
    _write_csv(
        output_dir / "source_summary.csv",
        sources,
        [
            "world",
            "model",
            "source_file",
            "records",
            "completed_runs",
            "failed_runs",
            "api_metrics_found",
        ],
    )

    _write_api_plots(output_dir, regular_records)
    _write_api_efficiency_analysis(output_dir, regular_records)
    _write_configuration_outcome_plots(output_dir, regular_records)
    _write_conditional_round_limit_plots(output_dir, regular_records)
    _write_gems_vs_deaths(output_dir, regular_records)
    _write_history_round_analysis(output_dir, records)
    _write_dataset_report(
        output_dir / "report.md",
        dataset_root.name,
        records,
        regular_records,
        special_records,
    )
    return regular_records, sources


def _comparison_value(record: dict[str, Any], metric: str) -> float | None:
    if metric == "max_score_attainment":
        score = record.get("score")
        maximum = record.get("max_score")
        return float(score == maximum) if score is not None and maximum is not None else None
    value = record.get(metric)
    return float(value) if value is not None else None


def _comparison_rows(
    datasets: dict[str, list[dict[str, Any]]],
    dataset_names: tuple[str, ...],
    metrics: tuple[str, ...],
) -> list[dict[str, Any]]:
    models_per_dataset = [
        {record["model"] for record in datasets.get(name, [])}
        for name in dataset_names
    ]
    shared_models = set.intersection(*models_per_dataset) if models_per_dataset else set()
    grouped: dict[tuple[Any, ...], list[float]] = {}
    for dataset_name in dataset_names:
        for record in datasets.get(dataset_name, []):
            if record["model"] not in shared_models or record["status"] != "completed":
                continue
            for metric in metrics:
                value = _comparison_value(record, metric)
                if value is None:
                    continue
                key = (
                    metric,
                    dataset_name,
                    record["model"],
                    *_configuration_key(record),
                )
                grouped.setdefault(key, []).append(value)

    rows = []
    for key, values in sorted(grouped.items(), key=lambda item: tuple(map(str, item[0]))):
        metric, dataset_name, model, *configuration = key
        rows.append(
            {
                "metric": metric,
                "world_type": dataset_name,
                "model": model,
                **dict(zip(BOOLEAN_FIELDS, configuration)),
                "configuration": _configuration_label(tuple(configuration)),
                "n_runs": len(values),
                "mean": _mean(values),
                "std": _stddev(values),
                "median": statistics.median(values),
                "min": min(values),
                "max": max(values),
                "percentage": (
                    100 * _mean(values)
                    if metric in {"hit_round_limit", "max_score_attainment"}
                    else None
                ),
            }
        )
    return rows


def _write_world_comparison(
    output_dir: Path,
    comparison_name: str,
    datasets: dict[str, list[dict[str, Any]]],
    dataset_names: tuple[str, ...],
    metrics: tuple[str, ...],
) -> None:
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    output_dir.mkdir(parents=True, exist_ok=True)
    rows = _comparison_rows(datasets, dataset_names, metrics)
    _write_csv(output_dir / "comparison_summary.csv", rows)
    models = sorted(
        set.intersection(
            *[
                {record["model"] for record in datasets.get(name, [])}
                for name in dataset_names
            ]
        )
    )
    configurations = sorted(
        {
            _configuration_key(record)
            for name in dataset_names
            for record in datasets.get(name, [])
        }
    )
    dataset_colors = list(plt.get_cmap("Set1").colors)
    colors = {
        name: dataset_colors[index % len(dataset_colors)]
        for index, name in enumerate(dataset_names)
    }

    for metric in metrics:
        binary = metric in {"hit_round_limit", "max_score_attainment"}
        fig, axes = plt.subplots(
            1,
            max(len(models), 1),
            figsize=(max(12, len(models) * 8), 7),
            squeeze=False,
        )
        for axis, model in zip(axes.flat, models):
            metric_rows = [
                row for row in rows
                if row["metric"] == metric and row["model"] == model
            ]
            offsets = {
                name: (index - (len(dataset_names) - 1) / 2)
                * (0.8 / len(dataset_names))
                for index, name in enumerate(dataset_names)
            }
            if binary:
                for dataset_name in dataset_names:
                    values_by_config = {
                        tuple(row[field] for field in BOOLEAN_FIELDS): row
                        for row in metric_rows
                        if row["world_type"] == dataset_name
                    }
                    values = []
                    positions = []
                    annotations = []
                    for index, configuration in enumerate(configurations):
                        row = values_by_config.get(configuration)
                        if row is None:
                            continue
                        value = row["percentage"] or 0
                        values.append(value)
                        positions.append(index + offsets[dataset_name])
                        annotations.append((index + offsets[dataset_name], value, row["n_runs"]))
                    axis.bar(
                        positions,
                        values,
                        width=0.8 / len(dataset_names),
                        color=colors[dataset_name],
                        label=dataset_name,
                    )
                    for x, value, n_runs in annotations:
                        axis.annotate(
                            f"{value:.1f}% (n={n_runs})",
                            (x, value),
                            xytext=(0, 3),
                            textcoords="offset points",
                            ha="center",
                            va="bottom",
                            fontsize=7,
                        )
                axis.set_ylim(0, 100)
                axis.set_ylabel("Runs (%)")
            else:
                for dataset_name in dataset_names:
                    data = []
                    positions = []
                    for index, configuration in enumerate(configurations):
                        samples = [
                            _comparison_value(record, metric)
                            for record in datasets.get(dataset_name, [])
                            if record["model"] == model
                            and record["status"] == "completed"
                            and _configuration_key(record) == configuration
                        ]
                        values = [value for value in samples if value is not None]
                        if values:
                            data.append(values)
                            positions.append(index + offsets[dataset_name])
                    if data:
                        boxes = axis.boxplot(
                            data,
                            positions=positions,
                            vert=True,
                            widths=0.8 / len(dataset_names),
                            showmeans=True,
                            showfliers=False,
                            patch_artist=True,
                        )
                        for box in boxes["boxes"]:
                            box.set_facecolor(colors[dataset_name])
                            box.set_alpha(0.75)
                axis.set_ylabel(metric.replace("_", " "))
            axis.set_xticks(
                range(len(configurations)),
                [_configuration_label(config) for config in configurations],
                rotation=35,
                ha="right",
            )
            axis.set_xlabel("Configuration")
            axis.set_title(model)
            axis.grid(axis="y", alpha=0.25)
            axis.legend(
                handles=[
                    Patch(facecolor=colors[name], label=name)
                    for name in dataset_names
                ],
                fontsize=8,
            )
        fig.suptitle(f"{comparison_name}: {metric.replace('_', ' ')}")
        fig.tight_layout()
        fig.savefig(
            output_dir / f"{metric}_comparison.png",
            dpi=160,
            bbox_inches="tight",
        )
        plt.close(fig)

    with (output_dir / "model_coverage.txt").open("w", encoding="utf-8") as file:
        file.write("Models are shown separately; only models present in every compared dataset are included.\n")
        file.write(f"Compared models: {', '.join(models) if models else 'none'}\n")
        for name in dataset_names:
            file.write(
                f"{name}: {', '.join(sorted({row['model'] for row in datasets.get(name, [])}))}\n"
            )


def _has_run_results(path: Path) -> bool:
    return any(path.rglob("run_results.csv"))


def _analyze_all_datasets(
    results_root: Path,
    output_root: Path | None = None,
) -> list[Path]:
    dataset_dirs = sorted(
        path
        for path in results_root.iterdir()
        if path.is_dir() and _has_run_results(path)
    )
    if not dataset_dirs:
        raise FileNotFoundError(f"No result datasets found under {results_root}.")

    standard_by_dataset: dict[str, list[dict[str, Any]]] = {}
    output_dirs = []
    for dataset_dir in dataset_dirs:
        if output_root is None:
            destination = dataset_dir / "analysis"
        else:
            destination = output_root / dataset_dir.name
        regular_records, _ = _analyze_dataset(dataset_dir, destination)
        standard_by_dataset[dataset_dir.name] = regular_records
        output_dirs.append(destination)

    comparison_root = (
        results_root / "analysis" / "comparisons"
        if output_root is None
        else output_root / "comparisons"
    )
    for comparison_name, dataset_names, metrics in COMPARISONS:
        missing = [name for name in dataset_names if name not in standard_by_dataset]
        if missing:
            raise FileNotFoundError(
                "Missing datasets required for "
                f"{comparison_name}: {', '.join(missing)}."
            )
        _write_world_comparison(
            comparison_root / comparison_name,
            comparison_name,
            standard_by_dataset,
            dataset_names,
            metrics,
        )
    output_dirs.append(comparison_root)
    return output_dirs


def analyze_results(
    input_dir: str | Path = DEFAULT_INPUT,
    output_dir: str | Path | None = None,
) -> Path:
    """Analyze one dataset using its default-history runs for standard plots."""
    input_root = Path(input_dir).expanduser().resolve()
    if not input_root.is_dir():
        raise FileNotFoundError(f"Result directory does not exist: {input_root}")
    destination = (
        Path(output_dir).expanduser().resolve()
        if output_dir is not None
        else input_root / "analysis"
    )
    _analyze_dataset(input_root, destination)
    return destination


def _is_dataset_root(path: Path) -> bool:
    return any(
        child.is_dir()
        and (re.fullmatch(r"world\d+", child.name) or child.name == "level6")
        and _has_run_results(child)
        for child in path.iterdir()
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Analyze all experiment datasets and the requested world comparisons, "
            "or a single dataset when --input points to one."
        )
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help=f"dataset directory or results root (default: {DEFAULT_INPUT})",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help=(
            "output directory; for a results root, dataset reports go in "
            "<output>/<dataset>/ and comparisons in <output>/comparisons/"
        ),
    )
    args = parser.parse_args()
    input_root = args.input.expanduser().resolve()
    if _is_dataset_root(input_root):
        output_dir = analyze_results(input_root, args.output)
        print(f"Analysis written to {output_dir}")
    else:
        output_root = args.output.expanduser().resolve() if args.output else None
        output_dirs = _analyze_all_datasets(input_root, output_root)
        for output_dir in output_dirs:
            print(f"Analysis written to {output_dir}")


if __name__ == "__main__":
    main()