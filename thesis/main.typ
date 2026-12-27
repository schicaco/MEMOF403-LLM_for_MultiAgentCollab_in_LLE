#set document(title: "Using LLMs for Multi-Agent Collaboration in the Laser Learning Environment")
#set page(paper: "a4", margin: (top: 25mm, bottom: 25mm, left: 32mm, right: 25mm))
// #set text(font: "Times New Roman", size: 11pt)
#set par(justify: true, leading: 0.65em)
#set heading(numbering: "1.1")
#let todo(body) = text(fill: rgb("#6666FF"), weight: "bold")[TODO: #body]


#align(center)[
  #v(10mm)
  #text(size: 16pt)[Faculty of Sciences]
  #h(1fr)
  #text(size: 16pt)[Department of Computer Science]

  #v(10mm)
  #image("images/sceau-ulb.jpg", width: 25%)

  #v(10mm)
  #text(size: 16pt, weight: "regular")[Master thesis]

  #v(10mm)
  #line(length: 100%, stroke: 1mm)
  #v(3mm)
  #text(size: 22pt, weight: "bold")[
    Using LLMs for Multi-Agent Collaboration in the Laser Learning Environment
  ]
  #v(3mm)
  #line(length: 100%, stroke: 1mm)

  #v(10mm)
  #text(size: 18pt)[
    *Author:* Sofia Chica Cobo \
    *Supervisor:* Derar Alnakeb \
    *Director:* Tom Lenaerts
  ]

  #v(1fr)
  #text(size: 16pt)[Academic year 2026–2027]
]

#pagebreak()

#outline(title: "Contents", depth: 3)

#pagebreak()
#set page(numbering: "1")
#counter(page).update(1)

= Introduction


This thesis investigates whether independently LLM-controlled agents can coordinate in the Laser Learning Environment (LLE), and how well they perform on the environment’s coordination-critical tasks. In particular, it examines whether the agents can reach the exit and collect all available gems, thereby achieving the maximum map score n+g+1 , where n  is the number of agents and g  is the number of gems. The study analyzes not only task completion and score, but also the agents’ coordination behavior and the conditions under which they succeed or fail.

#todo[it's to give an idea]


//======================================================================================================

#pagebreak()
= Background & related work

== Laser Learning Problem

The Laser Learning Environment is a multi-agent grid world populated by agents of different colours. It includes various types of elements: floor, wall, laser, laser source, gems, start and exit tiles. The main objective in this environment is for all agents to reach the exit tile.

However, to do so, the agents must overcome several constraints. Since laser beams are deadly to agents of a different colour, an agent cannot cross a laser unless it matches their colour. To get around this, agents must cooperate: one can block a laser beam, allowing another to pass safely. This makes the game fully cooperative, as success depends on helping teammates advance through the level.

The points distribution is as follows:

- +1 point per agent that reaches the exit tile;
- +1 point if all agents reach the exit tile;
- +1 point per collected gem;
- -1 point per agent death 
- 0 points for intermediate cooperative actions;


This environment is particularly relevant because it introduces key coordination challenges:

- *Perfect coordination.* Agents must follow a precise sequence of actions. A single mistake, like moving too early or too late, can lead to failure. For example, if an agent does not block a laser at the right moment, a teammate may be eliminated.
- *Interdependence.* Agents depend on one another to complete the task. Some areas are inaccessible to a single agent acting alone. Only by helping each other can they progress.
- *Zero-incentive dynamics.* Essential cooperative actions, like blocking a laser for another agent, provide no direct reward. This forces agents to learn helpful behaviours even in the absence of positive reward.

#figure(
  image("images/LLE.png", width: 50%),
  caption: [Level 6 of the Laser Learning Environment. It has a high level of interdependence. It features 4 agents, 3 lasers, and 4 hidden gems.],
) <fig:level-6> 


#pagebreak()


== Large Language Models (LLMs)

== Prompt techniques 

=== Chain-of-thought

Chain-of-Thought (CoT) prompting is a method that encourages language models
to generate intermediate reasoning steps before arriving at a final answer. Rather
than immediately producing a solution, the model is prompted to reason through
the task step-by-step in natural language. This technique has been shown to signif-
icantly improve performance on complex tasks such as mathematical reasoning or
logic puzzles. 

#todo[add example image & tell that it was prove effective from 100b parameters]

=== Prompt compression

@li2025_prompt_compression



== Cooperative LLM-based 

=== LLM-based agents 

A LLM-based agent is an agent empowered by  a Large Language Model, meaning that the decision are made by the LLM. 
To do so the LLM-based agent needs to be provide of a context to be able to make decisions

Unlike RL agents, which learn a policy through training, an LLM-based agent relies on the knowledge already contained in the model and on the instructions given in its prompt.




== Cooperative MARL

This section introduces the formal framework and the learning methods used as references in related work of LLE.

=== Multi-agent Markov Decision Process 

