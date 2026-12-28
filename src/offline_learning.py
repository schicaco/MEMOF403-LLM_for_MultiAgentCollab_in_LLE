"""Offline training of a lesson memory: the coach learns from episodes that were already played.

Online training (tests_runs.py --learn) plays a game, then asks the coach to reflect on it. Offline training
skips the playing: it takes saved episodes from tests/results, rebuilds each one in LLE, and gives it to the
same coach with the same prompt. Only the coach is called, so it costs one API call per episode.

How one episode is handled:
1. Read the run's history.csv (the actions and messages of every round).
2. Replay it: load the batch's world.txt in LLE and play the recorded actions, round by round. This rebuilds
   what the coach needs and the CSV does not keep: the map as the agents first saw it and the laser beams
   that are on after every round.
3. Check the replay against run_results.csv (rounds, gems, exits, deaths). If they differ, skip the episode.
4. Call Coach.learn_from_run, exactly as online: reflect, apply the operations, save the memory, a snapshot
   and a line in the reflections log.

Episodes that ended on a parse failure or an invalid action are skipped, as online.

The coach prompt is the online one, with one harmless difference: LLE does not return the cells of a laser
beam in a stable order, so the same cells can be listed in another order (checked on the 19 episodes of the
online training batch learned_2A1L1G_coop: identical once the cells are sorted).

Usage (from the repository root):
    # check that the episodes replay correctly, without calling the coach (free)
    .env/bin/python -m src.offline_learning offline_coop \\
        "tests/results/2A1L1G_cooperative/world[0-4]/gpt-oss_120b-cloud/configurations" --config 1,0,1 --dry-run

    # train: the memory is tests/memories/offline_coop.json (created if missing)
    .env/bin/python -m src.offline_learning offline_coop \\
        "tests/results/2A1L1G_cooperative/world[0-4]/gpt-oss_120b-cloud/configurations" --config 1,0,1

The batch argument is a glob pattern (quote it) over batch folders, i.e. folders holding a run_results.csv.

Failure/success pairs (--pairs), as in ExpeL: instead of one game at a time, the coach compares a failed game
with a successful one played on the same map with the same configuration, and writes lessons from the
difference. Inside each (map, configuration) group, the failures and the successes are sorted by repetition
and matched one to one, so every episode is used at most once and a group gives min(failures, successes)
pairs. A map with no success (or no failure) gives no pair. The prompt is REFLECT_PAIR_USER_PROMPT; the system
prompt, the operations and the memory update are the ones of the single-game reflection.

    .env/bin/python -m src.offline_learning offline_pairs_coop \\
        "tests/results/2A1L1G_cooperative/world[0-4]/gpt-oss_120b-cloud/configurations" --config 1,0,1 --pairs

Control for the pairs (--paired-only): single-game training on exactly the episodes that --pairs uses, in their
usual order. Comparing it with --pairs on the same batches changes only the prompt (one game vs a contrast).

    .env/bin/python -m src.offline_learning offline_single_coop \\
        "tests/results/2A1L1G_cooperative/world[0-4]/gpt-oss_120b-cloud/configurations" --config 1,0,1 --paired-only
"""

import argparse
import glob
import json
from pathlib import Path

import pandas as pd
from lle import LLE
from lle.exceptions import InvalidActionError

from src.configs import (ACTION_MAP, REFLECT_PAIR_GAME, REFLECT_PAIR_USER_PROMPT, REFLECT_SCHEMA,
                         REFLECT_SYSTEM_PROMPT)
from src.Environment import Environment
from src.LessonMemory import _COMM_RULE, MAX_OPS, Coach, LessonMemory, summarize_episode

DEFAULT_COACH = "gpt-oss:120b-cloud"


def as_bool(value):
    """run_results.csv stores booleans as True/False, but pandas may read them as text."""
    return str(value).strip().lower() == "true"


def config_folder(row):
    """Folder name of a run's configuration, e.g. actions-1_cot-0_communication-1."""
    return (f"actions-{int(as_bool(row.show_available_actions))}_cot-{int(as_bool(row.chain_of_thoughts))}"
            f"_communication-{int(as_bool(row.communication))}")


