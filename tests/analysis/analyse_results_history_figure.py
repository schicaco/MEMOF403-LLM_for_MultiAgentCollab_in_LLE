#!/usr/bin/env python3
"""Outcomes by number of past rounds shown, as a line chart, for the thesis Results chapter.

Usage (from the repository root):
    .env/bin/python tests/analysis/analyse_results_history_figure.py [--thesis-images thesis/images/history]

First history-rounds verification batch only (gpt-oss 120b, 2A1L1G cooperative, 0 to 5 past rounds, before the
confirmation batch of 25-26 December). Server errors are excluded. The 95 % intervals resample the maps.
Outputs in ``output/history_figure/``: ``outcomes_by_past_rounds.csv`` and ``.png``.
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analyse_results import GRID, PAIR_COLORS, TEXT, TEXT_2
from analyse_results_failures import OUT, RESULTS

CONFIRMATION_DAYS = ("20261225", "20261226")
CONFIGS = {0: "A1 | C0 | M1 (without chain-of-thought)", 1: "A1 | C1 | M1 (with chain-of-thought)"}
METRICS = {"success": "Success", "exit_rate": "Exit rate", "hit_round_limit": "Round limit reached"}  # drawn


def load() -> pd.DataFrame:
    frames = []
    for path in RESULTS.glob("2A1L1G_cooperative/*/gpt-oss_120b-cloud/history-rounds-verification-*/run_results.csv"):
        if not path.parent.name.split("-")[-1].startswith(CONFIRMATION_DAYS):
            frames.append(pd.read_csv(path).assign(world=path.parts[-4]))
    df = pd.concat(frames)
    df = df[df.status != "failed"].copy()
    for c in ("success", "hit_round_limit", "chain_of_thoughts"):
        df[c] = df[c].astype(str).str.lower().isin(["true", "1", "1.0"]).astype(float)
    score = df.gems_collected + df.n_agents_exited + (df.n_agents_exited == df.n_agents) - df.n_agents_dead
    df["score_ratio"] = score / df.max_score
    df["score_ratio_recorded"] = df.score / df.max_score
    return df


def summary(df: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(20261231)
    rows = []
    for (cot, k), g in df.groupby(["chain_of_thoughts", "history_rounds"]):
        for metric in [*METRICS, "score_ratio", "score_ratio_recorded"]:
            maps = g.groupby("world")[metric].mean().to_numpy()
            boot = maps[rng.integers(0, len(maps), (10000, len(maps)))].mean(axis=1)
            rows.append(dict(cot=int(cot), past_rounds=int(k), metric=metric, runs=len(g), mean=maps.mean(),
                             run_mean=g[metric].mean(), ci_low=np.quantile(boot, .025),
                             ci_high=np.quantile(boot, .975)))
    return pd.DataFrame(rows)


def plot(t: pd.DataFrame, folders: list[Path]) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(6.6, 2.6), sharey=True)
    for ax, (metric, title) in zip(axes, METRICS.items()):
        for cot, color in zip(CONFIGS, PAIR_COLORS):
            g = t[(t.metric == metric) & (t.cot == cot)].sort_values("past_rounds")
            x = g.past_rounds + (cot - 0.5) * 0.14
            ax.vlines(x, 100 * g.ci_low, 100 * g.ci_high, color=color, linewidth=1.1, alpha=0.45)
            ax.plot(x, 100 * g["mean"], color=color, linewidth=1.8, marker="os"[cot], markersize=5, label=CONFIGS[cot])
        ax.set_title(title, loc="left", fontsize=9, fontweight="bold", color=TEXT)
        ax.set_ylim(0, 102)
        ax.set_yticks(range(0, 101, 25))
        ax.set_xticks(range(6))
        ax.tick_params(length=0, labelsize=8, colors=TEXT_2)
        ax.grid(False)
        ax.grid(axis="y", color=GRID, linewidth=0.7)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
    axes[1].set_xlabel("Number of past rounds shown", fontsize=8.5, color=TEXT)
    axes[0].set_ylabel("Share (%)", fontsize=8.5, color=TEXT)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, ncol=2, loc="upper center", frameon=False, fontsize=8.5)
    fig.tight_layout(rect=(0, 0, 1, 0.91), w_pad=1.2)
    for folder in folders:
        fig.savefig(folder / "outcomes_by_past_rounds.png", dpi=300, facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--thesis-images", type=Path)
    args = parser.parse_args()
    folders = [OUT / "history_figure"] + ([args.thesis_images] if args.thesis_images else [])
    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)
    t = summary(load())
    t.round(3).to_csv(OUT / "history_figure" / "outcomes_by_past_rounds.csv", index=False)
    plot(t, folders)
    print(t.pivot_table(index=["past_rounds", "cot"], columns="metric", values="run_mean").round(3).to_string())


if __name__ == "__main__":
    main()