In an MMDP @boutilier1996, a team of $n$ agents acts in a shared environment, and every agent sees the full state. It is a tuple $ (n, S, A, T, R, s_0, s_f, gamma) $. Here, $S$ is the set of states and $A = A_1 times dots.c times A_n$ is the set of joint actions, where $A_i$ is the set of actions available to agent $i$. The transition function $T(s, a)$ gives the probability distribution over next states $s'$ when the team plays joint action $a$ in state $s$. The reward
function $R(s, a, s')$ gives the team reward for that transition. The episode starts in $s_0$ and ends in $s_f$, and $gamma in [0, 1)$ discounts future rewards.

Each agent $i$ follows a policy $pi_i: S -> Delta(A_i)$. Together, they form the joint policy $pi = (pi_1, dots.c, pi_n)$, and the team seeks the policy that maximises

$ E[ sum_(t=0)^infinity gamma^t R_t | s = s_0, pi ]. $

The joint action-value function $Q^pi(s, a)$ is the expected return when the team plays $a$ in state $s$ and then follows $pi$.

#todo[to be checked]

=== Independent Q-Learning


The simplest approach is independent Q-learning (IQL): each agent learns its own Q-function and treats the others as part of the environment.

When multiple agents collaborate, we face the problem of non-stationarity. As the other agents also learn and change the environment, they must not only learn from their own strategies but also adapt to those of the other agents, which makes learning more challenging. 


=== QMIX

QMIX @rashid2020QMIX is a value-based method for cooperative multi-agent reinforcement learning. Each agent learns an action-value function, $Q_i$​ , from its local observation and action history. A mixing network combines these individual values into a joint value, $Q_"tot"$​ , conditioned on the global state available during training.

The key constraint is monotonicity: increasing any agent’s $Q_i$​  cannot decrease $Q_"tot"$​ . This allows each agent to choose its locally highest-valued action independently at execution time, while those choices also maximize the joint value.

Its limitation is that the monotonic constraint cannot represent every possible interaction among agents’ actions.

More formally QMIX combines each agent’s action-value function into a team value:

$ Q_"tot" = f_"mix"(Q_1, Q_2, dots, Q_n | s) $

The mixing function is constrained to be monotonic:

$ (partial Q_"tot") / (partial Q_i) >= 0 quad "for every agent" i. $

Here, $Q_i$ is agent $i$'s action-value, and $s$ is the global state used during training. This constraint lets each agent choose its locally best action, $arg max_(a_i) Q_i$, while ensuring those choices maximize the joint value $Q_"tot"$.


#todo[to be checked]

=== Value Decomposition Networks (VDN)

The Value Decomposition Network (VDN) @sunehag2017VDN introduces a simple yet effective idea: rather than learning a single joint Q-function for the entire team, the total team value is approximated as the sum of the individual Q-values of each agent.

Formally:

$
Q_"total"(s, a_1, dots, a_n) approx sum_(i=1)^n Q_i(s_i, a_i)
$

This is one way to deal with the non-stationarity problem in cooperative multi-agent environments

=== Centralised Training with Decentralised Execution (CTDE)

CTDE @oliehoek_concise_2016 is a common approach used in multi-agent reinforcement learning to deal with the challenges of coordination and partial observability. The idea is simple: during training, agents can use *extra information* (like the global state or other agents’ observations), but during execution, each agent must act *independently*, based only on its own local observation.

So in practice:
- *Centralised training* means the algorithm can access the full environment state and even other agents' actions to help learn better policies.
- *Decentralised execution* means that once training is done, each agent has to make decisions using only what it can see on its own.

This setup helps solve the problem of *non-stationarity*, where the environment changes from each agent's point of view as others are learning. It also allows agents to learn *cooperative behaviour* using shared information, while still being able to act independently at test time.

CTDE is used in many MARL algorithms like *VDN* and *QMIX*.


== Last collaboration over the LLE problem


=== Using RL techniques

#figure(
  image("images/LLE_VDN_baseline.svg", width: 40%),
  caption: [Training score and exit rate over time for IQL, VDN and QMIX on Level 6 (@fig:level-6). @Molinghen2024LLE],
) <fig:lle-vdn-baseline>


To address cooperative multi-agent environment challenges like the Laser Learning Environment (LLE), researchers have explored various reinforcement learning (RL) algorithms. Similar cooperative problems have been studied in environments such as Hanabi @bard2019Hanabi and Overcooked @sarah2020Overcook.

In these contexts, Q-learning-based methods have been used extensively to train agents. In this setup, agents learn action policies by maximizing expected rewards over time.

However, when multiple agents are involved, things get more complicated. Each agent influences the environment, so what one agent learns changes the experience of the others. This problem is known as *non-stationarity*, and it makes learning stable strategies much harder.


According to the results in @fig:lle-vdn-baseline from the original LLE paper @Molinghen2024LLE, VDN was the most successful among the tested baseline algorithms. While more advanced methods like QMIX @rashid2020QMIX were also evaluated, VDN performed better in terms of both score and exit rate, especially on Level 6, which has the highest level of interdependence among all the levels.

Howerver, in the experiments with IQL, VDN, and QMIX, the agents learned some local coordination—for example, blocking lasers for teammates—but did not learn to reliably complete the overall task. None reached the maximum score, and at most half the agents reached the exits, the policies did not wait for all agents to finish.  #todo[to be checked]

#todo[check if there is more about the results to say]

==== Challenges 

- There's is a combination of *perfect coordination, interdependence, and zero-incentive dynamics*. Indeed, an agent’s unilateral mistake can cause a penalty or end the episode; agents sometimes need one another to progress; and some necessary cooperative actions receive no immediate reward, this creates *state-space bottlenecks* that are difficult for learning agents to discover and pass through. 

#todo[to be completed]


==== Experimental setup

- *Observation:* The experimental setup is fully observable. All agents have a knowledge of the map' state.  
- *Maps: * Six standard maps increase in coordination difficulty; Level 6 is the main experiment map and has four agents and three lasers
- *Episode Limit:* $frac("width" times "height", 2)$ (ex. Level 6 is $12 × 13$ and which gives its limit as 12 × 13 / 2 = 78 steps.)
- *Metrics used: * the score and exit rate. The maximum score is $n + g + 1$, where $n$ is the number of agents and $g$ is the number of gems.
- *Repeated runs: * The paper’s main training plots average 20 seeds and show 95% confidence intervals 
- *Agents actions:* simultanuous each round 


=== Certified cooperation 

#figure(
  image("images/layouts_training_500.png"), caption: [Effect of the number of training layouts on final policy generalization, for independent (left) and cooperative (right) 5 × 5 layouts with two agents and one laser. The top row reports exit rate, the mean fraction of agents that exit; the bottom row reports joint success rate, the fraction of episodes in which both agents exit]
) <fig:layouts-training-500>