def find_episodes(batch_pattern, config=None):
    """All usable episodes of the batches matching the pattern, as a list of (batch_dir, row) pairs.

    config is an optional "A,C,M" string (e.g. "1,0,1") to keep a single configuration.
    """
    episodes = []
    for batch_dir in sorted(Path(p) for p in glob.glob(batch_pattern)):
        csv_path = batch_dir / "run_results.csv"
        if not csv_path.is_file():
            continue
        for row in pd.read_csv(csv_path).itertuples():
            if row.status != "completed" or as_bool(row.parse_failure) or as_bool(row.invalid_action_taken):
                continue
            if config is not None:
                flags = (as_bool(row.show_available_actions), as_bool(row.chain_of_thoughts),
                         as_bool(row.communication))
                if flags != tuple(c == "1" for c in config.split(",")):
                    continue
            episodes.append((batch_dir, row))
    return episodes


def replay_episode(batch_dir, row):
    """Rebuild a saved episode in LLE. Returns (environment, result), as run_experiment would have left them.

    Raises ValueError if the replay does not match what was recorded.
    """
    run_dir = batch_dir / config_folder(row) / f"run-{int(row.repetition):02d}"
    history = pd.read_csv(run_dir / "history.csv", sep=";").rename(columns={"agent position": "position"})

    env = LLE.from_file(str(batch_dir / "world.txt")).obs_type("layered").build()
    env.reset()
    experiment = Environment(env, "offline-replay", as_bool(row.communication),
                             as_bool(row.show_available_actions), as_bool(row.chain_of_thoughts))
    # What set_chat_agents records at the start of a real game (no ChatAgent is needed here)
    experiment.initial_observation = experiment.build_observation_str()
    experiment.beam_trace = {0: experiment.active_beams_str()}

    for round_number, moves in history.groupby("round", sort=True):
        moves = moves.sort_values("agent_id")
        for move in moves.itertuples():
            position = env.world.agents_positions[move.agent_id]
            if str(position) != str(move.position):
                raise ValueError(f"round {round_number}: agent {move.agent_id} is at {position}, "
                                 f"the record says {move.position}")
            experiment.history.append({
                "round": round_number,
                "agent_name": move.agent_name,
                "agent_id": move.agent_id,
                "agent position": position,
                "action": move.action,
                "message": "" if pd.isna(move.message) else str(move.message),
                "gems_collected": env.world.get_state().gems_collected,
            })
        try:
            env.step([ACTION_MAP[a] for a in moves.action])
        except InvalidActionError as exc:
            raise ValueError(f"round {round_number}: invalid action in the replay ({exc})") from exc
        experiment.beam_trace[round_number] = experiment.active_beams_str()

    # The result dict, computed as in run_experiment (the score with every gem counted, see CLAUDE.md)
    world = env.world
    n_agents = env.n_agents
    exited = sum(p in world.exit_pos for p in world.get_state().agents_positions)
    dead = sum(agent.is_dead for agent in world.agents)
    gems = sum(world.get_state().gems_collected)
    n_rounds = int(history["round"].max())
    result = {
        "round_limit": int(row.round_limit),
        "n_rounds": n_rounds,
        "n_lasers": world.n_laser_colours,
        "n_gems": world.n_gems,
        "max_score": world.n_gems + n_agents + 1,
        "gems_collected": gems,
        "n_agents_exited": exited,
        "n_agents_dead": dead,
        "score": gems + exited + (1 if exited == n_agents else 0) - dead,
        "success": exited == n_agents and dead == 0,
        "hit_round_limit": exited < n_agents and dead == 0 and n_rounds >= int(row.round_limit),
    }

    recorded = {"n_rounds": row.n_rounds, "gems_collected": row.gems_collected,
                "n_agents_exited": row.n_agents_exited, "n_agents_dead": row.n_agents_dead}
    for key, value in recorded.items():
        if int(value) != int(result[key]):
            raise ValueError(f"{key}: replay gives {result[key]}, the record says {int(value)}")
    return experiment, result


