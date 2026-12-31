"""Cross-episode lesson memory, maintained by a "coach" LLM (ExpeL-style insight list).

After a training episode, the coach reads a summary of the game and the current lessons,
and returns operations (ADD / EDIT / AGREE / DISAGREE / REMOVE) that are applied here.
The lessons are inserted into the agents' background prompt in later episodes.

Command line (from the repository root):
    # control condition: lessons written from the rules alone, without any game, in the same file format
    .env/bin/python -m src.LessonMemory rules-only rules_only_X --model gpt-oss:120b-cloud --match learned_X
    # print a memory
    .env/bin/python -m src.LessonMemory show learned_X
    # print what the coach would see for an already played run (no LLM call)
    .env/bin/python -m src.LessonMemory summary tests/results/.../actions-1_cot-0_communication-1/run-01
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

MEMORIES_DIR = Path(__file__).resolve().parents[1] / "tests" / "memories"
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
        """"Load a memory from a JSON file. If the file does not exist, return an empty memory."""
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
        """
        Text for the coach to see the memory (as a list of lessons). Returns <id>(<support count>) <text>
        ex: [1] (support 10) Before moving, check if a teammate can step onto a laser ...
            [2] (support 17) When a laser row seems to block all routes, ...
            [4] (support 9) When multiple exits are available, ...
        """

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
        """Apply the coach's operations in order. Returns (applied, rejected) for the log.
            - operations: list of dicts with keys "op", "id", "text" (for ADD/EDIT), or just "op" and "id" (for AGREE/DISAGREE/REMOVE)
                ex: '[
                        {"op": "EDIT", "id": 3, "text": "Before stepping onto a laser row, get a teammate's confirmation they are currently blocking the beam, then move immediately without extra waiting."},
                        {"op": "ADD", "text": "Agree early on which exit each player will use and stick to that plan to avoid later indecision."},
                        {"op": "ADD", "text": "When a teammate has secured a laser block, move through the cleared path in the next round instead of staying idle."},
                        {"op": "AGREE", "id": 2}
                    ]'
            - source : the id of the run (episode) the coach just reviewed
        """
        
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
        """A bare name ("test_mem" or "test_mem.json") means tests/memories/<name>.json in the project.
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

    def make_api_call_json(self, system, user, schema):
        response = self.client.chat(
            self.model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            format=schema,
            options={"temperature": self.temperature},
        )
        return json.loads(response.message.content), response

    def reflect(self, memory, summary, communication):
        """Builds the system prompts from REFLECT_SYSTEM_PROMPT and 
        builds the user prompt from REFLECT_USER_PROMPT, 
        calls the coach LLM, and returns the parsed JSON. (one review by the coach)"""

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
            data, prompt, response = self.reflect(memory, summarize_episode(experiment, result), experiment.communication)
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




def _strip_quotes(message):
    """Agents often wrap their message in quotes themselves; drop them before quoting it again."""
    text = (message or "").strip()
    while len(text) >= 2 and text[0] in _QUOTES and text[-1] in _QUOTES:
        text = text[1:-1].strip()
    return text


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
            text = _strip_quotes(rec["message"]) if env.communication else ""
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



def test_summerize_episode(run_dir, full_prompt=False):
    """Print what the coach would see for an already played run, without calling any LLM.

    run_dir is a run folder, e.g.
    tests/results/2A1L1G_cooperative/world0/gpt-oss_120b-cloud/configurations/actions-1_cot-0_communication-1/run-01
    The episode is replayed in LLE from the batch's world.txt and history.csv (as offline training does),
    then summarize_episode is called on it. With full_prompt=True, the whole REFLECT_USER_PROMPT is printed
    (with an empty lesson list), otherwise only the outcome and the trajectory.
    """
    import pandas as pd

    from src.offline_learning import as_bool, config_folder, replay_episode  # here, to avoid a circular import

    run_dir = Path(run_dir)
    batch_dir = run_dir.parents[1]
    repetition = int(run_dir.name.split("-")[1])

    # The row of run_results.csv that belongs to this run (same configuration folder and repetition)
    rows = [row for row in pd.read_csv(batch_dir / "run_results.csv").itertuples()
            if config_folder(row) == run_dir.parent.name and int(row.repetition) == repetition]
    if not rows:
        raise ValueError(f"No row for {run_dir.parent.name}/{run_dir.name} in {batch_dir / 'run_results.csv'}")
    row = rows[0]
    if as_bool(row.parse_failure) or as_bool(row.invalid_action_taken):
        print("Warning: this run ended with a parse failure or an invalid action, it is never reflected on.")

    experiment, result = replay_episode(batch_dir, row)
    summary = summarize_episode(experiment, result)

    if full_prompt:
        print(REFLECT_USER_PROMPT.format(n_lessons=0, max_lessons=MAX_LESSONS, lessons="(none)", **summary))
    else:
        print(f"Outcome: score {summary['score']}/{summary['max_score']}, "
              f"diamonds {summary['gems_collected']}/{summary['n_gems']}, "
              f"exits {summary['exited']}/{summary['n_agents']}, dead {summary['dead']}. "
              f"The game ended because {summary['end_reason']}.")
        print(f"Active beam cells at the start: {summary['beams_start']}")
        print(summary["trajectory"])
        print(f"Final positions: {summary['final_positions']}")
    return summary


def main():
    parser = argparse.ArgumentParser(description="Lesson-memory utilities.")
    sub = parser.add_subparsers(dest="command", required=True)

    rules = sub.add_parser("rules-only", help="write the rules-only (no experience) control memory")
    rules.add_argument("output", type=LessonMemory.resolve_path,
                       help="bare name = tests/memories/<name>.json; or a path")
    rules.add_argument("--model", required=True, help="coach model, e.g. gpt-oss:120b-cloud")
    rules.add_argument("--n-lessons", type=int, default=None,
                       help="number of lessons; default: as many as --match has")
    rules.add_argument("--match", type=LessonMemory.resolve_path, default=None,
                       help="learned memory whose number of lessons the control should match")
    rules.add_argument("--no-communication", action="store_true",
                       help="the players cannot send messages (changes the rules given to the coach)")

    show = sub.add_parser("show", help="print a memory as the coach and the agents see it")
    show.add_argument("memory", type=LessonMemory.resolve_path, help="bare name = tests/memories/<name>.json; or a path")

    summary = sub.add_parser("summary", help="print the coach's summary of an already played run (no LLM call)")
    summary.add_argument("run_dir", help="a run folder, .../actions-A_cot-C_communication-M/run-NN")
    summary.add_argument("--full-prompt", action="store_true", help="print the whole coach user prompt")

    args = parser.parse_args()
    if args.command == "rules-only":
        n_lessons = args.n_lessons
        if n_lessons is None:
            if args.match is None:
                parser.error("give --n-lessons or --match")
            if not args.match.is_file():
                parser.error(f"memory file does not exist: {args.match}")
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
    elif args.command == "summary":
        test_summerize_episode(args.run_dir, args.full_prompt)


if __name__ == "__main__":
    main()