- On cooperative layouts, the policies almost never complete the task (joint success stays low).
- Cooperative events are rare among episodes where both agents exit an independent layout (0.09%).
- On cooperative layouts, 3.15% of test episodes contain a cooperative event, against 3.44% of episodes where no agent exits.

"The policies occasionally cooperate within a trajectory, but almost never complete the task." 

On exit rate as a metric: "Exit rate, and more generally any metric that credits partial completion, is therefore unsafe as the primary measure of cooperation."

(gives the motivation to also reporting joint success and cooperative events alongside exit rate. )

#todo[to be complete]

//=====================================================================================================

#pagebreak()
= Problem formulation 

// objectives 

The Laser Learning Environment (LLE) is a cooperative multi-agent task in which agents must coordinate their actions to collect gems and reach exit tiles while avoiding lethal hazards. The LLE paper characterizes the task as requiring perfect coordination and interdependence, and discusses zero-incentive dynamics. For a map with n agents and g  gems, the maximum score is n+g+1 : one point for each collected gem, one for each agent reaching an exit, and one additional point for completing the task 

This thesis investigates how LLM-based agents perform in selected LLE settings, focusing on their ability to coordinate, collect gems, and complete the task. Rather than assuming that LLM agents outperform reinforcement-learning methods or solve every map, the study examines their performance and the coordination difficulties observed under the chosen agent, information, and communication settings. The work also considers how results vary across the selected maps and experimental conditions.


How does LL-based agzents perform in the Laser Learning Environment (LLE) under different information and communication settings? Specifically, how do they coordinate to collect gems and reach exit tiles, and what are the observed difficulties in achieving maximum scores across various maps?

#todo[rephrase]




// ==========================================================================================

#pagebreak()
= Method

== Architecture: agent loop, belief state, message passing


#figure(
  image("images/LLM_for_multi-agent_collab_framework.png"),
  caption: [Framework for LLM-based agents in the Laser Learning Environment (LLE). Each agent receives a system prompt and a belief state describing the current episode. The LLM generates an action and, when communication is enabled, a message to teammates. The belief state is updated after each round with the new observations, actions and messages.]
) <fig:framework>



Each player in the tested LLE environment is implement as one independent `ChatAgent`, those are our `LLM-based agents`. 

The system prompt or what we can also call `background prompt`  defines the map size, the agent role (name and color) as well as its teammates roles, the rules of the environment, the team objective, and the response format. This part is fixed and will be receive by the agent at each round. 

The belief state contains the agent's position, the current round, the team score and the current state of the map. 

At the beginning of an episode, the agents do not have previous observations and the belief state only describes the initial state. For the following rounds, `ChatAgent` keeps the belief states of the last round at least. The new belief is appended to a short history, so the agent can refer to earlier positions and interactions while deciding on its next action. The number of stored rounds can also be changed during verification experiments.

The agents act in rounds. In every round, the LLM is called for each agent and produces an action and, when communication is enabled, a message. The calls are made independently, but all actions are submitted to the LLE together at the end of the round. Therefore, the agents move synchronously in the environment. An agent that has reached an exit remains inactive and automatically continues to wait for the teammates.

Communication is implemented as delayed text message passing. A message generated by an agent is included in the belief states of the teammates at the start of the following round. The agents do not receive the planned actions of the other agents. Their teammates' beliefs and actions must therefore be inferred from their positions, observations and received messages.

== How  LLM models are called/ used (rephrase title)

The LLMs are accessed through the Ollama Python client. At each round, the `Environment` sends a separate chat request for each active agent. Each request contains two messages: the background prompt is sent as the system message, and the agent's current belief state, including its available history, is sent as the user message. The calls are made sequentially, one agent at a time. The response from each call contains the agent's action and, when communication is enabled, its message to the team.

Responses are requested as a stream. The generated text is collected from the stream before it is parsed to extract the action and, when enabled, the message and reasoning. Once all agents have responded, their actions are submitted to the LLE together, so the agents act synchronously even though their LLM calls are made sequentially. A seed and temperature are passed to the API only when they are set in the experiment configuration.

#todo[rephrase?]


== Prompt design and its iteration

One of the main experimental variables is the prompt design, several techniques are used to improve the prompt and make it more effective for the LLM-based agents. The prompt design is evaluated through a combination of three factors: available actions included or excluded, communication enabled or disabled, and chain-of-thought prompting enabled or disabled.

=== Prompt factors

To determine whether the prompt structure affects agent coordination and decision-making, the following three factors were evaluated:

- Available actions included or excluded :  This setting is useful for preventing obvious invalid moves, while the version without available actions requires the agent to derive legal moves from the position and map information it receives.
- Communication enabled or disabled :  When communication is enabled, the agents can send and receive messages to coordinate their actions. When disabled, they must rely solely on their observations and the belief state.
- Chain-of-thought prompting enabled or disabled : When chain-of-thought prompting is enabled, the agents are instructed to provide reasoning for their selected action. This reasoning is included in the response and can help the agent justify its decision-making process. When disabled, the agents only return the action and, if communication is enabled, the team message.


=== Background prompt

Background prompt, also refered as the system prompt,   is the fixed instruction provided to an LLM-based agent at the beginning of each episode and repeated for every round. It informs the agents of: 
- its role, including its name and color;
- the map dimensions;
- the roles of its teammates, including their names and colors;
- the rules of the environment;
- the expected response format for both the action and the message to teammates.

The system prompt is used to define the agent’s persistent context: what the agent is, what it must achieve, how the environment works, and how it should communicate or output decisions. It also specifies the experimental prompting configuration, such as whether communication, chain-of-thought reasoning, or available actions are enabled.

