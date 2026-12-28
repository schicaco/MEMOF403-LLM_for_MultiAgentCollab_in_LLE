"""Offline checks for src/LessonMemory.py. No API calls: the agents and the coach get canned replies.

Run from the repo root after changing LessonMemory.py:
    .env/bin/python tests/check_memory_offline.py

Everything is written to a temporary directory, removed at the end. Exit code 1 if a check fails.
"""

import contextlib
import io
import json
import sys
import tempfile
import traceback
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
from lle import LLE

import src.ChatAgent as chat_agent_module
from src.Environment import Environment
from src.LessonMemory import MEMORIES_DIR, Coach, Lesson, LessonMemory

MAP_PATH = ROOT / "maps" / "generated_maps" / "2A1L1G_cooperative" / "world0.txt"
RUN_ID = "world0/fake/actions-1_cot-0_communication-1/run-01"


# --- fake LLM replies ---------------------------------------------------------------

class _FakePart(dict):
    def __getattr__(self, key):
        return self.get(key)


class _FakeAgentClient:
    """Replaces ollama.Client in ChatAgent: every agent stays put and says hello."""

    def chat(self, model, **kwargs):
        yield _FakePart(
            message={"content": "Reasoning: test.\nAction selection: STAY\nMessage to Team: hello"},
            total_duration=1, load_duration=0, prompt_eval_count=1, prompt_eval_duration=None,
            eval_count=1, eval_duration=None, done=True,
        )


def _fake_coach(reply):
    """A Coach whose LLM call returns `reply` (a dict) and remembers the prompt it got."""
    coach = Coach("fake-coach", max_ops=4)
    coach.prompts = []

    def make_api_call_json(system, user, schema):
        coach.prompts.append(user)
        response = types.SimpleNamespace(prompt_eval_count=10, eval_count=5, total_duration=7)
        return reply, response

    coach.make_api_call_json = make_api_call_json
    return coach


def _play_short_episode(out_dir, n_rounds=3):
    """A real LLE episode on MAP_PATH with the fake agents. Returns (environment, result)."""
    chat_agent_module.Client = _FakeAgentClient
    world = LLE.from_file(str(MAP_PATH)).obs_type("layered").build()
    world.reset()
    env = Environment(world, "fake", True, True, False, 0, 0.0, "")
    with contextlib.redirect_stdout(io.StringIO()):  # run_experiment prints a lot
        result = env.run_experiment(
            str(out_dir / "history.csv"), str(out_dir / "prompt_history.csv"),
            str(out_dir / "chat_log.csv"), 5, n_rounds,
        )
    return env, result


def _memory(*specs, max_lessons=15):
    """Memory from (id, text, support) tuples."""
    lessons = [Lesson(i, text, support, [f"ADD:seed"]) for i, text, support in specs]
    next_id = max((i for i, _, _ in specs), default=0) + 1
    return LessonMemory(lessons, next_id, 0, max_lessons)


# --- checks ---------------------------------------------------------------------------

def check_apply_operations(tmp):
    memory = _memory((1, "one", 1), (2, "two", 2), (3, "three", 1))
    applied, rejected = memory.apply(
        [
            {"op": "ADD", "text": "four"},
            {"op": "EDIT", "id": 2, "text": "two (edited)"},
            {"op": "AGREE", "id": 2},
            {"op": "DISAGREE", "id": 1},  # support 1 -> 0: lesson 1 disappears
        ],
        "run-A",
    )
    assert len(applied) == 4 and rejected == [], (applied, rejected)
    by_id = {l.id: l for l in memory.lessons}
    assert sorted(by_id) == [2, 3, 4], sorted(by_id)
    assert by_id[2].text == "two (edited)" and by_id[2].support == 3
    assert by_id[2].sources[-2:] == ["EDIT:run-A", "AGREE:run-A"], by_id[2].sources
    assert by_id[4].support == 1 and by_id[4].sources == ["ADD:run-A"]
    assert memory.next_id == 5 and memory.version == 1

    applied, rejected = memory.apply([{"op": "REMOVE", "id": 3}, {"op": "AGREE", "id": 3}], "run-B")
    assert [l.id for l in memory.lessons] == [2, 4]
    assert rejected == [{"op": "AGREE", "id": 3}], "an op on a lesson removed earlier in the list is rejected"


def check_apply_rejections(tmp):
    memory = _memory((1, "one", 1), (2, "two", 1), max_lessons=2)
    applied, rejected = memory.apply(
        [
            {"op": "ADD", "text": "full"},     # list is full
            {"op": "AGREE", "id": 99},         # unknown id
            {"op": "EDIT", "id": 1},           # no text
            {"op": "JUMP", "id": 1},           # unknown op
            "not a dict",
        ],
        "run-C",
        max_ops=10,
    )
    assert applied == [] and len(rejected) == 5, (applied, rejected)
    assert memory.version == 1, "version counts reflections, even when nothing is applied"

    applied, rejected = memory.apply([{"op": "AGREE", "id": 1}] * 6, "run-D", max_ops=4)
    assert len(applied) == 4 and rejected == [], "ops beyond max_ops are dropped, not rejected"


