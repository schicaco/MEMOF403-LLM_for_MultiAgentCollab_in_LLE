#!/usr/bin/env python3
"""Direct comparisons between the training methods of the lesson memory, for the thesis section "Lessons memory".

Usage (from the repository root, after analyse_results_memory.py, whose memory_runs_detail.csv is read):
    .env/bin/python tests/analysis/analyse_results_memory_methods.py [--thesis-images thesis/images/memory]

Complements ``analyse_results_memory.py``, which only compares memories with the two controls (no memory,
rules-only). The success rate is averaged per map first; the 95 % intervals resample maps.
Also gives the results per map, the API usage per memory, and the "how the episodes ended" figures with the
names used in the thesis.
Outputs in ``output/memory_methods/``: ``method_comparisons.csv``, ``success_by_day.csv``,
``success_by_map.csv``, ``api_usage.csv`` and ``outcomes_<family>.png`` (also copied to --thesis-images).
``outcomes_2A2L1G_interdependent_worlds5-9.png`` keeps only the maps not used to train ``learned-inter``.
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

from analyse_results import TEXT, TEXT_2

OUT = Path(__file__).resolve().parent / "output"
RESULTS = Path(__file__).resolve().parents[1] / "results"
PAIRS = [("2A1L1G_cooperative", "offline-single-coop", "offline-pairs-coop"),
         ("2A1L1G_cooperative", "offline-pairs-coop", "learned"),
         ("2A1L1G_cooperative", "offline-single-coop", "learned"),
         ("2A1L1G_cooperative", "learned-v5", "learned"),
         ("2A1L1G_cooperative", "learned-v10", "learned"),
         ("2A2L1G_interdependent", "learned-v19", "learned-coop-all")]
METRICS = ["success", "score_ratio", "gem_rate", "hit_round_limit"]

LABELS = {
    "2A1L1G_cooperative": {"none": "None", "rules-only": "Rules-only", "learned": "Online",
                           "offline-single-coop": "Offline, one by one", "offline-pairs-coop": "Offline, pairs"},
    "2A2L1G_interdependent": {"none": "None", "rules-only-coop-all": "Rules-only",
                              "learned-v19": "Online, 5 coop. maps", "learned-coop-all": "Online, 10 coop. maps"},
}
# Memory trained on interdependent worlds 0-4: every condition is compared on the other maps only
TEST_WORLDS = [f"world{i}" for i in range(5, 10)]
TEST_LABELS = {"none": "None", "rules-only-coop-all": "Rules-only", "learned-inter": "Online, 5 interdep. maps",
               "learned-v19": "Online, 5 coop. maps", "learned-coop-all": "Online, 10 coop. maps"}
# label: (outcomes of analyse_results_memory.py, colour, text colour)
ENDINGS = {
    "Success, with the gem": (["all exited, every gem"], "#008a17", "white"),
    "Success, without the gem": (["all exited, gem missed"], "#9bd6a4", TEXT),
    "Round limit": (["round limit"], "#f2a600", TEXT),
    "Dead agent": (["agent died"], "#c92a2b", "white"),
    "Invalid action or answer": (["invalid action", "parse failure"], "#8a8a8a", "white"),
}


def plot_outcomes(runs: pd.DataFrame, family: str, folders: list[Path], labels: dict[str, str] | None = None,
                  suffix: str = "") -> None:
    labels = labels or LABELS[family]
    g = runs[runs.family == family]
    fig, ax = plt.subplots(figsize=(6.3, 0.36 * len(labels) + 0.95))
    for y, memory_id in enumerate(labels):
        outcomes = g[g.memory_id == memory_id].outcome
        left = 0.0
        for names, color, ink in ENDINGS.values():
            share = 100 * outcomes.isin(names).mean()
            ax.barh(y, share, left=left, height=0.68, color=color, edgecolor="white", linewidth=1.2)
            if share >= 4:
                ax.text(left + share / 2, y, f"{int(share + 0.5)}", ha="center", va="center", fontsize=7.5, color=ink)
            left += share
    ax.set_yticks(range(len(labels)), labels.values(), fontsize=8.5, color=TEXT)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of the episodes (%)", fontsize=8.5, color=TEXT)
    ax.tick_params(axis="x", labelsize=7.5, colors=TEXT_2)
    ax.tick_params(length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    fig.legend(handles=[Patch(color=c, label=k) for k, (_, c, _) in ENDINGS.items()], ncol=3, loc="upper center",
               frameon=False, fontsize=7.5, columnspacing=1.4, handlelength=1.2)
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.42 / fig.get_figheight()))
    for folder in folders:
        fig.savefig(folder / f"outcomes_{family}{suffix}.png", dpi=300, facecolor="white")
    plt.close(fig)


def api_usage() -> pd.DataFrame:
    rows = []
    for path in RESULTS.glob("*/*/*/memory-*-eval-*/api_metrics.csv"):
        df = pd.read_csv(path)
        calls = df.api_call_count
        rows.append(pd.DataFrame(dict(
            family=path.parts[-5], memory_id=path.parent.name.removeprefix("memory-").split("-eval-")[0], calls=calls,
            prompt_tokens_per_call=df.mean_prompt_eval_count, input_tokens=calls * df.mean_prompt_eval_count,
            output_tokens=calls * df.mean_eval_count, minutes=calls * df.mean_total_duration / 6e10)))
    t = pd.concat(rows)
    t["total_tokens"] = t.input_tokens + t.output_tokens
    return t.groupby(["family", "memory_id"]).mean().round(2).reset_index()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--thesis-images", type=Path)
    args = parser.parse_args()
    runs = pd.read_csv(OUT / "memory_details" / "memory_runs_detail.csv")
    rng = np.random.default_rng(20261231)
    rows = []
    for family, a, b in PAIRS:
        g = runs[runs.family == family]
        for metric in METRICS:
            means = g.assign(v=g[metric].astype(float)).pivot_table(index="world", columns="memory_id", values="v")
            d = (means[b] - means[a]).dropna().to_numpy()
            boot = d[rng.integers(0, len(d), (10000, len(d)))].mean(axis=1)
            rows.append(dict(family=family, a=a, b=b, metric=metric, maps=len(d), mean_a=means[a].mean(),
                             mean_b=means[b].mean(), diff=d.mean(), ci_low=np.quantile(boot, .025),
                             ci_high=np.quantile(boot, .975)))
    days = []
    for path in RESULTS.glob("*/*/*/memory-*-eval-*/run_results.csv"):
        memory_id, stamp = path.parent.name.removeprefix("memory-").split("-eval-")
        df = pd.read_csv(path)
        df = df[df.status != "failed"]
        days.append(pd.DataFrame(dict(family=path.parts[-5], memory_id=memory_id, day=stamp[:8],
                                      success=df.success.astype(float))))
    by_day = pd.concat(days).groupby(["family", "memory_id", "day"]).success.agg(["size", "mean"]).reset_index()
    out = OUT / "memory_methods"
    out.mkdir(parents=True, exist_ok=True)
    comparisons = pd.DataFrame(rows).round(3)
    comparisons.to_csv(out / "method_comparisons.csv", index=False)
    by_day.to_csv(out / "success_by_day.csv", index=False)
    by_map = runs.pivot_table(index=["family", "world"], columns="memory_id", values="success")
    by_map.round(3).to_csv(out / "success_by_map.csv")
    usage = api_usage()
    usage.to_csv(out / "api_usage.csv", index=False)
    folders = [out] + ([args.thesis_images] if args.thesis_images else [])
    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)
    for family in LABELS:
        plot_outcomes(runs, family, folders)
    plot_outcomes(runs[runs.world.isin(TEST_WORLDS)], "2A2L1G_interdependent", folders, TEST_LABELS, "_worlds5-9")
    print(usage.to_string())
    print(comparisons.to_string(), by_day.round(3).to_string(), sep="\n")


if __name__ == "__main__":
    main()