It is necessary because an LLM has no inherent knowledge of the specific task or game. Without a system prompt, the model could not consistently interpret the environment, identify its teammates, follow the response format, or coordinate with other agents. Unlike the belief state, which changes from round to round, the system prompt provides stable background information throughout the episode.




#figure(block( stroke: 0.2pt, inset: 8pt)[
```text
BACKGROUND_PROMPT = ``You are Player Alpha (color red) on a search-and-rescue team in a 5x5 (rows x columns) grid. Positions are (row, column); (1,1) is top-left, (5,5) bottom-right. Teammates: Omega  as blue.

Goal: maximize the TEAM score.
- Each diamond collected: +1.
- Each agent that reach an exit tile: +1. If ALL agents reach an exit: +1.
- Each agent that dies: -1. 

Rules:
- Walls and laser sources are impassable. 
- An agent that reaches an exit tile cannot move anymore. 
- Two agents cannot share a cell.
- You may safely step on beams of your own color; standing on one blocks it beyond you.
- Stepping on a beam of another color kills you and ends the episode for everyone.

Each round, you see your position and current tile, the round number, team score, teammates’ positions, the observed map information (laser, remaining-diamond, exit, and wall positions), the messages they sent last round, the available actions you have. No other diamonds or map features are hidden. Each round all teammates move simultaneously.

Reply with one action format: move NORTH, move SOUTH, move EAST, move WEST, or move STAY. You may also send a message to all teammates, delivered at the start of their next round. Use it for what you see, your plan, help you need, and safety warnings.
 
Before the final action and message to team, briefly reason through the relevant observations and safety constraints.
 
Only state what you have observed or been told; if unsure, say so. Do not invent diamonds, exits, walls, lasers or teammates positions. You do not see teammates’ intended actions or any information not included in your observation or their messages.

Reply exactly in this format:
Reasoning: 'your reasoning'
Action selection: 'your action'
Message to Team: 'your message to the team' ``
```], caption: [Example of background prompt when all configurations are enable: communication, chain of thoughts and available actions included],) <fig:background_prompt> 


#pagebreak()
==== Background prompt design 

The background prompt must be precise and unambiguous, since an LLM does not interpret implicit assumptions in the same way as a human. For example, a human may reasonably infer that two agents cannot occupy the same cell, whereas this rule must be explicitly stated for an LLM. Similarly, the prompt specifies that no other gems or map features are hidden and describes the map dimensions in an explicit format, such as `{height}x{width}`, with `(1,1)` defined as the top-left position and `({height},{width})` as the bottom-right position.

Using `(1,1)` rather than `(0,0)` as the origin improves the LLM's interpretation of the grid. When `(0,0)` was used, the model sometimes made coordinate errors and interpreted the map as larger than it is. Such errors can lead to invalid actions and unnecessary communication overhead.

Prompt compression techniques @li2025_prompt_compression are also applied to reduce the length of the background prompt and the number of tokens required for each call. Repeated information is avoided and each instruction is expressed concisely. 


=== Belief state 

Belief State is used as externalized memory. One limitations of LLMs in multi-step
environments is their lack of persistent memory. They can easily lose track of what has
been observed or communicated previously. To overcome this we introduce a technique known
as belief state @Li2023tom. Due to input length constraints, the full interaction 
history cannot be included at every step. Instead, each agent maintains a structured, 
compressed summary of its understanding of the world, encoded as a belief state and injected into the prompt at each round.

The belief state includes the current round, the agent's position, the positions of the teammates, remaining gems, exit tiles, walls, laser sources and laser beams. The belief state also contains the last messages sent by the teammates and the agent's own last message. When available actions are included, they are listed in the belief state.


This design helps the agent reason coherently across steps. It acts as an exter-
nalized memory system that simulates state tracking.
Adding belief state prompting helps LLM agents reason better about what oth-
ers know or believe. 



