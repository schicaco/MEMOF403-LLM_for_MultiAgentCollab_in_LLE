"""Success rate by prompt configuration, for the thesis figures.

Two figures: gpt-oss 120b alone on the three families where the agents need each other, and the comparison of the
three models on the two families they all played (one bar per model in each configuration). (A = available actions,
C = chain-of-thought, M = communication). The rates are averaged over the maps, so that every map counts
equally even when the number of episodes per map differs. Maps that a model did not play in all eight
configurations are left out for that model, otherwise the bars would not compare the same maps (this
concerns gpt-oss 120b on 2A1L1G_cooperative: world5, world6 and world7).

Usage:
    .env/bin/python tests/analysis/analyse_results_success.py [--results tests/results] [--output tests/analysis/output]
        [--thesis-images thesis/images/success]

Output in <output>/success/: success_by_configuration.csv, success_by_configuration.png (three models)
and success_by_configuration_gpt-oss-120b.png. The PNGs are also written to
--thesis-images when it is given.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

from analyse_results import (
    CONFIGS, DEFAULT_OUTPUT, DEFAULT_RESULTS, FACTORS, GRID, TEXT, TEXT_2,
    clean_runs, load_runs, model_color, model_label, models_in,
)

FAMILIES = {
    "2A1L1G_cooperative": "2A1L1G cooperative",
    "2A2L1G_interdependent": "2A2L1G interdependent",
}
MAIN_MODEL = "gpt-oss:120b-cloud"
MAIN_FAMILIES = {"2A1L_cooperative": "2A1L cooperative", **FAMILIES}
MAIN_FIGURE_NAME = "success_by_configuration_gpt-oss-120b.png"
FIGURE_NAME = "success_by_configuration.png"


def success_table(runs: pd.DataFrame) -> pd.DataFrame:
    keys = ["family", "model", *FACTORS]
    runs = runs.assign(success=runs["success"].astype(float))
    complete = runs.groupby(["family", "model", "world"])["config"].transform("nunique") == len(CONFIGS)
    runs = runs[complete]
    per_map = runs.groupby([*keys, "world"])["success"].agg(["mean", "size"]).reset_index()
    return per_map.groupby(keys).agg(
        success=("mean", "mean"), maps=("world", "nunique"), episodes=("size", "sum")).reset_index()


def plot_panel(ax, table: pd.DataFrame, models: list[str], title: str) -> None:
    x = np.arange(len(CONFIGS))
    step = 0.84 / len(models)
    for i, model in enumerate(models):
        rates = table[table.model == model].set_index(list(FACTORS))["success"]
        values = [100 * rates.loc[c] for c in CONFIGS]
        pos = x + (i - (len(models) - 1) / 2) * step
        ax.bar(pos, values, width=step * 0.92, color=model_color(model), zorder=2)
        for px, v in zip(pos, values):
            ax.text(px, v + 1.5, f"{int(v + 0.5)}", ha="center", va="bottom", fontsize=6.5, color=TEXT)
    ax.set_title(title, loc="left", fontsize=9, fontweight="bold", color=TEXT, pad=8)
    ax.set_xticks(x, [f"A{a:d} C{c:d} M{m:d}" for a, c, m in CONFIGS], fontsize=7.5, color=TEXT)
    ax.set_ylim(0, 108)
    ax.set_yticks(range(0, 101, 20))
    ax.set_ylabel("Success rate (%)", fontsize=8.5, color=TEXT)
    ax.tick_params(axis="y", labelsize=7.5, colors=TEXT_2)
    ax.tick_params(length=0)
    ax.grid(axis="y", color=GRID, linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)


def plot_figure(table: pd.DataFrame, paths: list[Path]) -> None:
    models = models_in(table)
    fig, axes = plt.subplots(len(FAMILIES), 1, figsize=(6.3, 4.9))
    for ax, (family, title) in zip(axes, FAMILIES.items()):
        plot_panel(ax, table[table.family == family], models, title)
    fig.legend(handles=[Patch(color=model_color(m), label=model_label(m)) for m in models], ncol=len(models),
               loc="upper center", frameon=False, fontsize=8.5)
    fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=1.5)
    for path in paths:
        fig.savefig(path, dpi=300, facecolor="white")
    plt.close(fig)


def plot_main_model(table: pd.DataFrame, paths: list[Path]) -> None:
    """One panel per family, horizontal bars, one row per configuration."""
    fig, axes = plt.subplots(1, len(MAIN_FAMILIES), figsize=(6.3, 2.6), sharey=True)
    y = np.arange(len(CONFIGS))
    for ax, (family, title) in zip(axes, MAIN_FAMILIES.items()):
        part = table[(table.family == family) & (table.model == MAIN_MODEL)].set_index(list(FACTORS))["success"]
        values = [100 * part.loc[c] for c in CONFIGS]
        ax.barh(y, values, height=0.68, color=model_color(MAIN_MODEL), zorder=2)
        for py, v in zip(y, values):
            ax.text(v + 1, py, f"{int(v + 0.5)}", ha="left", va="center", fontsize=7.5, color=TEXT)
        ax.set_title(title, loc="left", fontsize=8.5, fontweight="bold", color=TEXT)
        ax.set_xlim(0, 60)
        ax.set_xticks(range(0, 61, 20))
        ax.set_xlabel("Success rate (%)", fontsize=8, color=TEXT)
        ax.tick_params(length=0, labelsize=7.5, colors=TEXT_2)
        ax.grid(axis="x", color=GRID, linewidth=0.7, zorder=0)
        for side in ("top", "right", "bottom"):
            ax.spines[side].set_visible(False)
        ax.spines["left"].set_color(GRID)
    axes[0].set_yticks(y, [f"A{a:d} C{c:d} M{m:d}" for a, c, m in CONFIGS], fontsize=8, color=TEXT)
    axes[0].invert_yaxis()
    fig.tight_layout(w_pad=1.5)
    for path in paths:
        fig.savefig(path, dpi=300, facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--thesis-images", type=Path)
    args = parser.parse_args()

    runs = clean_runs(load_runs(args.results))
    runs = runs[runs.completed & ~runs.history_verification & ~runs.memory_batch & runs.family.isin(MAIN_FAMILIES)]
    table = success_table(runs)
    out = args.output / "success"
    out.mkdir(parents=True, exist_ok=True)
    table.to_csv(out / "success_by_configuration.csv", index=False)
    folders = [out] + ([args.thesis_images] if args.thesis_images else [])
    plot_main_model(table, [folder / MAIN_FIGURE_NAME for folder in folders])
    plot_figure(table[table.family.isin(FAMILIES)], [folder / FIGURE_NAME for folder in folders])


if __name__ == "__main__":
    main()
