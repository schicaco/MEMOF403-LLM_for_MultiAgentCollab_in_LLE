"""Effect of each prompt option (available actions, chain-of-thought, communication) on how episodes end.

For each option, the runs with and without it are compared, the two other options being pooled. Rates are first
averaged per map (each configuration counts equally), then over the maps. The 95% CIs come from a bootstrap
over the maps. Maps that a model did not play in all eight configurations are left out for that model, and the
four-agent family (one map) is not used.

The rows with family "all" average the families of one model with equal weights; maps are then resampled inside
each family. Models are never pooled.

Usage:
    .env/bin/python tests/analysis/analyse_results_prompt_options.py [--results tests/results]
        [--output tests/analysis/output]

Output in <output>/prompt_options/: prompt_options.csv, and cot_by_available_actions.csv, which gives the effect of
chain-of-thought without and with the available actions, and the difference between these two effects.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from analyse_results import CONFIGS, DEFAULT_OUTPUT, DEFAULT_RESULTS, FACTORS, clean_runs, load_runs

MEASURES = ["invalid_action_taken", "hit_round_limit", "any_death", "success", "n_rounds", "mean_eval_count"]
N_BOOT = 20000


def per_map(runs: pd.DataFrame, option: str, measure: str) -> np.ndarray:
    """One row per map: mean without and with the option."""
    cells = runs.groupby(["world", *FACTORS])[measure].mean().reset_index()
    return cells.pivot_table(index="world", columns=option, values=measure).dropna().to_numpy()


def compare(families: list[np.ndarray], rng: np.random.Generator) -> dict[str, float]:
    without, with_ = np.mean([f.mean(axis=0) for f in families], axis=0)
    boot = np.mean([(f[:, 1] - f[:, 0])[rng.integers(0, len(f), (N_BOOT, len(f)))].mean(axis=1)
                    for f in families], axis=0)
    low, high = np.percentile(boot, [2.5, 97.5])
    return {"without": without, "with": with_, "difference": with_ - without, "ci_low": low, "ci_high": high,
            "maps": sum(len(f) for f in families)}


def cot_by_available_actions(families: list[pd.DataFrame], measure: str, rng: np.random.Generator) -> dict[str, float]:
    """Effect of chain-of-thought without and with the available actions (communication pooled)."""
    tables = []
    for runs in families:
        cells = runs.groupby(["world", *FACTORS])[measure].mean().reset_index()
        tables.append(cells.pivot_table(index="world", columns=["show_available_actions", "chain_of_thoughts"],
                                        values=measure).to_numpy())  # neither, CoT, actions, both
    row = dict(zip(["neither", "cot", "actions", "actions_cot"], np.mean([t.mean(axis=0) for t in tables], axis=0)))
    contrasts = {"cot_without_actions": [-1, 1, 0, 0], "cot_with_actions": [0, 0, -1, 1],
                 "interaction": [1, -1, -1, 1]}
    samples = [t[rng.integers(0, len(t), (N_BOOT, len(t)))].mean(axis=1) for t in tables]
    for name, weights in contrasts.items():
        row[name] = np.mean([t.mean(axis=0) @ weights for t in tables])
        row[f"{name}_low"], row[f"{name}_high"] = np.percentile(
            np.mean([s @ weights for s in samples], axis=0), [2.5, 97.5])
    return row


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    runs = clean_runs(load_runs(args.results))
    runs = runs[runs.completed & ~runs.history_verification & ~runs.memory_batch
                & (runs.family != "4A3L4G_interdependent")]
    complete = runs.groupby(["family", "model", "world"])["config"].transform("nunique") == len(CONFIGS)
    runs = runs[complete].copy()
    runs[MEASURES] = runs[MEASURES].astype(float)

    rng = np.random.default_rng(0)
    rows = []
    for model, model_runs in runs.groupby("model"):
        for option in FACTORS:
            for measure in MEASURES:
                tables = {f: per_map(r, option, measure) for f, r in model_runs.groupby("family")}
                for family, families in [*((f, [t]) for f, t in tables.items()), ("all", list(tables.values()))]:
                    rows.append({"model": model, "option": option, "measure": measure, "family": family,
                                 **compare(families, rng)})
    cot_rows = []
    for model, model_runs in runs.groupby("model"):
        parts = {f: r for f, r in model_runs.groupby("family")}
        for measure in MEASURES:
            for family, families in [*((f, [r]) for f, r in parts.items()), ("all", list(parts.values()))]:
                cot_rows.append({"model": model, "measure": measure, "family": family,
                                 **cot_by_available_actions(families, measure, rng)})
    out = args.output / "prompt_options"
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out / "prompt_options.csv", index=False)
    pd.DataFrame(cot_rows).to_csv(out / "cot_by_available_actions.csv", index=False)


if __name__ == "__main__":
    main()