#figure(block( stroke: 0.2pt, inset: 8pt)[
```text
"BELIEF_STATE = ``Below is your current belief about the game based on the observations and teammate interactions from the LAST round.
  - Your role: You are Player Alpha, color red, currently at position (4, 1). 
  - Current round: 0. Total team score: 0. 
  - Your current observation (this round): laser beam red at (3, 2) projecting at [(2, 2), (1, 2)]; diamond at (1, 1); Exit tile at (1, 5) and (2, 5); Walls at (3, 2); (4, 3); (5, 3). 
  - Teammates: Omega is blue at (5, 1).  
  - Your own message from last round: "..." . 
  - Teammate messages received from last round: from Omega : "..." . 
  - Available actions: NORTH, EAST, STAY.``
```], caption : [Example of belief state at the the beginning of an episode, when all configurations are enable : communication, chain-of-thoughts and available actions included. #footnote[notes: the dashes are not included in the prompt when doing the API call, they were added for better lisibility]])

=== Prompt Construction 

The `Environment` class receives the LLE environment, including its map, as a parameter. It uses this environment's world state to construct the belief state as a text description for each agent. At the beginning of an episode, it creates an initial belief state for each agent. After the agents' actions have been applied to the environment, it constructs a new belief state for each agent using the resulting state. The representation includes the agent's position, the positions of its teammates, the current round, the remaining gems, exit and wall tiles, and the laser sources and the tiles affected by their beams. Positions are converted from the environment's zero-based coordinates to coordinates starting at `(1,1)`.

Some fields are included only when the corresponding prompt option is enabled. Available actions are added to the belief state when this option is enabled. When communication is enabled, the state also includes the agent's message from the previous round and the messages received from its teammates; for the initial state, these fields indicate that no messages have yet been sent. Each agent maintains its own history of belief states. After each round, the new state is added to this history, and the previous states are included in the next prompt with their round numbers, up to the configured history length. The current belief state is combined with this history and provided to the agent alongside the fixed background prompt.

#todo[rephrase]

=== Prompt Iteration 

At each round, the agent receives a prompt that combines the background prompt with its current belief state. The background prompt remains fixed throughout the episode, whereas the belief state is updated after each round to reflect the latest information available to the agent.

The response is generated as a stream. The complete response is collected before it is parsed. After each agent’s response has been parsed, its action is submitted together with the other agents’ actions at the end of the round.

When an agent reaches an exit tile, it can no longer move and remains inactive. Therefore, no further API calls are made for that agent.


== Learning methods 

=== History rounds

Each `ChatAgent` maintains its own history of belief states. The initial belief state is stored at the beginning of the episode. After each round, once the joint actions have been applied to the LLE environment, a new belief state is constructed for each agent and added to its history. The history therefore contains a sequence of summaries of the agent's previous states, rather than the full interaction transcript.

When preparing the prompt for the next round, the stored belief states are combined in chronological order. Previous states are labelled with their round numbers, followed by an introduction and the latest belief state. The history length $k$ is the number of past belief states shown in addition to the latest one, so with $k = 0$ the agent only sees the current state. This allows the agent to refer to earlier positions, observations, and messages while limiting how much past information is included in each prompt. Each extra past round makes the prompt longer, by about 200 tokens on the two-agent cooperative maps.

A past belief state contains the same fields as the current one: the agent's position, the round, the team score, the observation and, when the options are enabled, the available actions and the messages of that round. It does not contain the reasoning of the agent when chain-of-thought is enabled, nor the action that was chosen. The action can still be recovered from the change of position between two rounds, and from the agent's own message, since the agents usually announce their move (see @sec:history-results).

#todo[rephrase]

=== Lessons memory


== Answer handling

How the agents' responses are handled is a critical part of the system. The responses are expected to follow a specific format, which includes reasoning, action selection, and an optional message to teammates. The parsing mechanism ensures that the responses adhere to this format and extracts the necessary information for further processing.

#todo[rephrase]

=== Parsing 

The answer parser accepts the following format : 

`Reasoning: <reasoning> Action: <action> Message to Team: <message>`

The answer parser accepts only the movement actions move NORTH, move SOUTH, move EAST, move WEST and move STAY. These strings are converted to the action indices expected by LLE. When communication is enabled, the response must contain both an action and a `Message to Team` section. When chain-of-thought prompting is enabled, it must additionally contain a `Reasoning` section.

The parser uses regular expressions to separate the fields of the answer. It also searches for complete action words so that text around the selected action does not prevent parsing. If the response has an incorrect structure or does not contain a valid action, `ResponseParseError` is raised. This run is marked as a parse failure and the episode is stopped.

=== Invalid action handling

A parsed action can nevertheless be invalid in the LLE environment, for example because it would move an agent into a wall or another occupied cell. Invalid actions raised by LLE are also recorded and stop the episode. At the end of a run, the implementation records the number of rounds, collected gems, agents at exits, dead agents, total score and success status. It also records whether the run reached the round limit or ended because of a parsing or action failure.


== One episode / End of a episode

One episode is at complete run of the agents before ending it with the following elements

- When there is a parsing error 
- when an invalid action has been chosen 
- When an agzent dies 
- When all agent reached an exit tile 
- When there is an error independent of us and happens in the api calls 

#todo[rephrase/complete]

=== Results handling / Recording episode outcomes

All the results are collected and stored in a dictionary at the end of an episode. Two types of results are collected: those that are generated by the LLM-based agents and those that are generated by the environment.

==== From the environment 

Those are the results that are get from the environment when the episode ends. It establish the state of the maps and the performance of the agents. The following metrics are collected:

```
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
```
#todo[rephrase]


==== From the API calls  

THose are the results that are get from the API calls. It establish the state of the agents and their performance. The following metrics are collected:

```
  row = {
      'round': round_number,
      'model': response.model,
      'created_at': response.created_at,
      'total_duration': response.total_duration,
      'load_duration': response.load_duration,
      'prompt_eval_count': response.prompt_eval_count,
      'prompt_eval_duration': response.prompt_eval_duration,
      'eval_count': response.eval_count,
      'eval_duration': response.eval_duration,
  }
```

Each element means : 
- `total_duration`: How long the response took to generate
- `prompt_eval_count`: How many input tokens were in the prompt
- `prompt_eval_duration`: How long it took to evaluate the uncached prompt tokens
- `eval_count`: How many output tokens were processes
- `eval_duration`: How long it took to generate the output tokens
- `repetition` : the run number 


// =====================================================================

#pagebreak()
= Experimental setup 

#todo[to be completed]

== The maps

The experiments are conducted in the Laser Learning Environment using the layered observation interface. The maps are selected to represent cooperative situations and more demanding interdependent situations.

The first group of maps contains two agents, one laser and one gem. Another evaluated group contains two agents, two lasers and one gem. These maps are used to study relatively simple coordination and the effect of adding an extra laser. Interdependent maps with two agents, two lasers and one gem are also generated to require cooperation between the teammates. The main high-interdependence map is Level 6, which contains four agents, three lasers and four gems. This map is used as the principal example because it has the largest number of agents and the highest number of coordination constraints among the evaluated maps.

The map generator can save LLE worlds to text files and later load them with `LLE.from_file`. A set of ten worlds is generated for several map configurations. This allows the experiments to compare different initial positions and layouts instead of relying on a single hand-designed map. The recorded world configuration is also saved in each result batch, which makes an experiment run reproducible from the same map file.

The episode limit is defined by the experimental runner. In the current runner, it is set to 20 rounds by default, and can be changed from the command line. The LLE environment itself determines when an episode is terminal, for example after a lethal event or when all agents have reached exit tiles.

=== The LLM models

- gpt-oss:20b
- gpt-oss:120b
- deepseek-v4.1-flash:1214


== Prompt techniques

The main experimental comparison is a full Boolean combination of the three prompt factors:

- communication enabled or disabled;
- chain-of-thought prompting enabled or disabled;
- available actions included or excluded.

This gives eight prompt configurations per selected map and model. When communication is disabled, the agents do not send or receive teammate messages. When chain-of-thought is disabled, the agent only returns the action and, if communication is enabled, the team message. The communication and reasoning options are therefore tested as actual prompt variants rather than as separate implementation models.



==== History rounds 

The belief history is also considered as an experimental variable. In the main configuration batches, the agents saw the four previous belief states. A separate verification mode changes the number of past rounds shown, while the other settings stay fixed. It was run with `gpt-oss:120b-cloud` for two configurations only, A1 | C0 | M1 and A1 | C1 | M1, that is with available actions and communication enabled, with and without chain-of-thought. On the ten 2A1L1G cooperative maps, 0 to 5 past rounds were tested with one run per map, configuration and history length, and a round limit of 20. On Level 6 (4A3L4G interdependent), 0 to 4 past rounds were tested with four runs per configuration and history length, and a round limit of 78.

An error in an earlier version of the history code showed one past round less than the configured value, and every past round when the value was 0. The verification runs were therefore relabelled with the number of past rounds actually shown, and the condition with no past round was run again after the fix. As a consequence, the condition with 0 past rounds has twice as many runs and combines runs from two different days, and the runs with 5 past rounds were made on a later day than the others. This is taken into account in the analysis (@sec:history-results).

Since these runs suggested a possible improvement with chain-of-thought, a second batch was run to test it. It only compares two conditions, 0 and 2 past rounds, with the configuration A1 | C1 | M1 on the ten 2A1L1G cooperative maps, six runs per map and condition, and a round limit of 20. Both conditions were run in parallel, on the same maps at the same time, so that a difference between the days of the runs cannot explain the result. One run with 0 past rounds failed because of a server error and is excluded, which leaves 59 runs without history and 60 with two past rounds.

The runner performs sequential repetitions of each configuration. The current default is 8 repetitions, although larger datasets in the result directory may contain additional repetitions. A repetition resets the LLE world before starting the episode. The run configuration, map, model, repetition number, action history, prompt history and API log are stored in a dedicated output directory.

 #todo[to be checked]

== Settings 

=== Maps 

- Cooperative maps : 
- Interdependent maps :

=== LLM-based agents 

- Full observability 
- Actions each round : 
  - Synchronous
- Get same system prompt 
- Different prompt to specify who they are and what they can do 
- Information given : 
  - The fact that we tell them that they can communicate between each other is variable 
  - The fact that they can communicate between each other is variable 
  - ... 

#todo[scratch]


== Evaluation metrics

The score is calculated from the state at the end of the episode. A collected gem gives one point, each agent that reaches an exit gives one point, and an additional point is given if all agents reach exits. Each dead agent subtracts one point. For a map with $n$ agents and $g$ gems, the maximum score is therefore $n+g+1$.

An episode is considered successful when every agent reaches an exit and no agent dies. The recorded measures include the success flag, score, number of collected gems, exit rate and number of rounds. Exit rate is calculated by dividing the number of agents at exit tiles by the total number of agents. The implementation also records whether the episode reached the round limit and whether it ended through a parse failure or an invalid action.

- The score 
- n_agent_dead
- ... 






= Results

== Independent maps

#figure(image("images/success/2A1L_success.png", width: 50%), caption: [2A1L independent]) <fig:2A1L_independent>

#figure(image("images/success/2A2L1G_success.png", width: 50%), caption: [2A2L1G independent]) <fig:2A2L1G_independent>



=== Independent and interdependent maps


// #figure(
//   image("../tests/results/analysis/comparisons/comparison_2_independent_vs_interdependent/score_comparison.png", width: 50%),
//   caption: [Score distributions for gpt-oss:120b-cloud on the independent and interdependent maps.],
// ) <fig:independent-interdependent-scores>

// #figure(
//   image("../tests/results/analysis/comparisons/comparison_2_independent_vs_interdependent/hit_round_limit_comparison.png", width: 50%),
//   caption: [Share of completed gpt-oss:120b-cloud runs reaching the round limit on the independent and interdependent maps.],
// ) <fig:independent-interdependent-limits>


Gem collection was similar in the two settings: the mean number collected ranged from 0.65 to 0.88 on the independent map and from 0.75 to 0.90 on the interdependent map. However, the interdependent runs were more likely to reach the round limit. Depending on the prompt configuration, this happened in 0% to 7.5% of the independent runs and 40% to 95% of the interdependent runs. Deaths remained uncommon in both settings. This suggests that completing the coordinated route, rather than collecting the gem alone, was the more difficult part of the interdependent task. 


== Cooperation and communication

#figure(image("images/success/2A1L1G_coop_success.png", width: 50%), caption: [2A1L1G cooperative]) <fig:2A1L1G_cooperative>

#figure(image("images/success/2A2L1G_inter_success.png", width: 50%), caption: [2A2L1G interdependent]) <fig:2A2L1G_interdependent>

Always a better result when communication is enabled, but not always a better result when chain-of-thought is enabled. 


== Prompt settings

The effect of the prompt settings was not the same for every map. Communication was associated with higher maximum-score attainment on the two-agent cooperative maps, while the independent/interdependent comparison shows that the best configuration depended on the task. For example, on the two-agent interdependent map, the highest mean exit rate for `gpt-oss:120b-cloud` was 62.5%, with available actions and communication enabled but chain-of-thought disabled. Adding chain-of-thought did not consistently improve the outcomes across the configurations.

== History rounds <sec:history-results>

@tab:history-rounds-results gives the outcomes of the history verification runs on the 2A1L1G cooperative maps. Showing more past rounds did not lead to a consistent improvement. When the two configurations are pooled, the score ratio stays between 0.45 and 0.60 for every history length, and the success rate between 0.20 and 0.35.

#figure(
  table(
    columns: (1fr, 1.5fr, 0.6fr, 1fr, 1fr, 1fr, 1fr),
    align: (center, left, center, center, center, center, center),
    inset: 4pt,
    [*Past rounds*], [*Configuration*], [*Runs*], [*Score ratio*], [*Success*], [*Exit rate*], [*Round limit*],
    [0], [A1 | C0 | M1], [20], [0.70], [55%], [78%], [45%],
    [0], [A1 | C1 | M1], [20], [0.40], [5%], [50%], [85%],
    [1], [A1 | C0 | M1], [10], [0.52], [20%], [60%], [80%],
    [1], [A1 | C1 | M1], [10], [0.45], [20%], [55%], [70%],
    [2], [A1 | C0 | M1], [10], [0.57], [30%], [65%], [70%],
    [2], [A1 | C1 | M1], [10], [0.62], [40%], [70%], [60%],
    [3], [A1 | C0 | M1], [10], [0.55], [30%], [65%], [70%],
    [3], [A1 | C1 | M1], [10], [0.48], [20%], [55%], [70%],
    [4], [A1 | C0 | M1], [10], [0.45], [10%], [55%], [80%],
    [4], [A1 | C1 | M1], [10], [0.50], [30%], [60%], [60%],
    [5], [A1 | C0 | M1], [10], [0.35], [10%], [45%], [70%],
    [5], [A1 | C1 | M1], [10], [0.55], [30%], [65%], [70%],
  ),
  caption: [Mean outcomes by number of past rounds shown and prompt configuration, `gpt-oss:120b-cloud` on the ten 2A1L1G cooperative maps (round limit 20). Score ratio is the score divided by the maximum score; round limit is the share of runs that reached it.],
) <tab:history-rounds-results>

