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
additional repetitions. N_RUNS is the total number of sequential experiments
per selected model, distributed across the Boolean configurations.
"""

import csv
import math
import re
from datetime import datetime
from itertools import product
from pathlib import Path
from statistics import fmean

from ChatAgent import LLM_MODEL
from lle import LLE

from Environment import Environment


MODELS: dict[str, list[str]] = {
    "small": ["gpt-oss:20b-cloud"],
    "medium": ["gpt-oss:120b-cloud"],
    "large": ["glm-5.3-flash:cloud"],
}

N_RUNS = 8
DEFAULT_MODEL = "gpt-oss:120b-cloud"
MODEL_SELECTION = "default"
DEFAULT_MAP = LLE.from_file("maps/map_2A1G2L_interdependent.txt").obs_type("layered").build()
DEFAULT_MAP_NAME = "2A1G2L_interdependent"
HISTORY_ROUNDS = 5
RESULTS_ROOT = Path(__file__).resolve().parent / "results" / "test_runs"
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


def run_tests(world=DEFAULT_MAP,model_selection: str = MODEL_SELECTION,output_root: str | Path = RESULTS_ROOT,map_name: str = DEFAULT_MAP_NAME,) -> list[dict[str, object]]:
    """Run N_RUNS experiments per model, distributed across configurations.

    `world` must be an LLE environment, as returned by the documented
    `LLE.level(...).obs_type(...).build()` workflow.
    """
    models = _resolve_models(model_selection)
    unsupported_models = [model for model in models if model != LLM_MODEL]
   
    if unsupported_models:
        raise ValueError(
            "ChatAgent.makeApiCall currently uses the hard-coded model "
            f"{LLM_MODEL!r}; it cannot honor these selections: {unsupported_models}."
        )

    batch_id = datetime.now().strftime("%Y%m%dT%H%M%S.%f")
    map_slug = _model_slug(map_name)
    batch_dir = Path(output_root).expanduser().resolve() / map_slug / batch_id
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
        "model_selection",
        "model",
        "seed",
        "run_directory",
        "history",
        "prompt_history",
        "api_calls",
        "run_results",
        "api_metrics",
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
    ]
    api_metrics_fields = [
        "run_id",
        "status",
        "show_available_actions",
        "chain_of_thoughts",
        "communication",
        "repetition",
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

    configurations = list(product((False, True), repeat=3))
    runs_per_configuration, remaining_runs = divmod(N_RUNS, len(configurations))

    for configuration_index, (
        show_available_actions,
        chain_of_thoughts,
        communication,
    ) in enumerate(configurations):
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
        runs_for_configuration = runs_per_configuration + int(
            configuration_index < remaining_runs
        )

        for model in models:
            for repetition in range(1, runs_for_configuration + 1):
                run_id = (
                    f"{map_slug}/{_model_slug(model)}/{configuration_slug}/"
                    f"run-{repetition:02d}"
                )
                run_dir = (
                    batch_dir
                    / _model_slug(model)
                    / configuration_slug
                    / f"run-{repetition:02d}"
                )
                run_dir.mkdir(parents=True, exist_ok=False)

                history_path = run_dir / "history.csv"
                prompt_history_path = run_dir / "prompt_history.csv"
                log_path = run_dir / "chat_log.csv"
                metadata: dict[str, object] = {
                    "map_name": map_name,
                    "configuration": configuration,
                    "repetition": repetition,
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

                try:
                    world.reset()
                    experiment = Environment(world,model,communication,show_available_actions,chain_of_thoughts,RUN_SEED,RUN_TEMPERATURE)
                   
                    result = experiment.run_experiment(
                        history_path=str(history_path),
                        prompt_history=str(prompt_history_path),
                        log_path=str(log_path),
                        n_hist_rounds=HISTORY_ROUNDS,
                    )
                except Exception as exc:
                    run_record["failure"] = {
                        "type": type(exc).__name__,
                        "message": str(exc),
                    }
                else:
                    run_record["status"] = "completed"
                    run_record["result"] = result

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
    run_tests()
