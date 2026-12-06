from lle import LLE
import time
import cv2
import sys
import os 
import csv
import collections  
import json


from ChatAgent import ChatAgent, LLM_MODEL, ResponseParseError
from configs import ACTION_MAP, ACTION_MAP_REVERSE, AGENT_NAME_MAP, COLOR_MAP, BACKGROUND_PROMPT, INITIAL_BELIEF


class Environment():

    def __init__(
        self,
        env,
        model=LLM_MODEL,
        communication=True,
        show_available_actions=True,
        chain_of_thought=False,
        seed=None,
        temperature=None,
    ):
        """
        env = lle environment 
        """
        self.env = env 
        self.model = model
        self.communication = communication
        self.show_available_actions = show_available_actions
        self.chain_of_thought = chain_of_thought
        self.seed = seed
        self.temperature = temperature
        self.chat_agents = []
        self.agents_pos = env.world.agents_positions 
        self.history = [] # list of dict, each dict contains: agent_id, action, message
        self.step_trace = []
        self.n_invalid_actions = 0
        self.n_parse_failures = 0
        self.n_llm_calls = 0
        self.n_messages = 0
        self.n_rounds = 0
        self.prompt_tokens = 0
        self.completion_tokens = 0


    def  set_chat_agents(self, agents):
        self.chat_agents.clear()
        messages = ["" for _ in range(self.env.n_agents)]

        for i in range(self.env.n_agents):
            chat_agent = ChatAgent(
                agents[i].num,
                model=self.model,
                communication=self.communication,
                chain_of_thought=self.chain_of_thought,
                seed=self.seed,
                temperature=self.temperature,
            )
            chat_agent.set_background_prompt(self.build_background_prompt(i, False))
            # chat_agent.set_background_prompt_first(self.build_background_prompt(i,True))
            chat_agent.set_initial_belief(self.build_initial_belief(i, 0, 0, "", messages, self.str_action(self.env.available_actions(), i)))
            self.chat_agents.append(chat_agent)


    def build_background_prompt(self, agent_id, first = False):
        agent_name = AGENT_NAME_MAP[agent_id]
        agent_color = COLOR_MAP[agent_id]

        teammate_ids = [i for i in range(self.env.world.n_agents) if i != agent_id]
        teammates_info = ", ".join(
            f"{AGENT_NAME_MAP[i]}  as {COLOR_MAP[i]}" for i in teammate_ids
        )

        first_background_prompt = ""
        if first: 
            first_background_prompt = "Since this is the round 0, you must remain in your current position to ensure coordination with your other teammates."

        # Build grid size dynamically (in case it's not always 5x5)
        width = self.env.world.width
        height = self.env.world.height

    
        background_prompt = BACKGROUND_PROMPT.format(
            agent_name=agent_name,
            agent_color=agent_color,
            teammates_info=teammates_info,
            width=width,
            height=height,
            width_minus_1 = width - 1,      
            height_minus_1 = height -1,
            first_background_prompt=first_background_prompt
        )

        if not self.communication:
            background_prompt = background_prompt.replace(
                "the messages they sent last round and ", ""
            )
            background_prompt = background_prompt.replace(
                "You do not see their local tiles or actions unless they tell you.",
                "You do not see their local tiles or actions.",
            )
            background_prompt = background_prompt.replace(
                "You may also send a message to all teammates, delivered at the start "
                "of their next round. Use it for what you see, your plan, help you "
                "need, and safety warnings.\n",
                "",
            )
            background_prompt = background_prompt.replace(
                "Reply exactly in this format:\n"
                "Action selection: 'your action'\n"
                "Message to Team: 'your message to the team'",
                "Reply exactly in this format:\nAction selection: 'your action'",
            )

        return background_prompt

    def get_real_position(self, position): 
        """Update position to a grid value that begins from 1"""
        return (position[0] + 1, position[1] + 1)  


    def build_initial_belief(self, agent_id, current_round, team_score,own_messages, team_messages, available_actions):
        
        agent_name = AGENT_NAME_MAP[agent_id]
        agent_color = COLOR_MAP[agent_id]
        agent_pos = self.get_real_position(self.env.world.agents_positions[agent_id])
        
        
        teammate_ids = [i for i in range(self.env.world.n_agents) if i != agent_id]

        # Teammates info: name, color, and position combined
        teammates_info = ", ".join(
            f"{AGENT_NAME_MAP[i]} is {COLOR_MAP[i]} at {self.get_real_position(self.env.world.agents_positions[i])}"
            for i in teammate_ids
        )

        # Build team messages string: "from Alpha : 'message'"
        if current_round in (0, "0"):
            team_messages_str = "no message sent yet (this is the first round)"
            own_messages_str = "no message sent yet (this is the first round)"
        else: 
            team_messages_str = "; ".join(
                f"from {AGENT_NAME_MAP[i]} : {team_messages[i]}"
                for i in teammate_ids
            )
            own_messages_str = own_messages
    
        # Build laser info string
        laser_lines = []
        for i in range(self.env.world.n_laser_colours):
            laser_source = self.env.world.laser_sources[i]
            laser_color = COLOR_MAP[laser_source.agent_id]
            laser_tile_pos = [
                self.get_real_position(laser.pos) for laser in self.env.world.lasers 
                if laser.agent_id == laser_source.agent_id
            ]
            laser_lines.append(
                f"laser beam {laser_color} at {self.get_real_position(laser_source.pos)} projecting at {laser_tile_pos}"
            )
        laser_info = "; ".join(laser_lines) if laser_lines else "no lasers visible"

        # Build gems info string
        state = self.env.world.get_state()  # returns a WorldState
        gems_collected = state.gems_collected  # list[bool], indexed by gem id

        gems_positions = ", ".join(
            str(self.get_real_position(self.env.world.gems[i].pos)) 
            for i in range(self.env.world.n_gems) 
            if not gems_collected[i]
        )
        gems_info = f"diamond at {gems_positions}" if gems_positions else "no diamonds visible"

        # Build wall info string
        wall_positions = self.env.world.wall_pos if hasattr(self.env.world, "wall_pos") else []
        walls_info = "; ".join(str(self.get_real_position(pos)) for pos in wall_positions) if wall_positions else "no walls visible"

        # Exit tiles info
        exits_str = " and ".join(str(self.get_real_position(pos)) for pos in self.env.world.exit_pos)

        # Combine full observation string
        observation_str = (
            f"{laser_info}; {gems_info}; Exit tile at {exits_str}; Walls at {walls_info}"
        )

        message_context = ""
        if self.communication:
            message_context = (
                f" Your own message from last round: {own_messages_str}. "
                f"Teammate messages received from last round: {team_messages_str}."
            )
        available_actions_line = ""
        if self.show_available_actions:
            available_actions_line = f" Available actions: {available_actions}."

        initial_belief = INITIAL_BELIEF.format(
            agent_name=agent_name,
            agent_color=agent_color,
            agent_pos=agent_pos,
            current_round=current_round, 
            team_score= team_score, 
            observation_str = observation_str, 
            teammates_info = teammates_info, 
            message_context=message_context,
            available_actions_line=available_actions_line,
        )

        return initial_belief



    def str_action(self, actions, agent_id):
        """Convert the list of available actions for an agent into a string format to be included in the belief state."""
        
        action_str = ""
        agent_action = []
        for j in range(len(actions[agent_id])):
            if actions[agent_id][j]:
                agent_action.append(list(ACTION_MAP.keys())[j])
        action_str += ", ".join(agent_action) 
        return action_str
    

    def save_history(self, data_path, record):
        """Append a single record to the history CSV file. Creates file with header if it doesn't exist."""
        file_exists = os.path.exists(data_path)
        
        print("Record:", record)

        with open(data_path, 'a', newline='') as csvfile:
            fieldnames = ['round','agent_name','agent_id','agent position', 'action', 'message', 'gems_collected']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=';')
            
            # Write header only if file is new
            if not file_exists:
                writer.writeheader()
            
            writer.writerow(record)


    def play_history(self, history_path):
        """Play back the recorded action from the history CSV file with the rendering."""

        n_agents = self.env.n_agents  # adjust to self.env.world.n_agents if needed

        actions = []
        with open(history_path, 'r', newline='') as file:
            reader = csv.DictReader(file, delimiter=';')

            current_round = None
            round_actions = []
            for row in reader:
                if current_round is None:
                    current_round = int(row['round'])
                    round_actions.append(ACTION_MAP[row['action']])
                elif int(row['round']) == current_round:
                    round_actions.append(ACTION_MAP[row['action']])
                else:
                    actions.append(round_actions)
                    round_actions = []
                    current_round = int(row['round'])
                    round_actions.append(ACTION_MAP[row['action']])

            if round_actions:
                actions.append(round_actions)

        time.sleep(1)
        self.env.render()
        self.env.step([4] * n_agents)  # make everyone stay so we can see the init state
        self.env.render()
        time.sleep(2)

        for i in range(len(actions)):
            time.sleep(0.4)
            self.env.render()
            self.env.step(actions[i])
            self.env.render()

            round_str = ", ".join(
                ACTION_MAP_REVERSE[actions[i][j]] for j in range(n_agents)
            )
            print("Round ", i, " actions: ", round_str, " agents positions: ", self.env.world.agents_positions)

        self.env.render()
        cv2.waitKey(0)
        cv2.destroyAllWindows()


    def run_from_paused_experiment(self, parsed_history = "history.csv", prompt_history = "prompt_history.csv"): 
        # TODO : Make it cleaner, erase for last lines after 
        n_agents = self.env.n_agents
        actions = []

        self.set_chat_agents(self.env.world.agents)

        with open(prompt_history, newline="") as f:
            last_prompt_history_n = list(csv.reader(f, delimiter=";"))[-n_agents:]

        with open(parsed_history) as f: 
            last_parsed_history_n = list(csv.reader(f, delimiter=";"))[-n_agents:]


        for i in range(n_agents):

            prompt_history_line = last_prompt_history_n[i]
            parsed_history_line = last_parsed_history_n[i]
            current_round = int(parsed_history_line[0])-1
            chat_agent = self.chat_agents[i]
            chat_agent.set_current_round(current_round)
            chat_agent.set_last_belief(prompt_history_line[3])
            self.env.world.set_agent_position(i, tuple(map(int, prompt_history_line[2].strip("()").split(","))))
            actions.append(ACTION_MAP[parsed_history_line[4]])

        state = self.env.get_state()        

        state.gems_collected = parsed_history_line[-1]

        # self.env.step(actions)
        print(self.env.world.get_state())
        print(current_round)
        self.run_experiment(parsed_history, False, prompt_history, current_round )
                    


    def run_experiment(
        self,
        history_path="history.csv",
        prompt_history="prompt_history.csv",
        n_hist_round=5,
        current_round=0,
        trace_path=None,
        log_path="chat_log.csv",
    ):
        limit_rounds = self.env.world.width * self.env.world.height // 2

        if history_path:
            os.makedirs(os.path.dirname(os.path.abspath(history_path)), exist_ok=True)
        if prompt_history:
            os.makedirs(os.path.dirname(os.path.abspath(prompt_history)), exist_ok=True)
        if trace_path:
            os.makedirs(os.path.dirname(os.path.abspath(trace_path)), exist_ok=True)
            with open(trace_path, "w", encoding="utf-8"):
                pass

        if self.seed is not None:
            self.env.reset(seed=self.seed)
        self.set_chat_agents(self.env.world.agents)

        done = False
        episode_score = 0.0
        rounds_run = 0
        while not done and rounds_run < limit_rounds:
            agents_positions = self.env.world.agents_positions

            actions = []
            messages = []
            round_trace = {"round": current_round + 1, "agents": []}

            for i in range(self.env.n_agents):
                agent = self.chat_agents[i]
                agent_pos = self.env.world.get_state().agents_positions[i]
                trace_agent = {
                    "agent_id": agent.agent_id,
                    "position": list(agent_pos),
                    "action": "STAY",
                    "requested_action": None,
                    "message": "",
                    "reasoning": "",
                    "raw_response": "",
                    "invalid_action": False,
                }

                if agent_pos not in self.env.world.exit_pos:
                    self.n_llm_calls += 1
                    try:
                        response = agent.makeApiCall(
                            current_round + 1,
                            agents_positions[i],
                            prompt_history,
                            log_path=log_path,
                        )
                    except ResponseParseError as exc:
                        self.n_parse_failures += 1
                        round_trace["agents"].append(
                            {
                                **trace_agent,
                                "raw_response": exc.raw_response,
                                "parse_error": str(exc),
                            }
                        )
                        self.step_trace.append(round_trace)
                        if trace_path:
                            with open(trace_path, "a", encoding="utf-8") as trace_file:
                                trace_file.write(json.dumps(round_trace) + "\n")
                        raise

                    action = response["action"]
                    trace_agent["requested_action"] = ACTION_MAP_REVERSE[action]
                    available = self.env.available_actions()[i]
                    if not available[action]:
                        self.n_invalid_actions += 1
                        trace_agent["invalid_action"] = True
                        print(
                            f"Invalid action {ACTION_MAP_REVERSE[action]} for agent "
                            f"{agent.agent_id} at {agent_pos}; falling back to STAY."
                        )
                        action = ACTION_MAP["STAY"]
                    message = response.get("message", "") if self.communication else ""
                    trace_agent["message"] = message
                    trace_agent["reasoning"] = response.get("reasoning", "")
                    trace_agent["raw_response"] = response.get("raw_response", "")
                    if response.get("prompt_tokens") is not None:
                        self.prompt_tokens += int(response["prompt_tokens"])
                    if response.get("completion_tokens") is not None:
                        self.completion_tokens += int(response["completion_tokens"])

                    actions.append(action)
                    messages.append(message)
                    trace_agent["action"] = ACTION_MAP_REVERSE[action]
                    if message:
                        self.n_messages += 1
                else:
                    actions.append(ACTION_MAP["STAY"])
                    messages.append("")
                    if prompt_history:
                        agent.save_prompt(
                            prompt_history,
                            current_round + 1,
                            agent_pos,
                            "",
                            "",
                        )

                round_trace["agents"].append(trace_agent)

                # Increment round and save the action and message to history
                record = {
                    "round": current_round + 1,
                    "agent_name": AGENT_NAME_MAP[agent.agent_id],
                    "agent_id": agent.agent_id,
                    "agent position": agents_positions[i],
                    "action": trace_agent["action"],
                    "message": trace_agent["message"],
                    "gems_collected": self.env.world.get_state().gems_collected
                }
                self.history.append(record)
                if history_path:
                    self.save_history(history_path, record)

            step = self.env.step(actions)
            reward = step.reward
            try:
                episode_score += float(reward.sum())
            except AttributeError:
                episode_score += float(sum(reward))

            done = bool(step.is_terminal)
            rounds_run += 1
            self.n_rounds = rounds_run
            current_round += 1
            round_trace["reward"] = float(reward.sum()) if hasattr(reward, "sum") else float(sum(reward))
            round_trace["is_terminal"] = done
            self.step_trace.append(round_trace)

            if trace_path:
                with open(trace_path, "a", encoding="utf-8") as trace_file:
                    trace_file.write(json.dumps(round_trace) + "\n")

            if not done:
                state = self.env.world.get_state()
                team_score = sum(state.gems_collected)
                for i in range(self.env.n_agents):
                    self.chat_agents[i].update_history(
                        self.build_initial_belief(
                            i,
                            current_round,
                            team_score,
                            messages[i],
                            messages,
                            self.str_action(self.env.available_actions(), i),
                        ),
                        current_round,
                        n_hist_round,
                    )

        state = self.env.world.get_state()
        exited = sum(position in self.env.world.exit_pos for position in state.agents_positions)
        dead = sum(not alive for alive in state.agents_alive)
        success = exited == self.env.n_agents and dead == 0
        hit_round_limit = not done and rounds_run >= limit_rounds
        result = {
            "round_limit": limit_rounds,
            "n_rounds": rounds_run,
            "hit_round_limit": hit_round_limit,
            "gems_collected": sum(state.gems_collected),
            "gems_total": self.env.world.n_gems,
            "n_agents_exited": exited,
            "n_agents_dead": dead,
            "success": success,
            "exit_rate": exited / self.env.n_agents if self.env.n_agents else 0.0,
            "score": episode_score,
            "n_invalid_actions": self.n_invalid_actions,
            "n_parse_failures": self.n_parse_failures,
            "n_messages": self.n_messages,
            "n_llm_calls": self.n_llm_calls,
            "prompt_tokens": self.prompt_tokens or None,
            "completion_tokens": self.completion_tokens or None,
        }
        print("Team's score :", episode_score)
        return result



