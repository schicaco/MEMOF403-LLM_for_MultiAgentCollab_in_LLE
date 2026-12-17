"""Summarize experiment results and generate method-comparison plots.

Run ``python3 analysis.py`` to analyze the default cooperative result set, or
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
DEFAULT_INPUT = ROOT / "results" / "test_runs" / "2A1L_cooperative"
# DEFAULT_INPUT = ROOT / "results" / "test_runs" / "2A1L1G_cooperative"
# DEFAULT_INPUT = ROOT / "results" / "test_runs" / "2A2L1G_interdependent"
# DEFAULT_INPUT = ROOT / "results" / "test_runs" / "4A3L4G_interdependent"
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
                    row["repetition"], "repetition", result_path, row_number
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
            for field in ("failure_type", "failure_message", "metrics_status"):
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
        f"{name}={'on' if record[field] else 'off'}"
        for name, field in (
            ("Actions", "show_available_actions"),
            ("CoT", "chain_of_thoughts"),
            ("Communication", "communication"),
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

        for metric in ("success", "hit_round_limit", "invalid_action_taken"):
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
            "- `method_performance.png`, `world_variation.png`, and `failure_types.png`.",
            "",
            "Configuration plots separate models and label the Actions/CoT/Communication "
            "settings. API response durations are call-weighted and converted from "
            "nanoseconds to seconds. Summary CSVs retain sample sizes; partial batches "
            "are included.",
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


def analyze_results(
    input_dir: str | Path = DEFAULT_INPUT,
    output_dir: str | Path | None = None,
) -> Path:
    """Analyze run CSVs below ``input_dir`` and return the output directory."""
    input_root = Path(input_dir).expanduser().resolve()
    if not input_root.is_dir():
        raise FileNotFoundError(f"Result directory does not exist: {input_root}")
    destination = (
        Path(output_dir).expanduser().resolve()
        if output_dir is not None
        else input_root / "analysis"
    )
    destination.mkdir(parents=True, exist_ok=True)

    records, sources = _load_records(input_root)
    summaries = _summarize(records)
    world_method_summaries = _summarize(
        records, ("world", "model", *BOOLEAN_FIELDS)
    )
    model_summaries = _summarize(records, ("model",))
    world_model_summaries = _summarize(records, ("world", "model"))
    failures = _failure_summary(records)
    parse_failures = _parse_failure_summary(records)
    round_limits = _round_limit_summary(summaries)
    _write_csv(destination / "run_level_results.csv", records)
    _write_csv(destination / "method_summary.csv", summaries)
    _write_csv(destination / "world_method_summary.csv", world_method_summaries)
    _write_csv(destination / "model_summary.csv", model_summaries)
    _write_csv(destination / "world_model_summary.csv", world_model_summaries)
    _write_csv(destination / "parse_failure_by_model.csv", parse_failures)
    _write_csv(destination / "round_limit_by_configuration.csv", round_limits)
    _write_csv(
        destination / "failure_summary.csv",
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
        destination / "source_summary.csv",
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
    _write_report(
        destination / "report.md",
        input_root,
        records,
        summaries,
        model_summaries,
        sources,
    )
    _write_plots(
        destination,
        summaries,
        model_summaries,
        world_model_summaries,
        failures,
    )
    _write_requested_plots(
        destination,
        records,
        summaries,
        parse_failures,
        round_limits,
    )
    return destination


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Summarize experiment results and generate comparison plots."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help=f"directory containing run_results.csv files (default: {DEFAULT_INPUT})",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="output directory (default: <input>/analysis)",
    )
    args = parser.parse_args()
    output_dir = analyze_results(args.input, args.output)
    print(f"Analysis written to {output_dir}")
    print(f"Report: {output_dir / 'report.md'}")
    print(f"Method statistics: {output_dir / 'method_summary.csv'}")


if __name__ == "__main__":
    main()