from lle import LLE
import lle 
from lle.exceptions import InvalidActionError
import time
import cv2
import sys
import os 
import csv
import collections  


from src.ChatAgent import ChatAgent, ResponseParseError
from src.configs import ACTION_MAP, ACTION_MAP_REVERSE, AGENT_NAME_MAP, COLOR_MAP, BACKGROUND_PROMPT, INITIAL_BELIEF


class Environment():

    def __init__(self, env, model, communication = True, show_available_actions = True, chain_of_thoughts = False, seed = None, temperature = None, lessons_block = ""):
        """
        env = lle environment 
        """

        self.env = env 
        self.model = model
        self.communication = communication
        self.show_available_actions = show_available_actions
        self.chain_of_thoughts = chain_of_thoughts
        self.seed = seed
        self.temperature = temperature
       
        # Lessons from the cross-episode memory, inserted into the background prompt ('' = no memory)
        self.lessons_block = lessons_block
        self.initial_observation = ""
        
        # round -> beam cells that are on after that round's moves (0 = start); used by the memory coach
        self.beam_trace = {}
        
        self.chat_agents = []
        self.agents_pos = env.world.agents_positions 
        self.history = [] # list of dict, each dict contains: agent_id, action, message

        self.step_trace = []
        self.n_invalid_actions = 0
        self.n_parse_failures = 0
        self.prompt_tokens = 0
        self.completion_tokens = 0


    def  set_chat_agents(self, agents):
        messages = ["" for i in range(self.env.n_agents)]
        # Map as the agents see it before any move (used by the memory coach)
        self.initial_observation = self.build_observation_str()
        self.beam_trace = {0: self.active_beams_str()}

        for i in range(self.env.n_agents):
            chat_agent = ChatAgent(agents[i].num, self.model, self.communication, self.chain_of_thoughts, self.seed, self.temperature)
            chat_agent.set_background_prompt(self.build_background_prompt(i,False))
            chat_agent.set_initial_belief(self.build_belief_state(i, 0, 0, "", messages, self.str_action(self.env.available_actions(), i)))
            self.chat_agents.append(chat_agent)

    def get_real_position(self, position): 
        """Update position to a grid value that begins from 1"""
        return (position[0] + 1, position[1] + 1)  

    def build_background_prompt(self, agent_id, first = False):
        safety = ""
        back_available_actions = ""
        back_comm_message = ""
        back_comm_message2 = ""
        comm_format = ""
        back_reasoning = ""
        reasoning_format = ""

        agent_name = AGENT_NAME_MAP[agent_id]
        agent_color = COLOR_MAP[agent_id]

        teammate_ids = [i for i in range(self.env.world.n_agents) if i != agent_id]
        teammates_info = ", ".join(
            f"{AGENT_NAME_MAP[i]}  as {COLOR_MAP[i]}" for i in teammate_ids
        )
        

        # Build grid size dynamically (in case it's not always 5x5)
        width = self.env.world.width
        height = self.env.world.height


        if self.chain_of_thoughts:
            back_reasoning = "\n \nBefore the final action and message to team, briefly reason through the relevant observations and safety constraints."
            reasoning_format = "\nReasoning: 'your reasoning'"
            safety = "Only state what you have observed or been told; if unsure, say so. Do not invent diamonds, exits, walls or lasers."
        

        if self.communication:
            back_comm_message = ", the messages they sent last round"
            back_comm_message2 = "You may also send a message to all teammates, delivered at the start of their next round. Use it for what you see, your plan, help you need, and safety warnings."
            comm_format = "\nMessage to Team: 'your message to the team'"
            safety = "\n \nOnly state what you have observed or been told; if unsure, say so. Do not invent diamonds, exits, walls, lasers or teammates positions."


        if self.show_available_actions:
            back_available_actions = ", the available actions you have"

        background_prompt = BACKGROUND_PROMPT.format(
            agent_name = agent_name,
            agent_color = agent_color,
            teammates_info = teammates_info,
            width = width,
            height = height,
            width_minus_1 = width - 1,
            height_minus_1 = height - 1,
            safety = safety, 
            back_comm_message = back_comm_message,
            back_available_actions = back_available_actions, 
            back_comm_message2 = back_comm_message2,
            comm_format = comm_format,
            back_reasoning = back_reasoning,
            reasoning_format = reasoning_format,
            lessons_block = self.lessons_block
        )
    
        return background_prompt


    def build_belief_state(self, agent_id, current_round, team_score, own_messages, team_messages, available_actions):
        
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
        if current_round == "0" and self.communication:
            team_messages_str = "no message sent yet (this is the first round)"
            own_messages_str = "no message sent yet (this is the first round)"
        elif current_round != "0" and self.communication: 
            team_messages_str = "; ".join(
                f"from {AGENT_NAME_MAP[i]} : {team_messages[i]}"
                for i in teammate_ids
            )
            own_messages_str = own_messages


        observation_str = self.build_observation_str()

        message_communication = ""
        if self.communication:
            message_communication = (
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
            message_communication = message_communication,
            available_actions_line = available_actions_line
        )
    
        return initial_belief



    def build_observation_str(self):
        """Lasers, remaining diamonds, exits and walls, with 1-indexed positions, as shown to the agents."""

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

        return observation_str


    def active_beams_str(self):
        """Beam cells that are currently on (deadly for other colours), 1-indexed and sorted.

        A beam is off from the cell of a same-coloured agent onward, so blocked cells are not listed.
        """
        cells = {}
        for laser in self.env.world.lasers:
            if laser.is_on:
                cells.setdefault(laser.agent_id, []).append(self.get_real_position(laser.pos))
        if not cells:
            return "none"
        return "; ".join(
            f"{COLOR_MAP[agent_id]} " + ", ".join(str(pos) for pos in sorted(positions))
            for agent_id, positions in sorted(cells.items())
        )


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


    def run_from_paused_experiment(self, parsed_history, prompt_history):
        """
        Resume the experiment from a paused state using the provided parsed history (history.csv) and prompt history CSV files.
        """ 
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
        # self.run_experiment(parsed_history, False, prompt_history, current_round )
                    


    def run_experiment(self, history_path, prompt_history, log_path, n_hist_rounds, limit_rounds,  current_round = 0): 
      
        done = False
        team_score = 0
        parse_failure = False
        invalid_action_taken = False
        # limit_rounds = len(lle.solve(self.env.world)) + len(lle.solve(self.env.world)) // 2
        # limit_rounds = 20

        self.set_chat_agents(self.env.world.agents)

        while not done and current_round < limit_rounds:

            agents_positions = self.env.world.agents_positions

            actions = []
            messages = []
            response = []
            current_round += 1

            action = ""
            message = ""

            responses = []
            for i in range(self.env.n_agents):
                
                agent = self.chat_agents[i]

                if not self.env.world.get_state().agents_positions[i] in self.env.world.exit_pos: # if agent alive

                    try:
                        response = agent.makeApiCall(current_round, agents_positions[i], prompt_history, log_path)
                    except ResponseParseError as exc:
                        parse_failure = True
                        print(f"Parse failure: {exc}")
                        break
                    responses.append(response)

                    action = response["action"]
                    message = response["message"]

                    actions.append(action)
                    messages.append(message)

                else: 
                    action = 4
                    if self.communication:
                        message = "I reach an  exit cell, I cannot move anymore, waiting for you to arrive as well "

                    actions.append(action)
                    messages.append(message)

                    agent.save_prompt(prompt_history, current_round, self.env.world.get_state().agents_positions[i], "", message)

                # Increment round and save the action and message to history
                record = {
                    "round": current_round,
                    "agent_name": AGENT_NAME_MAP[agent.agent_id],
                    "agent_id": agent.agent_id,
                    "agent position": agents_positions[i],
                    "action": ACTION_MAP_REVERSE[action],
                    "message": message, 
                    "gems_collected": self.env.world.get_state().gems_collected
                }
                self.history.append(record)
                # Save to CSV
                self.save_history(history_path, record) # Save to CSV

            exited = sum(position in self.env.world.exit_pos for position in self.env.world.get_state().agents_positions)

            if parse_failure:
                done = True
                break

            try:
                step = self.env.step(actions)
            except InvalidActionError as exc:
                invalid_action_taken = True
                print(exc)
                done = True
                break
            self.beam_trace[current_round] = self.active_beams_str()
            

            for i in range(self.env.n_agents):
                own_message = ""
                team_messages = "" 
                if self.communication:
                    own_message = messages[i]
                    team_messages = messages 

                self.chat_agents[i].update_history(
                    self.build_belief_state(i, current_round, team_score, own_message, team_messages, self.str_action(self.env.available_actions(), i)),
                    current_round, n_hist_rounds)

            if parse_failure or invalid_action_taken: 
                done = True 
            else: 
                done = step.is_terminal


        team_score = 0
        team_score += self.env.world.gems_collected

        state = self.env.world.get_state()
        exited = sum(position in self.env.world.exit_pos for position in state.agents_positions)
        team_score += exited

        if exited == self.env.n_agents:
            team_score += 1

        agents = self.env.world.agents
        dead = sum(agent.is_dead for agent in agents)

        team_score -= dead

        success = exited == self.env.n_agents and dead == 0

        hit_round_limit = not done and current_round >= limit_rounds
        result = {
            "round_limit": limit_rounds,
            "n_rounds": current_round,
            "n_agents": self.env.n_agents,
            "n_gems": self.env.world.n_gems,
            "n_lasers": self.env.world.n_laser_colours,
            "max_score": self.env.world.n_gems + self.env.n_agents + 1,
            "hit_round_limit": hit_round_limit,
            "gems_collected": sum(state.gems_collected),
            "gems_total": self.env.world.n_gems,
            "n_agents_exited": exited,
            "n_agents_dead": dead,
            "exit_rate": exited / self.env.n_agents if self.env.n_agents else 0.0,
            "score": team_score,
            "success": success,
            "parse_failure": parse_failure,
            "invalid_action_taken": invalid_action_taken
        }

        print("Experiment finished. Results:")
        for key, value in result.items():
            print(f"  {key}: {value}")

        return result


