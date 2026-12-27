BACKGROUND_PROMPT = """
You are Player {agent_name} (color {agent_color}) on a search-and-rescue team in a {height}x{width} (rows x columns) grid. Positions are (row, column); (1,1) is top-left, ({height},{width}) bottom-right. Teammates: {teammates_info}.

Goal: maximize the TEAM score.
- Each diamond collected: +1.
- Each agent that reach an exit tile: +1. If ALL agents reach an exit: +1.
- Each agent that dies: -1. 

Rules:
- Walls and laser sources are impassable. 
- An agent that reaches an exit tile cannot move anymore. 
- Two agents cannot share a cell.
- You may safely step on beams of your own color; standing on one blocks it beyond you.
- Stepping on a beam of another color kills you and ends the episode for everyone.{lessons_block}

Each round, you see your position and current tile, the round number, team score, teammates’ positions, the observed map information (laser, remaining-diamond, exit, and wall positions){back_comm_message}{back_available_actions}. No other diamonds or map features are hidden. Each round all teammates move simultaneously.

Reply with one action format: move NORTH, move SOUTH, move EAST, move WEST, or move STAY. {back_comm_message2}{back_reasoning}{safety} You do not see teammates’ intended actions or any information not included in your observation or their messages.

Reply exactly in this format:{reasoning_format}
Action selection: 'your action'{comm_format}
"""


INTRO_BELIEF = "Below is your current belief about the game based on the observations and teammate interactions from the LAST round.\n"

INITIAL_BELIEF = ("Your role: You are Player {agent_name}, color {agent_color}, currently at position {agent_pos}. "
                  "Current round: {current_round}. Total team score: {team_score}. "
                  "Your current observation (this round): {observation_str}. "
                  "Teammates: {teammates_info}. "
                  "{message_communication}{available_actions_line}")


INITIAL_PROMPT = "Given the above belief state, what is your next action?"


ACTION_MAP = {
    "NORTH": 0,
    "SOUTH": 1,
    "EAST": 2,
    "WEST": 3,
    "STAY": 4
}


ACTION_MAP_REVERSE ={
    0: "NORTH",
    1: "SOUTH",
    2: "EAST",
    3: "WEST",
    4: "STAY"
}


COLOR_MAP = {
    0: "red",
    1: "blue",
    2: "yellow",
    3: "green"
}

AGENT_NAME_MAP = {
    0: "Alpha",
    1: "Omega",
    2: "Sigma",
    3: "Delta"
}


# ---------------------------------------------------------------------------
# Cross-episode memory (see src/memory.py)
# ---------------------------------------------------------------------------

# Inserted into BACKGROUND_PROMPT through {lessons_block}. Empty string = no memory,
# which leaves the agents' prompt exactly as it was before memory existed.
LESSONS_BLOCK = ("\n\nLessons from previous games on other maps (written by a coach who reviewed them; "
                 "this map may differ, so check that a lesson applies before following it):\n{lessons}")

# Keep these rules in sync with the rules in BACKGROUND_PROMPT.
COACH_RULES = """Rules of the game (the players know them):
- Team score: +1 per diamond collected, +1 per player on an exit tile, +1 if ALL players reach an exit, -1 per dead player.
- Walls and laser sources are impassable. Two players cannot share a cell. A player on an exit tile cannot move anymore.
- A player can safely step on a laser beam of its own color; standing on it blocks the beam beyond that cell.
- Stepping on a beam of another color kills the player and ends the game for everyone.
- All players move at the same time and do not see each other's chosen actions{comm_rule}."""

LESSON_CRITERIA = """A good lesson is:
- General: it must still hold on another map. Never mention coordinates, specific cells, round numbers, player names or the color of a specific player.
- Actionable: one sentence telling a player what to check or do before acting.
- About strategy, coordination, communication or safety. Never about the reply format."""

REFLECT_SYSTEM_PROMPT = """You are the coach of a team of AI players in a cooperative grid game. After each game you review what happened and maintain a short list of LESSONS. The lessons are given to the players at the start of their future games, which are played on DIFFERENT maps (other sizes, layouts, numbers of players, lasers and diamonds).

""" + COACH_RULES + """

""" + LESSON_CRITERIA + """
- Supported by this game: it explains a mistake that cost points (a death, wasted rounds, a missed diamond, a player blocking another) or a behaviour that earned points.

You change the list with these operations:
- ADD (text): a new lesson the list does not already cover. Only possible if the list is not full.
- EDIT (id, text): rewrite a lesson so it is more precise or more general.
- AGREE (id): this game confirms the lesson.
- DISAGREE (id): this game shows the lesson is wrong or harmful.
- REMOVE (id): the lesson duplicates another one or is wrong.
Use at most {max_ops} operations. Prefer improving an existing lesson to adding a near-duplicate. If the game teaches nothing new, return only AGREE/DISAGREE operations, or none."""

