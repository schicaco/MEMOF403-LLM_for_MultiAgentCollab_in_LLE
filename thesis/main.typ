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

#show heading.where(level: 4): set heading(numbering: none, outlined: false)


= Introduction

Many tasks cannot be done by one agent alone: several agents have to work together, and sometimes one of them has to help another one without getting anything for it. Learning this kind of cooperation is difficult. In Multi-Agent Reinforcement Learning (MARL), the agents learn by trial and error from the rewards they receive. So when helping a teammate is not rewarded, they have to discover by chance that it is useful.

The Laser Learning Environment (LLE) @Molinghen2024LLE was created to study this problem. It is a grid where the agents have to collect gems and reach the exits without being killed by the lasers. Each laser has a colour, and only the agent of the same colour can block it to let the others pass. Blocking a laser gives no reward, but without it the team often cannot finish the map. On the most difficult map of LLE, the MARL algorithms tested by Molinghen et al. @Molinghen2024LLE never complete the task.

Large Language Models (LLMs) offer another way to control the agents. They do not have to learn the game from zero, since the rules can be explained to them in a text. They can also reason before acting and send messages to each other. Li et al. @Li2023tom have already shown that LLM agents can work together in a text game, but the agents play one after the other and cannot die. In LLE, all agents move at the same time, and one mistake can end the game.

In this thesis, we test if LLM agents can cooperate in LLE. Each agent is controlled by its own LLM, which receives a description of the map in text and chooses the next action. We first look at whether the agents can complete maps where they need each other, and why they fail. Then we test what can help them: the information given in the prompt, like the messages of the teammates or the available actions, and a list of lessons learned from previous episodes.

The thesis is organised as follows. We first present the background and the related work on MARL, LLE and LLM agents. Then we formulate the problem and the research questions, and we describe our method and the experimental setup. Finally, we present the results, and we discuss them with their limitations before the conclusion.




// This thesis investigates whether independently LLM-controlled agents can coordinate in the Laser Learning Environment (LLE), and how well they perform on the environment’s coordination-critical tasks. In particular, it examines whether the agents can reach the exit and collect all available gems, thereby achieving the maximum map score n+g+1 , where n  is the number of agents and g  is the number of gems. The study analyzes not only task completion and score, but also the agents’ coordination behavior and the conditions under which they succeed or fail.

#todo[it's to give an idea]


//======================================================================================================

#pagebreak()
= Background & related work

== Laser Learning Problem

The Laser Learning Environment is a multi-agent grid world populated by agents of different colours. It includes various types of elements: floor, wall, laser, laser source, gems, start and exit tiles. The main objective in this environment is for all agents to reach the exit tile while getting the maximum score value.

However, to do so, depending on the map, the agents must overcome several constraints. Since laser beams are deadly to agents of a different colour, an agent cannot cross a laser unless it matches their colour. To get around this, agents must cooperate: one can block a laser beam, allowing another to pass safely. This makes the game fully cooperative, as success depends on helping teammates advance through the level.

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


== Cooperative MARL

This section introduces the formal framework and the learning methods used as references in related work of LLE.

=== Multi-agent Markov Decision Process (MMDP) <sec:mmdp>

// Defines the problem 

In an MMDP @boutilier1996, a team of $n$ agents acts in a shared environment, and every agent sees the full state. It is a tuple 

$ (n, S, A, T, R, s_0, s_f, gamma) $

 Here, $S$ is the set of states and $A = A_1 times dots.c times A_n$ is the set of joint actions, where $A_i$ is the set of actions available to agent $i$. The transition function $T(s, a)$ gives the probability distribution over next states $s'$ when the team plays joint action $a$ in state $s$. The reward
function $R(s, a, s')$ gives the team reward for that transition. The episode starts in $s_0$ and ends in $s_f$, and $gamma in [0, 1)$ discounts future rewards.

Each agent $i$ follows a policy $pi_i: S -> Delta(A_i)$.Together, they form the joint policy $pi=(pi_1, dots.c, pi_n)$, and the team seeks the policy that maximises

$ E[ sum_(t=0)^infinity gamma^t R_(t) | s = s_0, pi ]. $

The joint action-value function $Q^pi(s, a)$ is the expected return when the team plays $a$ in state $s$ and then follows $pi$.

When the agents do not see the full state but only receive their own observation of it, the problem is called a Decentralised Partially Observable Markov Decision Process (Dec-POMDP) @oliehoek_concise_2016.

=== Value-based methods

// Explain how joint action-value function are solve (To choose what to do in state $s$, the team compares the Q-values of all the joint actions in $A$ and takes the one with the highest value.)

Value-based methods learn a Q-function, which estimates the expected return of each action in a given state, and the agents then choose the actions with the highest value.

==== Independent Q-Learning (IQL)
The simplest approach is independent Q-learning (IQL): each agent learns its own Q-function and treats the others as part of the environment.

When multiple agents collaborate, we face the problem of *non-stationarity*. As the other agents also learn and change the environment, they must not only learn from their own strategies but also adapt to those of the other agents, which makes learning more challenging. 


==== Value Decomposition Networks (VDN)

The Value Decomposition Network (VDN) @sunehag2017VDN introduces a simple yet effective idea: rather than learning a single joint Q-function for the entire team, the total team value is approximated as the sum of the individual Q-values of each agent.

Formally:

$
Q_"tot"(s, a_1, dots, a_n) approx sum_(i=1)^n Q_i(s_i, a_i)
$

This is one way to deal with the non-stationarity problem in cooperative multi-agent environments

==== QMIX

QMIX @rashid2020QMIX extends VDN. Each agent learns an action-value function, $Q_i$, from its local observation and action history. A mixing network combines these individual values into a joint value, $Q_"tot"$, conditioned on the global state available during training.

$ Q_"tot" = f_"mix"(Q_1, Q_2, dots, Q_n | s) $

During execution, each agent only uses its own $Q_i$, so the best action for each agent must also be the best one for the team. To ensure this, $f_"mix"$ can be non-linear, but it has to be monotonic: when the value of one agent increases, the joint value cannot decrease.

$ (partial Q_"tot") / (partial Q_i) >= 0 quad "for every agent" i. $

This is enforced by keeping the weights of the mixing network non-negative. The limitation is that QMIX cannot perfectly represent situations where the best action of an agent depends on what the other agents do at the same time step.



=== Centralised Training with Decentralised Execution (CTDE) <sec:ctde>

CTDE @oliehoek_concise_2016 is a common approach used in multi-agent reinforcement learning to deal with the challenges of coordination and partial observability. The idea is simple: during training, agents can use *extra information* (like the global state or other agents’ observations), but during execution, each agent must act *independently*, based only on its own local observation.

So in practice:
- *Centralised training* means the algorithm can access the full environment state and even other agents' actions to help learn better policies.
- *Decentralised execution* means that once training is done, each agent has to make decisions using only what it can see on its own.

This setup helps solve the problem of *non-stationarity*, where the environment changes from each agent's point of view as others are learning. It also allows agents to learn *cooperative behaviour* using shared information, while still being able to act independently at test time.

CTDE is used in many MARL algorithms like *VDN* and *QMIX*.


 #pagebreak()
== Related work over the LLE problem


=== Using RL techniques


Cooperative multi-agent problems have been studied with reinforcement learning (RL) in environments such as Hanabi @bard2019Hanabi and Overcooked @wu2020too. For LLE, Molinghen et al. @Molinghen2024LLE tested three of the value-based methods presented above: IQL, VDN and QMIX.


#figure(
  image("images/LLE_VDN_baseline.svg", width: 50%), placement : top, 
  caption: [Training score and exit rate over time for IQL, VDN and QMIX on Level 6 (@fig:level-6). with 95% confidence interval, capped by the minimum and
maximum @Molinghen2024LLE],
) <fig:lle-vdn-baseline>


According to the results in @fig:lle-vdn-baseline from the original LLE paper @Molinghen2024LLE, VDN was the most successful among the tested baseline algorithms. While more advanced methods like QMIX @rashid2020QMIX were also evaluated, VDN performed better in terms of both score and exit rate, on Level 6, which has the highest level of interdependence among all the levels.

However, in the experiments with IQL, VDN, and QMIX, none of the three algorithms learned to complete the task. The agents learned some local coordination, but at most half of them reached the exits: two agents left the map without helping the two others to pass. The authors explain this by the interdependence between the agents and by the zero-incentive dynamics of the game: blocking a laser gives no reward, so nothing encourages the agents to do it for their teammates.

The agents are trained for 1 million steps, and the results are averaged over 20 seeds. The episode is limited to $floor("width" times "height" / 2)$ steps, which gives 78 steps on Level 6 ($12 times 13$).

The maximum score on Level 6 is $4 + 4 + 1 = 9$. The authors describe the optimal policy as follows: (i) agent green collects the gem in the top left corner; (ii) agent red blocks the red laser and waits for every other agent to cross; (iii) agent yellow crosses the red laser and collects the gem that only it can collect, near the yellow source; (iv) agent yellow blocks the yellow laser for every agent to cross; (v) the agents collect the remaining gems in the bottom half; (vi) the agents go to the exit tiles. Such an episode takes about 30 steps, well below the limit of 78. The best learned policy only completes steps (i), (iii) and (v): agents red and yellow escape the top half of the map, collect the gems on that side and reach the exit, while agents green and blue are not waited for. This gives a score of 6 and an exit rate of 0.5.

The authors also show that the agents achieve perfect coordination. After training, they learn low $Q_i$-values for walking into a deadly laser and for releasing a laser beam on another agent. Agents red and yellow learn to block lasers for each other, with the right timing, in order to reach the bottom half of the map. What they do not learn is to wait for the remaining agents. 

// To try to improve VDN, the authors add three common extensions of Q-learning. Prioritised experience replay (PER) and 3-step return give worse results than VDN alone, and intrinsic curiosity with random network distillation (RND) gives results similar to VDN. The authors relate the poor results of PER and n-step return to the zero-incentive dynamics of the game and to the high probability of dying while exploring, which leads the agents to learn more conservative policies. These explanations are given as hypotheses. In any case, none of these extensions allows the agents to escape the state space bottlenecks of Level 6.µ


==== Challenges 

- *Interdependence makes exploration hard*. Some parts of the map can only be reached if another agent blocks a laser. These passages are called *state-space bottlenecks*. To learn how to pass them, the agents first have to find the right sequence of actions by chance during exploration.
- *Zero-incentive dynamics give no guidance*. Blocking a laser gives no reward, so nothing tells the agents that they are on the right track when they pass a bottleneck.

In short, the agents learn perfect coordination over a few steps, but they fail at the long-term coordination needed to complete the task @Molinghen2024LLE. These difficulties are linked to how RL agents learn: they have to discover the cooperative actions by exploration, and they are only guided by the reward. An LLM agent does not learn from the reward in this way: the rules, including how laser blocking works, are given to it in the prompt. Whether this allows it to pass the bottlenecks of LLE is one of the questions of this thesis.



=== Certified cooperation

A shared reward gives the agents a common goal, but it does not say whether they actually need to cooperate to reach it. In LLE, some maps look cooperative but can still be solved by each agent on its own path. Molinghen et al. @molinghen2026certifying address this problem by *certifying* whether a map requires cooperation.

In their work, cooperation means that one agent blocks a laser so that a teammate can pass safely. They model LLE as a multi-agent path finding problem with a fixed horizon $t_max$, which is the maximum number of steps to finish the map, and encode the rules of the game as a logical formula. A solver can then check two things for a given map:

- the map *admits* cooperation: at least one winning trajectory (a sequence of moves that finishes the map) contains a cooperative event;
- the map *requires* cooperation: every winning trajectory within $t_max$ steps contains a cooperative event, so the task cannot be completed without it.

They also describe six profiles of cooperation, depending on who helps whom and in which order. The most important one for this thesis is the *interdependent* profile, where an agent helps a teammate and the help later comes back to it. 

// These checks can be used as a filter on randomly generated maps, to keep only the maps that require a given type of cooperation. The maps of this thesis were generated and checked in this way (see @sec:maps).

In a first experiment, they train five MARL algorithms (DQN, VDN, QMIX, IPPO and MAPPO) on $5 times 5$ maps with two agents and one laser. They compare *independent* maps, which can be won without cooperation, with *cooperative* maps, which require it. The agents are trained for one million steps on 1 to 500 maps, and tested on 500 unseen maps.

#figure(
  image("images/layouts_training_500.png"),  placement : top,  caption: [Effect of the number of training layouts on final policy generalization, for independent (left) and cooperative (right) 5 × 5 layouts with two agents and one laser. The top row reports exit rate, the mean fraction of agents that exit; the bottom row reports joint success rate, the fraction of episodes in which both agents exit]
) <fig:layouts-training-500>

As shown in @fig:layouts-training-500, training on more maps helps on independent maps: the joint success rate on unseen maps goes from 0.08 with one training map to 0.70 with 500 maps. On cooperative maps, it never goes above 0.004. The exit rate still increases, but almost only because one agent escapes alone. For example, MAPPO has an exit rate of 0.436, but only 0.2% of its episodes end with both agents out.

// In a second experiment, they use $9 times 9$ maps with three agents and two lasers, with a different profile of cooperation for each group of maps. The results are also very low: after training, none of the test episodes on the interdependent maps was solved.

Two points from this paper are important for this thesis. First, when a map is certified for the round limit used, a successful episode necessarily contains cooperation, so the success rate is a direct measure of cooperation. Second, the exit rate alone can hide a failure to cooperate. This is why the success rate is the main metric here, and the exit rate is only reported next to it.


== Large Language Models (LLMs)

A Large Language Model (LLM) is a neural network trained on a very large amount of text to predict the next token of a sequence @zhao2023survey. A token is a piece of text, often a word or a part of a word. Given the tokens already written, the model gives a probability for each possible next token. It then generates a text one token at a time, each new token being added to the input for the next one. 

// Most current LLMs are based on the Transformer architecture @vaswani2017attention and have billions of parameters.

The text given to the model is called the *prompt*. The model can only read a limited number of tokens at once, called its *context window*, so the length of the prompt matters. The next token is sampled from the probabilities given by the model, and a *temperature* parameter controls how random this choice is. Because of this, the same prompt can give different answers, which is why each experiment of this thesis is repeated several times.

When they are large enough, LLMs can solve a new task only from a description and a few examples given in the prompt, without changing their weights. This is called *in-context learning* @brown2020language. When the prompt contains a few solved examples, this is called *few-shot prompting*. When it only contains the description of the task, it is called *zero-shot prompting*.

However, a model that is only trained to predict the next token does not always do what the user asks. For this reason, models are also fine-tuned to follow instructions, using answers written by humans and human rankings of the answers of the model @ouyang2022training. In-context learning and this ability to follow instructions make it possible to use an LLM as an agent (see @sec:llm-agents). 


=== LLM agents <sec:llm-agents>

An agent is something that observes its environment and acts on it. An LLM alone only generates text, so it is not an agent by itself. In an *LLM agent*, also called LLM-based agent, the decisions are made by the LLM: it receives the observations as text, and its answer is converted into an action in the environment.

