#!/usr/bin/env python3
"""Exit rate per world as heatmaps, for the thesis Results chapter.

Usage (from the repository root, after analyse_results_memory.py, whose memory_runs_detail.csv is read):
    .env/bin/python tests/analysis/analyse_results_heatmaps.py [--thesis-images thesis/images/heatmaps]

Three heatmaps: the three models on the 2A2L1G interdependent maps (main batches, eight prompt configurations
pooled), and the types of lessons on the cooperative and on the interdependent test maps (evaluation batches).
A fourth figure puts gpt-oss 120b without and with the online lessons (trained on five cooperative maps) next to
deepseek without lessons, all with A1 C0 M1, on the maps of both families that were not used for the training.
Exit rate = agents on an exit / agents, averaged over the episodes of the world. Server errors are excluded.
Outputs in ``output/heatmaps/``: one CSV and one PNG per heatmap.
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from analyse_results import BLUE_RAMP, TEXT, TEXT_2
from analyse_results_failures import load
from analyse_results_memory_methods import LABELS

OUT = Path(__file__).resolve().parent / "output"
MODELS = {"gpt-oss_20b-cloud": "gpt-oss 20b", "gpt-oss_120b-cloud": "gpt-oss 120b",
          "deepseek-v4.1-flash_1214-cloud": "deepseek-v4.1-flash"}
CMAP = LinearSegmentedColormap.from_list("exit_rate", ["#f4f8fe", *BLUE_RAMP])


def table(df: pd.DataFrame, row: str, labels: dict[str, str]) -> pd.DataFrame:
    t = df[df[row].isin(labels)].pivot_table(index=row, columns="world", values="exit_rate")
    return (100 * t).reindex(list(labels)).rename(index=labels)


def draw(ax, t: pd.DataFrame):
    image = ax.imshow(t.to_numpy(), cmap=CMAP, vmin=0, vmax=100, aspect="auto")
    for y, row in enumerate(t.to_numpy()):
        for x, value in enumerate(row):
            ax.text(x, y, f"{int(value + 0.5)}", ha="center", va="center", fontsize=8,
                    color="white" if value >= 55 else TEXT)
    ax.set_xticks(range(t.shape[1]), [w.removeprefix("world") for w in t.columns], fontsize=8.5, color=TEXT)
    ax.set_yticks(range(len(t)), t.index, fontsize=8.5, color=TEXT)
    ax.set_xlabel("World", fontsize=8.5, color=TEXT)
    ax.set_xticks([x + 0.5 for x in range(t.shape[1] - 1)], minor=True)
    ax.set_yticks([y + 0.5 for y in range(len(t) - 1)], minor=True)
    ax.grid(False, which="major")
    ax.grid(which="minor", color="white", linewidth=1.5)
    ax.tick_params(which="both", length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    return image


def colorbar(fig, image, ax) -> None:
    bar = fig.colorbar(image, ax=ax, fraction=0.03, pad=0.02, ticks=[0, 50, 100])
    bar.set_label("Exit rate (%)", fontsize=8, color=TEXT)
    bar.ax.tick_params(labelsize=7.5, colors=TEXT_2, length=0)
    bar.outline.set_visible(False)


def plot(t: pd.DataFrame, name: str, folders: list[Path]) -> None:
    fig, ax = plt.subplots(figsize=(6.3, 0.36 * len(t) + 0.75))
    colorbar(fig, draw(ax, t), ax)
    fig.tight_layout()
    for folder in folders:
        fig.savefig(folder / f"{name}.png", dpi=300, facecolor="white")
    plt.close(fig)


def stronger_model(runs: pd.DataFrame, memory: pd.DataFrame) -> dict[str, pd.DataFrame]:
    flags = runs[["show_available_actions", "chain_of_thoughts", "communication"]].astype(float)
    deepseek = runs[(flags == [1, 0, 1]).all(axis=1) & runs.model.str.startswith("deepseek")]
    result = {}
    for family, online in [("2A1L1G_cooperative", "learned"), ("2A2L1G_interdependent", "learned-v19")]:
        m = memory[memory.family == family]
        rows = {"gpt-oss 120b, no lessons": m[m.memory_id == "none"],
                "gpt-oss 120b, online lessons": m[m.memory_id == online],
                "deepseek, no lessons": deepseek[(deepseek.family == family) & deepseek.world.isin(m.world)]}
        result[family] = 100 * pd.DataFrame({k: v.groupby("world").exit_rate.mean() for k, v in rows.items()}).T
        print(f"\n{family}\n{pd.DataFrame({k: v.groupby('world').size() for k, v in rows.items()}).T.to_string()}")
    return result


def plot_stronger_model(tables: dict[str, pd.DataFrame], folders: list[Path]) -> None:
    titles = {"2A1L1G_cooperative": "2A1L1G cooperative", "2A2L1G_interdependent": "2A2L1G interdependent"}
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 1.85), width_ratios=[5, 10], layout="constrained")
    for ax, (family, t) in zip(axes, tables.items()):
        image = draw(ax, t)
        ax.set_title(titles[family], loc="left", fontsize=8.5, fontweight="bold", color=TEXT)
    axes[1].set_yticks([])
    colorbar(fig, image, axes)
    for folder in folders:
        fig.savefig(folder / "lessons_vs_deepseek.png", dpi=300, facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--thesis-images", type=Path)
    args = parser.parse_args()
    folders = [OUT / "heatmaps"] + ([args.thesis_images] if args.thesis_images else [])
    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)
    runs = load()
    memory = pd.read_csv(OUT / "memory_details" / "memory_runs_detail.csv")
    inter = "2A2L1G_interdependent"
    tables = {f"models_{inter}": table(runs[runs.family == inter], "model", MODELS)}
    for family, labels in LABELS.items():
        tables[f"lessons_{family}"] = table(memory[memory.family == family], "memory_id", labels)
    for name, t in tables.items():
        t.round(1).to_csv(OUT / "heatmaps" / f"{name}.csv")
        plot(t, name, folders)
        print(f"\n{name}\n{t.assign(mean=t.mean(axis=1)).round(1).to_string()}")
    comparison = stronger_model(runs, memory)
    pd.concat(comparison).round(1).to_csv(OUT / "heatmaps" / "lessons_vs_deepseek.csv")
    plot_stronger_model(comparison, folders)
    for family, t in comparison.items():
        print(f"\n{family}\n{t.assign(mean=t.mean(axis=1)).round(1).to_string()}")


if __name__ == "__main__":
    main()
