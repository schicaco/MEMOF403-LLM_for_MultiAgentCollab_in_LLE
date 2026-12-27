"""Cross-episode lesson memory, maintained by a "coach" LLM (ExpeL-style insight list).

After a training episode, the coach reads a summary of the game and the current lessons,
and returns operations (ADD / EDIT / AGREE / DISAGREE / REMOVE) that are applied here.
The lessons are inserted into the agents' background prompt in later episodes.

Control condition: `python -m src.memory rules-only ...` writes lessons from the rules alone,
without any game, in the same file format.
"""

import argparse
import json
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

from ollama import Client

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.configs import (
    AGENT_NAME_MAP,
    COLOR_MAP,
    LESSONS_BLOCK,
    REFLECT_SCHEMA,
    REFLECT_SYSTEM_PROMPT,
    REFLECT_USER_PROMPT,
    RULES_ONLY_SCHEMA,
    RULES_ONLY_SYSTEM_PROMPT,
    RULES_ONLY_USER_PROMPT,
)

MEMORIES_DIR = Path(__file__).resolve().parents[1] / "memories"
MAX_LESSONS = 15
MAX_OPS = 4
_COMM_RULE = ", except through the messages they send (delivered next round)"
_QUOTES = "\"'“”‘’`"


@dataclass
class Lesson:
    id: int
    text: str
    support: int = 1
    sources: list[str] = field(default_factory=list)  # "<OP>:<run_id>" for each ADD/EDIT/AGREE/DISAGREE