With ten runs per cell, the differences between two history lengths are within the noise. To estimate the size of the effect, the runs with at least one past round were compared with the runs without history, and a linear slope over the number of past rounds was fitted. The 95% confidence intervals come from a bootstrap over the maps, since the runs on the same map are not independent (@fig:history-effects). With the two configurations pooled, the difference in score ratio is −0.05 (95% CI [−0.11, 0.03]) and the difference in success rate is −0.06 ([−0.19, 0.05]). Showing past rounds therefore has no measurable effect on the outcomes, and an effect larger than about 0.11 on the score ratio can be excluded for this setting.

#figure(
  image("images/history/effects_2A1L1G_coop.png", width: 100%),
  caption: [Effect of showing past rounds on the 2A1L1G cooperative maps. Left: mean with history (at least one past round) minus mean without. Right: change per extra past round. Points are estimates and lines are 95% bootstrap confidence intervals over the maps. The first six rows are outcomes, the last four describe the behaviour of the agents.],
) <fig:history-effects>

The two configurations seem to react in opposite ways. Without chain-of-thought, the success rate drops from 55% without history to 20% with one past round. However, this is mostly explained by the way the condition with no past round was built. Its runs made after the fix of the history code are clearly better than the older ones (80% against 30% success). When only the runs of the main batch day are kept, the difference with and without history becomes −0.08 ([−0.35, 0.18]). With chain-of-thought, the success rate increases with history, by 0.23 ([0.12, 0.34]) on all runs and by 0.18 ([0.08, 0.28]) on the runs of the main batch day. This result relies on small groups and is one comparison among many, so it was tested again in a dedicated batch.

