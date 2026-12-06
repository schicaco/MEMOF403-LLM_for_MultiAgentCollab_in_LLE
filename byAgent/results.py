"""Run LLE episodes and persist raw results and per-step traces."""

from __future__ import annotations

import argparse
import itertools
import json
import os
import random
import re
import time
from pathlib import Path
from typing import Any, Iterable

from lle import LLE

from ChatAgent import LLM_MODEL
from Environment import Environment


# TODO: Fill these with model IDs and parameter counts verified from model cards.
# No parameter counts are assumed here. The existing project default is unclassified.
MODELS: dict[str, list[str]] = {
    "small": [],
    "medium": [],
    "large": [],
}
MAPS: list[int | str] = ["maps/map_2A1G1L.txt"]  # TODO: add other verified level numbers or map file paths.
N_RUNS = 1
DEFAULT_MODELS = [LLM_MODEL]
DEFAULT_OUT_DIR = Path("results")

RESULT_COLUMNS = (
    "model",
    "size_class",
    "map_label",
    "comm",
    "show_actions",
    "cot",
    "seed",
    "n_agents",
    "world_width",
    "world_height",
    "round_limit",
    "n_rounds",
    "hit_round_limit",
    "gems_collected",
    "gems_total",
    "n_agents_exited",
    "n_agents_dead",
    "success",
    "exit_rate",
    "score",
    "n_invalid_actions",
    "n_parse_failures",
    "n_messages",
    "n_llm_calls",
    "prompt_tokens",
    "completion_tokens",
    "wall_time_s",
    "status",
    "error_msg",
)


def build_env(map_spec: int | str):
    """Build a layered LLE environment and return it with a compact map label.

    Integer map specs select a standard level; strings are paths accepted by
    ``LLE.from_file``. A label identifies the map but is not a map difficulty score.
    """
    if isinstance(map_spec, bool):
        raise TypeError("map_spec must be an integer level or a map-file path.")
    if isinstance(map_spec, int):
        builder = LLE.level(map_spec)
        label = f"level{map_spec}"
    elif isinstance(map_spec, str):
        path = Path(map_spec)
        builder = LLE.from_file(str(path))
        label = path.stem
    else:
        raise TypeError("map_spec must be an integer level or a map-file path.")

    return builder.obs_type("layered").build(), label


def _size_class(model: str) -> str:
    for label, configured_models in MODELS.items():
        if model in configured_models:
            return label
    return "unclassified"


def _slug(value: Any) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", str(value)).strip("-") or "item"


def _trace_file(
    trace_dir: Path,
    model: str,
    map_label: str,
    communication: bool,
    show_actions: bool,
    cot: bool,
    seed: int,
    attempt: int,
) -> Path:
    trace_name = (
        f"{_slug(model)}_{_slug(map_label)}_comm{int(communication)}_"
        f"actions{int(show_actions)}_cot{int(cot)}_seed{seed}_attempt{attempt}.jsonl"
    )
    return trace_dir / trace_name