Unlike RL agents, which learn a policy through training, an LLM agent relies on the knowledge already contained in the model and on the instructions given in its prompt. To be able to make decisions, it needs a context. This context usually contains a description of the environment and its rules, the goal of the agent, the actions it can take, and the format of the expected answer.

The agent then works in a loop. At each step:
+ it receives the current observation, converted into text and added to the prompt;
+ the LLM generates an answer;
+ the action is extracted from this answer and executed in the environment.

In a game, this conversion between the environment and the text is done by a text interface, as in Li et al. @Li2023tom.

Wang et al. @wang2024survey describe LLM agents with four modules:
- *Profile:* the role given to the agent in its prompt.
- *Memory:* what the agent keeps from the past. Short-term memory is what is written in the current prompt. Long-term memory is kept outside the prompt and reused later.
- *Planning:* how the agent decides what to do, for example by reasoning step by step before it acts.
- *Action:* how the answer of the LLM becomes an action in the environment.


In the terms of the MMDP (@sec:mmdp), the LLM together with its prompt plays the role of the policy $pi_i$ of the agent. This policy is not learned from the reward. Changing what is written in the prompt can change the behaviour of the agent, while the weights of the model stay the same.

Compared with RL agents, this has some advantages. An LLM agent needs no training on the task, and the rules of a new environment can be given directly in natural language. It can also explain its reasoning in its answer, which helps to understand its decisions, even if this explanation does not always show how the decision was really made.

But there are also drawbacks. Each decision is a call to the model, which is slow and costly compared with the small neural networks used in RL. The answers are also not always correct: the model can invent facts, misread the state, choose an action that is not allowed, or not follow the expected format. 

#pagebreak()
=== Reasoning and learning from experience 

==== Chain-of-Thought (CoT)

#figure(
  image("images/CoT.png", width: 80%), placement: top, caption: [Example of Chain-of-Thought (CoT) prompting @wei2023chainofthought]
) <fig:cot>


Chain-of-Thought (CoT) @wei2023chainofthought prompting is a method that encourages language models
to generate intermediate reasoning steps before arriving at a final answer. Rather
than immediately producing a solution, the model is prompted to reason through
the task step-by-step in natural language. This technique has been shown to significantly improve performance on complex tasks such as mathematical reasoning or
logic puzzles. In @fig:cot, for example, the model gives a wrong answer with standard prompting, but finds the right one when it writes the steps of its reasoning.

It was shown to be effective for models with at least 100 billion parameters, as smaller models often lack the capacity to maintain coherent reasoning across multiple steps.


==== React : Synergizing reasoning and acting

ReAct @yao2022react combines reasoning and acting in the same prompt. With CoT alone, the model reasons only with its own knowledge, without any contact with the environment, so it can invent facts, and one error at the beginning can make the rest of the reasoning wrong. On the other side, an agent that only generates actions does not reason about its goal or about what it has already done.

In ReAct, the LLM interacts with the environment step by step. At each step, it receives an observation and can write a *thought* before choosing an action. A thought does not change the environment, it is only added to the context of the agent. It helps the agent to make a plan, to follow its progress, and to change the plan when something unexpected happens. In the two examples of @fig:react, only ReAct solves the task.

The authors test it on question answering and on two text-based interactive tasks. On ALFWorld, a household game, the best ReAct run reaches a success rate of 71%, against 45% for the same agent without thoughts.

The authors also report a frequent failure of ReAct: the model repeats its previous thoughts and actions and is not able to get out of this loop.

// The agent loop of this thesis follows the same idea. At each round, the agent receives an observation of the grid, and when chain-of-thought is enabled it writes a `Reasoning` section before its action. When it is disabled, the agent answers with an action only, which corresponds to the Act baseline of ReAct. Unlike ReAct, no example trajectories are given in the prompt.

#pagebreak()

#figure(
  image("images/ReAct.png", width: 80%), caption: [Comparison of ReAct with standard prompting, CoT and acting only, on two tasks @yao2022react]
) <fig:react>

==== Reflexion: Learning from verbal feedback

Reflexion @shinn2023reflexion lets an LLM agent improve over several trials of the same task, without updating the weights of the model. The authors call it *verbal reinforcement*: instead of learning from a reward, the agent receives feedback written in natural language.

The idea is to learn from its own mistakes. It uses three parts:
- *The Actor* is the agent that plays the task, for example with ReAct.
- *The Evaluator* gives a score to what the agent did, for example success or failure.
- *The Self-Reflection model* is an LLM that reads the episode and its score, and writes what went wrong and what to do differently.

The agent then tries the same task again, with this reflection in its prompt. This is repeated until the task is solved or the maximum number of trials is reached. Only the last one to three reflections are kept, so that the prompt does not become too long.

On ALFWorld, ReAct with Reflexion solves 130 of the 134 tasks after 12 trials, while ReAct alone stops improving after 6 or 7 trials. But it does not work on every task. On WebShop, an online shopping website, the agent does not improve after four trials and does not write useful reflections. According to the authors, Reflexion cannot solve tasks that need a lot of exploration.

#pagebreak()
==== Expel: Learning from past experience

#figure(
  image("images/expel.png", width: 50%),placement:top,  caption: [Overview of ExpeL: the agent gathers experiences during training, extracts insights from them, and uses both during evaluation @zhao2024expel]
) <fig:expel>


ExpeL @zhao2024expel is an LLM agent that learns from its own experience without updating the weights of the model. Fine-tuning a model is costly and needs access to its weights, which is not possible for models used through an API. Prompting methods do not have this problem, but the agent does not remember anything from one task to the next. ExpeL keeps what the agent learned in natural language, inside the prompt.

ExpeL works in three stages, shown in @fig:expel:
+ *Gathering experiences.* The agent, based on ReAct, attempts a set of training tasks. When it fails, it reflects on its failure and retries the task, using Reflexion. Successful and failed attempts are stored in an experience pool.All the attempts, successful or not, are kept.
+ *Extracting insights.* A second LLM, which does not play, receives either a failed and a successful attempt at the same task, or a list of successes from different tasks. It updates a list of *insights* (short rules in natural language) with four operations: ADD, EDIT, UPVOTE and DOWNVOTE. Each insight has an importance count that increases with UPVOTE and EDIT and decreases with DOWNVOTE, and it is removed when the count reaches zero. This protects the list against misleading insights, since even a successful attempt can be suboptimal.
+ *Evaluation.* On new tasks, the agent has a single attempt. Its prompt contains the full list of insights and the most similar successful attempts from the pool, used as examples.

On ALFWorld, the success rate goes from 40% with ReAct to 59% with ExpeL. The authors also show that using both the insights and the examples works better than using only one of them.



== Cooperation between LLM agents related work

#figure(
  image("images/ToM_paper_framework.png", width: 80%), caption: [Framework of Li et al. @Li2023tom. A text interface converts the state of the game into text for the three agents, and their answers into actions. After each observation, the agents update their belief state, then choose an action and send a message.]
) <fig:ToM_framework>


Modern Large Language Models (LLMs) show impressive reasoning and planning abilities in single-agent settings. However, their performance in multi-agent settings is less explored. 
Which lead to the question : How can LLMs be effectively utilized in multi-agent collaborative scenarios?

In the Li et al. @Li2023tom research, it explores whether LLM agents can plan, communicate, and coordinate in a team task and compares them to reinforcement learning baselines (MAPPO). 

They introduce a new text-based multi-agent environment which consists in a search and rescue mission: Three agents, Alpha, Bravo and Charlie, must find and defuse colour-coded bombs spread over five rooms connected as a graph #footnote[The nodes are the rooms and the edges are the hallways]. Each bomb has a sequence of one to three colours, and the agents must use the wire cutters in the right order to defuse it. The agents act sequentially (one after the other) choosing one of the following actions: move to an adjacent room, inspect a bomb or apply a wire cutter. They can also send a message to their teammates. The models tested are GPT-3.5, called ChatGPT in the paper, and GPT-4. The three agents of a team always use the same model. 

Each agent is regularly informed of the team score, the content of its current room, the location of its teammates and the messages received. The team gets 10 points for each phase of a bomb that is correctly defused. 


There is some key constraints to this introduced environment : 
- Partial observability: each agent only see their current room 
- Communication: only through text message
- Turns : agents act one after the other 
- Coordination : each agent have different colored wire cutters, they must synchronize to finish the game. 


To evaluate how well the LLM agents cooperate, Li et al. @Li2023tom compare them with two methods that do not use an LLM: a reinforcement learning algorithm (MAPPO) and a planner (CBS). MAPPO @yu2022mappo is an actor-critic MARL algorithm that follows the CTDE principle: each agent has its own policy, and a shared critic uses the global state during training. The CBS planner is based on Conflict-Based Search @sharon2015cbs, a multi-agent path finding algorithm, that Li et al. extend to also assign the bombs to the agents. It plans for the whole team with full information, so it gives an optimal reference rather than a fair competitor. They also add a random baseline, where the agents choose their actions at random. 

#figure(table(
  columns: 4,
  align: (left, center, center, center),
  inset: 7pt,
  table.header(
    [*Agent*],
    [*Score*],
    [*Rounds to Completion*],
    [*Valid Action %*],
  ),
  [ChatGPT], [43 ± 4.7], [30.0 ± 0.0], [62.5%],
  [GPT-4], [90 ± 0.0], [28.3 ± 2.6], [71.8%],
  [GPT-4 + Belief], [90 ± 0.0], [12.3 ± 2.0], [86.1%],
  [MAPPO], [90 ± 0.0], [11.0 ± 0.0], [N/A],
  [CBS Planner], [90 ± 0.0], [6.0 ± 0.0], [N/A],
  [Random], [38 ± 14.7], [30.0 ± 0.0], [N/A],),
  caption: [Results of Li et al. @Li2023tom (mean ± standard deviation): team score, number of rounds to finish the mission, and percentage of actions that are allowed by the rules.],
) <tab:li-results>

The results are summarised in @tab:li-results. GPT-4 teams reach the maximum score, but almost at the round limit. With an explicit belief state (see @sec:belief-state-bg) they are more than twice as fast, close to MAPPO, which needed 45 million timesteps of training. The CBS planner stays the fastest, but it has centralised coordination and perfect information. ChatGPT teams never complete the task and score close to the random baseline. The authors also observe emergent collaborative behaviours: in one example, Alpha takes the role of team leader on its own and gives sub-tasks to the other agents.
  

=== Text interface and limitations

An LLM agent cannot read the state of the game directly. The environment has to be turned into text, and the answer of the LLM has to be turned back into an action. In Li et al. paper @Li2023tom, a rule-based text interface does both. For the observations, it fills templates with the current round, the team score, the feedback on the last action, the contents of the current room, the positions of the teammates and the messages received. For the actions, the LLM is asked to answer in a fixed format, and the action is found by keyword matching. If the answer cannot be encoded or the action is not allowed, the interface sends an error message, such as "There is no bomb in the current location, Room X, for you to inspect.", and the agent can correct itself.

At each round, the prompt contains the rules of the game and the interaction history. Because of the input size of the model, only the rules and the history of the last two rounds are kept (4096 tokens).

Two systematic failures of LLM agents were identified:

- *Long-horizon contexts.* The agents sometimes choose actions that break the rules, like moving to a room that is not connected to their current room, or using a cutter they do not have. The information is in the prompt, but the LLM overlooks it because it is far from the question at the end. GPT-4 makes fewer of these errors with 71.8% of its action being valid against ChatGPT that has 62.5% of valid actions.
- *Hallucination.* The agents sometimes choose actions that are valid but useless, like searching for a bomb that was already defused, or claiming the sequence of a bomb they never inspected. These actions come from false beliefs about the state of the game. With messages, one agent's false belief can also be passed on to the whole team.


=== Belief state <sec:belief-state-bg>

LLMs have no memory between two calls: they only know what is in the prompt. As the full history doesn't fit in it, an agent can forget what it saw or what a teammate told it. To solve this, Li et al. @Li2023tom give each agent a *belief state*: a short text that summarises what the agent knows about the game, and that is added to the prompt at each round.

The belief state is written by the LLM itself. After each observation, the agent is asked to update it with the important information, like the location and the sequence of each bomb. For example, when Alpha inspects bomb 1, it changes the sequence of this bomb from unknown to red, and keeps it until the next update. The agents receive an initial belief state that shows the format, but no example of how to update it (zero-shot). The idea comes from chain-of-thought prompting @wei2023chainofthought, where a complex task is split into intermediate steps.

With the belief state, GPT-4 makes 50.7% fewer invalid actions and the team is 130% more efficient (@tab:li-results). It also improves the theory of mind of the agents, which is measured with questions during the mission:
- *Introspection:* what the agent itself knows (from 80.0% to 97.2% of correct answers).
- *First-order:* what a teammate knows (from 60.0% to 80.1%).
- *Second-order:* what a teammate thinks that the agent knows (from 64.3% to 69.4%). It stays the hardest one.


=== Other recent work

More recent work shows that cooperation is still difficult for LLM agents. Agashe et al. @agashe2025llmcoordination test them on several cooperative games. On Overcooked, the best LLM is as good as RL methods. But on Hanabi, where an agent has to reason about what its partner knows and wants, it is much weaker than them.

Tessera et al. @tessera2026alem introduce ALEM, a survival game where some tasks need several agents, sometimes at the same moment. The 13 LLMs tested only reach about 6% of the maximum reward on average. The authors also show that a model that is good at the individual tasks is not always good at coordinating, and that communication is what helps coordination the most.

Finally, Yadav et al. @yadav2026capable study a game where helping a teammate costs nothing, but gives no direct benefit to the agent that helps. Even then, and even when they are asked to work for the group, some LLMs do not help, and the more capable models do not always cooperate more.


=== Difference with LLE

The setting of Li et al. @Li2023tom is different from LLE on several points (@tab:li-vs-lle). In their game, cooperation is mostly about dividing the work between agents, an invalid action is corrected by feedback, and a mistake does not end the episode. In LLE, the agents move at the same time on a grid, one wrong step can kill an agent and end the episode, and the actions that make cooperation possible, like blocking a laser for a teammate, give no reward.

#figure(
  table(
    columns: (auto, 1fr, 1fr),
    align: (left, left, left),
    inset: 5pt,
    [], [Search and rescue mission *@Li2023tom*], [*LLE*],
    [Environment], [5 rooms connected as a graph], [Grid world],
    [Observation], [Partial (current room only)], [Full],
    [Turns], [Agents act one after the other], [Agents act at the same time],
    [Invalid action], [Feedback, the agent can try again], [The episode ends],
    [Mistakes], [A bomb explodes, the game continues], [An agent dies, the episode ends],
    [Cooperation], [Dividing the work (who defuses which bomb)], [Joint actions at the right time, without reward],
    [Runs], [3 trials per condition], [Usually 2 to 8 runs per configuration and map],
  ),
  caption: [Differences between the setting of Li et al. @Li2023tom and the setting of this thesis.],
) <tab:li-vs-lle>



//=====================================================================================================

#pagebreak()
= Problem formulation

#todo[To be checled AND rephrase]

== Research gap

Firs of all, the related work leaves two observations. First, MARL methods do not solve LLE. On Level 6, IQL, VDN and QMIX learn to block lasers for each other over a few steps, but never complete the task @Molinghen2024LLE. On small $5 times 5$ maps where cooperation is certified to be required, five MARL algorithms almost never get both agents out @molinghen2026certifying. The authors explains those results by the fact that in LLE, the cooperative actions give no reward, and RL agents have to discover them by exploration.

