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

from tests.tests_configs import RUN_RESULT_FIELDS, API_METRICS_FIELDS
from src.Environment import Environment
from src.LessonMemory import MAX_OPS, Coach, LessonMemory


# Default parameters for the test runs
N_RUNS = 4
LIMIT_ROUNDS = 20
HISTORY_ROUNDS = 2

# LLM model 
DEFAULT_MODEL = "gpt-oss:120b-cloud"

# Directories for maps and results
DEFAULT_MAP = LLE.level(6).obs_type("layered").build()
DEFAULT_MAP_NAME = "2A1G2L_interdependent"
RESULTS_ROOT = Path(__file__).resolve().parent / "results" 
GENERATED_MAPS_DIR = (Path(__file__).resolve().parents[1]/ "maps" / "generated_maps" / "2A1L_interdependent")

# Seed and temperature for the LLM API calls
RUN_SEED = None 
RUN_TEMPERATURE: float | None = None

_API_METRICS = ("total_duration", "prompt_eval_count", "eval_count")


def _path_safe(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("_")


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
    model: str = DEFAULT_MODEL,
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
    history_rounds_only: bool = False,
) -> list[dict[str, object]]:
   
    """Run each Boolean configuration `n_runs` times with the LLM `model`.

    `world` must be an LLE environment, as returned by the documented
    `LLE.level(...).obs_type(...).build()` workflow.
    The maps directory's name is used as the results folder name.
    `history_rounds_max` is the number of past rounds shown to the agents.
    Set `verify_history_rounds` to test history-round counts from zero through
    `history_rounds_max`, using only actions=True, communication=True and
    chain-of-thought on/off. With `history_rounds_only` as well, only the
    single count `history_rounds_max` is tested (in its own verification batch).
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
    if history_rounds_only and not verify_history_rounds:
        raise ValueError("history_rounds_only needs verify_history_rounds")

    coach = None 
    if learn:
        coach = Coach(coach_model or model, max_ops)

    map_folder = _path_safe(map_name) # ex: world0, world1, etc.
    model_folder = _path_safe(model)
    maps_family_folder = Path(maps_directory).expanduser().resolve().name # ex : 2A1L_interdependent, 2A1L1G_cooperative, etc.
    
    # The batch directory is where all results for this map, model, and memory condition go.
    batch_dir = ( Path(output_root).expanduser().resolve() / maps_family_folder / map_folder / model_folder)

    if verify_history_rounds:
        batch_id = datetime.now().strftime("%Y%m%dT%H%M%S.%f")
        batch_dir /= f"history-rounds-verification-{batch_id}"
    if memory_id:
        batch_id = datetime.now().strftime("%Y%m%dT%H%M%S.%f")
        batch_dir /= f"memory-{_path_safe(memory_id)}-{'train' if learn else 'eval'}-{batch_id}"
    if not verify_history_rounds and not memory_id:
        # Configuration-comparison batch (all 8 or the --config subset)
        batch_dir /= "configurations"
    batch_dir.mkdir(parents=True, exist_ok=False)

    _save_world(world, batch_dir)
    run_results_path = batch_dir / "run_results.csv"
    api_metrics_path = batch_dir / "api_metrics.csv"
    run_records: list[dict[str, object]] = []

    run_result_fields = RUN_RESULT_FIELDS
    api_metrics_fields = API_METRICS_FIELDS


    history_round_values = ( range(history_rounds_max + 1) if verify_history_rounds and not history_rounds_only  else (history_rounds_max,)    )

    # History-rounds verification only tests actions=True, communication=True,
    # with CoT on and off; the normal mode runs all 8 configurations.
    if configurations is None:
        if verify_history_rounds:
            configurations = [(True, False, True), (True, True, True)]
        else:
            configurations = list(product((False, True), repeat=3))


    for history_rounds in history_round_values:
        for show_available_actions, chain_of_thoughts, communication in configurations:
            
            configuration = {"show_available_actions": show_available_actions,"chain_of_thoughts": chain_of_thoughts,"communication": communication}
            
            configuration_folder = (f"actions-{int(show_available_actions)}_" f"cot-{int(chain_of_thoughts)}_" f"communication-{int(communication)}") #ex : actions-1_cot-0_communication-1
            
            for repetition in range(1, n_runs + 1):

                history_segment = ""
                if verify_history_rounds:
                    history_segment = f"history-{history_rounds}/"

                run_id = (
                    f"{map_folder}/{model_folder}/{history_segment}"
                    f"{configuration_folder}/"
                    f"run-{repetition:02d}"
                )

                run_dir = batch_dir
                if verify_history_rounds:
                    run_dir /= f"history-{history_rounds}"

                run_dir = run_dir / configuration_folder / f"run-{repetition:02d}"
                run_dir.mkdir(parents=True, exist_ok=True)

                history_path = run_dir / "history.csv"
                prompt_history_path = run_dir / "prompt_history.csv"
                log_path = run_dir / "chat_log.csv"
                
                metadata: dict[str, object] = {
                    "map_name": map_name,
                    "configuration": configuration,
                    "repetition": repetition,
                    "history_rounds": history_rounds,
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

                lessons_block = ""
                if memory is not None: 
                    lessons_block = memory.as_prompt_block()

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
                            reflection = coach.learn_from_run(
                                experiment, result, memory, memory_path, run_id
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Run tests for each map file in the specified directory."
    )
    parser.add_argument("maps_directory",
        nargs="?",
        type=Path,
        default=GENERATED_MAPS_DIR,
        help=f"directory containing map .txt files (default: {GENERATED_MAPS_DIR})",
    )
    parser.add_argument("--limit-rounds",
        type=int,
        default=LIMIT_ROUNDS,
        help=f"maximum rounds per experiment (default: {LIMIT_ROUNDS})",
    )
    parser.add_argument("--n-runs",
        type=int,
        default=N_RUNS,
        help=f"repetitions per configuration (default: {N_RUNS})",
    )
    parser.add_argument("--verify-history-rounds",
        action="store_true",
        help="test history-round counts from 0 through --history-rounds",
    )
    parser.add_argument("--history-rounds",
        type=int,
        default=HISTORY_ROUNDS,
        help=(
            "past rounds shown to the agents; with --verify-history-rounds, "
            f"the highest count tested (default: {HISTORY_ROUNDS})"
        ),
    )
    parser.add_argument("--history-rounds-only",
        action="store_true",
        help=(
            "with --verify-history-rounds, test only the --history-rounds count "
            "(not 0 through it), in a new verification batch"
        ),
    )
    parser.add_argument("--model",
        default=DEFAULT_MODEL,
        help=f"Ollama model used by every agent (default: {DEFAULT_MODEL})",
    )
    parser.add_argument("--config",
        action="append",
        default=None,
        metavar="A,C,M",
        help=(
            "run only this (show_available_actions, chain_of_thoughts, communication) "
            "configuration, as 0/1 flags such as 1,1,1; repeat for several (default: all 8)"
        ),
    )
    parser.add_argument("--maps",
        nargs="+",
        default=None,
        metavar="STEM",
        help="run only these maps of the directory, by file stem (e.g. world0 world1)",
    )
    parser.add_argument("--memory",
        type=LessonMemory.resolve_path,
        default=None,
        help=(
            "lesson-memory JSON shown to the agents (created by --learn if missing); "
            "a bare name means tests/memories/<name>.json"
        ),
    )
    parser.add_argument("--memory-id",
        default="",
        help=(
            "name of the memory condition; results go to a memory-<id>-<train|eval>-<time> "
            "subdirectory. Without --memory, this is a no-memory baseline batch (e.g. --memory-id none)"
        ),
    )
    parser.add_argument("--learn",
        action="store_true",
        help="reflect after every run and update --memory (training phase)",
    )
    parser.add_argument("--coach-model",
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
    if args.history_rounds_only and not args.verify_history_rounds:
        parser.error("--history-rounds-only needs --verify-history-rounds")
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
            model=args.model,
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
            history_rounds_only=args.history_rounds_only,
        )