def episode_id(batch_dir, row):
    """Where the episode comes from: family/world/model/batch/configuration/run-NN.

    Longer than the online run id on purpose, so episodes of different families and batches never clash.
    """
    family, world, model_folder, batch = batch_dir.parts[-4:]
    return f"{family}/{world}/{model_folder}/{batch}/{config_folder(row)}/run-{int(row.repetition):02d}"


# --------------------------------------------------------------------------- #
# Failure/success pairs
# --------------------------------------------------------------------------- #

def make_pairs(episodes):
    """Match failures with successes of the same map and configuration. Returns [(failed, succeeded), ...]."""
    groups = {}
    for batch_dir, row in episodes:
        groups.setdefault((batch_dir, config_folder(row)), []).append((batch_dir, row))
    pairs = []
    for group in groups.values():
        group.sort(key=lambda episode: int(episode[1].repetition))
        failures = [e for e in group if not as_bool(e[1].success)]
        successes = [e for e in group if as_bool(e[1].success)]
        pairs += list(zip(failures, successes))  # zip stops at the shorter list
    return pairs


def pair_id(failed, succeeded):
    """e.g. 2A1L1G_cooperative/world0/.../actions-1_cot-0_communication-1/run-02-vs-run-05"""
    return f"{episode_id(*failed)}-vs-run-{int(succeeded[1].repetition):02d}"


def learn_from_pair(coach, memory, memory_path, failed, succeeded, run_id):
    """Same steps as Coach.learn_from_run, with the pair prompt. failed/succeeded are (experiment, result).

    A failed reflection is logged and not raised. Returns the log record.
    """
    memory_path = Path(memory_path)
    log = {"run_id": run_id, "pair": True, "model": coach.model, "version_before": memory.version}
    try:
        summary_failed = summarize_episode(*failed)
        summary_succeeded = summarize_episode(*succeeded)
        communication = failed[0].communication
        system = REFLECT_SYSTEM_PROMPT.format(max_ops=coach.max_ops, comm_rule=_COMM_RULE if communication else "")
        # Map, players and settings are the same in both games: they are taken from the failed one.
        user = REFLECT_PAIR_USER_PROMPT.format(
            n_lessons=len(memory.lessons),
            max_lessons=memory.max_lessons,
            lessons=memory.as_coach_list(),
            game_failed=REFLECT_PAIR_GAME.format(**summary_failed),
            game_succeeded=REFLECT_PAIR_GAME.format(**summary_succeeded),
            **{k: summary_failed[k] for k in ("height", "width", "n_agents", "n_lasers", "n_gems", "observation",
                                              "beams_start", "players", "communication")},
        )
        data, response = coach.make_api_call_json(system, user, REFLECT_SCHEMA)
        if not isinstance(data.get("operations"), list):
            raise ValueError(f"Coach reply has no operations list: {data!r}")
        applied, rejected = memory.apply(data["operations"], run_id, coach.max_ops)
        log.update({
            "version_after": memory.version,
            "analysis": data.get("analysis", ""),
            "applied": applied,
            "rejected": rejected,
            "n_lessons": len(memory.lessons),
            "prompt": user,
            "prompt_eval_count": response.prompt_eval_count,
            "eval_count": response.eval_count,
            "total_duration": response.total_duration,
        })
        memory.save(memory_path)
        memory.save(LessonMemory.snapshot_path(memory_path, memory.version))
    except Exception as exc:  # noqa: BLE001 - logged, as in Coach.learn_from_run
        log["error"] = f"{type(exc).__name__}: {exc}"
    with LessonMemory.reflections_log_path(memory_path).open("a", encoding="utf-8") as f:
        f.write(json.dumps(log, ensure_ascii=False) + "\n")
    return log


# --------------------------------------------------------------------------- #
# Training loop
# --------------------------------------------------------------------------- #

