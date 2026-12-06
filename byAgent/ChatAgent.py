from ollama import Client 
import re 
import csv 
import sys
import os
import sys
import collections

from configs import AGENT_NAME_MAP, INTRO_BELIEF, ACTION_MAP

LLM_MODEL = 'gpt-oss:120b-cloud'


class ResponseParseError(ValueError):
    """Raised when an LLM response does not contain a parseable action."""

    def __init__(self, message, raw_response=""):
        super().__init__(message)
        self.raw_response = raw_response


class ChatAgent():

    def __init__(
        self,
        agent_id,
        model=LLM_MODEL,
        communication=True,
        chain_of_thought=False,
        seed=None,
        temperature=None,
    ):

        self.agent_id = agent_id
        self.model = model
        self.communication = communication
        self.chain_of_thought = chain_of_thought
        self.seed = seed
        self.temperature = temperature

        self.current_round = 0

        self.own_messages = ""  # Track messages this agent has sent
        self.background_prompt = ""
        self.background_prompt_first = ""
        self.last_belief = ""

        # Initialize belief history to store last 3 rounds
        self.belief_history = []
        self.own_messages_history = []  # Track this agent's sent messages
        self.team_messages = []

    def set_background_prompt(self, background_prompt):
        self.background_prompt = background_prompt

    def set_background_prompt_first(self, background_prompt_first): 
        self.background_prompt_first = background_prompt_first

    def set_initial_belief(self, initial_belief): 
        self.last_belief = initial_belief
        self.update_history(self.last_belief, self.current_round)

    def set_last_belief(self, last_belief): 
        self.last_belief = last_belief

    def set_current_round(self, round): 
        self.current_round = round


    def parse_action(self, action_str): 
        """
        Example input: "move EAST"
        """
        # Search for any valid action word
        for action in ACTION_MAP.keys():
            if re.search(rf"\b{action}\b", action_str):
                return ACTION_MAP[action]

        raise ResponseParseError(
            f"Invalid action {action_str!r}; expected one of {', '.join(ACTION_MAP)}."
        )



    def parse_agent_response(self, text):
        result = {"action": None, "message": "", "reasoning": "", "belief": None}

        action_matches = list(
            re.finditer(
                r"Action selection:\s*(.+?)(?=\n\s*(?:Message to Team:|Action selection:)|\Z)",
                text,
                re.DOTALL,
            )
        )
        message_matches = list(
            re.finditer(r"Message to Team:\s*(.+)", text, re.DOTALL)
        )
        action_match = action_matches[-1] if action_matches else None
        message_match = message_matches[-1] if message_matches else None

        if not action_match:
            raise ResponseParseError(
                "Response format is incorrect: missing 'Action selection:'.",
                raw_response=text,
            )
        if self.communication and not message_match:
            raise ResponseParseError(
                "Response format is incorrect: missing 'Message to Team:'.",
                raw_response=text,
            )

        try:
            result["action"] = self.parse_action(action_match.group(1).strip())
        except ResponseParseError as exc:
            raise ResponseParseError(str(exc), raw_response=text) from exc
        if self.communication:
            result["message"] = message_match.group(1).strip()

        reasoning = text[:action_match.start()].strip()
        reasoning = re.sub(r"^(?:Reasoning|Chain of thought)\s*:\s*", "", reasoning, flags=re.IGNORECASE)
        result["reasoning"] = reasoning

        return result

    def save_prompt(self, data_path, round_number, agent_pos, last_belief, agent_raw_response):
        """
        Debug function: Save the prompt that the agent gets and its raw response to a CSV file.

        """

        if not data_path:
            return

        parent = os.path.dirname(os.path.abspath(data_path))
        os.makedirs(parent, exist_ok=True)
        file_exists = os.path.exists(data_path)

        with open(data_path, 'a', newline='') as csvfile: 
            fieldnames = ['round', 'agent_name','agent_pos',  'last_belief', 'agent_raw_response']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=";")
            
            if not file_exists:
                writer.writeheader()  # Write header if file doesn't exist

            writer.writerow({
                 'round': round_number,
                 'agent_name': AGENT_NAME_MAP[self.agent_id],
                 'agent_pos': agent_pos,
                 'last_belief':  last_belief ,
                 'agent_raw_response':  agent_raw_response 
            })

    def save_logs(self, response, round_number, log_path='chat_log.csv'):
        if not log_path:
            return

        def response_value(name):
            if isinstance(response, dict):
                return response.get(name)
            return getattr(response, name, None)

        row = {
            'round': round_number,
            'model': response_value('model'),
            'created_at': response_value('created_at'),
            'total_duration': response_value('total_duration'),
            'load_duration': response_value('load_duration'),
            'prompt_eval_count': response_value('prompt_eval_count'),
            'prompt_eval_duration': response_value('prompt_eval_duration'),
            'eval_count': response_value('eval_count'),
            'eval_duration': response_value('eval_duration'),
        }

        csv_path = log_path
        os.makedirs(os.path.dirname(os.path.abspath(csv_path)), exist_ok=True)
        fieldnames = list(row.keys())

        # write header only if the file doesn't exist yet (so you can log many calls)
        with open(csv_path, 'a', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if f.tell() == 0:
                writer.writeheader()
            writer.writerow(row)



    def makeApiCall(
        self,
        current_round,
        agent_pos,
        prompt_history=None,
        log_path="chat_log.csv",
    ):

        self.current_round = current_round

        background_prompt = self.background_prompt
        if self.chain_of_thought:
            background_prompt += (
                "\nBefore the final action, briefly reason through the relevant "
                "observations and safety constraints."
            )

        client = Client()
        messages = [
            {'role': 'system', 'content': background_prompt},
            {'role': 'user','content': self.last_belief},
        ]
        raw_message = ''
        options = {}
        if self.seed is not None:
            options["seed"] = self.seed
        if self.temperature is not None:
            options["temperature"] = self.temperature
        call_args = {"messages": messages, "stream": True}
        if options:
            call_args["options"] = options
        last_part = None
        for part in client.chat(self.model, **call_args):
            last_part = part
            response_message = (
                part.message if hasattr(part, "message") else part["message"]
            )
            content = (
                response_message.content
                if hasattr(response_message, "content")
                else response_message["content"]
            )
            raw_message += content

        if last_part is None:
            raise RuntimeError("Ollama returned no response chunks.")

        self.save_logs(last_part, self.current_round, log_path)

        self.save_prompt(prompt_history, self.current_round, agent_pos, self.last_belief, raw_message)
        
        parsed_message = self.parse_agent_response(raw_message)
        parsed_message["raw_response"] = raw_message
        parsed_message["prompt_tokens"] = (
            last_part.get("prompt_eval_count")
            if isinstance(last_part, dict)
            else getattr(last_part, "prompt_eval_count", None)
        )
        parsed_message["completion_tokens"] = (
            last_part.get("eval_count")
            if isinstance(last_part, dict)
            else getattr(last_part, "eval_count", None)
        )
        return parsed_message 
    

    def update_history(self, new_belief, round_number=None, n_hist_rounds = 5): 
        """
        Update parameters of chatAgent after each round, which will be included in the belief state for the next round.
        Keeps only the last 5 rounds of belief states and labels them with their actual round numbers.
        """

        if round_number is None:
            round_number = self.current_round


        # Store each belief with its real round number and keep only the last 5
        self.belief_history.append((round_number, new_belief))
        if len(self.belief_history) > n_hist_rounds:
            self.belief_history = self.belief_history[-n_hist_rounds:]


        belief_string = ""
        # Build the new belief state with actual run numbers for historical entries
        for history_round, old_belief in self.belief_history[:-1]:
            if history_round == 0: 
                belief_string += f"\n Initial belief state : {old_belief}"        
            else: 
                # we don't keep the example belief state
                belief_string += f"\nRun {history_round}: {old_belief}"
        

        belief_string += "\n" + INTRO_BELIEF

        belief_string += new_belief
        self.last_belief = belief_string