REFLECT_USER_PROMPT = """CURRENT LESSONS ({n_lessons}/{max_lessons}):
{lessons}

GAME TO REVIEW
Map: {height}x{width} grid, {n_agents} players, {n_lasers} laser(s), {n_gems} diamond(s). Positions are (row, column), (1,1) is top-left.
Map at the start: {observation}
Active beam cells at the start: {beams_start}
Players: {players}
Communication between players: {communication}.
Outcome: score {score}/{max_score}. Diamonds {gems_collected}/{n_gems}, players on an exit {exited}/{n_agents}, dead players {dead}. The game ended because {end_reason}.

Round by round (position before the move -> chosen action, message sent), then the beam cells that are active after the moves. An active beam cell kills a player of another colour; a beam is blocked (inactive) from the cell of a player of its colour onward, and becomes active again as soon as that player leaves:
{trajectory}
Final positions: {final_positions}

Reply with JSON only, in this form:
{{"analysis": "2-4 sentences on what decided the outcome", "operations": [{{"op": "ADD", "text": "..."}}, {{"op": "AGREE", "id": 2}}]}}"""

REFLECT_SCHEMA = {
    "type": "object",
    "properties": {
        "analysis": {"type": "string"},
        "operations": {"type": "array", "items": {"type": "object", "properties": {
            "op": {"type": "string", "enum": ["ADD", "EDIT", "AGREE", "DISAGREE", "REMOVE"]},
            "id": {"type": "integer"},
            "text": {"type": "string"}}, "required": ["op"]}}},
    "required": ["analysis", "operations"],
}

# Control condition: lessons the coach writes from the rules alone, without seeing any game.
RULES_ONLY_SYSTEM_PROMPT = """You are the coach of a team of AI players in a cooperative grid game. Before the team has played any game, write a list of LESSONS that will be given to the players at the start of their games. The games are played on maps of different sizes and layouts, with different numbers of players, lasers and diamonds.

""" + COACH_RULES + """

""" + LESSON_CRITERIA

RULES_ONLY_USER_PROMPT = """Write exactly {n_lessons} lessons.

Reply with JSON only, in this form:
{{"lessons": ["...", "..."]}}"""

RULES_ONLY_SCHEMA = {
    "type": "object",
    "properties": {"lessons": {"type": "array", "items": {"type": "string"}}},
    "required": ["lessons"],
}






# Consolidation: the coach tidies the lesson list without seeing a game (no new advice).
CONSOLIDATE_SYSTEM_PROMPT = """You are the coach of a team of AI players in a cooperative grid game. You maintain a short list of LESSONS that are given to the players at the start of their games, which are played on maps of different sizes and layouts. The list was built game after game, so it now contains lessons that repeat each other, overlap or are too narrow. Tidy it.

""" + COACH_RULES + """

""" + LESSON_CRITERIA + """

The support of a lesson is how many reviewed games confirmed it, minus those that contradicted it.

You change the list with these operations:
- MERGE (ids, text): two or more lessons give the same advice; replace them with one lesson that keeps everything useful they said.
- EDIT (id, text): rewrite a lesson so it is clearer, more general or shorter, without changing its advice.
- REMOVE (id): the lesson is wrong, contradicts a better-supported lesson, or is too specific to help on other maps.
Do NOT add new advice: every lesson you write must come from the lessons in the list. Keep lessons that give different advice separate, even if they are about the same topic. If the list is already clean, return no operations."""

CONSOLIDATE_USER_PROMPT = """CURRENT LESSONS ({n_lessons}/{max_lessons}):
{lessons}

Reply with JSON only, in this form:
{{"analysis": "1-3 sentences on what you changed and why", "operations": [{{"op": "MERGE", "ids": [3, 7], "text": "..."}}, {{"op": "REMOVE", "id": 5}}]}}"""

CONSOLIDATE_SCHEMA = {
    "type": "object",
    "properties": {
        "analysis": {"type": "string"},
        "operations": {"type": "array", "items": {"type": "object", "properties": {
            "op": {"type": "string", "enum": ["MERGE", "EDIT", "REMOVE"]},
            "ids": {"type": "array", "items": {"type": "integer"}},
            "id": {"type": "integer"},
            "text": {"type": "string"}}, "required": ["op"]}}},
    "required": ["analysis", "operations"],
}