def run_single(
    model: str,
    map_spec: int | str,
    communication: bool = True,
    show_actions: bool = True,
    cot: bool = False,
    seed: int = 0,
    max_retries: int = 3,
    *,
    trace_dir: str | os.PathLike[str] | None = None,
    size_class: str | None = None,
) -> dict[str, Any]:
    """Run one model/map episode and return one raw metrics row.

    ``success`` means every agent reached an exit without a death; it is a
    supplementary binary outcome, not the LLE paper's score or exit rate. Failed
    runs are ``status="error"`` and must not be interpreted as agent failures.
    ``max_retries`` counts retries after the first attempt.
    """
    if max_retries < 0:
        raise ValueError("max_retries must be non-negative.")
    if not isinstance(seed, int):
        raise TypeError("seed must be an integer.")

    start = time.monotonic()
    map_label = Path(map_spec).stem if isinstance(map_spec, str) else f"level{map_spec}"
    class_label = size_class or _size_class(model)
    row: dict[str, Any] = {
        "model": model,
        "size_class": class_label,
        "map_label": map_label,
        "map_spec": str(map_spec),
        "comm": bool(communication),
        "show_actions": bool(show_actions),
        "cot": bool(cot),
        "seed": seed,
        "n_agents": None,
        "world_width": None,
        "world_height": None,
        "round_limit": None,
        "n_rounds": 0,
        "hit_round_limit": False,
        "gems_collected": None,
        "gems_total": None,
        "n_agents_exited": None,
        "n_agents_dead": None,
        "success": None,
        "exit_rate": None,
        "score": None,
        "n_invalid_actions": 0,
        "n_parse_failures": 0,
        "n_messages": 0,
        "n_llm_calls": 0,
        "prompt_tokens": None,
        "completion_tokens": None,
        "wall_time_s": None,
        "status": "error",
        "error_msg": None,
        "trace_path": None,
    }

    output_trace_dir = Path(trace_dir) if trace_dir is not None else DEFAULT_OUT_DIR / "traces"
    output_trace_dir.mkdir(parents=True, exist_ok=True)
    last_error: Exception | None = None
    calls_across_attempts = 0
    parse_failures_across_attempts = 0
    invalid_actions_across_attempts = 0
    messages_across_attempts = 0

    for attempt in range(max_retries + 1):
        env = None
        trace_path = _trace_file(
            output_trace_dir,
            model,
            map_label,
            communication,
            show_actions,
            cot,
            seed,
            attempt + 1,
        )
        try:
            raw_env, map_label = build_env(map_spec)
            row["map_label"] = map_label
            env = Environment(
                raw_env,
                model=model,
                communication=communication,
                show_available_actions=show_actions,
                chain_of_thought=cot,
                seed=seed,
            )
            row.update(
                {
                    "n_agents": raw_env.n_agents,
                    "world_width": raw_env.world.width,
                    "world_height": raw_env.world.height,
                    "round_limit": raw_env.world.width * raw_env.world.height // 2,
                }
            )
            episode = env.run_experiment(
                history_path=None,
                prompt_history=None,
                trace_path=str(trace_path),
                log_path=None,
            )
            row.update(episode)
            row["n_llm_calls"] += calls_across_attempts
            row["n_parse_failures"] += parse_failures_across_attempts
            row["n_invalid_actions"] += invalid_actions_across_attempts
            row["n_messages"] += messages_across_attempts
            row["status"] = "ok"
            row["error_msg"] = None
            row["trace_path"] = str(trace_path)
            break
        except Exception as exc:
            last_error = exc
            if env is not None:
                calls_across_attempts += env.n_llm_calls
                parse_failures_across_attempts += env.n_parse_failures
                invalid_actions_across_attempts += env.n_invalid_actions
                messages_across_attempts += env.n_messages
                row.update(
                    {
                        "n_rounds": env.n_rounds,
                        "n_invalid_actions": env.n_invalid_actions,
                        "n_parse_failures": env.n_parse_failures,
                        "n_messages": env.n_messages,
                        "n_llm_calls": env.n_llm_calls,
                        "prompt_tokens": env.prompt_tokens or None,
                        "completion_tokens": env.completion_tokens or None,
                    }
                )
                row["n_llm_calls"] += calls_across_attempts - env.n_llm_calls
                row["n_parse_failures"] += (
                    parse_failures_across_attempts - env.n_parse_failures
                )
                row["n_invalid_actions"] += (
                    invalid_actions_across_attempts - env.n_invalid_actions
                )
                row["n_messages"] += messages_across_attempts - env.n_messages
            row["error_msg"] = f"{type(exc).__name__}: {exc}"
            row["trace_path"] = str(trace_path) if trace_path.exists() else None
            if attempt < max_retries:
                time.sleep(min(0.5 * (2**attempt), 8.0))

    row["wall_time_s"] = time.monotonic() - start
    if last_error is not None and row["status"] == "error":
        row["error_msg"] = f"{type(last_error).__name__}: {last_error}"
    return row


def _append_jsonl(out_path: str | os.PathLike[str], row: dict[str, Any]) -> None:
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as output:
        output.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
        output.flush()
        os.fsync(output.fileno())


def run_condition(
    model: str,
    map_spec: int | str,
    communication: bool,
    show_actions: bool,
    cot: bool,
    n_runs: int = 10,
    seeds: Iterable[int] | None = None,
    out_path: str | os.PathLike[str] = DEFAULT_OUT_DIR / "raw_results.jsonl",
    *,
    trace_dir: str | os.PathLike[str] | None = None,
    size_class: str | None = None,
    max_retries: int = 3,
) -> list[dict[str, Any]]:
    """Run a condition and append each completed row immediately to JSONL.

    The returned rows include errors; they are not counted as agent failures.
    """
    if n_runs < 0:
        raise ValueError("n_runs must be non-negative.")
    run_seeds = list(range(n_runs)) if seeds is None else list(seeds)
    if len(run_seeds) != n_runs:
        raise ValueError("seeds must contain exactly n_runs entries.")

    rows = []
    for run_seed in run_seeds:
        row = run_single(
            model,
            map_spec,
            communication,
            show_actions,
            cot,
            seed=run_seed,
            max_retries=max_retries,
            trace_dir=trace_dir,
            size_class=size_class,
        )
        _append_jsonl(out_path, row)
        rows.append(row)
    return rows


def _load_existing_keys(path: Path) -> set[tuple[Any, ...]]:
    keys: set[tuple[Any, ...]] = set()
    if not path.exists():
        return keys
    with path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSONL in {path} at line {line_number}: {exc}"
                ) from exc
            keys.add(
                (
                    row.get("model"),
                    row.get("map_spec", row.get("map_label")),
                    row.get("comm"),
                    row.get("show_actions"),
                    row.get("cot"),
                    row.get("seed"),
                )
            )
    return keys