@tab:history-confirm gives the results of this second batch. With two past rounds, the success rate goes from 25% to 37% and the score ratio from 0.50 to 0.56, but the confidence intervals include zero for every outcome. The improvement goes in the same direction as before but is about half as large (+0.11 instead of +0.23 on the success rate), so the first result is not confirmed. With six runs per map, an improvement larger than about 0.27 on the success rate and 0.16 on the score ratio can still be excluded.

#figure(
  table(
    columns: (2fr, 1fr, 1fr, 2fr),
    align: (left, center, center, center),
    inset: 4pt,
    [*Measure*], [*0 past rounds*], [*2 past rounds*], [*Difference [95% CI]*],
    [Success], [25%], [37%], [+0.11 [−0.07, 0.27]],
    [Score ratio], [0.50], [0.56], [+0.06 [−0.05, 0.16]],
    [Exit rate], [61%], [65%], [+0.04 [−0.06, 0.12]],
    [Round limit reached], [70%], [57%], [−0.13 [−0.33, 0.08]],
    [Back-and-forth moves], [0.17], [0.15], [−0.02 [−0.06, 0.03]],
    [Revisited cells], [0.15], [0.14], [−0.01 [−0.05, 0.03]],
    [Waiting plan kept], [0.30], [0.36], [+0.06 [−0.01, 0.13]],
    [Plan reversed], [0.09], [0.05], [−0.04 [−0.06, −0.02]],
  ),
  caption: [Second history batch: A1 | C1 | M1, `gpt-oss:120b-cloud`, ten 2A1L1G cooperative maps, six runs per map and condition (59 and 60 runs). The 95% confidence intervals come from a bootstrap over the maps. The last four rows are shares of the moves or of the pairs of consecutive announcements.],
) <tab:history-confirm>

The history does change the behaviour of the agents. With at least one past round, the agents go back to the cell they just left less often (−0.05 of their moves, [−0.08, −0.03]) and enter a cell they already visited less often (−0.08, [−0.12, −0.04]). Most of this change appears with the first one or two past rounds and does not grow afterwards. The messages give a similar picture. The agents usually announce their move, and the announced cell is reached in about 95% of the cases, so the past messages in the prompt are a reliable record of what the agents did. Comparing the announcements of two consecutive rounds, the agents keep the same plan more often with history, but the increase comes almost entirely from plans of waiting at the same cell (from 31% to 45% of the pairs, a difference of 0.14 with 95% CI [0.01, 0.25]), while plans of moving are kept as often as without history.

