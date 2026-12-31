#!/usr/bin/env python3
"""Level 6, how the episodes end, results by map and causes of death, for the thesis Results chapter.

Usage (from the repository root, after analyse_results_deaths.py, whose deaths_detail.csv is read):
    .env/bin/python tests/analysis/analyse_results_failures.py

Main batches only (configurations/), server errors excluded, models never pooled. The score is recomputed from
gems, exits and deaths (the recorded one can be one point too low). Episodes with a parse failure are not counted
as round limit (old loop bug). Each episode has one ending, in this order: success, dead agent, invalid answer,
invalid action, round limit, other.
Outputs in ``output/failures/``: ``endings.csv``, ``level6.csv``, ``success_by_map.csv``,
``exits_at_round_limit.csv`` and ``death_causes.csv``.
"""
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent / "output"
RESULTS = Path(__file__).resolve().parents[1] / "results"


def load() -> pd.DataFrame:
    frames = []
    for path in sorted(RESULTS.glob("*/*/*/configurations/run_results.csv")):
        frames.append(pd.read_csv(path).assign(family=path.parts[-5], world=path.parts[-4], model=path.parts[-3]))
    df = pd.concat(frames)
    df = df[df.status != "failed"].copy()
    flag = {c: df[c].astype(str).str.lower().isin(["true", "1", "1.0"])
            for c in ("success", "parse_failure", "invalid_action_taken", "hit_round_limit")}
    df["success"] = flag["success"].astype(float)
    df["ending"] = np.select(
        [flag["success"], df.n_agents_dead > 0, flag["parse_failure"], flag["invalid_action_taken"],
         flag["hit_round_limit"]],
        ["success", "dead agent", "invalid answer", "invalid action", "round limit"], "other")
    everyone = df.n_agents_exited == df.n_agents
    df["true_score"] = df.gems_collected + df.n_agents_exited + everyone - df.n_agents_dead
    return df


def main() -> None:
    df = load()
    out = OUT / "failures"
    out.mkdir(parents=True, exist_ok=True)
    keys = ["family", "model"]
    endings = df.groupby([*keys, "ending"]).size().unstack(fill_value=0)
    endings["episodes"] = endings.sum(axis=1)
    l6 = df[df.family == "4A3L4G_interdependent"]
    by = ["model", "communication"]
    level6 = l6.groupby(by).agg(episodes=("success", "size"), successes=("success", "sum"),
                                score=("true_score", "mean"), best=("true_score", "max"),
                                gems=("gems_collected", "mean"), exited=("n_agents_exited", "mean"))
    level6 = level6.join(l6.groupby([*by, "ending"]).size().unstack(fill_value=0).drop(columns="success"))
    by_map = df.pivot_table(index=["family", "world"], columns="model", values="success")
    limit = df[df.ending == "round limit"].groupby([*keys, "n_agents_exited"]).size().unstack(fill_value=0)
    deaths = pd.read_csv(OUT / "deaths" / "deaths_detail.csv")
    deaths = deaths[deaths.batch_kind == "configurations"].groupby(["model", "cause"]).size().unstack(fill_value=0)
    for name, table in [("endings", endings), ("level6", level6.round(3)), ("success_by_map", by_map.round(3)),
                        ("exits_at_round_limit", limit), ("death_causes", deaths)]:
        table.to_csv(out / f"{name}.csv")
        print(f"\n{name}\n{table.round(2).to_string()}")


if __name__ == "__main__":
    main()
