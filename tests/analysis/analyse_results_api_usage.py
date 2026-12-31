"""API usage per episode: calls, time and tokens (thesis section "API usage").

- by_model.csv: means per model and map family (each map and configuration counts equally).
- communication.csv: usage without and with communication, with 95% CIs from a bootstrap over the maps.
- totals.csv: total calls, hours and tokens of the main batches.

Only the main batches are used. Maps that a model did not play in all eight configurations are left out of the
first two tables, and runs hit by the old parse-failure loop bug have no API metrics. Times are the
total_duration returned by Ollama, so they include the load of the cloud servers.

Usage:
    .env/bin/python tests/analysis/analyse_results_api_usage.py [--results tests/results] [--output tests/analysis/output]

Output in <output>/api_usage_summary/.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from analyse_results import CONFIGS, DEFAULT_OUTPUT, DEFAULT_RESULTS, FACTORS, clean_runs, load_runs

MEASURES = ["api_calls", "mean_call_duration_s", "total_duration_min", "mean_prompt_eval_count", "mean_eval_count",
            "tokens_in", "tokens_out", "tokens"]
N_BOOT = 20000


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    out = args.output / "api_usage_summary"
    out.mkdir(parents=True, exist_ok=True)

    runs = clean_runs(load_runs(args.results))
    runs = runs[runs.completed & ~runs.history_verification & ~runs.memory_batch].copy()
    runs["tokens_in"] = runs.api_calls * runs.mean_prompt_eval_count
    runs["tokens_out"] = runs.api_calls * runs.mean_eval_count
    runs["tokens"] = runs.tokens_in + runs.tokens_out

    totals = runs.groupby("model").agg(episodes=("api_calls", "size"), with_api_metrics=("api_calls", "count"),
                                       calls=("api_calls", "sum"), hours=("total_duration_min", "sum"),
                                       tokens_in=("tokens_in", "sum"), tokens_out=("tokens_out", "sum"))
    totals["hours"] /= 60
    totals.to_csv(out / "totals.csv")

    complete = runs.groupby(["family", "model", "world"])["config"].transform("nunique") == len(CONFIGS)
    runs = runs[complete & (runs.family != "4A3L4G_interdependent")]
    keys = ["family", "model", "world", *FACTORS]
    cells = runs.groupby(keys)[MEASURES].mean().reset_index()
    cells.groupby(["family", "model"])[MEASURES].mean().to_csv(out / "by_model.csv")

    rng = np.random.default_rng(0)
    rows = []
    for (family, model), part in cells.groupby(["family", "model"]):
        for measure in MEASURES:
            table = part.pivot_table(index="world", columns="communication", values=measure).dropna().to_numpy()
            diff = table[:, 1] - table[:, 0]
            low, high = np.percentile(diff[rng.integers(0, len(diff), (N_BOOT, len(diff)))].mean(axis=1), [2.5, 97.5])
            without, with_ = table.mean(axis=0)
            rows.append({"family": family, "model": model, "measure": measure, "without": without, "with": with_,
                         "difference": with_ - without, "ci_low": low, "ci_high": high})
    pd.DataFrame(rows).to_csv(out / "communication.csv", index=False)


if __name__ == "__main__":
    main()
