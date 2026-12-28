"""How agents die: replay every run that ended with a dead agent and classify the fatal move.

For each completed run with n_agents_dead > 0, the run's history.csv is replayed in LLE from the batch's
world.txt (no LLM call, so this is free). At the round where an agent dies, the script records where it went
and the state of the beam on that cell *before* the move:

- "teammate unblocked same round": the cell was safe because the teammate whose laser it is was standing on
  its own beam, but the teammate left that cell in the same round (both agents move at the same time);
- "beam already active": the agent walked into a beam that was already on.

The messages of both agents in the fatal round and the round before are kept, for reading the case studies.

Usage:
    .env/bin/python tests/analysis/analyse_results_deaths.py [--results tests/results] [--output tests/analysis/output]

Output in <output>/deaths/: deaths_detail.csv (one row per dead agent), deaths_summary.csv (death rate and
causes per family, model, batch kind and condition) and deaths_report.md.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "src"), str(Path(__file__).resolve().parent)]

from lle import LLE  # noqa: E402
from lle.exceptions import InvalidActionError  # noqa: E402

from analyse_results import DEFAULT_OUTPUT, DEFAULT_RESULTS, md_table  # noqa: E402
from src.configs import ACTION_MAP  # noqa: E402
from src.offline_learning import as_bool, config_folder  # noqa: E402

NAMES = ["Alpha", "Omega", "Sigma", "Delta"]
UNBLOCKED = "teammate unblocked same round"
ACTIVE = "beam already active"
NOT_REPLAYED = "not replayed (invalid-action run)"
MESSAGE_CHARS = 300


def batch_kind(batch_dir: Path) -> str:
    name = batch_dir.name
    if name == "configurations":
        return "configurations"
    if name.startswith("history-rounds-verification"):
        return "history"
    if name.startswith("memory-"):
        return "memory-train" if "-train-" in name else "memory-eval"
    return "other"


def condition(kind: str, row) -> str:
    """Memory id for memory batches, the prompt configuration otherwise (A = actions, C = CoT, M = messages)."""
    if kind.startswith("memory") and isinstance(getattr(row, "memory_id", None), str):
        return row.memory_id
    if kind == "history":
        return f"history-{int(row.history_rounds)}"
    return (f"A{int(as_bool(row.show_available_actions))}C{int(as_bool(row.chain_of_thoughts))}"
            f"M{int(as_bool(row.communication))}")


def pos1(p) -> str:
    """LLE positions are 0-indexed; the prompts (and messages) are 1-indexed."""
    return f"({p[0] + 1},{p[1] + 1})"


def clip(message) -> str:
    return "" if pd.isna(message) else str(message).replace("\n", " ").strip("'\"")[:MESSAGE_CHARS]


def run_folder(batch_dir: Path, row) -> Path:
    """Rebuilt from the layout (the path columns of run_results.csv are stale); history batches have history-k/."""
    base = batch_dir / f"history-{int(row.history_rounds)}" if batch_kind(batch_dir) == "history" else batch_dir
    return base / config_folder(row) / f"run-{int(row.repetition):02d}"


def replay_death(batch_dir: Path, row) -> list[dict]:
    """Replay one run until the first death and describe every agent that died in that round."""
    if as_bool(getattr(row, "invalid_action_taken", False)):
        # Its history.csv does not replay cleanly (an invalid move is logged); offline_learning skips these too.
        return [{"n_rounds": row.n_rounds, "cause": NOT_REPLAYED}]
    history = pd.read_csv(run_folder(batch_dir, row) / "history.csv", sep=";")
    env = LLE.from_file(str(batch_dir / "world.txt")).obs_type("layered").build()
    env.reset()
    world = env.world
    for rnd, moves in history.groupby("round", sort=True):
        moves = moves.sort_values("agent_id").set_index("agent_id")
        before = list(world.agents_positions)
        beam_before = {laser.pos: (laser.agent_id, laser.is_on) for laser in world.lasers}
        try:
            env.step([ACTION_MAP[a] for a in moves.action])
        except InvalidActionError:
            return [{"death_round": rnd, "n_rounds": row.n_rounds, "cause": "replay failed: invalid action"}]
        dead = [agent.num for agent in world.agents if agent.is_dead]
        if not dead:
            continue
        previous = history[history["round"] == rnd - 1].set_index("agent_id")
        rows = []
        for d in dead:
            cell = world.agents_positions[d]
            owner, was_on = beam_before.get(cell, (None, None))
            if owner is None:
                cause, blocker_action = "no beam on cell", ""
            elif was_on:
                cause, blocker_action = ACTIVE, ""
            else:
                blocker_action = moves.action[owner]
                cause = UNBLOCKED if before[owner] != world.agents_positions[owner] else "other"
            mates = [i for i in moves.index if i != d]
            rows.append({
                "death_round": rnd,
                "n_rounds": row.n_rounds,
                "dead_agent": NAMES[d],
                "from_cell": pos1(before[d]),
                "action": moves.action[d],
                "cell": pos1(cell),
                "beam_of": NAMES[owner] if owner is not None else "",
                "cause": cause,
                "blocker_action": blocker_action,
                "dead_message": clip(moves.message[d]),
                "teammate_messages_previous_round": " | ".join(
                    f"{NAMES[m]}: {clip(previous.message[m])}" for m in mates if m in previous.index),
                "teammate_moves_and_messages": " | ".join(
                    f"{NAMES[m]} {moves.action[m]}: {clip(moves.message[m])}" for m in mates),
            })
        return rows
    return [{"cause": "death not reproduced"}]


def load_deaths(results: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """All completed runs (for the denominators) and one row per dead agent."""
    runs, deaths = [], []
    for csv in sorted(results.glob("*/*/*/*/run_results.csv")):
        batch_dir = csv.parent
        kind = batch_kind(batch_dir)
        family, world, model = batch_dir.parts[-4:-1]
        for row in pd.read_csv(csv).itertuples():
            if row.status != "completed":
                continue
            key = {"family": family, "world": world, "model": model, "batch_kind": kind,
                   "condition": condition(kind, row), "repetition": int(row.repetition)}
            died = int(row.n_agents_dead) > 0
            runs.append({**key, "died": died})
            if died:
                deaths += [{**key, "batch": batch_dir.name, **d} for d in replay_death(batch_dir, row)]
    return pd.DataFrame(runs), pd.DataFrame(deaths)


def summarise(runs: pd.DataFrame, deaths: pd.DataFrame) -> pd.DataFrame:
    group = ["family", "model", "batch_kind", "condition"]
    summary = runs.groupby(group).agg(n_runs=("died", "size"), death_runs=("died", "sum")).reset_index()
    summary["death_run_share"] = summary.death_runs / summary.n_runs
    if not deaths.empty:
        causes = deaths.pivot_table(index=group, columns="cause", values="world", aggfunc="size", fill_value=0)
        summary = summary.merge(causes.reset_index(), on=group, how="left")
        summary[list(causes.columns)] = summary[list(causes.columns)].fillna(0).astype(int)
    return summary


def write_report(path: Path, summary: pd.DataFrame, deaths: pd.DataFrame) -> None:
    lines = ["# Death runs", "",
             "Every completed run with a dead agent was replayed in LLE (no API call). Causes, judged on the "
             "cell the agent died on, *before* the move:", "",
             f"- **{UNBLOCKED}**: the teammate was standing on its own beam (so the cell was safe) and left in "
             "the same round;",
             f"- **{ACTIVE}**: the beam was already on.", "",
             "Positions are 1-indexed, as in the prompts. Failed runs (server errors) are not counted. Death runs "
             f"that also ended on an invalid action are counted but not replayed (*{NOT_REPLAYED}*).", ""]
    for kind in ["memory-eval", "configurations", "memory-train", "history"]:
        part = summary[summary.batch_kind == kind]
        if kind != "memory-eval":  # memory eval: keep zero-death conditions, they are the comparison
            part = part[part.death_runs > 0]
        if part.empty:
            continue
        lines += [f"## {kind}", "", md_table(part.drop(columns="batch_kind"), ".3f"), ""]
    cases = deaths[(deaths.batch_kind == "memory-eval") & deaths.dead_agent.notna()]
    if not cases.empty:
        lines += ["## Memory eval case studies", ""]
        for c in cases.itertuples():
            lines += [f"**{c.family} {c.world} · {c.condition} · run-{c.repetition:02d}, round {int(c.death_round)}**: "
                      f"{c.dead_agent} {c.action} {c.from_cell} → {c.cell} ({c.beam_of}'s beam), "
                      f"*{c.cause}*" + (f" ({c.beam_of} moved {c.blocker_action})" if c.blocker_action else ""), "",
                      f"- {c.dead_agent}: {c.dead_message}",
                      f"- teammate, round before: {c.teammate_messages_previous_round}",
                      f"- teammate, same round: {c.teammate_moves_and_messages}", ""]
    path.write_text("\n".join(lines))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    out = args.output / "deaths"
    out.mkdir(parents=True, exist_ok=True)

    print("Replaying death runs ...")
    runs, deaths = load_deaths(args.results)
    if deaths.empty:
        sys.exit("No death runs found.")
    summary = summarise(runs, deaths)
    deaths.to_csv(out / "deaths_detail.csv", index=False)
    summary.to_csv(out / "deaths_summary.csv", index=False)
    write_report(out / "deaths_report.md", summary, deaths)

    mismatch = deaths[deaths.death_round != deaths.n_rounds]
    print(f"{runs.died.sum()} death runs out of {len(runs)} completed runs, {len(deaths)} dead agents.")
    print(deaths.groupby(["batch_kind", "cause"]).size().to_string())
    failed = deaths.cause.isin(["death not reproduced", "replay failed: invalid action"])
    mismatch = mismatch[mismatch.cause != NOT_REPLAYED]
    if failed.any() or not mismatch.empty:
        print(f"Warning: {failed.sum()} deaths not reproduced, "
              f"{len(mismatch)} with death round != n_rounds.")
    print(f"Written to {out}")


if __name__ == "__main__":
    main()