Second, LLM agents have been used for sequential decisions (@yao2022react, @zhao2024expel) and for cooperation between several agents (@Li2023tom). In these settings, however, the agents act one after the other, an invalid action is corrected by feedback, and a mistake does not end the episode. A more recent benchmark, ALEM @tessera2026alem, has joint actions and agents that can die, but its coordination tasks are rewarded, unlike blocking a laser in LLE. To our knowledge, LLM agents have not been tested in LLE, or in a setting that combines simultaneous moves, lethal mistakes and cooperative actions without reward.

An LLM agent does not need to discover the rules by exploration: they are written in its prompt. It is therefore an open question whether such agents can pass the bottlenecks that RL agents cannot, and, if they fail, where they fail.

== Objectives

The goal of this thesis is to see how LLM agents perform in LLE, when each agent is controlled by its own LLM. The main question is:

_How well do LLM agents cooperate in LLE, and what can help them to cooperate better?_

To answer it, we first test the agents on maps where they need each other and on maps where they do not, and we look at why they fail. Then we try to help them in two ways. The first one is to change the information given in the prompt. The second one is to give them lessons learned from previous episodes.


== Formal setting

LLE is a fully observable cooperative game, so it can be described as an MMDP $(n, S, A, T, R, s_0, s_f, gamma)$ (@sec:mmdp). The state $s_t$ contains the positions of the agents, the state of the lasers, the remaining gems and the exits. The joint action $a_t = (a_t^1, dots.c, a_t^n)$ is played by all agents at the same time, and each $a_t^i$ is one of NORTH, SOUTH, EAST, WEST or STAY.

In this thesis, each agent $i$ is controlled by its own instance of an LLM. The LLM is not trained: its weights stay fixed, and the policy of the agent is defined by the prompt it receives at each round:

$ a_t^i tilde pi_i (dot | p^i, b_t^i, m_(t-1)) $

where $p^i$ is the background prompt of agent $i$ (rules, objective, its name and colour, answer format), $b_t^i$ is its belief state, a text description of $s_t$ with the last $k$ rounds, and $m_(t-1)$ are the messages sent by the teammates at the previous round, when communication is enabled. All agents use the same model, and only the identity given in $p^i$ changes between them.

This corresponds to decentralised execution: each agent chooses its action alone, from its own prompt, without seeing the actions chosen by the others in the same round. Unlike CTDE (@sec:ctde), there is no centralised training. The only way for the agents to coordinate within a round is through what they can predict from the state and from the messages of the previous round.

The reward $R$ is not used to learn: the team score at the end of the episode is used only to evaluate the agents. An episode ends when all agents are on an exit, when an agent dies, or when the round limit is reached. In this implementation, it also ends when the answer of an agent cannot be parsed, or when it chooses an action that LLE does not allow.

== Research questions

The main question is divided into three sub-questions:

- *RQ1, task completion.* Can decentralised LLM agents complete LLE maps, and how does their success change when the map requires cooperation? Since the cooperative and interdependent maps are certified to require cooperation (@molinghen2026certifying), a success on these maps shows that the agents did cooperate. When they fail, the question is where: by dying, by stalling until the round limit, or because of an invalid answer.
- *RQ2, prompt information.* Which information in the prompt helps the agents: the list of available actions, chain-of-thought reasoning, communication between agents, and the number of past rounds in the belief state?
- *RQ3, learning from experience.* Can the agents improve doing something similar to training, with a list of lessons extracted from previous episodes and added to their prompt, compared with no memory and with a list of general rules written without experience?

== Scope

The following points are not studied in this thesis and are left for further research:
- *Comparison with MARL on equal terms.* The LLM agents are not trained, and they are not tested with the same protocol as the MARL baselines. The results of Molinghen et al. @Molinghen2024LLE on Level 6 are only used as a reference.
- *Partial observability.* All agents see the full map. LLE can also give partial observations, which would make the problem a Dec-POMDP.
- *Larger maps.* The generated maps are small ($5 times 5$, two agents), and Level 6 is the only map with four agents.
- *Other architectures.* Only one LLM per agent is tested. A single LLM controlling all agents, a central planner, or fine-tuned models are not considered.
- *Models.* Three models are tested through Ollama (gpt-oss 20b, gpt-oss 120b and deepseek-v4.1-flash). Their results are reported separately and are not pooled.




// ==========================================================================================

#pagebreak()
= Method

== Architecture: agent loop, belief state, message passing


#figure(
  image("images/LLM_for_multi-agent_collab_framework.png"),
  caption: [Framework for LLM agents in the Laser Learning Environment (LLE). Each agent receives a system prompt and a belief state describing the current episode. The LLM generates an action and, when communication is enabled, a message to teammates. The belief state is updated after each round with the new observations, actions and messages.]
) <fig:framework>



Each player in the tested LLE environment is implement as one independent `ChatAgent`, those are our `LLM agents`. 

The system prompt or what we can also call `background prompt`  defines the map size, the agent role (name and color) as well as its teammates roles, the rules of the environment, the team objective, and the response format. This part is fixed and will be receive by the agent at each round. 

The belief state contains the agent's position, the current round, the team score, the current state of the map and potentially the communication messages sent. 

At the beginning of an episode, the agents do not have previous observations and the belief state only describes the initial state. For the following rounds, the `LLM agent` keeps the belief states of the last round at least. The new belief is appended to a short history, so the agent can refer to earlier positions and interactions while deciding on its next action. The number of stored rounds can also be changed during verification experiments.

The agents act in rounds. In every round, the LLM is called for each agent and produces an action and, when communication is enabled, a message. The calls are made independently, but all actions are submitted to the LLE together at the end of the round. Therefore, the agents move synchronously in the environment. An agent that has reached an exit remains inactive: no API call is made for it, and it automatically continues to wait for the teammates.

Communication is implemented as delayed text message passing. A message generated by an agent is included in the belief states of the teammates at the start of the following round. The agents do not receive the planned actions of the other agents. Their teammates' beliefs and actions must therefore be inferred from their positions, observations and received messages.

== Calling the LLMs

The LLMs are called through the Python client of Ollama, as cloud models. At each round, one request is sent for each agent that has not reached an exit. It contains the background prompt as the system message and the belief state with its history as the user message (@fig:prompt-structure). The model keeps nothing from one call to the next, so everything the agent knows has to be in these two messages.

The calls are made one agent after the other, but the actions are only played in LLE once all answers are collected, so the agents still act at the same time. Each answer is received as a stream, put together, then parsed (@sec:answer-handling). Its duration and number of tokens are also saved for the analysis of the API usage.

No seed or temperature was set for the agents, so each model uses its default sampling and the same prompt can give different answers. This is why each configuration is repeated several times.


== Prompt design and its iteration

Since the prompt is the only thing an LLM agent knows about the game, the way it is written is an important part of the work. The prompt design is evaluated through a combination of three factors: available actions included or excluded, communication enabled or disabled, and chain-of-thought prompting enabled or disabled. It is divided into two parts the background prompt, which stays the same during the whole episode, and the belief state, which changes at each round. The past rounds and the lessons can also be added to the prompt. They are explained later, in @sec:history-rounds and @sec:lessons-memory.


=== Prompt factors

To determine whether the prompt structure affects agent coordination and decision-making, the following three factors were evaluated:

- Available actions included or excluded :  This setting is useful for preventing obvious invalid moves, while the version without available actions requires the agent to derive legal moves from the position and map information it receives. It was also added to see if chain-of-thought has a real effect: without the list, a part of the reasoning can be used to find the legal moves, while with the list this work is already done.
- Communication enabled or disabled :  When communication is enabled, the agents can send and receive messages to coordinate their actions. When disabled, they must rely solely on their observations and the belief state.
- Chain-of-thought prompting enabled or disabled : When chain-of-thought prompting is enabled, the agents are instructed to provide reasoning for their selected action. This reasoning is included in the response and can help the agent justify its decision-making process.
=== Background prompt

Background prompt, also refered as the system prompt,   is the fixed instruction provided to an LLM agent at the beginning of each episode and repeated for every round. It informs the agents of: 
- its role, including its name and color;
- the map dimensions;
- the roles of its teammates, including their names and colors;
- the rules of the environment;
- the expected response format.

The system prompt is used to define the agent’s persistent context: what the agent is, what it must achieve, how the environment works, and how it should communicate or output decisions. It also specifies the experimental prompting configuration, such as whether communication, chain-of-thought reasoning, or available actions are enabled.

It is necessary because an LLM has no inherent knowledge of the specific task or game. Without a system prompt, the model could not consistently interpret the environment, identify its teammates, follow the response format, or coordinate with other agents. Unlike the belief state, which changes from round to round, the system prompt provides stable background information throughout the episode.

The prompt is zero-shot: it gives the rules of the game and the answer format, but no example of a solved game.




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
```],placement: top, caption: [Example of background prompt when all configurations are enable: communication, chain of thoughts and available actions included but no lessons-memory included.],) <fig:background_prompt> 


When the lessons memory is enabled, the background prompt also contains a block of lessons, added just after the rules of the game. Without memory, this block is empty and the background prompt stays the same as in @fig:background_prompt. How these lessons are written and added to the prompt is explained later, in @sec:lessons-memory.


=== Belief state 

Following Li et al. @Li2023tom structure (see @sec:belief-state-bg), each agent receives a belief state at every round (@fig:belief-state). It is a short text that describes the game from the point of view of the agent. It contains:

- the role of the agent: its name, its colour and its position;
- the current round and the team score;
- the observation of the map: the laser sources and their beams, the remaining gems, the exit tiles and the walls;
- the teammates: their name, colour and position;
- when communication is enabled, the agent's own message from the last round and the messages received from its teammates;
- when the option is enabled, the available actions of the agent.

#figure(block( stroke: 0.2pt, inset: 8pt)[
```python
BELIEF_STATE = '''Below is your current belief about the game based on the observations and teammate interactions from the LAST round.
  - Your role: You are Player Alpha, color red, currently at position (4, 1). 
  - Current round: 0. Total team score: 0. 
  - Your current observation (this round): laser beam red at (3, 2) projecting at [(2, 2), (1, 2)]; diamond at (1, 1); Exit tile at (1, 5) and (2, 5); Walls at (3, 2); (4, 3); (5, 3). 
  - Teammates: Omega is blue at (5, 1).  
  - Your own message from last round: "..." . 
  - Teammate messages received from last round: from Omega : "..." . 
  - Available actions: NORTH, EAST, STAY.'''
```], caption : [Example of belief state at the beginning of an episode, when all configurations are enabled: communication, chain-of-thought and available actions included. #footnote[The dashes are not included in the prompt sent to the API, they were added for better readability.]]) <fig:belief-state>


There are two main differences with the belief state of Li et al. @Li2023tom. First, in their work, the belief state is written and updated by the LLM itself after each observation. Here, it is built by the environment from the state of the map, so it is always correct: the agent cannot hold a false belief about the positions or the lasers. The other side is that the agent cannot write down its own conclusions, like a plan, from one round to the next. Second, in their game the agents act one after the other, so a message can be read by the next agent in the same round. In LLE, all agents act at the same time, so a message sent at a round is only received by the teammates at the next round. The belief state therefore always contains the messages of the last round, and never the intentions of the teammates for the current round.


In an earlier version of the prompt (see @sec:prompt-evolution), the agents were also asked to update their belief state themselves, as in Li et al. @Li2023tom. This was not kept in the final version, where the belief state is built by the environment. In the tests, the models used in this thesis were not able to do it and to keep their belief state coherent with what happened on the map: the positions, the lasers and the gems written by the agent did not always match the real state of the game. The game of Li et al. @Li2023tom is much less complex in this respect, since the agents only need to remember the content of five rooms and the sequences of the bombs, while in LLE the belief state has to follow the exact positions of all agents and of the laser beams at every round.


=== History rounds <sec:history-rounds>

Each call to the LLM is independent: at each round, the agent only receives the background prompt and its current belief state, so it cannot remember what happened in the previous rounds. To give the agents more information to analyse before acting, we added the history rounds. They allow the agents to keep track of the previous rounds, for example the intentions announced in their messages.

Each agent keeps its own history of belief states. At the beginning of the episode, the history only contains the initial belief state. Then, after each round, once the actions of all agents have been played in LLE, a new belief state is built for each agent and added to its history. So the history is a list of the previous belief states of the agent, and not the full conversation with the LLM.

To build the prompt of the next round, the past belief states are put in chronological order, each one with its round number. They are followed by a short introduction and by the current belief state. The number of past rounds $k$ is the number of past belief states shown in addition to the current one: with $k = 0$, the agent only sees the current state. This way, the agent can look back at earlier positions, observations and messages. 

Nevertheless, the prompt does not grow without limit. Each past round makes the prompt longer, by about 200 tokens on the two-agent cooperative maps. As in Li et al. @Li2023tom, where the agents keep the history of the two previous rounds, only a limited number of past rounds is kept in the prompt. Here, this number $k$ is not fixed but varied in the experiments.

A past belief state has the same content as the current one: the position of the agent, the round, the team score, the observation and, when these options are enabled, the available actions and the messages of that round. It does not contain the reasoning of the agent (when chain-of-thought is enabled) nor the action it chose. The action can still be found from the change of position between two rounds, or from the message of the agent, since the agents usually say where they are going to move (see @sec:history-results).

=== Prompt Construction 

The prompts are not written by hand for each map. They are built from fixed templates, with empty fields that are filled in depending on the state of the map and on the configuration.

The fields are filled in by the `Environment` class, which receives the LLE environment and its map as a parameter. At the beginning of an episode, it builds an initial belief state for each agent. Then, after each round, once the actions have been played in LLE, it builds a new belief state for each agent from the new state of the map. The positions given by LLE start at `(0,0)`, so they are converted to positions starting at `(1,1)` before being written in the prompt.

Some parts of the belief state depend on the configuration. The available actions are only added when this option is enabled. When communication is enabled, the agent's own message and the messages of its teammates from the last round are added. At the first round, no message has been sent yet, so these fields say it explicitly.

At each round, one request is sent to the LLM for each agent, with two messages (@fig:prompt-structure):
- the *system* message is the background prompt. It stays the same during the whole episode, and contains the lessons block when the lessons memory is enabled;
- the *user* message contains the past belief states kept in the history of the agent (see @sec:history-rounds), each one with its round number, then a short introduction and the current belief state.

#figure(block(stroke: 0.2pt, inset: 8pt)[
```text
system:  <background prompt>

user:    Run 3: <belief state of round 3>
         Run 4: <belief state of round 4>
         Below is your current belief about the game based on the
         observations and teammate interactions from the LAST round.
         <current belief state>