The second batch only partly reproduces these changes. The decrease in back-and-forth moves and in revisited cells is smaller and no longer clear (@tab:history-confirm). On the other hand, the agents reverse their announced move less often with two past rounds, that is they announce a move in the opposite direction of the one they announced in the previous round (from 9% to 5% of the pairs, [−0.06, −0.02]). Plans of waiting are again kept more often, but here the interval includes zero.

This may explain why the change in behaviour does not improve the outcomes. Most of the failed runs on these maps end at the round limit, and in these runs the agents spend a large part of the episode staying in place rather than wandering, for example waiting for a teammate to block a laser. About half of all actions are STAY, and the runs that reach the round limit actually contain fewer back-and-forth moves than the others. A history that helps the agents keep their decisions also helps them keep a waiting plan. Waiting is not always a mistake in these maps, since an agent sometimes has to stay on a laser to block it for a teammate, but the current measures do not separate useful from useless waiting.

On Level 6, the four-agent map, the confidence intervals on the outcomes are between ±0.3 and ±0.6, and they only describe one map. These runs do not allow any conclusion on the effect of the history.

Overall, in this setting, showing past rounds makes the agents a bit more consistent in their plans, but has no measurable effect on the team outcomes. The improvement with chain-of-thought seen in the first runs was not confirmed by the second batch. Both batches point towards a small positive effect, so a small improvement cannot be ruled out, but if it exists it is too small to be detected with about 60 runs per condition.

#todo[To be checked]
== APi usage 

=== Duration 

#figure(image("images/api_duration/2A1L1G_coop_api_duration.png", width: 50%), caption: [2A1L1G cooperative]) <fig:2A1L1G_cooperative_api_duration>

#figure(image("images/api_duration/2A2L1G_inter_api_duration.png", width: 50%), caption: [2A2L1G interdependent]) <fig:2A2L1G_interdependent_api_duration>

=== Cost 


= Discussion
#todo[ex: why LLMs succeed or fail, failure taxonomy]

= Limitations

= Conclusion


#pagebreak()
#bibliography("bibtex.bib", style: "ieee")



#pagebreak()
= Annexes 




// =====================================================================================================================


// === Multi-agent Markov Decision Process 

// A Multi-agent Markov Decision Process (MMDP) [Boutilier, 1996] is described as a tuple
// $⟨n, S, A, T, R, s_0, s_f, gamma⟩$, where $n$ is the number of agents, $S$ is the set of states, and $A = A_1 times dots times A_n$ is the set of joint actions, with $A_i$ the set of actions available to agent $i$. The transition function $T: S times A arrow.r Delta(S)$ gives the probability of transitioning from state $s$ to state $s'$ by taking action $a$. The reward function $R: S times A times S arrow.r RR$ gives the reward obtained by transitioning from $s$ to $s'$ after performing joint action $a$. The initial state is $s_0 in S$, $s_f$ is the final state, and $gamma in [0, 1)$ is a discount factor.

// A transition is defined as $tau = ⟨s, a, r, s'⟩$, where $s, s' in S$, $a in A$, and $r in RR$. An episode of length $l$ is a sequence of transitions $tau_1, dots, tau_l$ such that $tau_1 = ⟨s_0, a, r, s'⟩$ and $tau_l = ⟨s_(l - 1), a, r, s_f⟩$.

// Each agent $i$ acts according to a policy $pi_i: S arrow.r Delta(A_i)$. Their objective is to find the joint policy $pi = ⟨pi_1, dots, pi_n⟩$ that maximises their expected discounted reward:
// $ E[sum_(t = 0)^infinity gamma^t R_t | s = s_0, pi] $.

// The action-value function of a policy measures the expected return obtained by taking action $a$ in state $s$ and then following policy $pi$. In particular, we define the joint action-value function as $Q^pi: S times A arrow.r RR$. Scenarios in which agents receive individual observations of the state instead of the full state are referred to as Decentralised Partially Observable Markov Decision Processes @oliehoek_concise_2016.

// #todo[This is a copy/paste of Yannick's paper, write your own explanation]


// === Challenges
// - The authors identify a difficult combination of *perfect coordination, interdependence, and zero-incentive dynamics*. In practical terms, an agent’s unilateral mistake can cause a penalty or end the episode; agents sometimes need one another to progress; and some necessary cooperative actions receive no immediate reward. The authors argue that this creates *state-space bottlenecks* that are difficult for learning agents to discover and pass through. *(Molinghen et al., §3.1, PDF pp. 5–6; also abstract, PDF p. 1.)*

// - In their *Level 6 experiments* with IQL, VDN, and QMIX, the agents learned some local coordination—for example, blocking lasers for teammates—but did not learn to reliably complete the overall task. None reached the maximum score, and at most half the agents reached the exits. The authors note that the policies did not wait for all agents to finish. *(§4.1, Figure 3, PDF p. 9; §5.1, Figure 5 and Table 1, PDF pp. 11–12; §6, PDF p. 14.)*

// - They also tested prioritized experience replay (PER), n-step returns, and random network distillation (RND); these additions did not resolve the Level 6 difficulty in their experiments. The authors’ explanations—that PER may overemphasize penalties, and n-step returns may spread sparse penalties backward—are presented as hypotheses, not established mechanisms. *(§4.2, Figure 4, PDF pp. 10–11; §§5.2–5.3, PDF pp. 13–14.)*

// - *Scope:* These results concern the algorithms and setup tested in the paper, especially Level 6. They do not prove that RL in general cannot solve LLE, or establish failure on every level.