def train_offline(memory_name, batch_pattern, config=None, coach_model=DEFAULT_COACH, max_ops=MAX_OPS,
                  limit=None, dry_run=False, pairs=False, paired_only=False):
    memory_path = LessonMemory.resolve_path(memory_name)
    memory = LessonMemory.load(memory_path)
    if not memory_path.exists():
        memory.origin = "offline-pairs" if pairs else "offline"
    coach = None if dry_run else Coach(coach_model, max_ops)

    episodes = find_episodes(batch_pattern, config)
    n_found = len(episodes)
    if paired_only and not pairs:
        # Keep only the episodes that --pairs would use, in their usual order (map, then repetition).
        in_a_pair = {(str(b), int(r.repetition), config_folder(r)) for pair in make_pairs(episodes) for b, r in pair}
        episodes = [(b, r) for b, r in episodes if (str(b), int(r.repetition), config_folder(r)) in in_a_pair]
    # One item = what the coach sees in one reflection: one episode, or a (failed, succeeded) pair.
    items = make_pairs(episodes) if pairs else [(episode,) for episode in episodes]
    items = items[:limit]
    kind = "pairs" if pairs else "episodes"
    print(f"{n_found} episodes found, {len(items)} {kind} used{' (episodes of a pair only)' if paired_only else ''}. Memory: {memory_path} (version "
          f"{memory.version}, {len(memory.lessons)} lessons){' [dry run: no coach call]' if dry_run else ''}")

    n_done = n_skipped = n_failed = 0
    for i, item in enumerate(items, 1):
        run_id = pair_id(*item) if pairs else episode_id(*item[0])
        try:
            replays = [replay_episode(batch_dir, row) for batch_dir, row in item]
        except (ValueError, FileNotFoundError, KeyError) as exc:
            n_skipped += 1
            print(f"[{i}/{len(items)}] skipped {run_id}: {exc}")
            continue
        if dry_run:
            n_done += 1
            print(f"[{i}/{len(items)}] replay ok {run_id}")
            continue
        if pairs:
            log = learn_from_pair(coach, memory, memory_path, replays[0], replays[1], run_id)
        else:
            log = coach.learn_from_run(*replays[0], memory, memory_path, run_id)
        if "error" in log:
            n_failed += 1
            print(f"[{i}/{len(items)}] reflection failed {run_id}: {log['error']}")
        else:
            n_done += 1
            print(f"[{i}/{len(items)}] {run_id}: {len(log['applied'])} applied, {len(log['rejected'])} "
                  f"rejected -> version {memory.version}, {len(memory.lessons)} lessons")

    verb = "replayed" if dry_run else "reflected on"
    print(f"\nDone: {n_done} {kind} {verb}, {n_skipped} skipped (replay mismatch), {n_failed} failed reflections.")
    return memory


def main():
    parser = argparse.ArgumentParser(description="Train a lesson memory on saved episodes (no game is played).")
    parser.add_argument("memory", help="memory name (tests/memories/<name>.json) or a path; created if missing")
    parser.add_argument("batches", help='glob pattern of batch folders, in quotes, e.g. "tests/results/'
                                        '2A1L1G_cooperative/world[0-4]/gpt-oss_120b-cloud/configurations"')
    parser.add_argument("--config", help='keep one configuration, as "A,C,M" (e.g. 1,0,1)')
    parser.add_argument("--coach-model", default=DEFAULT_COACH, help=f"default: {DEFAULT_COACH}")
    parser.add_argument("--max-ops", type=int, default=MAX_OPS, help=f"operations per reflection (default {MAX_OPS})")
    parser.add_argument("--limit", type=int, help="use only the first N episodes (or pairs)")
    parser.add_argument("--dry-run", action="store_true", help="only check the replays; no coach call, no file written")
    parser.add_argument("--paired-only", action="store_true",
                        help="single-game training on only the episodes --pairs would use (control for --pairs)")
    parser.add_argument("--pairs", action="store_true",
                        help="reflect on failure/success pairs of the same map and configuration (ExpeL)")
    args = parser.parse_args()
    train_offline(args.memory, args.batches, args.config, args.coach_model, args.max_ops, args.limit, args.dry_run,
                  args.pairs, args.paired_only)


if __name__ == "__main__":
    main()