def main(): 

    world = LLE.from_file("maps/map_2A1G1L_reversed.txt").obs_type("layered").build()
    # world = LLE.from_file("maps/map_2A1G1L.txt").obs_type("layered").build()
    # world = LLE.from_file("maps/map_3A1L.txt").obs_type("layered").build()
    # world = LLE.from_file("maps/map_3A1L1G.txt").obs_type("layered").build()
    # world = LLE.from_file("maps/map_3A2G2L.txt").obs_type("layered").build()
    # world = LLE.level(6).obs_type("layered").build()

    env = Environment(world)
    
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    mode_arg = sys.argv[2] if len(sys.argv) > 2 else None

    if arg == "run":

        # env.run_experiment("history/new_belief_handling/history_new_belief_handling.csv", "history/new_belief_handling/prompt_history_new_belief_handling.csv")
        # env.run_experiment("history/2A1G1L/history_2A1G1L.csv", "history/2A1G1L/prompt_history_2A1G1L.csv")
        # env.run_experiment("history/3A1L/history_3A1L.csv", "history/3A1L/prompt_history_3A1L.csv")
        # env.run_experiment("history/3A1L1G/history_3A1L1G.csv", "history/3A1L1G/prompt_history_3A1L1G.csv")
        # env.run_experiment("history/3A2G2L/history_3A2G2L.csv", "history/3A2G2L/prompt_history_3A2G2L.csv")
        # env.run_experiment("history/2A1G1G_backPrpt_short/history_2A1G1L_short.csv", "history/2A1G1G_backPrpt_short/prompt_history_2A1G1L_short.csv")
        # env.run_experiment("history/level6/history_level6.csv", "history/level6/prompt_history_level6.csv")

        env.run_experiment("history.csv", "prompt_history.csv", 1)
        


    elif arg == "play":

        env.play_history("play.csv")
        # env.run_from_paused_experiment()
    else:
        print("Please provide a valid argument: 'run' or 'play'.")
        sys.exit(1)


if __name__ == "__main__": 
    main()