```], caption: [Structure of the request sent to the LLM for one agent at round 5, with two past rounds kept in the history]) <fig:prompt-structure>

=== Prompt development through time <sec:prompt-evolution>

An LLM does not always guess the rules that seem obvious to a human, for example that two agents cannot be on the same cell, so they have to be written in the prompt.

The final prompt (@fig:background_prompt) is the result of several iterations. Each time the agents made the same kind of mistake, the episodes were read to understand which part of the prompt was misunderstood, and the prompt was changed.

The first version was based on the prompt of Li et al. @Li2023tom: a long introduction ("Welcome to our interactive game…") in which the agent is a specialist of a search and rescue team, followed by the rules, the role, the map, the communication, the observations and the answer format. At that time, the goal was only to reach an exit tile, the map was always $5 times 5$ and the observation in the belief state was written by hand for one map.

@tab:prompt-iteration gives the main problems observed in the answers of the agents and the changes that were made to the prompt to fix them.

#figure(
  table(
    columns: (1fr, 1fr),
    align: (left, left),
    inset: 5pt, stroke: 0.4pt,
    [*Problem observed*], [*Change in the prompt*],
    [The agent tries to go on the laser source to block the laser, which is not allowed.], [Blocking only happens on beam cells, not at the source, and the source cannot be stepped on.],
    [Two agents plan to go on the same cell.], [Two agents cannot occupy the same cell.],
    [The agent mixes up its own messages and the ones of its teammates.], ["Your messages" becomes "your message from last round".],
    [An agent on an exit tile is asked by its teammate to move, and moves.], [An agent who has reached an exit tile cannot move anymore.],
    [The agents try to coordinate a joint action within the same round.], [Messages have a one-round delay: a message sent at round $n$ is received at the start of round $n+1$, after the teammates have already chosen their action.],
    [The agents make coordinate errors and think the map is larger than it is.], [Positions start at `(1,1)` instead of `(0,0)`, and the size is given as `{height}x{width}` (rows $times$ columns).],
    [The agents think that a part of the map is hidden], [Only state what was observed or told, and say when unsure. No other diamonds or map features are hidden.],
  ),
  caption: [Main problems observed during the iterations of the prompt, and the changes made to fix them.],
) <tab:prompt-iteration>

The objective of the agents also changed. In the first versions, the goal was to reach an exit tile. It was then changed to maximise the team score, so that the agents also collect the gems. In the final version, all the elements of the score are given explicitly: +1 for each gem, +1 for each agent on an exit, +1 if all agents reach an exit and -1 for each dead agent.

Then, the structure of the prompt was changed. A new version was proposed and then adapted: the long text was replaced by short sections with lists (game rules, role, actions, observations, communication), the size of the map and the observation became dynamic so that the same prompt can be used on any map, and instructions about what to write in the messages were added.

Finally, the prompt was made much shorter by removing the parts that were repeated or that did not change the behaviour of the agents. The background prompt went from about 586 tokens before the change of structure to about 378 tokens in the final version with communication enabled, so about 35% shorter. In the last version, the prompt also says that all the agents move at the same time, and its parts depend on the configuration: the messages, the available actions and the reasoning are only described when the corresponding option is enabled.



== Lessons memory <sec:lessons-memory>

// Here we explain the learn_from run part 


With the history rounds, the agents can see what happened in the previous rounds of the same episode. But each episode starts from zero: what the agents did in other runs is lost. The idea of the lessons memory is to keep what can be learned from previous runs and to give it to the agents in their next runs, without any training of the model.

This is close to Reflexion @shinn2023reflexion, where an LLM also writes feedback after each trial. But in Reflexion, the feedback is only used to try the same task again. Here, the lessons are general, so they can be used on other maps, as in ExpeL @zhao2024expel.

To write these lessons, we introduce the *Coach*, an LLM that reviews the runs. After a run, the Coach receives a summary of it:

- *the map state: its size*, the players role including their name and their colours, the lasers, laser beam, gems and exits positions;
- *the outcome*: the score value, the number of gems collected, the number of agents on an exit tile and the number of dead agents;


- and most importantly, *the reason why the run ended*, which can be one of the following:
  - all players reached an exit;
  - an agent $X$ stepped on a laser of another color in round $n$;
  - the round limit was reached.

The Coach also sees the current list of lessons. From this information, he is asked to analyse the run and to update the list with the following operations, inspired by ExpeL @zhao2024expel:

- `ADD`: add a new lesson;
- `EDIT`: change the text of an existing lesson;
- `AGREE/DISAGREE`: each lesson has a support number, which goes up by one with `AGREE` and down by one with `DISAGREE`. A new lesson starts with a support of 1, and a lesson is removed when its support reaches 0;
- `REMOVE`: remove a lesson from the list.


#pagebreak()
The Coach can combine several operations after one run, with a maximum of 4 operations, applied in the order he gives them. To avoid too many similar lessons, he is encouraged to improve an existing lesson rather than adding a new one, and to only use `AGREE/DISAGREE` if the run teaches nothing new. The list is limited to 15 lessons: when it is full, the Coach has to `REMOVE` or `EDIT` a lesson before he can add a new one.

The lessons are then added to the `BACKGROUND_PROMPT` of the agents, so every agent sees all the lessons at each round. They are sorted by support, so the lessons the Coach agreed with the most come first, but the agents do not see the support number. The support therefore creates a hierarchy between the lessons, without telling the agents how much to trust each one.

Different types of learning from other runs are possible, and several modes were tested to see which is the most efficient. 

=== Online 

In the online training, the agents play with the lessons the Coach has already written (@fig:online-training). After each run, the Coach reviews it and updates the lessons, and the next run is played with the updated lessons. At the start, the list is empty, so the first run is played without any lesson.

#figure(
  // The box cuts the white margins of the image
  box(width: 11cm, height: 9.53cm, clip: true,
    place(top + left, dx: -0.81cm, dy: -1.25cm, image("images/online_schema.png", width: 12.05cm, height: 12.05cm))), placement: top ,
  caption: [Online training. The agents play a run with the current lessons, then the Coach reviews it and updates the list for the next run. Runs that end with a parsing error or an invalid action are not reviewed.],
) <fig:online-training>

That's why it is called online: the lessons change during the training, and the Coach learns from runs that were themselves influenced by his previous lessons. Runs that end with a parsing error or an invalid action are not reviewed, since they do not say anything about the game.


=== Offline 

In the offline training, the Coach learns from runs that already exist, and the lessons are then given to the agents in new runs. The existing runs come from the main experiments, so they were played without any lesson. Each run is replayed in LLE from its saved actions, which gives the Coach the same summary as in the online training, and he reviews it in the same way.

Unlike the online training, it is not dynamic: the Coach never sees runs where his lessons were already given. On the other hand, no new run has to be played, so it only costs one call to the Coach per run.

=== Failures/successes pairs 

This method is inspired by the comparison of a failed and a successful trajectory in ExpeL @zhao2024expel. Instead of one run, the Coach receives two runs played on the same map and with the same configuration: one run succeeded (all agents reached an exit) and the other one failed. He is asked to find what the successful team did differently, and to turn this difference into lessons. The operations and the update of the lessons are the same as before.

For each map and configuration, the failed and the successful runs are matched one to one, so each run is used in only one pair. A map with no successful run gives no pair. This is done in offline training, since we need runs that already exist.

=== Rules-only 

The `rules-only` mode is a control, used to see if learning from the runs works. The Coach writes the lessons in a single call, without seeing any run: he only knows the rules of the game and gives lessons from the rules. He is asked for the same number of lessons as the learned memory it is compared with, so that only the content of the lessons changes, not their number.

If the agents do better with the learned lessons than with these ones, the gain comes from the experience of the Coach, and not only from having lessons in the prompt. The rules-only memory is written once and never changes: no run is ever reviewed with it.

#figure(
  table(
    columns: (0.8fr, 1.9fr, 1.3fr, 0.8fr),
    align: (left, left, left, center),
    inset: 4pt,stroke: 0.4pt, 
    [*Mode*], [*What the Coach sees*], [*How the list is written*], [*New runs*],
    [Online], [One new run at a time, played with the current lessons], [Step by step, after each run], [Yes],
    [Offline], [One existing run at a time, played without lessons], [Step by step, after each run], [No],
    [Pairs (offline)], [Two existing runs at a time, one failed and one successful, on the same map and with the same configuration], [Step by step, after each pair], [No],
    [Rules-only], [No run, only the rules of the game], [All at once, in one call], [No],
  ),placement: top,
  caption: [The four ways to write the lessons. "New runs" says if the agents have to play new runs to write them.],
) <tab:lesson-modes>


== Answer handling <sec:answer-handling>

The answer of an LLM is a text, so it has to be converted into something LLE can use. Each agent is asked to answer in a fixed format: its action, and depending on the configuration, its reasoning and a message to its teammates. The parser checks that the answer follows this format and extracts the action and the message from it.

=== Parsing 

==== For the Agent 


The answer parser accepts only the movement actions move NORTH, move SOUTH, move EAST, move WEST and move STAY. These strings are converted to the action indices expected by LLE. When communication is enabled, the response must contain both an action and a `Message to Team` section. When chain-of-thought prompting is enabled, it must additionally contain a `Reasoning` section.
#figure(block(stroke: 0.2pt, inset: 8pt)[
```
Reasoning: 'your reasoning'
Action selection: 'your action'
Message to Team: 'your message to the team'
```],
  caption: [Answer format asked to the agents. The `Reasoning` line is only asked when chain-of-thought is enabled, and the `Message to Team` line only when communication is enabled.],
) <fig:agent-answer-format>

The parser uses regular expressions to separate the fields of the answer. It also searches for complete action words so that text around the selected action does not prevent parsing. If the response has an incorrect structure or does not contain a valid action, `ResponseParseError` is raised. This run is marked as a parse failure and the episode is stopped.

==== For the Coach

A schema is given to Ollama with the API request, so the coach is forced to answer with a JSON object that follows the structure in @fig:reflect-schema

#figure(
```python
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
```,
  caption: [JSON schema of the answer of the coach (`REFLECT_SCHEMA`), given to Ollama with each request.],
) <fig:reflect-schema>

This schema (@fig:reflect-schema) is given to Ollama with the request, so the coach is forced to answer with a JSON object that follows this structure. Unlike the answers of the agents, there is no need for a parser with regular expressions. The structure is guaranteed, but not the content: an operation can still refer to a lesson that does not exist, or add a lesson when the list is full. These operations are rejected and recorded in the log, while the other operations of the same answer are applied.

We only discovered this option of Ollama later, when the Coach was implemented. At that time, the experiments with the agents had already started. We kept the text format and the parser for the agents, so that all the episodes are played with the same answer format and can be compared. Forcing a JSON structure could also change the answers of the agents, and with them the behaviour that is measured.



=== Invalid action handling

A parsed action can nevertheless be invalid in the LLE environment, for example because it would move an agent into a wall or another occupied cell. Invalid actions raised by LLE are also recorded and stop the episode.



==  End of an episode 
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             
One episode is a complete run of the agents on a map, from the initial state until the episode ends. At each round, every agent chooses an action, and the actions are played together in LLE. The episode ends in one of the following cases:

- When all agents reached an exit tile: the episode is a success if no agent is dead.
- When an agent dies: LLE ends the episode as soon as an agent steps on a laser beam of another colour.
- When the round limit is reached: each map has a maximum number of rounds (see @sec:maps), and at least one agent has not reached an exit before the end.
- When there is a parsing error: the answer of an agent does not follow the expected format.
- When an invalid action has been chosen: LLE refuses the action, for example a move into a wall.
- When there is an error in the API calls, which does not depend on us, for example when the server does not answer.

The first three cases are part of the game, they are decided by LLE or by the round limit. The parsing error and the invalid action come from the answer of the LLM. In these two cases, the episode is stopped directly and no other LLM call is made: the agent is not asked to answer again. The reason why the episode ended is recorded with its results.

In these five cases, the score is computed from the final state of the map: the gems already collected and the agents already on an exit still count, even if the team did not finish.

An error in the API calls is different, since it does not depend on the agents. The episode is not counted as a failure of the agents: it is marked as `failed` in the results and is not used in the analysis.


// =====================================================================

#pagebreak()
= Experimental setup 

== The maps <sec:maps>

Working with LLMs takes a lot of time, since each agent needs one call per round, and the budget for the API calls is limited. For these reasons, most of the experiments were done on small maps with only 2 agents.

All the maps with 2 agents were generated with the LLE generator. The agents start next to each other, and the exits are grouped on the opposite side of the map, so the agents have to cross the map to finish. The generator also makes sure that each map can be solved in a limited number of steps.

The maps are grouped into *map families* of 10 maps each. The maps of a family have the same number of agents, lasers and gems, and the name of the family gives these numbers: for example, 2A1L1G means 2 agents, 1 laser and 1 gem. There are three types of families, depending on the cooperation that is asked to the generator:

- *Independent maps:* each agent can reach an exit alone, without the help of its teammate.
- *Cooperative maps:* at least one agent has to block a laser to let its teammate cross.
- *Interdependent maps:* both agents need each other. One agent helps its teammate, and later needs help in return.

The cooperative and interdependent maps are certified with the method of Molinghen et al. @molinghen2026certifying: a solver proves that they cannot be finished without cooperation within the round limit. An episode can therefore only succeed on these maps if the agents cooperate. On the independent maps, the solver finds a solution without cooperation. Two of the ten main interdependent maps require cooperation, but not help in both directions. #todo[do we keep it ? ]

The only map with more than 2 agents is Level 6 of LLE (@fig:level-6), with 4 agents, 3 lasers and 4 gems. It was not generated: it is the map used by Molinghen et al. @Molinghen2024LLE, so the results can be compared with theirs.

Each episode has a round limit, so that a team that is blocked does not play forever. It depends on the maps, because some of them need more steps than others:

- *Independent maps:* 15 rounds;
- *Cooperative maps:* 30 rounds for the main experiments with `gpt-oss:120b-cloud`, 20 or 30 rounds with `gpt-oss:20b-cloud`, and 20 rounds with `deepseek-v4.1-flash` and for the history rounds and the lessons memory;
- *Interdependent maps:* 20 rounds;
- *Level 6:* 78 rounds, as in Molinghen et al. @Molinghen2024LLE.

To test the effect of the map size, three other families of 2A2L1G interdependent maps were generated, with 10 maps of $5 times 5$, $7 times 7$ and $10 times 10$ cells. Since the agents have to walk more on the larger maps, the round limit is 20, 30 and 40 rounds.

The round limit of the cooperative maps was reduced during the project. The first runs showed that, from a certain point, a team that has not finished almost always stays blocked until the round limit: with 30 rounds, only 3 of the 151 successes came after round 20. The last rounds were therefore not very useful, and removing them also saves a part of the budget.


== LLMs 

=== The models

The models are open source models chosen from the Ollama catalogue:
- gpt-oss:20b
- gpt-oss:120b
- deepseek-v4.1-flash:1214

The default value of the temperature and seed of the LLMs models were used. 

All the experiments were done with `gpt-oss:120b-cloud`. The two other models were only used to compare the models, on the 2A1L1G cooperative and the 2A2L1G interdependent maps, and `deepseek-v4.1-flash` was also tested on Level 6. Since the answers of the models are not always the same, each configuration is repeated several times on each map: usually 2 to 8 times, depending on the experiment and on the budget.


=== Prompt configuration <sec:prompt-config-exp>

The main experimental comparison is a full Boolean combination of the three prompt factors:

- communication enabled or disabled;
- chain-of-thought prompting enabled or disabled;
- available actions included or excluded.

This gives eight prompt configurations per selected map and model. When communication is disabled, the agents do not send or receive teammate messages. When chain-of-thought is disabled, the agent only returns the action and, if communication is enabled, the team message. The communication and reasoning options are therefore tested as actual prompt variants rather than as separate implementation models.

In the rest of the thesis, a configuration is written with three letters: A for the available actions, C for chain-of-thought and M for the messages (communication), with 1 when the option is enabled and 0 when it is not. For example, A1 | C0 | M1 means with the available actions and communication, but without chain-of-thought.

=== History rounds 

The number of past rounds shown to the agents can go from 0, where they only see the current round, up to 5.

In the other experiments, it is fixed: 4 past rounds when the prompt configurations and the models are compared, and for the lessons memory, 5 on the cooperative maps and 2 on the interdependent ones. It is also 2 for the size of the maps.

#todo[explain why it changes so much, explain that through time some realization were done but depending on the type of test on when it is done and because ones I just didn't see that the history was 5 (but already knew that 2 were enough)]

=== LLM agents 

The agents are set up in the same way in all the experiments:

- *Model:* each agent is controlled by its own LLM, and all the agents of a team use the same model.
- *Observability:* the agents see the full state of the map (full observability).
- *Execution:* it is decentralised, each agent chooses its action alone. Unlike CTDE (@sec:ctde), there is no training.
- *Actions:* they are synchronyous, they are played at the same time in each round.
- *Prompts given:* the agents get the same background prompt, except for their name and colour. The belief state is different for each agent, since it contains its own position.
- *Prompt configuration*: they can get any of the 8 configuration explained in @sec:prompt-config-exp
- *Messages:* when communication is enabled, a message is only received at the next round.


=== The Coach 

The Coach is set up in the same way for all the trainings (@sec:lessons-memory):

- *Model:* the Coach uses the same model as the agents, `gpt-oss:120b-cloud`, but with a temperature of 0, so that its answers change less from one call to another.
- *Prompts given:* the background prompt is always the same: the rules of the game, what a good lesson is (general, useful for the next games and not linked to one map) and the operations it can use on the list. The second prompt changes at each call: it contains the current lessons and the summary of the run to review, or of the two runs for the pairs. For the rules-only lessons, the Coach only gets the rules, what a good lesson is and the number of lessons to write.
- *Prompt configuration:* the lessons memory was only tested with A1 | C0 | M1.
- *Training and test maps:* during the online training, the lessons are updated after each run, and the next run is played with the new lessons. During the offline training, they are updated from runs that already exist. Once the training is finished, the lessons do not change anymore, and they are tested on maps that were not used to train them.
- *Comparison of the pairs:* to check whether comparing two runs really helps, the runs of the pairs are also given to the Coach one by one, as in the offline training. The two memories are learned from exactly the same runs, and only the way they are shown to the Coach changes.
- *Repetition:* each memory was only trained once.


== Data collection

All the results are collected at the end of an episode and saved in the output directory of the experiment. Three types of results are recorded: the outcome of the episode, given by the environment, the usage of the API calls made by the LLM agents, and the traces of the episode, which keep what happened at each round.

For each map, model and type of experiment, a batch directory is created. It contains a copy of the map (`world.txt`), one file with a row per episode (`run_results.csv`) and one folder per configuration and repetition with the traces of the episode.

=== From the environment

Those are the results obtained from the environment when the episode ends. They describe the final state of the map and the performance of the agents. Each row of `run_results.csv` contains the configuration of the episode (available actions, chain-of-thought, communication, number of past rounds, model and repetition number) and the following results:

#figure(
  table(
    columns: (auto, 1fr),
    align: (left, left),
    inset: 5pt,
    [*Field*], [*Meaning*],
    [`n_agents`, `n_gems`, `n_lasers`], [Number of agents, gems and laser colours of the map],
    [`max_score`], [Maximum score of the map, $n + g + 1$],
    [`round_limit`, `n_rounds`], [Maximum number of rounds, and number of rounds played],
    [`gems_collected`], [Number of gems collected by the team],
    [`n_agents_exited`, `n_agents_dead`], [Number of agents on an exit tile, and number of dead agents],
    [`exit_rate`], [Agents on an exit divided by the number of agents],
    [`score`], [Team score at the end of the episode],
    [`success`], [All agents are on an exit and no agent is dead],
    [`hit_round_limit`], [The episode was stopped by the round limit],
    [`parse_failure`], [The episode was stopped because an answer could not be parsed],
    [`invalid_action_taken`], [The episode was stopped because an agent chose an action that LLE does not allow],
    [`status`], [`completed`, or `failed` when the API server returned an error and the episode could not be played],
  ),
  caption: [Results recorded for each episode in `run_results.csv`.],
) <tab:episode-results>

The fields `hit_round_limit`, `parse_failure` and `invalid_action_taken` give the reason why an unsuccessful episode ended. The metrics computed from these results are described in @sec:evaluation-metrics.

==== Traces of the episode

Those are the files that keep what happened during the episode, round by round. They are saved in one folder per configuration and repetition:

- `history.csv`: for each round and each agent, its position, the chosen action, the message sent and the gems collected;
- `prompt_history.csv`: for each round and each agent, the belief state it received and its raw answer;
- `chat_log.csv`: the API usage of each call, described above.

With the copy of the map, these traces are enough to replay an episode in LLE action by action. They are used to look at the behaviour of the agents, and as input for the lesson memory (@sec:lessons-memory).


== Evaluation metrics <sec:evaluation-metrics>

The results are evaluated at the end of each episode. The two main metrics, the score and the exit rate, are the same as in Molinghen et al. @Molinghen2024LLE.

*Score.* Each gem collected gives one point, each agent on an exit gives one point, and one more point is given if all the agents are on an exit. Each dead agent removes one point. For a map with $n$ agents and $g$ gems, the maximum score is therefore $n + g + 1$. Since this maximum is not the same for all the maps, the *score ratio* is also used: the score divided by the maximum score of the map.

*Exit rate.* It is the number of agents on an exit divided by the total number of agents. It shows how close the team was to finishing the map, even when the episode is not a success.

*Success rate.* An episode is a success when all the agents are on an exit and no agent is dead. The success rate is the share of the episodes that are a success. The gems are not taken into account, so a team can succeed without collecting all of them.

These metrics do not explain why a team fails. So the following values are also used:

- *Gems collected:* the share of the gems of the map collected by the team;
- *Dead agents:* the number of dead agents per episode, or the share of the episodes that end because an agent died;
- *Round limit:* the share of the episodes stopped by the round limit, which means that the agents are often blocked or waiting for each other;
- *Invalid actions and answers:* the share of the episodes stopped because of an action not allowed by LLE or an answer that could not be parsed;
- *Rounds played:* the number of rounds before the end of the episode.

For the history rounds and the lessons memory, the behaviour of the agents is also measured, for example with the share of STAY actions. These measures are explained with the results.

*Confidence intervals.* The episodes played on the same map are not independent, because some maps are easier than others. The 95% confidence intervals are therefore calculated with a bootstrap over the maps: the maps are drawn again at random many times, and not the episodes. When the interval of a difference includes zero, the difference is not considered as clear.




#pagebreak()

= Results

== Prompt (tests on the prompt configuration )

=== Independent and cooperative maps <sec:indep-inter-results>

The goal of this comparison is to see if the maps become harder when the agents need each other to reach the exits. The eight prompt configurations are pooled, since their effect is not the question here. Only `gpt-oss:120b-cloud` was tested on the independent maps, so the results are limited to this model.

#figure(
  table(
    columns: (1.6fr, 1.5fr, 1.5fr),
    align: (left, center, center),
    inset: 4pt,
    [*Measure*], [*Independent*], [*Interdependent*],
    [Exit rate], [88% [84, 92]], [19% [10, 31]],
    [Success], [85% [79, 90]], [1% [0, 2]],
    [Team score (max. 4)], [3.40 [3.23, 3.58]], [1.19 [0.94, 1.48]],
    [Agents dead per episode], [0], [0.04 [0.01, 0.07]],
    [Round limit reached], [3% [0, 7]], [88% [82, 93]],
  ),
  caption: [Outcomes on the 2A2L1G independent (320 episodes, round limit 15) and interdependent maps (160 episodes, round limit 20), `gpt-oss:120b-cloud`, ten maps per family. The 95% confidence intervals come from a bootstrap over the maps.],
) <tab:indep-inter>

On the independent maps, the task is easy for the agents: both of them reach an exit in 85% of the episodes and no agent dies (@tab:indep-inter). On the interdependent maps, they almost never succeed: only 1 of the 160 episodes is a success. The agents still collect the gem as often (79% on the independent maps and 84% on the interdependent ones), so the difficulty is to get both agents to the exits. They rarely die, but they get stuck: 88% of the episodes end at the round limit. Only one agent exits in 38% of all the episodes, and in most of the others no agent does. The exit rate on each map is given in @fig:maps-models.

However, the two families do not only differ by the need to cooperate. Eight of the ten interdependent maps are larger ($6 times 7$ instead of $5 times 5$), and the shortest path to the exits is longer, with 8.8 steps on average against 5.1. The 2A1L maps give a closer comparison, since they are all $5 times 5$ (@tab:indep-coop). The cooperative maps have only one laser, against two for the independent ones, and their shortest path is a bit longer (7.8 steps against 5.4). Even with twice as many rounds, the success rate goes from 84% to 22%, and most of the episodes end with one agent on an exit and the other one still in the map.

#figure(
  table(
    columns: (1.6fr, 1.5fr, 1.5fr),
    align: (left, center, center),
    inset: 4pt,
    [*Measure*], [*Independent*], [*Cooperative*],
    [Exit rate], [89% [79, 96]], [57% [54, 60]],
    [Success], [84% [67, 95]], [22% [15, 29]],
    [Team score (max. 3)], [2.63 [2.23, 2.88]], [1.32 [1.19, 1.45]],
    [Agents dead per episode], [0], [0.04 [0.02, 0.06]],
    [Round limit reached], [8% [0, 24]], [69% [58, 80]],
  ),
  caption: [Outcomes on the 2A1L independent (320 episodes, round limit 15) and cooperative maps (319 episodes, round limit 30), `gpt-oss:120b-cloud`, ten maps per family. The 95% confidence intervals come from a bootstrap over the maps.],
) <tab:indep-coop>

The failures on the independent maps are of another kind. On the 2A2L1G maps, 38 of the 49 failed episodes end because of an invalid action, and only 11 at the round limit. One 2A1L map is an exception, with a success rate of 9%. In 24 of its 32 episodes, Omega stops on the closest exit and blocks the direct way to the second one, while Alpha cannot go around because of a blue laser. The map can be solved without blocking any laser, but the agents still have to agree on who takes which exit.

These results strongly suggest that the agents can move, avoid the lasers and reach the exits when each one can do it alone, and that the need to cooperate is what makes the task difficult for them.


=== Cooperation and communication

This section looks at whether the messages help the agents, and on which maps. @tab:communication compares the success rate with and without communication for `gpt-oss:120b-cloud`, with the other prompt options pooled.

#figure(
  table(
    columns: (1.7fr, 1.4fr, 1.4fr, 1.6fr),
    align: (left, center, center, center),
    inset: 4pt,
    [*Maps*], [*Without*], [*With*], [*Difference [95% CI]*],
    [2A1L independent], [86%], [83%], [−0.03 [−0.09, 0.04]],
    [2A2L1G independent], [83%], [86%], [+0.03 [−0.06, 0.13]],
    [2A1L cooperative], [4%], [40%], [+0.37 [0.26, 0.50]],
    [2A1L1G cooperative], [3%], [25%], [+0.22 [0.13, 0.31]],
    [2A2L1G interdependent], [0%], [1%], [+0.01 [0.00, 0.04]],
  ),
  caption: [Success rate without and with communication, `gpt-oss:120b-cloud`. There are ten maps per family, except for 2A1L1G cooperative, where only the seven maps played in every configuration are kept. The rates are averaged over the maps, and the 95% confidence intervals of the difference come from a bootstrap over the maps.],
) <tab:communication>

On the independent maps, communication makes no clear difference. This is expected, since each agent can reach an exit without the help of its teammate. On the cooperative maps, the agents almost never succeed without messages, and the success rate rises to 40% on the 2A1L maps and 25% on the 2A1L1G maps. Communication therefore seems to help the agents to coordinate, and not just to play better in general.

On the interdependent maps, the messages are not enough to succeed, but they still have an effect: the exit rate goes from 10% to 29% (+0.19, [0.09, 0.29]). The messages help one agent to reach an exit, but almost never the whole team.

The effect of communication with the two other models is presented in @sec:model-comparison.

#pagebreak()
=== Prompt configuration

This section only uses the results of `gpt-oss:120b-cloud`. @fig:success-config-120b shows its success rate for the eight prompt configurations, on the maps where the agents need each other.

#figure(
  image("images/success/success_by_configuration_gpt-oss-120b.png", width: 100%),
  caption: [Success rate of `gpt-oss:120b-cloud` by prompt configuration. A: available actions, C: chain-of-thought, M: communication (1 = enabled, 0 = disabled). The rates are averaged over the ten maps of each family, except for 2A1L1G cooperative, where only the seven maps played in every configuration are kept. The independent maps are shown in @fig:2A1L_independent and @fig:2A2L1G_independent.],
) <fig:success-config-120b>

On the two cooperative families, the highest success rate is obtained with the available actions and communication, but without chain-of-thought (A1 | C0 | M1). The only success on the interdependent maps was also obtained with this configuration.

The success rate alone does not show how each option changes the episodes. @tab:prompt-options compares the runs with and without each option.

#figure(
  table(
    columns: (1.3fr, 1.5fr, 1.5fr, 1.5fr),
    align: (left, center, center, center),
    inset: 4pt,
    [*Option*], [*Invalid action*], [*Round limit reached*], [*Success*],
    [Available actions], [14% → 2% \ [−0.15, −0.08]], [44% → 52% \ [+0.04, +0.11]], [39% → 44% \ [+0.03, +0.08]],
    [Chain-of-thought], [10% → 6% \ [−0.06, 0.00]], [46% → 50% \ [0.00, +0.06]], [41% → 41% \ [−0.02, +0.02]],
    [Communication], [7% → 10% \ [0.00, +0.06]], [57% → 39% \ [−0.22, −0.13]], [35% → 47% \ [+0.08, +0.16]],
  ),
  caption: [Share of the episodes without → with each prompt option, `gpt-oss:120b-cloud`, averaged over the five two-agent map families. The two other options are pooled. The brackets give the 95% confidence interval of the difference, from a bootstrap over the maps.],
) <tab:prompt-options>

*Available actions.* This option does what it was made for: the invalid actions, which end the episode, almost disappear. They decrease on all the map families. On the 2A2L1G independent maps, this is enough to raise the success rate from 78% to 92%. On the interdependent maps, the success rate does not improve, and the episodes reach the round limit more often instead (from 83% to 93%). The agents make fewer basic mistakes, but they still do not manage to coordinate.

*Communication.* The teams finish earlier when they can send messages. On the 2A1L cooperative maps, the episodes last 20 rounds on average instead of 27, and the round limit is reached in 49% of them instead of 89%. However, the messages do not make the agents safer: the share of episodes with a dead agent stays low, but goes from 1% to 4% on average.

*Chain-of-thought.* On average, this option does not improve the success rate (@tab:prompt-options). The available actions were also added to see if chain-of-thought has a real effect on the decisions, or if it only helps the agents to find their legal moves. @tab:cot-actions therefore separates the runs without and with the list of available actions.

#figure(
  table(
    columns: (1.3fr, 1.5fr, 1.5fr),
    align: (left, center, center),
    inset: 4pt,
    [*Measure*], [*Actions not given*], [*Actions given*],
    [Invalid action], [16% → 12% \ [−0.09, +0.01]], [4% → 1% \ [−0.06, 0.00]],
    [Success], [37% → 40% \ [−0.02, +0.06]], [45% → 43% \ [−0.06, +0.02]],
  ),
  caption: [Share of the episodes without → with chain-of-thought, depending on whether the available actions are given, `gpt-oss:120b-cloud`, averaged over the five two-agent map families, with communication pooled. The brackets give the 95% confidence interval of the difference, from a bootstrap over the maps.],
) <tab:cot-actions>

Without the list, chain-of-thought seems to help a little: there are fewer invalid actions and the success rate is slightly higher, although both confidence intervals include zero. When the list is given, the success rate goes down a little instead. The effect of chain-of-thought is therefore lower with the list than without it, but this difference is not certain either (−0.04, 95% CI [−0.10, 0.02]).

The effect on the invalid actions also depends on communication. When the list is not given, chain-of-thought lowers the share of episodes that end with an invalid action from 15% to 5% without communication, but not with communication (from 17% to 20%). Writing a message may already push the agents to explain their plan, but this was not tested.

Chain-of-thought therefore seems to help mainly to find the legal moves, which the list of available actions does better. There is no sign that it helps the agents to coordinate.

#todo[check CoT 1 Act 0 and CoT 1 Act 1]

To answer the second research question for `gpt-oss:120b-cloud`, communication is the option that helps the most, but mainly on the cooperative maps. On the interdependent maps, it brings more agents to an exit, but the whole team almost never succeeds with any configuration. The available actions remove most of the basic mistakes, but they are not enough to make the agents coordinate. Chain-of-thought adds little once the available actions are given. The effect of the past rounds is analysed in @sec:history-results.



=== Comparison of the models <sec:model-comparison>

The three models were all tested on the 2A1L1G cooperative and the 2A2L1G interdependent maps. @fig:success-config shows their success rate for the eight prompt configurations. Some of the interdependent maps were replaced during the project, and only `gpt-oss:120b-cloud` was run again on the new ones. The models are therefore compared on the five interdependent maps that they all played (worlds 0, 1, 3, 4 and 6).

`deepseek-v4.1-flash` has the highest success rate in every configuration. On the 2A1L1G cooperative maps, it even had fewer rounds than `gpt-oss:120b-cloud` (a limit of 20 against 30, and 20 or 30 depending on the map for `gpt-oss:20b-cloud`). With the available actions and communication, but without chain-of-thought (A1 | C0 | M1), it succeeds in all its episodes on both families. On these five interdependent maps, the two `gpt-oss` models never succeed. The success rates of `gpt-oss:20b-cloud` are too low to say which configuration is the best.

#figure(
  image("images/success/success_by_configuration.png", width: 95%),
  caption: [Success rate by prompt configuration and model. A: available actions, C: chain-of-thought, M: communication (1 = enabled, 0 = disabled). The rates are averaged over the ten 2A1L1G cooperative maps (only the seven maps played in every configuration for `gpt-oss:120b`) and over the five 2A2L1G interdependent maps played by the three models.],
) <fig:success-config>


*Results by map.* The interdependent maps are not equally difficult (@fig:maps-models). `gpt-oss:120b-cloud` has its best exit rates on worlds 8 and 9, but this is because one agent exits and the other one almost never does. On the other maps, its exit rate is 25% or less. `gpt-oss:20b-cloud` only gets agents to an exit on these two maps. On the five maps that the three models played, `deepseek-v4.1-flash` always has the highest exit rate, and it succeeds at least once on each of them. These maps, which `gpt-oss:120b-cloud` never solves, are therefore possible for LLM agents.

#figure(
  image("images/heatmaps/models_2A2L1G_interdependent.png", width: 95%),
  caption: [Exit rate on each 2A2L1G interdependent map, with the eight prompt configurations pooled (16 episodes per cell). A dash means that the model did not play this version of the map.],
) <fig:maps-models>

*Communication.* With `deepseek-v4.1-flash`, communication raises the success rate from 28% to 85% on the 2A1L1G cooperative maps and from 18% to 80% on the interdependent ones. There are also fewer episodes with a dead agent, from 18% to 0% and from 50% to 13%. With `gpt-oss:20b-cloud`, the average success rate stays at 6% or less on the cooperative maps and at 0% on the interdependent ones, with or without messages. Being able to communicate is thus not enough, the model also has to make use of the messages.

*Available actions.* The invalid actions decrease for the three models. `deepseek-v4.1-flash` benefits the most from this option, especially when it is combined with communication: on the 2A1L1G cooperative maps, its success rate then goes from 70% to 100%.

*Chain-of-thought.* The results of `deepseek-v4.1-flash` are close to those of `gpt-oss:120b-cloud`. Without the list of available actions, chain-of-thought lowers its share of episodes with an invalid action from 23% to 13% ([−0.19, −0.01]), and its success rate goes from 40% to 46%, but the confidence interval includes zero ([−0.06, 0.20]). With the list, there is no gain anymore (from 66% to 58%, [−0.16, 0.00]).

#todo[So we can see as it was expected, more the model is powerful, easier it is to get really good results, so the idea is to see if how we can get even better results with middle power models]

=== Size of the maps <sec:map-size>

The maps used until now are small. To see if the task becomes harder when the map is larger, `gpt-oss:120b-cloud` was tested on 2A2L1G interdependent maps of three sizes, with the configuration A1 | C0 | M1. Each of the ten maps per size was played twice (@tab:map-size).

#figure(
  table(
    columns: (1.5fr, 1.2fr, 1.2fr, 1.2fr),
    align: (left, center, center, center),
    inset: 4pt,
    [*Measure*], [*$5 times 5$*], [*$7 times 7$*], [*$10 times 10$*],
    [Shortest path (steps)], [8.5], [11.5], [15.6],
    [Round limit], [20], [30], [40],
    [Success], [0 of 20], [1 of 20], [0 of 20],
    [Exit rate], [35% [25, 45]], [43% [28, 55]], [28% [15, 40]],
    [Team score (max. 4)], [1.40 [1.00, 1.75]], [1.75 [1.30, 2.20]], [1.50 [1.25, 1.75]],
    [Gem collected], [75% [50, 100]], [90% [70, 100]], [95% [85, 100]],
    [STAY actions], [64% [60, 68]], [61% [52, 71]], [45% [36, 55]],
    [Round limit reached], [95% [85, 100]], [85% [60, 100]], [90% [75, 100]],
  ),
  caption: [Results by map size on the 2A2L1G interdependent maps, `gpt-oss:120b-cloud`, A1 | C0 | M1 and 2 past rounds (ten maps and 20 episodes per size). The shortest path is the average number of rounds needed to finish the maps. The 95% confidence intervals come from a bootstrap over the maps.],
) <tab:map-size>

The size does not change the results much. The teams almost never succeed, even on the $5 times 5$ maps, so the success rate cannot show if the larger maps are harder. The exit rate is the lowest on the $10 times 10$ maps, but the confidence intervals overlap, and the score is about the same for the three sizes. The exit rate on each map is given in @fig:map-size-maps, in the annexes.

The agents do not seem to get lost on the larger maps. They collect the gem at least as often, and they stay in place less, since they have more distance to walk. But almost all the episodes end at the round limit, with one agent on an exit in 40 of the 60 episodes and none in 19 others. The difficulty therefore seems to come from the cooperation and not from the size of the map. With only two episodes per map, a small effect of the size cannot be excluded.

=== Level 6 <sec:level6-results>

Level 6 (@fig:level-6) is the most difficult map of the experiments, with four agents, three lasers and four gems. `gpt-oss:120b-cloud` and `deepseek-v4.1-flash` were tested on it, with a limit of 78 rounds as in Molinghen et al. @Molinghen2024LLE. @tab:level6 gives the results without and with communication.

#figure(
  table(
    columns: (auto, auto, 1fr, 0.8fr, 0.8fr, 0.8fr, 1fr),
    align: (left, center, center, center, center, center, center),
    inset: 4pt,
    [*Model*], [*Messages*], [*Success*], [*Mean \ score*], [*Best \ score*], [*Gems*], [*Agents \ exited*],
    [`gpt-oss:120b`], [no], [0 of 32], [0.8], [1], [0.9], [0.0],
    [`gpt-oss:120b`], [yes], [4 of 29], [3.2], [9], [2.3], [1.1],
    [`deepseek-v4.1-flash`], [no], [0 of 8], [−0.1], [5], [0.3], [0.4],
    [`deepseek-v4.1-flash`], [yes], [5 of 7], [6.3], [9], [2.9], [2.9],
  ),
  caption: [Results on Level 6 (maximum score of 9, round limit 78), with the two other prompt options pooled. The gems and the agents that exited are averages per episode, out of 4.],
) <tab:level6>

No team succeeds without communication. With `gpt-oss:120b-cloud`, no agent even reaches an exit, and the team usually gets one gem and then stays blocked until the round limit. With communication, both models complete the map in some episodes, and in all these episodes the team collects the four gems and gets the maximum score of 9. The four successes of `gpt-oss:120b-cloud` were all obtained with the available actions.

*Comparison with MARL.* To compare these results with the ones of Molinghen et al. @Molinghen2024LLE, 20 new episodes were played with `gpt-oss:120b-cloud`, with the configuration A1 | C0 | M1 and 2 past rounds. The number of repetitions, the round limit and the metrics are the same as in their work (@tab:level6-marl).

#figure(
  table(
    columns: (1.5fr, 1.3fr, 1.3fr, 1.4fr),
    align: (left, center, center, center),
    inset: 4pt,
    [*Team*], [*Training*], [*Score [95% CI]*], [*Exit rate [95% CI]*],
    [IQL], [1 million steps], [1.9 [1.3, 2.5]], [13% [8%, 19%]],
    [QMIX], [1 million steps], [2.6 [2.1, 3.1]], [19% [15%, 23%]],
    [VDN], [1 million steps], [3.9 [3.5, 4.4]], [34% [31%, 38%]],
    [`gpt-oss:120b`], [none], [5.3 [3.8, 6.7]], [55% [36%, 73%]],
  ),
  caption: [Results on Level 6 (maximum score of 9, round limit 78). The values of IQL, QMIX and VDN are read at the end of the training curves of Molinghen et al. @Molinghen2024LLE (@fig:lle-vdn-baseline), over 20 seeds. For `gpt-oss:120b-cloud`, there are 20 episodes, and the confidence intervals come from a bootstrap over the episodes, since there is only one map.],
) <tab:level6-marl>

Without any training, the LLM team gets a higher score and a higher exit rate than IQL and QMIX. It is also higher than VDN on average, but the confidence intervals of the score overlap, so this difference is not certain. The biggest difference is what the teams can reach. The best policy learned in Molinghen et al. @Molinghen2024LLE stops at a score of 6 with half of the agents on an exit, and no algorithm reaches the maximum score. The LLM team gets more than 6 in 9 of the 20 episodes, all the agents exit in 7 of them, and 5 reach the maximum score of 9.

But the LLM team is less reliable: the results go from −1 to 9, and an agent dies in 7 of the 20 episodes. In 6 of these 7 episodes, an agent dies because its teammate stops blocking the laser in the same round. The two approaches therefore seem to have opposite difficulties. The MARL agents learn to block the lasers with the right timing, but they do not wait for the whole team. The LLM agents are able to bring the whole team to the exits, but they make mistakes in the timing.

This comparison has limits. The LLM agents receive the rules of the game and can send messages, while the MARL agents have to discover everything from the reward. The 20 seeds are also 20 different trained teams, while the 20 episodes are all played by the same model. And it is only one map.

=== Why the agents fail <sec:failures>

@tab:endings shows how the episodes of `gpt-oss:120b-cloud` end on each type of map.

#figure(
  table(
    columns: (1.8fr, 1fr, 1fr, 1fr, 1.2fr),
    align: (left, center, center, center, center),
    inset: 4pt,
    [*Maps*], [*Success*], [*Round \ limit*], [*Dead \ agent*], [*Invalid action \ or answer*],
    [2A1L independent], [84%], [8%], [0%], [7%],
    [2A2L1G independent], [85%], [3%], [0%], [12%],
    [2A1L cooperative], [22%], [69%], [4%], [5%],
    [2A1L1G cooperative], [15%], [71%], [5%], [8%],
    [2A2L1G interdependent], [1%], [88%], [4%], [8%],
    [Level 6], [7%], [51%], [21%], [21%],
  ),
  caption: [How the episodes of `gpt-oss:120b-cloud` end, with all the maps and the eight prompt configurations pooled. Each episode is counted once.],
) <tab:endings>

*Stalling.* When the agents need each other, most of the failures are due to the round limit. On the 2A1L and 2A1L1G cooperative maps, the 578 episodes that reach it all end in the same way: one agent is on an exit and the other one is still in the map. An agent that has reached an exit cannot move anymore, so it can no longer go and block a laser for its teammate. On the interdependent maps, there is one agent on an exit in 56 of these 140 episodes, and none in the 84 others. Here, most of the teams are already stuck before the first exit.

*Dying.* Deaths are rare on the small maps, but more frequent on Level 6. The death episodes were replayed to find the cause (@tab:death-causes). With `gpt-oss:120b-cloud`, almost all of them have the same one: the teammate was blocking the laser and left in the same round as the other agent was crossing. The agents understood that they had to cooperate, but they did not synchronise their moves. With `gpt-oss:20b-cloud`, the agents more often walk into a laser that is already active, which is a more basic mistake.

#figure(
  table(
    columns: (1.3fr, 1.9fr, 1.3fr),
    align: (left, center, center),
    inset: 4pt,
    [*Model*], [*Teammate stopped blocking \ in the same round*], [*Laser already active*],
    [`gpt-oss:20b`], [10], [25],
    [`gpt-oss:120b`], [53], [5],
    [`deepseek-v4.1-flash`], [31], [14],
  ),
  caption: [Number of deaths by cause in the main experiments. One death per model is not included, because its episode also ended with an invalid action and could not be replayed. The models did not play the same number of episodes, so only the share of each cause can be compared.],
) <tab:death-causes>

*Invalid actions and answers.* On the independent maps, the few failures come from the round limit and from invalid actions. The answers that cannot be read are almost only a problem of `gpt-oss:20b-cloud`, where they end 8% of the episodes on the cooperative and interdependent maps.

To answer the first research question, LLM agents can complete LLE maps without any training, and even Level 6 in some episodes. But their success strongly depends on the need to cooperate: for `gpt-oss:120b-cloud`, it goes from about 85% on the independent maps to between 15% and 22% on the cooperative maps, and to 1% on the interdependent maps. The successes on the cooperative maps show that the agents are able to help each other, but it is much harder for them when both agents need help. When they fail, it is mostly by stalling until the round limit, and not by dying or because of an invalid answer. The result also depends on the model, since `deepseek-v4.1-flash` succeeds much more often on the same maps. The size of the map does not seem to be the main difficulty.

== Memory (tests on how to make them more have better comprtement)

=== History rounds <sec:history-results>
#todo[To be checked]


@fig:history-rounds-results shows the outcomes of the history verification runs on the 2A1L1G cooperative maps. Showing more past rounds did not lead to a consistent improvement. When the two configurations are pooled, the score ratio stays between 0.53 and 0.68 for every history length, and the success rate between 20% and 35%. All the values are given in @tab:history-rounds-results, in the annexes.

#figure(
  image("images/history/outcomes_by_past_rounds.png", width: 100%),
  caption: [Mean outcomes by number of past rounds shown, for the two prompt configurations, `gpt-oss:120b-cloud` on the ten 2A1L1G cooperative maps (round limit 20). There are 20 runs per point without past rounds and 10 for the others. The vertical lines are the 95% confidence intervals, from a bootstrap over the maps.],
) <fig:history-rounds-results>

With ten runs per cell, the differences between two history lengths are within the noise. To estimate the size of the effect, the runs with at least one past round were compared with the runs without history, and a linear slope over the number of past rounds was fitted. The 95% confidence intervals come from a bootstrap over the maps, since the runs on the same map are not independent (@fig:history-effects). With the two configurations pooled, the difference in score ratio is −0.05 (95% CI [−0.11, 0.03]) and the difference in success rate is −0.06 ([−0.19, 0.05]). Showing past rounds therefore has no measurable effect on the outcomes, and an effect larger than about 0.11 on the score ratio can be excluded for this setting.

#figure(
  image("images/history/effects_2A1L1G_coop.png", width: 95%),
  caption: [Effect of showing past rounds on the 2A1L1G cooperative maps. Left: mean with history (at least one past round) minus mean without. Right: change per extra past round. Points are estimates and lines are 95% bootstrap confidence intervals over the maps. The first six rows are outcomes, the last four describe the behaviour of the agents.],
) <fig:history-effects>

The two configurations seem to react in opposite ways. Without chain-of-thought, the success rate drops from 55% without history to 20% with one past round. However, this is mostly explained by the way the condition with no past round was built. Its runs made after the fix of the history code are clearly better than the older ones (80% against 30% success). When only the runs of the main batch day are kept, the difference with and without history becomes −0.08 ([−0.35, 0.18]). With chain-of-thought, the success rate increases with history, by 0.23 ([0.12, 0.34]) on all runs and by 0.18 ([0.08, 0.28]) on the runs of the main batch day. This result relies on small groups and is one comparison among many, so it was tested again in a dedicated batch.

@tab:history-confirm gives the results of this second batch. With two past rounds, the success rate goes from 25% to 37% and the score ratio from 0.57 to 0.64, but the confidence intervals include zero for every outcome. The improvement goes in the same direction as before but is about half as large (+0.11 instead of +0.23 on the success rate), so the first result is not confirmed. With six runs per map, an improvement larger than about 0.27 on the success rate and 0.16 on the score ratio can still be excluded.


The history does change the behaviour of the agents. With at least one past round, the agents go back to the cell they just left less often (−0.05 of their moves, [−0.08, −0.03]) and enter a cell they already visited less often (−0.08, [−0.12, −0.04]). Most of this change appears with the first one or two past rounds and does not grow afterwards. The messages give a similar picture. The agents usually announce their move, and the announced cell is reached in about 95% of the cases, so the past messages in the prompt are a reliable record of what the agents did. Comparing the announcements of two consecutive rounds, the agents keep the same plan more often with history, but the increase comes almost entirely from plans of waiting at the same cell (from 31% to 45% of the pairs, a difference of 0.14 with 95% CI [0.01, 0.25]), while plans of moving are kept as often as without history.

#figure(
  table(
    columns: (2fr, 1fr, 1fr, 2fr),
    align: (left, center, center, center),
    inset: 4pt,
    [*Measure*], [*0 past rounds*], [*2 past rounds*], [*Difference [95% CI]*],
    [Success], [25%], [37%], [+0.11 [−0.07, 0.27]],
    [Score ratio], [0.57], [0.64], [+0.07 [−0.05, 0.16]],
    [Exit rate], [61%], [65%], [+0.04 [−0.06, 0.12]],
    [Round limit reached], [70%], [57%], [−0.13 [−0.33, 0.08]],
    [Back-and-forth moves], [0.17], [0.15], [−0.02 [−0.06, 0.03]],
    [Revisited cells], [0.15], [0.14], [−0.01 [−0.05, 0.03]],
    [Waiting plan kept], [0.30], [0.36], [+0.06 [−0.01, 0.13]],
    [Plan reversed], [0.09], [0.05], [−0.04 [−0.06, −0.02]],
  ),
  caption: [Second history batch: A1 | C1 | M1, `gpt-oss:120b-cloud`, ten 2A1L1G cooperative maps, six runs per map and condition (59 and 60 runs). The 95% confidence intervals come from a bootstrap over the maps. The last four rows are shares of the moves or of the pairs of consecutive announcements.],
) <tab:history-confirm>


The second batch only partly reproduces these changes. The decrease in back-and-forth moves and in revisited cells is smaller and no longer clear (@tab:history-confirm). On the other hand, the agents reverse their announced move less often with two past rounds, that is they announce a move in the opposite direction of the one they announced in the previous round (from 9% to 5% of the pairs, [−0.06, −0.02]). Plans of waiting are again kept more often, but here the interval includes zero.

This may explain why the change in behaviour does not improve the outcomes. Most of the failed runs on these maps end at the round limit, and in these runs the agents spend a large part of the episode staying in place rather than wandering, for example waiting for a teammate to block a laser. About half of all actions are STAY, and the runs that reach the round limit actually contain fewer back-and-forth moves than the others. A history that helps the agents keep their decisions also helps them keep a waiting plan. Waiting is not always a mistake in these maps, since an agent sometimes has to stay on a laser to block it for a teammate, but the current measures do not separate useful from useless waiting.


Overall, in this setting, showing past rounds makes the agents a bit more consistent in their plans, but has no measurable effect on the team outcomes. The improvement with chain-of-thought seen in the first runs was not confirmed by the second batch. Both batches point towards a small positive effect, so a small improvement cannot be ruled out, but if it exists it is too small to be detected with about 60 runs per condition.


=== Lessons Memory <sec:lessons-results>

All the runs of this section use `gpt-oss:120b-cloud` with the configuration A1 | C0 | M1 and a round limit of 20. The agents see 5 past rounds on the cooperative test maps and 2 on the interdependent ones. During the evaluation, the lessons do not change anymore.

==== a. On new maps of the same family

The lessons were learned on five of the 2A1L1G cooperative maps (worlds 0 to 4), and tested on the five others (worlds 5 to 9). The online training used 20 new runs. The two offline memories were learned from the same 26 existing runs, given to the Coach one by one or as 13 pairs of a failed and a successful run. @tab:lessons-coop compares them with the two controls: no lessons at all, and the rules-only lessons.

#figure(
  table(
    columns: (1.5fr, 0.8fr, 1.6fr, 0.9fr, 0.9fr, 0.9fr),
    align: (left, center, center, center, center, center),
    inset: 4pt,
    [*Lessons*], [*Success*], [*Difference with \ no lessons [95% CI]*], [*Score \ ratio*], [*Gem \ collected*], [*Round \ limit*],
    [None], [28%], [-], [0.61], [95%], [68%],
    [Rules-only], [23%], [−0.05 [−0.10, 0.00]], [0.55], [75%], [78%],
    [Online], [80%], [+0.53 [0.43, 0.63]], [0.81], [78%], [10%],
    [Offline, one by one], [60%], [+0.33 [0.15, 0.53]], [0.68], [68%], [28%],
    [Offline, pairs], [75%], [+0.48 [0.33, 0.63]], [0.78], [70%], [18%],
  ),
  caption: [Results on the five 2A1L1G cooperative maps that were not used for the training, with 40 episodes per row. Score ratio is the score divided by the maximum score. The 95% confidence intervals come from a bootstrap over the maps.],
) <tab:lessons-coop>

The three learned memories help the agents a lot. With the online lessons, the success rate goes from 28% to 80%. The rules-only lessons do not help, even though there are as many of them as in the online memory. The gain therefore comes from what the Coach saw in the runs, and not only from having lessons in the prompt.

@fig:lessons-outcomes-coop shows how the episodes ended. Without lessons, almost all the failures are due to the round limit. With the learned lessons, most of these episodes become successes. The other types of failure stay rare: at most 2 episodes out of 40 end with a dead agent, and at most 3 with an invalid action or answer.

#figure(
  image("images/memory/outcomes_2A1L1G_cooperative.png", width: 95%),
  caption: [How the episodes ended on the five 2A1L1G cooperative test maps, for each type of lessons (40 episodes per row).],
) <fig:lessons-outcomes-coop>

The figure also shows a downside of the learned lessons. Without lessons, all the successful teams had the gem, while 5 of the 32 successful teams with the online lessons left without it, and 9 of the 30 with the pairs. For the online lessons, the loss only comes from worlds 5 and 8, where the gem is collected in 50% of the episodes instead of 94%. The teams seem to leave as soon as the way is free, and the score increases less than the success rate.

*Results by map.* The online lessons and the pairs improve the exit rate on each of the five maps (@fig:lessons-maps). World 9 is the most difficult one: without lessons or with the rules-only lessons, the exit rate is 50% and no team succeeds, so only one agent exits each time. The online lessons raise it to 81%.

#figure(
  image("images/heatmaps/lessons_2A1L1G_cooperative.png", width: 90%),
  caption: [Exit rate on each 2A1L1G cooperative test map, for each type of lessons (8 episodes per cell).],
) <fig:lessons-maps>

*Behaviour of the agents.* The main change is that the agents wait less (@tab:lessons-behaviour). Without lessons, 55% of their actions are STAY, against 29% with the online lessons, and the longest time an agent stays in place goes from about 11 rounds to 4. On the other hand, their messages speak more often about waiting or confirming. The agents seem to check more with each other, but to move once they have the answer. With the rules-only lessons, they also write more of these messages, but they wait even more.

#figure(
  table(
    columns: (1.5fr, 1fr, 1.2fr, 1.3fr, 1fr),
    align: (left, center, center, center, center),
    inset: 4pt,
    [*Lessons*], [*STAY \ actions*], [*Longest wait \ (rounds)*], [*Messages about \ waiting*], [*Rounds \ played*],
    [None], [55%], [10.7], [59%], [17.4],
    [Rules-only], [65%], [14.2], [63%], [18.8],
    [Online], [29%], [4.0], [70%], [10.7],
    [Offline, one by one], [39%], [5.5], [72%], [13.1],
    [Offline, pairs], [36%], [5.4], [69%], [12.1],
  ),
  caption: [Behaviour of the agents on the five 2A1L1G cooperative test maps, averaged over the episodes. The messages about waiting are found with keywords such as "wait" or "confirm", so this share is only an approximation.],
) <tab:lessons-behaviour>

*What the Coach wrote.* The lessons can explain this change. During the online training, the Coach reviewed 19 runs. He mostly agreed with existing lessons (47 `AGREE`), added 15 lessons, edited 4 and removed 3, and never used `DISAGREE`. The final list has 12 lessons, and most of them are about blocking the lasers and about when to move. For example:

- "Before moving, check if a teammate can step onto a laser of its own color to block the beam and open a safe path for you." (support 10)
- "When a teammate has secured a laser block, move through the cleared path in the next round instead of staying idle." (support 6)
- "If you are the only player who can block a dangerous laser, stay on the blocking cell until your teammate has safely crossed, then move away." (support 3)

The rules-only lessons are more general. They mostly ask the agents to be careful and to share their plans, for example: "Before each turn, broadcast the tile you intend to move to so teammates can avoid collisions." None of them asks a teammate to block a laser on purpose or tells the agents to stop waiting, which is what the teams without lessons fail to do.

*Comparison of the trainings.* From the same runs, the pairs give better results than the runs one by one (75% against 60%, a difference of +0.15 [0.03, 0.28]). Seeing a success next to a failure seems to help the Coach to write more useful lessons. The online training has the highest success rate, but the difference with the pairs is not clear (+0.05 [−0.13, 0.23]). Each training was only done once, so another training with the same method could give other lessons and other results.

*Amount of training.* The online memory was also tested at two earlier steps of its training, with 20 episodes each. The success rate is already 70% after 5 reviewed runs, then 50% after 10 and 80% after 19. The six lessons written after 5 runs are all still in the final list, word for word. A few runs seem to be enough to get the most useful lessons, but the progress is not regular.

*Cost.* The lessons make each prompt longer, from about 1~630 to 1~930 tokens with the online lessons. But the episodes are shorter, so an episode uses fewer tokens in total (55~000 instead of 65~000). With the rules-only lessons, the episodes are not shorter and the total goes up to 74~000 tokens.

==== b. On another family of maps

The next question is whether these lessons still help on maps of another type. The online memory was tested on the ten 2A2L1G interdependent maps, as it was after the training on five cooperative maps, and after continuing the training on the five others (@tab:lessons-inter).

#figure(
  table(
    columns: (1.7fr, 0.8fr, 1.6fr, 0.8fr, 0.9fr, 0.9fr),
    align: (left, center, center, center, center, center),
    inset: 4pt,
    [*Lessons*], [*Success*], [*Difference with \ no lessons [95% CI]*], [*Score \ ratio*], [*STAY \ actions*], [*Round \ limit*],
    [None], [5%], [-], [0.41], [60%], [87%],
    [Rules-only], [13%], [+0.07 [−0.01, 0.23]], [0.49], [50%], [80%],
    [Online, 5 coop. maps], [46%], [+0.41 [0.20, 0.62]], [0.59], [36%], [28%],
    [Online, 10 coop. maps], [28%], [+0.22 [0.05, 0.40]], [0.44], [41%], [48%],
  ),
  caption: [Results on the ten 2A2L1G interdependent maps with lessons learned on the 2A1L1G cooperative maps, with 40 episodes per row (38 without lessons and 39 with the lessons of 5 maps). The 95% confidence intervals come from a bootstrap over the maps.],
) <tab:lessons-inter>

The learned lessons also help on this family. Without lessons, the agents almost never succeed (2 of 38 episodes), and the success rate goes up to 46% with the lessons of five cooperative maps. The rules-only lessons only bring it to 13%, so here too the gain comes mostly from what the Coach saw in the runs. Training on more cooperative maps did not give better results: the success rate is lower with ten maps than with five, but this difference is not certain (−0.18 [−0.40, 0.04]).

*Results by map.* With the lessons of the five cooperative maps, the exit rate increases on eight of the ten maps (@fig:lessons-maps-inter), and at least one team succeeds on eight maps, against two without lessons. Only worlds 0 and 6 are never solved. With the lessons of the ten maps, the effect is less regular: the exit rate increases on five maps and decreases on three. There are only 4 episodes per cell, so the results of a single map have to be taken with caution.

#figure(
  image("images/heatmaps/lessons_2A2L1G_interdependent.png", width: 95%),
  caption: [Exit rate on each 2A2L1G interdependent map, for each type of lessons (4 episodes per cell, but 3 for worlds 0 and 2 without lessons and for world 5 with the lessons of 5 maps).],
) <fig:lessons-maps-inter>

*How the episodes ended.* As on the cooperative maps, the agents wait less and reach the round limit less often. But here, more episodes also end with a dead agent (@fig:lessons-outcomes-inter): 7 and 9 episodes with the two learned memories, against 2 without lessons and none with the rules-only lessons.

#figure(
  image("images/memory/outcomes_2A2L1G_interdependent.png", width: 95%),
  caption: [How the episodes ended on the ten 2A2L1G interdependent maps, for each type of lessons (40 episodes per row, 38 without lessons and 39 with the lessons of 5 maps).],
) <fig:lessons-outcomes-inter>

In 13 of these 16 episodes, the agent dies because its teammate stops blocking the laser in the same round. All the agents move at the same time, so the beam comes back when the other one is crossing. For example, on world 7, Omega wrote "Blue laser blocked at (4,4). Row 4 is safe. I'm moving EAST to (4,5) now.", and left in the same round, while Alpha was entering the beam at (3,4). The lessons do ask to stay until the teammate has crossed, but the agents do not always follow them. The agents therefore try to cooperate more, but they do not always synchronise well.

*Training on the same family.* A memory was also trained online directly on five interdependent maps (worlds 0 to 4, with an older version of world 2 that could also be finished without cooperation). It can only be compared with the other lessons on the five maps that were not used for this training (worlds 5 to 9). @fig:lessons-outcomes-inter-test shows how the episodes ended on these five maps.

#figure(
  image("images/memory/outcomes_2A2L1G_interdependent_worlds5-9.png", width: 95%),
  caption: [How the episodes ended on worlds 5 to 9 of the 2A2L1G interdependent maps, for each type of lessons (20 episodes per row, 19 with the lessons of 5 cooperative maps).],
) <fig:lessons-outcomes-inter-test>

The success rate is 40% with the lessons from the interdependent maps, against 5% without lessons, and it is almost the same with the two memories from the cooperative maps (42% and 40%). With the interdependent lessons, only one agent dies, but the episodes reach the round limit more often than with the cooperative ones (55% against 42% and 40%). The agents seem to be more careful, but they also stay blocked more often. There is therefore no sign that training on the same family is better here, but with only five maps a difference cannot be excluded.

*Quality of the lessons or difficulty of the maps.* Even with the lessons, the teams succeed less often on the interdependent maps than on the cooperative ones. This can come from the lessons, which do not fit these maps, or from the maps, which are more difficult for the agents. @tab:lessons-families compares the lessons from the same family with the ones from the other family. The two memories were trained in the same way: online, with 20 runs on five maps.

#figure(
  table(
    columns: (1.4fr, 0.8fr, 1.5fr, 1.5fr),
    align: (left, center, center, center),
    inset: 4pt,
    [*Test maps*], [*No \ lessons*], [*Lessons from the \ same family*], [*Lessons from the \ other family*],
    [2A1L1G cooperative], [28%], [80% \ +0.53 [0.43, 0.63]], [75% \ +0.48 [0.35, 0.63]],
    [2A2L1G interdependent], [5%], [40% \ +0.35 [0.10, 0.60]], [42% \ +0.37 [0.08, 0.70]],
  ),
  caption: [Success rate on worlds 5 to 9 of each family, with lessons learned online on worlds 0 to 4 of the same family or of the other one. Below each rate, the difference with no lessons and its 95% confidence interval, from a bootstrap over the maps.],
) <tab:lessons-families>

On the two families, the lessons of both origins improve the success rate. If the problem was that the cooperative lessons do not fit the interdependent maps, the lessons from the interdependent maps should work better there, and they do not (40% against 42%). On worlds 6 and 9, no team succeeds with them, as without lessons. The interdependent lessons are not bad lessons either. On the cooperative maps, they raise the success rate from 28% to 75%, almost as much as the lessons learned on these maps (a difference of −0.05 [−0.25, 0.18]). The teams only need a bit more time, with 13.3 rounds on average instead of 10.7, against 17.4 without lessons.

The lessons can therefore help on another family of maps than the one of the training. With both memories, the success rate stays around 40% on the interdependent maps and is at least 75% on the cooperative ones. The maps are also harder without lessons (5% against 28%), which suggests that the limit comes more from the difficulty of the interdependent maps than from the quality of the lessons.

// The numbers of the commented section below were computed before worlds 2, 5 and 7 were replaced.
// ==== Comparison with a stronger model

// `deepseek-v4.1-flash` is the best of the three models without any lesson (@sec:model-comparison). @fig:lessons-deepseek compares it with `gpt-oss:120b-cloud` without and with the online lessons learned on the five cooperative maps, to see if the lessons can bring a weaker model closer to it. All the runs use the configuration A1 | C0 | M1 and a round limit of 20.

// #figure(
//   image("images/heatmaps/lessons_vs_deepseek.png", width: 100%),
//   caption: [Exit rate of `gpt-oss:120b-cloud` without and with the online lessons, and of `deepseek-v4.1-flash` without lessons, on the maps that were not used for the training. For `gpt-oss:120b-cloud`, there are 8 episodes per cell on the cooperative maps and 4 on the interdependent maps (3 for world 0 without lessons). For `deepseek-v4.1-flash`, there are 2 episodes per cell.],
// ) <fig:lessons-deepseek>

// With this configuration, all the agents of `deepseek-v4.1-flash` exit on every map. On the cooperative maps, the lessons bring `gpt-oss:120b-cloud` much closer to this result: its average exit rate goes from 61% to 85%. The episodes also become almost as short, with 10.7 rounds on average instead of 17.4, against 9.8 for `deepseek-v4.1-flash`. On the interdependent maps, the exit rate only goes from 55% to 63%, and the difference with `deepseek-v4.1-flash` stays large.

// The lessons therefore seem to close a part of the gap with a stronger model, but this is only clear on maps similar to the ones of the training. This comparison has limits: `deepseek-v4.1-flash` only played two episodes per map, and it saw 4 past rounds, against 5 and 2 for `gpt-oss:120b-cloud` on the cooperative and interdependent maps.

==== Answer to the third research question
#todo[better in conclusion]

The agents can improve with lessons learned from previous episodes, without any training of the model. On new maps of the same family, the improvement is large, and general rules written without experience do not give it. The lessons mostly teach the agents to block the lasers for each other and to stop waiting. The lessons can also help on another family of maps: the ones learned on the interdependent maps work almost as well on the cooperative maps as their own lessons, and the ones learned on the cooperative maps raise the success rate on the interdependent maps from 5% to 46%. But on these maps the agents die more often, and more than half of the episodes still fail. Training directly on the interdependent maps did not give better results, which suggests that the limit is more the difficulty of these maps than the quality of the lessons. However, they do not help on a map with four agents (@sec:lessons-level6). These results only concern one model and one prompt configuration, and the cooperative results rely on five test maps.


=== Lessons memory on Level 6 <sec:lessons-level6>

The lessons were learned and tested on maps with 2 agents. The last question is whether they still help on a more difficult map with more agents. The lessons learned online on the interdependent maps were therefore tested on Level 6, since it is also a map where the agents need each other. The 20 episodes without lessons are the ones of the comparison with MARL (@sec:level6-results), and 20 others were played with the lessons, with the same settings (@tab:lessons-level6).

#figure(
  table(
    columns: (1.5fr, 1.3fr, 0.9fr, 0.8fr, 0.8fr, 0.8fr, 0.9fr),
    align: (left, center, center, center, center, center, center),
    inset: 4pt,
    [*Lessons*], [*Score \ [95% CI]*], [*Success*], [*Gems*], [*Dead \ agent*], [*Invalid \ action*], [*Round \ limit*],
    [None], [5.3 [3.8, 6.7]], [7 of 20], [3.1], [7], [1], [5],
    [Online, \ 5 interdep. maps], [2.7 [1.1, 4.3]], [4 of 20], [1.7], [9], [4], [3],
  ),
  caption: [Results on Level 6 without lessons and with the lessons learned on the interdependent maps, `gpt-oss:120b-cloud`, A1 | C0 | M1, 2 past rounds and a round limit of 78. The gems are averages per episode, out of 4. The last three columns give the number of episodes that ended for this reason. The confidence intervals come from a bootstrap over the episodes.],
) <tab:lessons-level6>

The lessons do not help on Level 6, and the results are even worse. The score goes from 5.3 to 2.7, a difference of −2.6 (95% CI [−4.8, −0.4]). There are also fewer successes and a lower exit rate (33% instead of 55%), but for the exit rate the confidence interval includes zero ([−0.48, 0.04]).

The main difference is that the episodes end much earlier. With the lessons, 9 of the 20 episodes are finished after 17 rounds or less, always because of a dead agent or an invalid action, against only one without lessons. In the four episodes that end with an invalid action, an agent tried to move to a cell where a teammate was standing.

In the 9 episodes with a dead agent, the cause is always the same: the teammate that was blocking the laser leaves in the same round. In 6 of them, another agent had already crossed, but not the one that dies. This can also be seen without lessons, so it is not created by them, but the lessons do not correct it, even though one of them asks to stay on the blocking cell until the teammate has crossed. The agents often announce that they are leaving, for example Alpha wrote "I am moving SOUTH to (6,3) this round, so the red-laser block at (5,3) will be released", but the message is only received at the next round, when it is too late.

A possible explanation is that the lessons were written for two agents. They often speak of "the teammate" or "your teammate", while on Level 6 an agent has to block the laser for three others. They may also push the agents to move earlier on a map where the timing is more difficult. This was not tested, and the rules-only lessons were not played on Level 6, so it is not possible to know if the problem comes from the content of these lessons or from having more text in the prompt.

The lessons can therefore be used on another family of maps with the same number of agents, but this result does not extend to a larger map with four agents. Learning lessons directly on maps with four agents could be a next step.



#pagebreak()
= Limitations

= Discussion
#todo[ex: why LLMs succeed or fail, failure taxonomy]


= Conclusion


#pagebreak()
#bibliography("bibtex.bib", style: "ieee")



#pagebreak()
= Annexes 

#figure(image("images/success/2A1L_success.png", width: 50%), caption: [Success rate by prompt configuration on the 2A1L independent maps, `gpt-oss:120b-cloud`. A: available actions, C: chain-of-thought, M: communication (1 = enabled, 0 = disabled).]) <fig:2A1L_independent>

#figure(image("images/success/2A2L1G_success.png", width: 50%), caption: [Success rate by prompt configuration on the 2A2L1G independent maps, `gpt-oss:120b-cloud`. Same notation as @fig:2A1L_independent.]) <fig:2A2L1G_independent>

#figure(
  table(
    columns: (1fr, 1.5fr, 0.6fr, 1fr, 1fr, 1fr, 1fr),
    align: (center, left, center, center, center, center, center),
    inset: 4pt,
    [*Past rounds*], [*Configuration*], [*Runs*], [*Score ratio*], [*Success*], [*Exit rate*], [*Round limit*],
    [0], [A1 | C0 | M1], [20], [0.78], [55%], [78%], [45%],
    [0], [A1 | C1 | M1], [20], [0.48], [5%], [50%], [85%],
    [1], [A1 | C0 | M1], [10], [0.60], [20%], [60%], [80%],
    [1], [A1 | C1 | M1], [10], [0.53], [20%], [55%], [70%],
    [2], [A1 | C0 | M1], [10], [0.65], [30%], [65%], [70%],
    [2], [A1 | C1 | M1], [10], [0.70], [40%], [70%], [60%],
    [3], [A1 | C0 | M1], [10], [0.63], [30%], [65%], [70%],
    [3], [A1 | C1 | M1], [10], [0.55], [20%], [55%], [70%],
    [4], [A1 | C0 | M1], [10], [0.53], [10%], [55%], [80%],
    [4], [A1 | C1 | M1], [10], [0.58], [30%], [60%], [60%],
    [5], [A1 | C0 | M1], [10], [0.43], [10%], [45%], [70%],
    [5], [A1 | C1 | M1], [10], [0.63], [30%], [65%], [70%],
  ),
  caption: [Mean outcomes by number of past rounds shown and prompt configuration, `gpt-oss:120b-cloud` on the ten 2A1L1G cooperative maps (round limit 20). Score ratio is the score divided by the maximum score; round limit is the share of runs that reached it.],
) <tab:history-rounds-results>

#figure(
  image("images/heatmaps/map_size.png", width: 95%),
  caption: [Exit rate on each 2A2L1G interdependent map of the three sizes, `gpt-oss:120b-cloud`, A1 | C0 | M1 (2 episodes per cell). The maps with the same number are not the same map in the three sizes.],
) <fig:map-size-maps>


== API usage

@tab:api-usage gives the usage of the API for the three models on the five 2A2L1G interdependent maps that they all played (@sec:model-comparison), with the same round limit.

#figure(
  table(
    columns: (auto, 0.7fr, 1fr, 1.1fr, 1fr, 1fr),
    align: (left, center, center, center, center, center),
    inset: 4pt,
    [*Model*], [*Calls*], [*Time per \ call*], [*Time per \ episode*], [*Input \ tokens*], [*Output \ tokens*],
    [`gpt-oss:20b`], [35], [13.3 s], [7.7 min], [57~000], [67~000],
    [`gpt-oss:120b`], [34], [5.1 s], [2.9 min], [55~000], [58~000],
    [`deepseek-v4.1-flash`], [20], [8.2 s], [2.4 min], [36~000], [34~000],
  ),
  caption: [Mean API usage on the five 2A2L1G interdependent maps played by the three models (round limit 20), with the eight prompt configurations pooled. The calls and the tokens are given per episode.],
) <tab:api-usage>

=== Duration

The smallest model is also the slowest: a call to `gpt-oss:20b-cloud` takes more than twice as long as a call to `gpt-oss:120b-cloud`. The order is the same on the 2A1L1G cooperative maps. The models run on the servers of Ollama, so these times also depend on the load of the servers and not only on the size of the model. `deepseek-v4.1-flash` is slower than `gpt-oss:120b-cloud` for each call, but it finishes its episodes in fewer rounds, so an episode takes a bit less time.


=== Cost

The cost is measured in tokens. Most of the output tokens are not in the answer itself. Without chain-of-thought and communication, the answer only contains the chosen action, but the models still generate between 1~900 and 2~200 tokens per call on these maps. They reason before they answer, even when the prompt does not ask for it. This may also explain why chain-of-thought adds little.

Communication makes each prompt longer, since the messages are added to the belief state and to its history. For `gpt-oss:120b-cloud` on the interdependent maps, a prompt goes from about 1~240 to 1~720 tokens. However, the episodes are shorter with communication, so the total number of tokens per episode does not clearly change (from 104~000 to 101~000), and an episode takes less time (2.3 minutes instead of 3.0). On the independent maps, where communication does not help, it only adds tokens.

In total, the main experiments, without the ones on the history rounds, the lessons memory and the size of the maps, needed about 71~000 calls, 114 hours of generation and 216 million tokens.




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