def check_prompt_blocks(tmp):
    assert LessonMemory().as_prompt_block() == "", "empty memory must leave the agents' prompt unchanged"
    assert LessonMemory().as_coach_list() == "(none yet)"
    memory = _memory((1, "low", 1), (2, "high", 5), (3, "mid", 3))
    block = memory.as_prompt_block()
    assert block.index("- high") < block.index("- mid") < block.index("- low"), block
    assert "support" not in block and "[2]" not in block, "players must not see ids or support"
    assert memory.as_coach_list().splitlines()[1] == "[2] (support 5) high"


def check_save_load_and_paths(tmp):
    memory = _memory((1, "one", 2), (4, "four", 1))
    memory.version, memory.origin = 7, "rules-only"
    path = tmp / "mem.json"
    memory.save(path)
    loaded = LessonMemory.load(path)
    assert [vars(l) for l in loaded.lessons] == [vars(l) for l in memory.lessons]
    assert (loaded.next_id, loaded.version, loaded.max_lessons, loaded.origin) == (5, 7, 15, "rules-only")
    assert LessonMemory.load(tmp / "missing.json").lessons == []

    assert MEMORIES_DIR == ROOT / "tests" / "memories", MEMORIES_DIR
    assert LessonMemory.resolve_path("x") == MEMORIES_DIR / "x.json"
    assert LessonMemory.resolve_path("x.json") == MEMORIES_DIR / "x.json"
    assert LessonMemory.resolve_path("some/dir/x.json") == Path("some/dir/x.json")
    assert LessonMemory.snapshot_path(path, 3) == tmp / "snapshots" / "mem_v003.json"
    assert LessonMemory.reflections_log_path(path) == tmp / "mem.reflections.jsonl"


def check_learn_from_run(tmp):
    env, result = _play_short_episode(tmp)
    assert result["n_rounds"] == 3 and not result["parse_failure"], result

    memory, memory_path = LessonMemory(), tmp / "learned.json"
    coach = _fake_coach({"analysis": "ok", "operations": [{"op": "ADD", "text": "Lesson A"}, {"op": "AGREE", "id": 99}]})
    log = coach.learn_from_run(env, result, memory, memory_path, RUN_ID)

    assert "error" not in log, log.get("error")
    assert log["applied"] == [{"op": "ADD", "text": "Lesson A"}] and log["rejected"] == [{"op": "AGREE", "id": 99}]
    assert (log["version_before"], log["version_after"], log["n_lessons"]) == (0, 1, 1)
    assert memory.lessons[0].sources == [f"ADD:{RUN_ID}"]

    assert LessonMemory.load(memory_path).version == 1
    assert LessonMemory.snapshot_path(memory_path, 1).is_file()
    lines = LessonMemory.reflections_log_path(memory_path).read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1 and json.loads(lines[0])["run_id"] == RUN_ID

    prompt = coach.prompts[0]
    for expected in ("Round 1:", "Round 3:", "Alpha at", "Omega at", 'Message: "hello"', "Final positions:", "(none yet)"):
        assert expected in prompt, f"{expected!r} missing from the coach prompt"


def check_failed_reflection(tmp):
    env, result = _play_short_episode(tmp)
    memory, memory_path = _memory((1, "one", 1)), tmp / "failing.json"
    coach = _fake_coach({"analysis": "no operations key"})
    log = coach.learn_from_run(env, result, memory, memory_path, RUN_ID)

    assert log.get("error", "").startswith("ValueError"), log
    assert memory.version == 0 and len(memory.lessons) == 1, "a failed reflection must not change the memory"
    assert not memory_path.exists() and not (tmp / "snapshots").exists(), "nothing saved on failure"
    assert "error" in json.loads(LessonMemory.reflections_log_path(memory_path).read_text(encoding="utf-8"))