class LessonMemory:
    def __init__(self, lessons=None, next_id=1, version=0, max_lessons=MAX_LESSONS, origin="learned"):
        self.lessons: list[Lesson] = lessons or []
        self.next_id = next_id          # ids are never reused, so the reflection logs stay unambiguous
        self.version = version          # number of reflections applied so far
        self.max_lessons = max_lessons
        self.origin = origin            # "learned" or "rules-only"

    @classmethod
    def load(cls, path):
        path = Path(path)
        if not path.exists():
            return cls()
        d = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            [Lesson(**lesson) for lesson in d["lessons"]],
            d["next_id"],
            d["version"],
            d["max_lessons"],
            d.get("origin", "learned"),
        )

    def save(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(
            json.dumps(
                {
                    "origin": self.origin,
                    "version": self.version,
                    "next_id": self.next_id,
                    "max_lessons": self.max_lessons,
                    "lessons": [asdict(lesson) for lesson in self.lessons],
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

    def as_coach_list(self):
        if not self.lessons:
            return "(none yet)"
        return "\n".join(f"[{l.id}] (support {l.support}) {l.text}" for l in self.lessons)

    def as_prompt_block(self):
        """
        Text inserted into the agents' background prompt ('' when the memory is empty).
        ex : 'Lessons from previous games on other maps (written by a coach who reviewed them; this map may differ, so check that a lesson applies before following it):
        - <lesson with highest support>
        - <next one>
        ...'
        """
        if not self.lessons:
            return ""
        ranked = sorted(self.lessons, key=lambda l: (-l.support, l.id))
        return LESSONS_BLOCK.format(lessons="\n".join(f"- {l.text}" for l in ranked))

    def apply(self, operations, source, max_ops=MAX_OPS):
        """Apply the coach's operations in order. Returns (applied, rejected) for the log."""
        by_id = {l.id: l for l in self.lessons}
        applied, rejected = [], []
        for op in operations[:max_ops]:
            if not isinstance(op, dict):
                rejected.append(op)
                continue
            kind = op.get("op")
            lesson = by_id.get(op.get("id"))
            text = (op.get("text") or "").strip()
            if kind == "ADD" and text and len(by_id) < self.max_lessons:
                new = Lesson(self.next_id, text, 1, [f"ADD:{source}"])
                self.next_id += 1
                by_id[new.id] = new
            elif kind == "EDIT" and lesson and text:
                lesson.text = text
                lesson.sources.append(f"{kind}:{source}")
            elif kind == "AGREE" and lesson:
                lesson.support += 1
                lesson.sources.append(f"{kind}:{source}")
            elif kind == "DISAGREE" and lesson:
                lesson.support -= 1
                lesson.sources.append(f"{kind}:{source}")
            elif kind == "REMOVE" and lesson:
                lesson.support = 0
            else:
                rejected.append(op)
                continue
            applied.append(op)
            by_id = {i: l for i, l in by_id.items() if l.support > 0}
        self.lessons = sorted(by_id.values(), key=lambda l: l.id)
        self.version += 1
        return applied, rejected

    @staticmethod
    def resolve_path(value):
        """A bare name ("test_mem" or "test_mem.json") means memories/<name>.json in the project.
        A path with a directory, or an absolute path, is used as given."""
        path = Path(value)
        if path.is_absolute() or "/" in str(value):  # str(value): Path drops a leading "./"
            return path
        return MEMORIES_DIR / (path if path.suffix else path.with_suffix(".json"))

    @staticmethod
    def snapshot_path(memory_path, version):
        memory_path = Path(memory_path)
        return memory_path.parent / "snapshots" / f"{memory_path.stem}_v{version:03d}.json"

    @staticmethod
    def reflections_log_path(memory_path):
        memory_path = Path(memory_path)
        return memory_path.with_name(f"{memory_path.stem}.reflections.jsonl")


class Coach:
    """The coach LLM: reviews finished games and maintains a LessonMemory."""

    def __init__(self, model, max_ops=MAX_OPS, temperature=0.0):
        self.model = model
        self.max_ops = max_ops
        self.temperature = temperature
        self.client = Client()

    @staticmethod
    def summarize_episode(env, result):
        """Build the fields of REFLECT_USER_PROMPT from a finished Environment and its result dict."""
        world = env.env.world
        n_agents = env.env.n_agents
        pos = env.get_real_position  # env.history stores 0-indexed LLE positions; the agents saw 1-indexed ones

        rounds = {}
        for rec in env.history:
            rounds.setdefault(rec["round"], []).append(rec)
        lines = []
        for round_number in sorted(rounds):
            lines.append(f"Round {round_number}:")
            for rec in rounds[round_number]:
                text = Coach._strip_quotes(rec["message"]) if env.communication else ""
                msg = f' Message: "{text}"' if text else ""
                lines.append(
                    f"  {AGENT_NAME_MAP[rec['agent_id']]} at {pos(rec['agent position'])} -> {rec['action']}.{msg}"
                )
            if round_number in env.beam_trace:
                lines.append(f"  Active beam cells after the moves: {env.beam_trace[round_number]}")

        dead = [AGENT_NAME_MAP[a.num] for a in world.agents if a.is_dead]
        if dead:
            end_reason = f"{', '.join(dead)} stepped on a laser beam of another color in round {result['n_rounds']}"
        elif result["success"]:
            end_reason = "all players reached an exit"
        elif result["hit_round_limit"]:
            end_reason = f"the round limit ({result['round_limit']}) was reached"
        else:
            end_reason = "the game ended"

        return {
            "height": world.height,
            "width": world.width,
            "n_agents": n_agents,
            "n_lasers": result["n_lasers"],
            "n_gems": result["n_gems"],
            "observation": env.initial_observation,
            "beams_start": env.beam_trace.get(0, "unknown"),
            "players": ", ".join(f"{AGENT_NAME_MAP[i]} ({COLOR_MAP[i]})" for i in range(n_agents)),
            "communication": "allowed" if env.communication else "not allowed",
            "score": result["score"],
            "max_score": result["max_score"],
            "gems_collected": result["gems_collected"],
            "exited": result["n_agents_exited"],
            "dead": result["n_agents_dead"],
            "end_reason": end_reason,
            "trajectory": "\n".join(lines),
            "final_positions": ", ".join(
                f"{AGENT_NAME_MAP[i]} {pos(p)}" for i, p in enumerate(world.agents_positions)
            ),
        }

    @staticmethod
    def _strip_quotes(message):
        """Agents often wrap their message in quotes themselves; drop them before quoting it again."""
        text = (message or "").strip()
        while len(text) >= 2 and text[0] in _QUOTES and text[-1] in _QUOTES:
            text = text[1:-1].strip()
        return text

    def make_api_call_json(self, system, user, schema):
        response = self.client.chat(
            self.model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            format=schema,
            options={"temperature": self.temperature},
        )
        return json.loads(response.message.content), response

    def reflect(self, memory, summary, communication):
        """One coach call. Returns (parsed JSON, user prompt, raw ollama response)."""
        system = REFLECT_SYSTEM_PROMPT.format(
            max_ops=self.max_ops, comm_rule=_COMM_RULE if communication else ""
        )
        user = REFLECT_USER_PROMPT.format(
            n_lessons=len(memory.lessons),
            max_lessons=memory.max_lessons,
            lessons=memory.as_coach_list(),
            **summary,
        )
        data, response = self.make_api_call_json(system, user, REFLECT_SCHEMA)
        if not isinstance(data.get("operations"), list):
            raise ValueError(f"Coach reply has no operations list: {data!r}")
        return data, user, response

    def learn_from_run(self, experiment, result, memory, memory_path, run_id):
        """Reflect on a finished run, update and save the memory, and log the reflection.

        A failed reflection is logged and never raised, so it cannot fail the run itself.
        Returns the log record.
        """
        memory_path = Path(memory_path)
        log = {"run_id": run_id, "model": self.model, "version_before": memory.version}
        try:
            data, prompt, response = self.reflect(
                memory, self.summarize_episode(experiment, result), experiment.communication
            )
            applied, rejected = memory.apply(data["operations"], run_id, self.max_ops)
            log.update(
                {
                    "version_after": memory.version,
                    "analysis": data.get("analysis", ""),
                    "applied": applied,
                    "rejected": rejected,
                    "n_lessons": len(memory.lessons),
                    "prompt": prompt,
                    "prompt_eval_count": response.prompt_eval_count,
                    "eval_count": response.eval_count,
                    "total_duration": response.total_duration,
                }
            )
            memory.save(memory_path)
            memory.save(LessonMemory.snapshot_path(memory_path, memory.version))
        except Exception as exc:  # noqa: BLE001 - logged, see docstring
            log["error"] = f"{type(exc).__name__}: {exc}"
        with LessonMemory.reflections_log_path(memory_path).open("a", encoding="utf-8") as f:
            f.write(json.dumps(log, ensure_ascii=False) + "\n")
        return log

    def rules_only_memory(self, n_lessons, communication=True):
        """Control condition: lessons written from the rules alone, without seeing any game."""
        system = RULES_ONLY_SYSTEM_PROMPT.format(comm_rule=_COMM_RULE if communication else "")
        user = RULES_ONLY_USER_PROMPT.format(n_lessons=n_lessons)
        data, _ = self.make_api_call_json(system, user, RULES_ONLY_SCHEMA)
        texts = [t.strip() for t in data["lessons"] if isinstance(t, str) and t.strip()][:n_lessons]
        lessons = [Lesson(i + 1, text, 1, ["ADD:rules-only"]) for i, text in enumerate(texts)]
        return LessonMemory(lessons, len(lessons) + 1, 0, max(MAX_LESSONS, len(lessons)), origin="rules-only")


def run_once(args):
    """One episode with the memory shown to the agents, then (by default) one coach reflection.

    Like `Environment.py run`, it writes history.csv, prompt_history.csv and chat_log.csv
    to the current directory. Without --learn the reflection is a dry run: the operations
    are applied to a copy and printed, nothing is saved.
    """
    import copy

    from lle import LLE

    from src.Environment import Environment

    if args.map is None:
        world = LLE.from_file("maps/generated_maps/2A1L1G_cooperative/world0.txt").obs_type("layered").build()

    else:
        world = LLE.from_file(str(args.map)).obs_type("layered").build()

    memory = LessonMemory.load(args.memory) if args.memory is not None else LessonMemory()
    print(f"Memory: {args.memory or '(empty)'}, version {memory.version}, {len(memory.lessons)} lessons")
    print(memory.as_prompt_block() or "(no lessons block in the prompt)")

    env = Environment(
        world, args.model, not args.no_communication, not args.no_actions, args.cot,
        None, None, memory.as_prompt_block(),
    )
    result = env.run_experiment(
        "history.csv", "prompt_history.csv", "chat_log.csv", args.history_rounds, args.limit_rounds
    )
    print("\nResult:")
    for key, value in result.items():
        print(f"  {key}: {value}")

    if args.no_reflect:
        return
    if result["parse_failure"] or result["invalid_action_taken"]:
        print("\nRun ended on a parse failure or invalid action: no reflection (as in the runner).")
        return

    coach = Coach(args.coach_model or args.model)
    run_id = "memory-run-once"
    if args.learn:
        log = coach.learn_from_run(env, result, memory, args.memory, run_id)
        if "error" in log:
            print(f"\nReflection failed: {log['error']}")
            return
        analysis, applied, rejected = log["analysis"], log["applied"], log["rejected"]
    else:
        data, _, _ = coach.reflect(memory, coach.summarize_episode(env, result), env.communication)
        memory = copy.deepcopy(memory)
        applied, rejected = memory.apply(data["operations"], run_id)
        analysis = data.get("analysis", "")

    print(f"\nCoach ({coach.model}) analysis:\n{analysis}")
    print(f"\nApplied: {json.dumps(applied, ensure_ascii=False, indent=2)}")
    print(f"Rejected: {json.dumps(rejected, ensure_ascii=False, indent=2)}")
    print(f"\nMemory after reflection (version {memory.version}):")
    print(memory.as_coach_list())
    print(f"\nSaved to {args.memory}" if args.learn else "\nDry run: nothing saved (use --learn to save).")


def main():
    parser = argparse.ArgumentParser(description="Lesson-memory utilities.")
    sub = parser.add_subparsers(dest="command", required=True)

    fake = sub.add_parser("rules-only", help="write the rules-only (no experience) control memory")
    fake.add_argument("output", type=LessonMemory.resolve_path,
                      help="bare name = memories/<name>.json; or a path")
    fake.add_argument("--model", required=True)
    fake.add_argument("--n-lessons", type=int, default=None,
                      help="number of lessons; default: as many as --match has")
    fake.add_argument("--match", type=LessonMemory.resolve_path, default=None,
                      help="learned memory whose lesson count the control should match")
    fake.add_argument("--no-communication", action="store_true")

    show = sub.add_parser("show", help="print a memory as the agents would see it")
    show.add_argument("memory", type=LessonMemory.resolve_path, help="bare name = memories/<name>.json; or a path")

    once = sub.add_parser("run", help="play one episode with a memory, then reflect on it")
    once.add_argument("--memory", type=LessonMemory.resolve_path, default=None,
                      help="memory JSON shown to the agents; bare name = memories/<name>.json (default: empty memory)")
    once.add_argument("--learn", action="store_true",
                      help="save the reflection to --memory (snapshot and log too); default: dry run")
    once.add_argument("--no-reflect", action="store_true", help="only play the episode")
    once.add_argument("--map", type=Path, default=None, help="map .txt file (default: LLE.level(6))")
    once.add_argument("--model", default="gpt-oss:120b-cloud")
    once.add_argument("--coach-model", default=None, help="default: --model")
    once.add_argument("--no-communication", action="store_true")
    once.add_argument("--no-actions", action="store_true", help="do not show available actions")
    once.add_argument("--cot", action="store_true", help="chain of thoughts")
    once.add_argument("--history-rounds", type=int, default=5)
    once.add_argument("--limit-rounds", type=int, default=20)

    args = parser.parse_args()
    if args.command == "run":
        if args.learn and args.memory is None:
            parser.error("--learn needs --memory")
        if args.learn and args.no_reflect:
            parser.error("--learn and --no-reflect exclude each other")
        if args.memory is not None and not args.learn and not args.memory.is_file():
            parser.error(f"memory file does not exist: {args.memory}")
        run_once(args)
    elif args.command == "rules-only":
        n_lessons = args.n_lessons
        if n_lessons is None:
            if args.match is None:
                parser.error("give --n-lessons or --match")
            n_lessons = len(LessonMemory.load(args.match).lessons)
        if n_lessons < 1:
            parser.error("the control needs at least one lesson")
        if args.output.exists():
            parser.error(f"{args.output} already exists")
        memory = Coach(args.model).rules_only_memory(n_lessons, not args.no_communication)
        memory.save(args.output)
        print(f"Wrote {len(memory.lessons)} lessons to {args.output}")
        print(memory.as_prompt_block())
    elif args.command == "show":
        if not args.memory.is_file():
            parser.error(f"memory file does not exist: {args.memory}")
        memory = LessonMemory.load(args.memory)
        print(f"origin={memory.origin} version={memory.version} lessons={len(memory.lessons)}")
        print(memory.as_coach_list())