def run_grid(
    models: Iterable[str],
    maps: Iterable[int | str],
    comms: Iterable[bool] = (True, False),
    actions: Iterable[bool] = (True, False),
    cots: Iterable[bool] = (False, True),
    n_runs: int = 10,
    resume: bool = True,
    shuffle: bool = True,
    out_dir: str | os.PathLike[str] = DEFAULT_OUT_DIR,
    *,
    max_retries: int = 3,
) -> list[dict[str, Any]]:
    """Run the Cartesian product, optionally interleaving conditions and resuming.

    The resume key is model, map spec, communication, action visibility, CoT, and
    seed. This schedule does not randomize model outputs beyond the supplied seeds.
    """
    if n_runs < 0:
        raise ValueError("n_runs must be non-negative.")
    models, maps = list(models), list(maps)
    comms, actions, cots = list(comms), list(actions), list(cots)
    out_path = Path(out_dir) / "raw_results.jsonl"
    trace_dir = Path(out_dir) / "traces"
    existing = _load_existing_keys(out_path) if resume else set()
    schedule = []
    for model, map_spec, communication, show_actions, cot, seed in itertools.product(
        models, maps, comms, actions, cots, range(n_runs)
    ):
        key = (
            model,
            str(map_spec),
            bool(communication),
            bool(show_actions),
            bool(cot),
            seed,
        )
        if key in existing:
            continue
        schedule.append((model, map_spec, communication, show_actions, cot, seed))
    if shuffle:
        random.Random(0).shuffle(schedule)

    rows = []
    for model, map_spec, communication, show_actions, cot, seed in schedule:
        row = run_single(
            model,
            map_spec,
            communication,
            show_actions,
            cot,
            seed=seed,
            max_retries=max_retries,
            trace_dir=trace_dir,
        )
        _append_jsonl(out_path, row)
        rows.append(row)
    return rows


def _models_from_args(model_args: list[str] | None, size_args: list[str] | None):
    if model_args:
        selected = [(model, _size_class(model)) for model in model_args]
    elif size_args:
        selected = [
            (model, size_class)
            for size_class in size_args
            for model in MODELS.get(size_class, [])
        ]
    else:
        configured = [
            (model, size_class)
            for size_class, class_models in MODELS.items()
            for model in class_models
        ]
        selected = configured or [(model, _size_class(model)) for model in DEFAULT_MODELS]
    return selected


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", nargs="+", help="Model IDs to run.")
    parser.add_argument(
        "--size-classes",
        nargs="+",
        choices=tuple(MODELS),
        help="Select model IDs from configured size classes.",
    )
    parser.add_argument("--maps", nargs="+", help="Level numbers or map-file paths.")
    parser.add_argument("--n-runs", type=int, default=N_RUNS)
    for arg_name, dest in (
        ("comm", "comms"),
        ("actions", "actions"),
        ("cot", "cots"),
    ):
        group = parser.add_mutually_exclusive_group()
        group.add_argument(f"--{arg_name}", dest=dest, action="append_const", const=True)
        group.add_argument(f"--no-{arg_name}", dest=dest, action="append_const", const=False)
    parser.add_argument("--dry-run", action="store_true", help="Print run and call limits without calling an LLM.")
    parser.add_argument("--resume", action="store_true", default=True)
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    return parser


def main(argv: list[str] | None = None) -> None:
    args = _build_parser().parse_args(argv)
    if args.n_runs < 0:
        raise SystemExit("--n-runs must be non-negative.")

    selected_models = _models_from_args(args.models, args.size_classes)
    selected_maps: list[int | str] = list(MAPS)
    if args.maps:
        selected_maps = []
        for value in args.maps:
            try:
                selected_maps.append(int(value))
            except ValueError:
                selected_maps.append(value)
    comms = tuple(args.comms) if args.comms else (True, False)
    actions = tuple(args.actions) if args.actions else (True, False)
    cots = tuple(args.cots) if args.cots else (False, True)

    n_conditions = (
        len(selected_models)
        * len(selected_maps)
        * len(comms)
        * len(actions)
        * len(cots)
    )
    n_runs = n_conditions * args.n_runs
    max_calls = 0
    for map_spec in selected_maps:
        raw_env, _ = build_env(map_spec)
        round_limit = raw_env.world.width * raw_env.world.height // 2
        max_calls += raw_env.n_agents * round_limit
    max_calls *= (
        len(selected_models) * len(comms) * len(actions) * len(cots) * args.n_runs
    )

    print(f"Models: {[model for model, _ in selected_models]}")
    print(f"Maps: {selected_maps}")
    print(f"Conditions: {n_conditions}; runs: {n_runs}")
    print(f"Maximum LLM calls at the round caps: {max_calls}")
    print("Actual calls depend on episode length and agents already at exits.")
    if args.dry_run:
        return

    output_dir = Path(args.out_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for model, size_class in selected_models:
        run_grid(
            [model],
            selected_maps,
            comms=comms,
            actions=actions,
            cots=cots,
            n_runs=args.n_runs,
            resume=args.resume,
            out_dir=output_dir,
        )
        # Preserve configured labels without asserting unverified parameter counts.
        if size_class != _size_class(model):
            print(f"Configured size class for {model}: {size_class}")


if __name__ == "__main__":
    main()
