#!/usr/bin/env python3
"""Level 6: gpt-oss 120b against the MARL baselines of Molinghen et al. (2023), for the thesis Results chapter.

Usage (from the repository root):
    .env/bin/python tests/analysis/analyse_results_level6.py

LLM side: the memory-<id>-eval batches of level6 (A1 | C0 | M1, 2 past rounds, 78 rounds, 20 episodes each). The score
is recomputed from gems, exits and deaths. One map, so the 95 % intervals resample the episodes.
MARL side: end of the training curves, read from the vector figure thesis/images/LLE_VDN_baseline.svg (mean and 95 %
band over 20 seeds, after 1 million steps), scaled with its grid lines (score 0-2-4, exit rate 0-0.2-0.4).
Output: ``output/level6/comparison.csv``.
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "output" / "level6"
LEVEL6 = ROOT / "tests/results/4A3L4G_interdependent/level6/gpt-oss_120b-cloud"
COLOURS = {"rgb(100%,59.99": "IQL", "rgb(29.99": "VDN", "rgb(79.99": "QMIX"}


def llm_rows() -> list[dict]:
    rng = np.random.default_rng(20261231)
    rows = []
    for memory_id in ("none", "learned-inter"):
        df = pd.concat([pd.read_csv(p) for p in LEVEL6.glob(f"memory-{memory_id}-eval-*/run_results.csv")])
        df = df[df.status != "failed"]
        everyone = df.n_agents_exited == df.n_agents
        values = {"score": df.gems_collected + df.n_agents_exited + everyone - df.n_agents_dead,
                  "exit_rate": df.n_agents_exited / df.n_agents}
        row = dict(team=f"gpt-oss 120b, lessons: {memory_id}", n=len(df), successes=int(everyone.sum()),
                   best=int(values["score"].max()))
        for name, v in values.items():
            v = v.to_numpy(float)
            low, high = np.quantile(v[rng.integers(0, len(v), (20000, len(v)))].mean(axis=1), [.025, .975])
            row |= {name: v.mean(), f"{name}_low": low, f"{name}_high": high}
        rows.append(row)
    return rows


def marl_rows() -> list[dict]:
    svg = (ROOT / "thesis/images/LLE_VDN_baseline.svg").read_text()
    rows = {name: dict(team=name, n=20) for name in ("IQL", "QMIX", "VDN")}
    ends = {}
    for style, d in re.findall(r'<path style="([^"]*)" d="([^"]*)"[^>]*transform="matrix\(1,0,0,-1,19.57,81.15\)"/>', svg):
        name = next((n for c, n in COLOURS.items() if "stroke:" + c in style), None)
        if name is None or len(d) < 2000:
            continue
        y = np.array(re.findall(r"-?[\d.]+ (-?[\d.]+)", d), dtype=float)
        metric = "exit_rate" if y.min() < -10 else "score"
        value = (y[-1] + 90.666406) / 249.277 * 2 if metric == "exit_rate" else (y[-1] - 15.821875) / 10.546875
        ends.setdefault((name, metric), []).append(value)
    for (name, metric), values in ends.items():
        low, mean, high = sorted(values)
        rows[name] |= {metric: mean, f"{metric}_low": low, f"{metric}_high": high}
    return list(rows.values())


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    table = pd.DataFrame(marl_rows() + llm_rows()).round(3)
    table.to_csv(OUT / "comparison.csv", index=False)
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
