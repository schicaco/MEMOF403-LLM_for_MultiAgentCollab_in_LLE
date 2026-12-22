"""Run the configured LLE experiments and save per-run data.

MODEL_SELECTION defaults to "default", meaning only DEFAULT_MODEL is selected.
Set it to "all", a MODELS group name, or a model ID to request another selection.
Non-matching models are rejected because ChatAgent currently ignores self.model.

Known test blockers left untouched because they are outside this runner:
- ChatAgent.makeApiCall uses its module-level LLM_MODEL rather than self.model.
- Environment.build_belief_state does not set initial_belief when
  show_available_actions is false, and compares current_round to the string "0".
- Environment.run_experiment references the undefined name team_Score when all
  agents exit.
- Environment.run_experiment reads step.is_terminal, while the bundled LLE docs
  describe the Step field as done. Whether the installed Step has an alias is
  unverified.

The original stub's HISTORY_ROUNDS loop is treated as n_hist_rounds, not as
additional repetitions. N_RUNS is the number of sequential repetitions per
Boolean configuration and selected model.
"""

import argparse
import csv
import math
import re
import sys 
from datetime import datetime
from itertools import product
from pathlib import Path
from statistics import fmean

from lle import LLE

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.Environment import Environment
from src.memory import MAX_OPS, LessonMemory, learn_from_run


MODELS: dict[str, list[str]] = {
    "small": ["gpt-oss:20b-cloud"],
    "medium": ["gpt-oss:120b-cloud"],
    "large": ["deepseek-v4.1-flash:1214-cloud"],
}

N_RUNS = 4
LIMIT_ROUNDS = 20
DEFAULT_MODEL = "gpt-oss:120b-cloud"
MODEL_SELECTION = "default"
DEFAULT_MAP = LLE.level(6).obs_type("layered").build()
DEFAULT_MAP_NAME = "2A1G2L_interdependent"
HISTORY_ROUNDS = 0
RESULTS_ROOT = Path(__file__).resolve().parent / "results" 
GENERATED_MAPS_DIR = (Path(__file__).resolve().parents[1]/ "maps" / "generated_maps" / "2A1L_interdependent")
RUN_SEED = None 
RUN_TEMPERATURE: float | None = None

_API_METRICS = ("total_duration", "prompt_eval_count", "eval_count")


def _resolve_models(selection: str) -> list[str]:
    grouped_models = list(dict.fromkeys(model for group in MODELS.values() for model in group))

    if selection == "default":
        return [DEFAULT_MODEL]
    if selection == "all":
        return grouped_models
    if selection in MODELS:
        return list(dict.fromkeys(MODELS[selection]))
    if selection in grouped_models or selection == DEFAULT_MODEL:
        return [selection]

    available = ["default", "all", *MODELS, *grouped_models]
    raise ValueError(f"Unknown model selection {selection!r}; choose from {available}.")