def main(): 

    # world = LLE.from_file("maps/map_2A1G2L_interdependent.txt").obs_type("layered").build()
    # world = LLE.from_file("generated_maps/world4.txt").obs_type("layered").build()
    world = LLE.level(6).obs_type("layered").build()
    # world = LLE.from_file("maps/map_3A1L.txt").obs_type("layered").build()

    model = "gpt-oss:120b-cloud" 
    communication = True
    show_available_actions = True
    chain_of_thoughts = False
    seed = None
    temperature = None 

    env = Environment(world, model, communication, show_available_actions, chain_of_thoughts, seed, temperature)

    arg = sys.argv[1] if len(sys.argv) > 1 else None

    n_hist_rounds = 5
    log_path = "chat_log.csv"
    history_path = "history.csv"
    prompt_history_path = "prompt_history.csv"
    limit_rounds = 20 

    if arg == "run":
        env.run_experiment(history_path, prompt_history_path, log_path, n_hist_rounds, limit_rounds)  # You can adjust the limit_rounds as needed
        
    elif arg == "play":
        env.play_history(os.path.join(os.path.dirname(__file__), "play.csv"))
        
    elif arg == "resume":
        env.run_from_paused_experiment(history_path, prompt_history_path)
    
    else:
        print("Please provide a valid argument: 'run' or 'play'.")
        sys.exit(1)


if __name__ == "__main__": 
    main()