def check_offline_learning(tmp):
    """Replay saved episodes from tests/results and learn from them with a fake coach."""
    import src.offline_learning as offline

    pattern = str(ROOT / "tests" / "results" / "2A1L1G_cooperative" / "world0" / "gpt-oss_120b-cloud" / "configurations")
    episodes = offline.find_episodes(pattern, config="1,0,1")
    assert episodes, f"no saved episode found under {pattern}"
    assert all(offline.as_bool(row.communication) for _, row in episodes), "--config filter not applied"

    experiment, result = offline.replay_episode(*episodes[0])
    row = episodes[0][1]
    assert result["n_rounds"] == row.n_rounds and result["gems_collected"] == row.gems_collected
    assert len(experiment.beam_trace) == result["n_rounds"] + 1, "one beam state per round, plus the start"

    reply = {"analysis": "ok", "operations": [{"op": "ADD", "text": "Offline lesson"}]}
    original_coach = offline.Coach
    offline.Coach = lambda model, max_ops: _fake_coach(reply)  # no API call
    try:
        memory = offline.train_offline(str(tmp / "offline.json"), pattern, config="1,0,1", limit=2)
    finally:
        offline.Coach = original_coach
    assert memory.version == 2 and memory.origin == "offline"
    assert memory.lessons[0].sources[0].startswith("ADD:2A1L1G_cooperative/world0/"), memory.lessons[0].sources
    assert LessonMemory.load(tmp / "offline.json").version == 2
    assert (tmp / "snapshots" / "offline_v002.json").is_file()


def check_offline_pairs(tmp):
    """Failure/success pairs: matched within one map and configuration, each episode used once, pair prompt."""
    import src.offline_learning as offline

    pattern = str(ROOT / "tests" / "results" / "2A1L1G_cooperative" / "world[0-4]" / "gpt-oss_120b-cloud"
                  / "configurations")
    episodes = offline.find_episodes(pattern, config="1,0,1")
    pairs = offline.make_pairs(episodes)
    assert pairs, "no failure/success pair found"
    used = [(str(b), int(r.repetition)) for pair in pairs for b, r in pair]
    assert len(used) == len(set(used)), "an episode is used in two pairs"
    for (b_f, r_f), (b_s, r_s) in pairs:
        assert b_f == b_s and offline.config_folder(r_f) == offline.config_folder(r_s), "pair across maps/configs"
        assert not offline.as_bool(r_f.success) and offline.as_bool(r_s.success), "pair is not failure then success"
    for (b, c), group in pd.DataFrame([(str(b), offline.config_folder(r), offline.as_bool(r.success))
                                       for b, r in episodes], columns=["b", "c", "s"]).groupby(["b", "c"]):
        expected = min(group.s.sum(), (~group.s).sum())
        assert sum(str(f[0]) == b for f, _ in pairs) == expected, f"{b}: wrong number of pairs"

    reply = {"analysis": "B moved on as soon as the beam was blocked", "operations": [{"op": "ADD", "text": "Pair lesson"}]}
    coaches = []
    original_coach = offline.Coach
    offline.Coach = lambda model, max_ops: coaches.append(_fake_coach(reply)) or coaches[-1]  # no API call
    try:
        memory = offline.train_offline(str(tmp / "pairs.json"), pattern, config="1,0,1", limit=2, pairs=True)
    finally:
        offline.Coach = original_coach
    assert memory.version == 2 and memory.origin == "offline-pairs"
    assert "-vs-run-" in memory.lessons[0].sources[0], memory.lessons[0].sources
    prompt = coaches[0].prompts[0]
    assert "GAME A (failed)" in prompt and "GAME B (succeeded)" in prompt and prompt.count("Round 1:") == 2
    log = json.loads(LessonMemory.reflections_log_path(tmp / "pairs.json").read_text(encoding="utf-8").splitlines()[0])
    assert log["pair"] is True and "error" not in log, log.get("error")

    # --paired-only: single-game training on exactly the episodes used in the pairs
    offline.Coach = lambda model, max_ops: coaches.append(_fake_coach(reply)) or coaches[-1]
    try:
        single = offline.train_offline(str(tmp / "single.json"), pattern, config="1,0,1", paired_only=True)
    finally:
        offline.Coach = original_coach
    logged = {json.loads(line)["run_id"] for line in
              LessonMemory.reflections_log_path(tmp / "single.json").read_text(encoding="utf-8").splitlines()}
    assert logged == {offline.episode_id(b, r) for pair in pairs for b, r in pair}, "not the paired episodes"
    assert single.version == 2 * len(pairs) and single.origin == "offline"


CHECKS = [
    check_apply_operations,
    check_apply_rejections,
    check_prompt_blocks,
    check_save_load_and_paths,
    check_learn_from_run,
    check_failed_reflection,
    check_offline_learning,
    check_offline_pairs,
]


def main():
    """Run every check, each in its own temporary directory."""
    n_failed = 0
    for check in CHECKS:
        with tempfile.TemporaryDirectory() as tmp:
            try:
                check(Path(tmp))
                print(f"PASS  {check.__name__}")
            except Exception:  # noqa: BLE001 - report every check, then exit 1
                n_failed += 1
                print(f"FAIL  {check.__name__}")
                traceback.print_exc()
    print(f"\n{len(CHECKS) - n_failed}/{len(CHECKS)} checks passed")
    return 1 if n_failed else 0


if __name__ == "__main__":
    sys.exit(main())