def _model_slug(model: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", model).strip("_")


def _append_csv(
    path: Path,
    record: dict[str, object],
    fieldnames: list[str],
) -> None:
    with path.open("a", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, extrasaction="ignore")
        if file.tell() == 0:
            writer.writeheader()
        writer.writerow(record)


def _save_world(world, batch_dir: Path) -> Path:
    """Reset and save the shared World configuration once for the test batch."""
    lle_world = world.world if hasattr(world, "world") else world
    lle_world.reset()

    world_path = batch_dir / "world.txt"
    lle_world.save(str(world_path))
    return world_path



def _read_api_metrics(log_path: Path) -> dict[str, object]:
    values: dict[str, list[float]] = {metric: [] for metric in _API_METRICS}
    api_call_count = 0

    if log_path.is_file():
        with log_path.open("r", newline="", encoding="utf-8") as file:
            for line_number, row in enumerate(csv.DictReader(file), start=2):
                api_call_count += 1
                for metric in _API_METRICS:
                    raw_value = row.get(metric)
                    if raw_value is None or not raw_value.strip():
                        continue
                    try:
                        value = float(raw_value)
                    except ValueError as exc:
                        raise ValueError(
                            f"Invalid {metric} value in {log_path} at line {line_number}: "
                            f"{raw_value!r}"
                        ) from exc
                    if not math.isfinite(value):
                        raise ValueError(
                            f"Non-finite {metric} value in {log_path} at line {line_number}: "
                            f"{raw_value!r}"
                        )
                    values[metric].append(value)

    metrics: dict[str, object] = {"api_call_count": api_call_count}
    for metric, samples in values.items():
        metrics[f"mean_{metric}"] = fmean(samples) if samples else None
    metrics["duration_units"] = "as recorded in the API-call log; no conversion applied"
    return metrics


def run_tests(
    world=DEFAULT_MAP,
    model_selection: str = MODEL_SELECTION,
    output_root: str | Path = RESULTS_ROOT,
    map_name: str = DEFAULT_MAP_NAME,
    maps_directory: str | Path = GENERATED_MAPS_DIR,
    limit_rounds: int = LIMIT_ROUNDS,
    verify_history_rounds: bool = False,
    n_runs: int = N_RUNS,
    history_rounds_max: int = HISTORY_ROUNDS,
    configurations: list[tuple[bool, bool, bool]] | None = None,
    memory: LessonMemory | None = None,
    memory_path: str | Path | None = None,
    memory_id: str = "",
    learn: bool = False,
    coach_model: str | None = None,
    max_ops: int = MAX_OPS,
) -> list[dict[str, object]]:
    """Run each Boolean configuration `n_runs` times per selected model.

    `world` must be an LLE environment, as returned by the documented
    `LLE.level(...).obs_type(...).build()` workflow.
    The maps directory's name is used as the results folder name.
    `history_rounds_max` is the number of past rounds shown to the agents.
    Set `verify_history_rounds` to test history-round counts from zero through
    `history_rounds_max`, using only actions=True, communication=True and
    chain-of-thought on/off.
    `configurations` restricts the (actions, cot, communication) triples run.

    Memory batches: with `memory_id`, results go to a separate
    `memory-<id>-<train|eval>-<timestamp>` subdirectory. `memory` (a LessonMemory)
    is shown to the agents; with `learn`, the coach (`coach_model`, default: the
    agents' model) reflects after every completed run and the memory is updated
    and saved to `memory_path`. Without `learn` the memory stays frozen.
    """
    if learn and (memory is None or memory_path is None):
        raise ValueError("learn=True needs a memory and a memory_path")
    if (memory is not None or learn) and not memory_id:
        raise ValueError("memory batches need a memory_id")
    models = _resolve_models(model_selection)
    if len(models) != 1:
        raise ValueError(
            "Select one LLM model at a time; multiple-model selections are not supported."
        )

    map_slug = _model_slug(map_name)
    maps_dir = Path(maps_directory).expanduser().resolve().name
    batch_dir = (
        Path(output_root).expanduser().resolve()
        / maps_dir
        / map_slug
        / _model_slug(models[0])
    )
    if verify_history_rounds:
        batch_id = datetime.now().strftime("%Y%m%dT%H%M%S.%f")
        batch_dir /= f"history-rounds-verification-{batch_id}"
    if memory_id:
        batch_id = datetime.now().strftime("%Y%m%dT%H%M%S.%f")
        batch_dir /= f"memory-{_model_slug(memory_id)}-{'train' if learn else 'eval'}-{batch_id}"
    batch_dir.mkdir(parents=True, exist_ok=False)

    _save_world(world, batch_dir)
    run_results_path = batch_dir / "run_results.csv"
    api_metrics_path = batch_dir / "api_metrics.csv"
    run_records: list[dict[str, object]] = []
    run_result_fields = [
        "run_id",
        "status",
        "show_available_actions",
        "chain_of_thoughts",
        "communication",
        "repetition",
        "history_rounds",
        "past_rounds_shown",
        "model_selection",
        "model",
        "seed",
        "run_directory",
        "history",
        "prompt_history",
        "api_calls",
        "run_results",
        "api_metrics",
        "n_agents",
        "n_gems",
        "n_lasers",
        "max_score",
        "round_limit",
        "n_rounds",
        "hit_round_limit",
        "gems_collected",
        "gems_total",
        "n_agents_exited",
        "n_agents_dead",
        "exit_rate",
        "score",
        "success",
        "parse_failure",
        "invalid_action_taken",
        "metrics_status",
        "failure_type",
        "failure_message",
        "memory_id",
        "memory_origin",
        "memory_learning",
        "memory_version",
        "n_lessons",
        "reflection_status",
    ]
    api_metrics_fields = [
        "run_id",
        "status",
        "show_available_actions",
        "chain_of_thoughts",
        "communication",
        "repetition",
        "history_rounds",
        "model_selection",
        "model",
        "seed",
        "run_directory",
        "api_call_count",
        "mean_total_duration",
        "mean_prompt_eval_count",
        "mean_eval_count",
        "duration_units",
        "failure_type",
        "failure_message",
    ]

    history_round_values = (
        range(history_rounds_max + 1)
        if verify_history_rounds
        else (history_rounds_max,)
    )
    # History-rounds verification only tests actions=True, communication=True,
    # with CoT on and off; the normal mode runs all 8 configurations.
    if configurations is None:
        configurations = (
            [(True, False, True), (True, True, True)]
            if verify_history_rounds
            else list(product((False, True), repeat=3))
        )
    for history_rounds, (
        show_available_actions,
        chain_of_thoughts,
        communication,
    ) in product(history_round_values, configurations):
        configuration = {
            "show_available_actions": show_available_actions,
            "chain_of_thoughts": chain_of_thoughts,
            "communication": communication,
        }
        configuration_slug = (
            f"actions-{int(show_available_actions)}_"
            f"cot-{int(chain_of_thoughts)}_"
            f"communication-{int(communication)}"
        )
        for model in models:
            for repetition in range(1, n_runs + 1):
                history_segment = (
                    f"history-{history_rounds}/" if verify_history_rounds else ""
                )
                run_id = (
                    f"{map_slug}/{_model_slug(model)}/{history_segment}"
                    f"{configuration_slug}/"
                    f"run-{repetition:02d}"
                )
                run_dir = batch_dir
                if verify_history_rounds:
                    run_dir /= f"history-{history_rounds}"
                run_dir = run_dir / configuration_slug / f"run-{repetition:02d}"
                run_dir.mkdir(parents=True, exist_ok=True)

                history_path = run_dir / "history.csv"
                prompt_history_path = run_dir / "prompt_history.csv"
                log_path = run_dir / "chat_log.csv"
                metadata: dict[str, object] = {
                    "map_name": map_name,
                    "configuration": configuration,
                    "repetition": repetition,
                    "history_rounds": history_rounds,
                    "model_selection": model_selection,
                    "model": model,
                    "seed": RUN_SEED,
                    "output_paths": {
                        "run_directory": str(run_dir),
                        "world": str(batch_dir / "world.txt"),
                        "history": str(history_path),
                        "prompt_history": str(prompt_history_path),
                        "api_calls": str(log_path),
                        "run_results": str(run_results_path),
                        "api_metrics": str(api_metrics_path),
                    },
                }

                run_record: dict[str, object] = {
                    "run_id": run_id,
                    "status": "failed",
                    "metadata": metadata,
                    "result": None,
                }

                # Memory state the agents see in this run (before any update from this run)
                memory_fields = {
                    "memory_id": memory_id,
                    "memory_origin": memory.origin if memory is not None else "",
                    "memory_learning": learn,
                    "memory_version": memory.version if memory is not None else "",
                    "n_lessons": len(memory.lessons) if memory is not None else 0,
                    "reflection_status": "",
                }
                lessons_block = memory.as_prompt_block() if memory is not None else ""

                try:
                    world.reset()
                    experiment = Environment(world,model,communication,show_available_actions,chain_of_thoughts,RUN_SEED,RUN_TEMPERATURE,lessons_block)
                   
                    result = experiment.run_experiment(
                        history_path=str(history_path),
                        prompt_history=str(prompt_history_path),
                        log_path=str(log_path),
                        n_hist_rounds=history_rounds,
                        limit_rounds=limit_rounds,
                    )
                except Exception as exc:
                    run_record["failure"] = {
                        "type": type(exc).__name__,
                        "message": str(exc),
                    }
                else:
                    run_record["status"] = "completed"
                    run_record["result"] = result
                    if learn:
                        # Runs ending on a parse failure or an invalid action say nothing
                        # about strategy: they are not reflected on.
                        if result["parse_failure"] or result["invalid_action_taken"]:
                            memory_fields["reflection_status"] = "skipped"
                        else:
                            reflection = learn_from_run(
                                experiment, result, memory, memory_path, run_id,
                                coach_model or model, max_ops,
                            )
                            memory_fields["reflection_status"] = (
                                "failed" if "error" in reflection else "completed"
                            )

                metrics_record: dict[str, object] = {
                    "run_id": run_id,
                    "metadata": metadata,
                }
                try:
                    metrics_record.update(_read_api_metrics(log_path))
                    metrics_record["status"] = "completed"
                except Exception as exc:
                    metrics_record.update(
                        {
                            "api_call_count": None,
                            "mean_total_duration": None,
                            "mean_prompt_eval_count": None,
                            "mean_eval_count": None,
                            "duration_units": "as recorded in the API-call log; no conversion applied",
                            "status": "failed",
                            "failure": {
                                "type": type(exc).__name__,
                                "message": str(exc),
                            },
                        }
                    )

                run_record["metrics_status"] = metrics_record["status"]
                result_values = run_record["result"] if isinstance(run_record["result"], dict) else {}
                failure = run_record.get("failure")
                failure = failure if isinstance(failure, dict) else {}

                run_csv_record = {
                    "run_id": run_id,
                    "status": run_record["status"],
                    "show_available_actions": show_available_actions,
                    "chain_of_thoughts": chain_of_thoughts,
                    "communication": communication,
                    "repetition": repetition,
                    "history_rounds": history_rounds,
                    # Set since the ChatAgent history fix: history_rounds = k shows exactly k past rounds.
                    # Older results lack this column (there, k showed k-1 past rounds and 0 showed all).
                    "past_rounds_shown": history_rounds,
                    "model_selection": model_selection,
                    "model": model,
                    "seed": RUN_SEED,
                    "run_directory": str(run_dir),
                    "history": str(history_path),
                    "prompt_history": str(prompt_history_path),
                    "api_calls": str(log_path),
                    "run_results": str(run_results_path),
                    "api_metrics": str(api_metrics_path),
                    "metrics_status": run_record["metrics_status"],
                    "failure_type": failure.get("type", ""),
                    "failure_message": failure.get("message", ""),
                }
                run_csv_record.update(memory_fields)
                run_csv_record.update(result_values)
                _append_csv(run_results_path, run_csv_record, run_result_fields)

                metrics_failure = metrics_record.get("failure")
                metrics_failure = (
                    metrics_failure if isinstance(metrics_failure, dict) else {}
                )
                api_csv_record = {
                    "run_id": run_id,
                    "status": metrics_record["status"],
                    "show_available_actions": show_available_actions,
                    "chain_of_thoughts": chain_of_thoughts,
                    "communication": communication,
                    "repetition": repetition,
                    "history_rounds": history_rounds,
                    "model_selection": model_selection,
                    "model": model,
                    "seed": RUN_SEED,
                    "run_directory": str(run_dir),
                    "api_call_count": metrics_record.get("api_call_count"),
                    "mean_total_duration": metrics_record.get("mean_total_duration"),
                    "mean_prompt_eval_count": metrics_record.get(
                        "mean_prompt_eval_count"
                    ),
                    "mean_eval_count": metrics_record.get("mean_eval_count"),
                    "duration_units": metrics_record.get("duration_units"),
                    "failure_type": metrics_failure.get("type", ""),
                    "failure_message": metrics_failure.get("message", ""),
                }
                _append_csv(api_metrics_path, api_csv_record, api_metrics_fields)
                run_records.append(run_record)

    return run_records


def analysis():
    """Analysis and plotting are intentionally out of scope for this runner."""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Run tests for each map file in the specified directory."
    )
    parser.add_argument(
        "maps_directory",
        nargs="?",
        type=Path,
        default=GENERATED_MAPS_DIR,
        help=f"directory containing map .txt files (default: {GENERATED_MAPS_DIR})",
    )
    parser.add_argument(
        "--limit-rounds",
        type=int,
        default=LIMIT_ROUNDS,
        help=f"maximum rounds per experiment (default: {LIMIT_ROUNDS})",
    )
    parser.add_argument(
        "--n-runs",
        type=int,
        default=N_RUNS,
        help=f"repetitions per configuration (default: {N_RUNS})",
    )
    parser.add_argument(
        "--verify-history-rounds",
        action="store_true",
        help="test history-round counts from 0 through --history-rounds",
    )
    parser.add_argument(
        "--history-rounds",
        type=int,
        default=HISTORY_ROUNDS,
        help=(
            "past rounds shown to the agents; with --verify-history-rounds, "
            f"the highest count tested (default: {HISTORY_ROUNDS})"
        ),
    )
    available_models = sorted(
        {model for model_group in MODELS.values() for model in model_group}
    )
    parser.add_argument(
        "--model",
        choices=available_models,
        default=DEFAULT_MODEL,
        help=f"LLM model to use (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--config",
        action="append",
        default=None,
        metavar="A,C,M",
        help=(
            "run only this (show_available_actions, chain_of_thoughts, communication) "
            "configuration, as 0/1 flags such as 1,1,1; repeat for several (default: all 8)"
        ),
    )
    parser.add_argument(
        "--maps",
        nargs="+",
        default=None,
        metavar="STEM",
        help="run only these maps of the directory, by file stem (e.g. world0 world1)",
    )
    parser.add_argument(
        "--memory",
        type=Path,
        default=None,
        help="lesson-memory JSON shown to the agents (created by --learn if missing)",
    )
    parser.add_argument(
        "--memory-id",
        default="",
        help=(
            "name of the memory condition; results go to a memory-<id>-<train|eval>-<time> "
            "subdirectory. Without --memory, this is a no-memory baseline batch (e.g. --memory-id none)"
        ),
    )
    parser.add_argument(
        "--learn",
        action="store_true",
        help="reflect after every run and update --memory (training phase)",
    )
    parser.add_argument(
        "--coach-model",
        default=None,
        help="model used for reflection (default: the agents' --model)",
    )
    args = parser.parse_args()
    configurations = None
    if args.config:
        configurations = []
        for value in args.config:
            flags = value.split(",")
            if len(flags) != 3 or any(flag not in ("0", "1") for flag in flags):
                parser.error(f"--config expects three 0/1 flags such as 1,1,1, got {value!r}")
            configurations.append(tuple(flag == "1" for flag in flags))
    if args.learn and args.memory is None:
        parser.error("--learn needs --memory")
    if (args.memory is not None or args.learn) and not args.memory_id:
        parser.error("--memory and --learn need --memory-id")
    if args.memory is not None and not args.learn and not args.memory.is_file():
        parser.error(f"memory file does not exist: {args.memory}")
    if args.memory_id and args.verify_history_rounds:
        parser.error("--memory-id cannot be combined with --verify-history-rounds")
    if args.limit_rounds < 1:
        parser.error("--limit-rounds must be a positive integer")
    if args.n_runs < 1:
        parser.error("--n-runs must be a positive integer")
    if args.history_rounds < 0:
        parser.error("--history-rounds must be zero or a positive integer")

    maps_directory = args.maps_directory.expanduser().resolve()
    if not maps_directory.is_dir():
        raise NotADirectoryError(f"Map directory does not exist: {maps_directory}")

    map_files = sorted(maps_directory.glob("*.txt"))
    if args.maps:
        missing = sorted(set(args.maps) - {path.stem for path in map_files})
        if missing:
            parser.error(f"maps not found in {maps_directory}: {', '.join(missing)}")
        # keep the order given on the command line (it is the training order with --learn)
        by_stem = {path.stem: path for path in map_files}
        map_files = [by_stem[stem] for stem in args.maps]
    if not map_files:
        raise FileNotFoundError(f"No map files found in {maps_directory}")

    # One memory object for the whole batch, so learning carries over from map to map
    memory = LessonMemory.load(args.memory) if args.memory is not None else None

    for map_path in map_files:
        world = LLE.from_file(str(map_path)).obs_type("layered").build()
        run_tests(
            world=world,
            map_name=map_path.stem,
            model_selection=args.model,
            maps_directory=maps_directory,
            limit_rounds=args.limit_rounds,
            verify_history_rounds=args.verify_history_rounds,
            n_runs=args.n_runs,
            history_rounds_max=args.history_rounds,
            configurations=configurations,
            memory=memory,
            memory_path=args.memory,
            memory_id=args.memory_id,
            learn=args.learn,
            coach_model=args.coach_model,
        )