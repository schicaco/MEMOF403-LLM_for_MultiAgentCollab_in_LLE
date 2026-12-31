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


== Cooperative MARL

This section introduces the formal framework and the learning methods used as references in related work of LLE.

=== Multi-agent Markov Decision Process <sec:mmdp>

In an MMDP @boutilier1996, a team of $n$ agents acts in a shared environment, and every agent sees the full state. It is a tuple $ (n, S, A, T, R, s_0, s_f, gamma) $. Here, $S$ is the set of states and $A = A_1 times dots.c times A_n$ is the set of joint actions, where $A_i$ is the set of actions available to agent $i$. The transition function $T(s, a)$ gives the probability distribution over next states $s'$ when the team plays joint action $a$ in state $s$. The reward
function $R(s, a, s')$ gives the team reward for that transition. The episode starts in $s_0$ and ends in $s_f$, and $gamma in [0, 1)$ discounts future rewards.

Each agent $i$ follows a policy $pi_i: S -> Delta(A_i)$. Together, they form the joint policy $pi = (pi_1, dots.c, pi_n)$, and the team seeks the policy that maximises

$ E[ sum_(t=0)^infinity gamma^t R_t | s = s_0, pi ]. $

The joint action-value function $Q^pi(s, a)$ is the expected return when the team plays $a$ in state $s$ and then follows $pi$.

When the agents do not see the full state but only receive their own observation of it, the problem is called a Decentralised Partially Observable Markov Decision Process (Dec-POMDP) @oliehoek_concise_2016.

=== Value-based methods


==== Independent Q-Learning (IQL)
The simplest approach is independent Q-learning (IQL): each agent learns its own Q-function and treats the others as part of the environment.

When multiple agents collaborate, we face the problem of non-stationarity. As the other agents also learn and change the environment, they must not only learn from their own strategies but also adapt to those of the other agents, which makes learning more challenging. 


==== Value Decomposition Networks (VDN)

The Value Decomposition Network (VDN) @sunehag2017VDN introduces a simple yet effective idea: rather than learning a single joint Q-function for the entire team, the total team value is approximated as the sum of the individual Q-values of each agent.

Formally:

$
Q_"total"(s, a_1, dots, a_n) approx sum_(i=1)^n Q_i(s_i, a_i)
$

This is one way to deal with the non-stationarity problem in cooperative multi-agent environments

==== QMIX

QMIX @rashid2020QMIX extends VDN. Each agent learns an action-value function, $Q_i$, from its local observation and action history. A mixing network combines these individual values into a joint value, $Q_"tot"$, conditioned on the global state available during training.

$ Q_"tot" = f_"mix"(Q_1, Q_2, dots, Q_n | s) $

Instead of a simple sum, $f_"mix"$ can be non-linear, but it is constrained to be monotonic:

$ (partial Q_"tot") / (partial Q_i) >= 0 quad "for every agent" i. $

This is enforced by keeping the weights of the mixing network non-negative. This constraint lets each agent choose its locally best action, $arg max_(a_i) Q_i$, while ensuring those choices maximize the joint value $Q_"tot"$. Its limitation is that the monotonic constraint cannot represent every possible interaction among agents' actions.



=== Centralised Training with Decentralised Execution (CTDE) <sec:ctde>

CTDE @oliehoek_concise_2016 is a common approach used in multi-agent reinforcement learning to deal with the challenges of coordination and partial observability. The idea is simple: during training, agents can use *extra information* (like the global state or other agents’ observations), but during execution, each agent must act *independently*, based only on its own local observation.

So in practice:
- *Centralised training* means the algorithm can access the full environment state and even other agents' actions to help learn better policies.
- *Decentralised execution* means that once training is done, each agent has to make decisions using only what it can see on its own.

This setup helps solve the problem of *non-stationarity*, where the environment changes from each agent's point of view as others are learning. It also allows agents to learn *cooperative behaviour* using shared information, while still being able to act independently at test time.

CTDE is used in many MARL algorithms like *VDN* and *QMIX*.


== Related work over the LLE problem


=== Using RL techniques

#figure(
  image("images/LLE_VDN_baseline.svg", width: 40%),
  caption: [Training score and exit rate over time for IQL, VDN and QMIX on Level 6 (@fig:level-6). @Molinghen2024LLE],
) <fig:lle-vdn-baseline>


To address cooperative multi-agent environment challenges like the Laser Learning Environment (LLE), researchers have explored various reinforcement learning (RL) algorithms. Similar cooperative problems have been studied in environments such as Hanabi @bard2019Hanabi and Overcooked @wu2020too.

In these contexts, Q-learning-based methods have been used extensively to train agents. In this setup, agents learn action policies by maximizing expected rewards over time.

However, when multiple agents are involved, things get more complicated. Each agent influences the environment, so what one agent learns changes the experience of the others. This problem is known as *non-stationarity*, and it makes learning stable strategies much harder.


According to the results in @fig:lle-vdn-baseline from the original LLE paper @Molinghen2024LLE, VDN was the most successful among the tested baseline algorithms. While more advanced methods like QMIX @rashid2020QMIX were also evaluated, VDN performed better in terms of both score and exit rate, on Level 6, which has the highest level of interdependence among all the levels.

Howerver, in the experiments with IQL, VDN, and QMIX, the agents learned some local coordination—for example, blocking lasers for teammates—but did not learn to reliably complete the overall task. None reached the maximum score, and at most half the agents reached the exits, the policies did not wait for all agents to finish.

The agents are trained for 1 million steps, and the results are averaged over 20 seeds. The episode is limited to $floor("width" times "height" / 2)$ steps, which gives 78 steps on Level 6 ($12 times 13$).

The maximum score on Level 6 is $4 + 4 + 1 = 9$. The authors describe the optimal policy as follows: (i) agent green collects the gem in the top left corner; (ii) agent red blocks the red laser and waits for every other agent to cross; (iii) agent yellow crosses the red laser and collects the gem that only it can collect, near the yellow source; (iv) agent yellow blocks the yellow laser for every agent to cross; (v) the agents collect the remaining gems in the bottom half; (vi) the agents go to the exit tiles. Such an episode takes about 30 steps, well below the limit of 78. The best learned policy only completes steps (i), (iii) and (v): agents red and yellow escape the top half of the map, collect the gems on that side and reach the exit, while agents green and blue are not waited for. This gives a score of 6 and an exit rate of 0.5.

The authors also show that the agents achieve perfect coordination. After training, they learn low $Q_i$-values for walking into a deadly laser and for releasing a laser beam on another agent. Agents red and yellow learn to block lasers for each other, with the right timing, in order to reach the bottom half of the map. What they do not learn is to wait for the remaining agents, which the authors relate to the zero-incentive dynamics of the game.

// To try to improve VDN, the authors add three common extensions of Q-learning. Prioritised experience replay (PER) and 3-step return give worse results than VDN alone, and intrinsic curiosity with random network distillation (RND) gives results similar to VDN. The authors relate the poor results of PER and n-step return to the zero-incentive dynamics of the game and to the high probability of dying while exploring, which leads the agents to learn more conservative policies. These explanations are given as hypotheses. In any case, none of these extensions allows the agents to escape the state space bottlenecks of Level 6.µ

#todo[rephrase, put experiment setup]

// ==== Experimental setup

// - *Observation:* The experimental setup is fully observable. All agents have a knowledge of the map' state.  
// - *Maps: * Six standard maps increase in coordination difficulty; Level 6 is the main experiment map and has four agents and three lasers
// - *Episode Limit:* $frac("width" times "height", 2)$ (ex. Level 6 is $12 × 13$ and which gives its limit as 12 × 13 / 2 = 78 steps.)
// - *Metrics used: * the score and exit rate. The maximum score is $n + g + 1$, where $n$ is the number of agents and $g$ is the number of gems.
// - *Repeated runs: * The paper’s main training plots average 20 seeds and show 95% confidence intervals 
// - *Agents actions:* simultanuous each round 

==== Challenges 

- There's is a combination of *perfect coordination, interdependence, and zero-incentive dynamics*. Indeed, an agent’s unilateral mistake can cause a penalty or end the episode; agents sometimes need one another to progress; and some necessary cooperative actions receive no immediate reward, this creates *state-space bottlenecks* that are difficult for learning agents to discover and pass through.
- *Interdependence makes exploration hard.* To learn a good policy, the agents first have to find it by chance during exploration. On Level 6, across the 20 runs with PER, no episode ever reached an exit rate above 0.5, so a successful episode was never there to be prioritised. With RND, the agents very occasionally reached an exit rate of 0.75 @Molinghen2024LLE.
- *Zero-incentive dynamics make the agents careful.* Since blocking a laser gives no reward, the only non-zero signal the agents often get near a laser is the punishment for dying in it. According to the authors' hypothesis, this pushes PER and n-step return towards "safer" policies, in which the agents avoid lasers instead of learning to cross them.

In short, the agents learn perfect coordination over a few steps, but they fail at the long-term coordination needed to complete the task @Molinghen2024LLE. These difficulties are linked to how RL agents learn: they have to discover the cooperative actions by exploration, and they are only guided by the reward. An LLM-based agent does not learn from the reward in this way: the rules, including how laser blocking works, are given to it in the prompt. Whether this allows it to pass the bottlenecks of LLE is one of the questions of this thesis.



=== Certified cooperation

A shared reward gives the agents a common goal, but it does not say whether they actually need to cooperate to reach it. In LLE, some maps look cooperative but can still be solved by each agent on its own path. Molinghen et al. @molinghen2026certifying address this problem by *certifying* whether a map requires cooperation.

In their work, cooperation means that one agent blocks a laser so that a teammate can pass safely. They model LLE as a multi-agent path finding problem with a fixed horizon $t_max$ and encode the rules of the game as a logical formula. A solver can then check two things for a given map:
- the map *admits* cooperation: at least one winning trajectory contains a cooperative event;
- the map *requires* cooperation: every winning trajectory within $t_max$ steps contains a cooperative event, so the task cannot be completed without it.

They also describe six profiles of cooperation (asymmetric, sequential, divergent, convergent, interdependent and fully coupled), depending on who helps whom and in which order. Used as a filter on randomly generated maps, these checks give pools of maps with a certified cooperation requirement. This is the generator used to create the maps of this thesis (`lle.generate(...).cooperative()` and `lle.is_cooperative(...)`).

They test five MARL algorithms (DQN, VDN, QMIX, IPPO and MAPPO) on $5 times 5$ maps with two agents and one laser. They compare *independent* maps, which can be won without cooperation, with *cooperative* maps, which require it ($t_max = 25$). The agents are trained for one million steps on pools of 1 to 500 maps, and are tested on 500 unseen maps.

#figure(
  image("images/layouts_training_500.png"), caption: [Effect of the number of training layouts on final policy generalization, for independent (left) and cooperative (right) 5 × 5 layouts with two agents and one laser. The top row reports exit rate, the mean fraction of agents that exit; the bottom row reports joint success rate, the fraction of episodes in which both agents exit]
) <fig:layouts-training-500>

- On cooperative layouts, the policies almost never complete the task (joint success stays low).
- Cooperative events are rare among episodes where both agents exit an independent layout (0.09%).
- On cooperative layouts, 3.15% of test episodes contain a cooperative event, against 3.44% of episodes where no agent exits.

"The policies occasionally cooperate within a trajectory, but almost never complete the task." 

On exit rate as a metric: "Exit rate, and more generally any metric that credits partial completion, is therefore unsafe as the primary measure of cooperation."

(gives the motivation to also reporting joint success and cooperative events alongside exit rate. )

On independent maps, training on more maps helps: the joint success rate on unseen maps goes from 0.08 with one training map to 0.70 with 500 maps. On cooperative maps, it stays close to zero and never goes above 0.004, whatever the algorithm or the number of maps. The exit rate still increases on cooperative maps, but almost only because one agent escapes alone. For example, MAPPO has an exit rate of 0.436, but only 0.2% of its episodes end with both agents out. In 90.4% of the episodes where only one agent exits, the other agent is still alive at the end: it is not killed by the laser, it just never crosses it.

Two points from this paper are important for this thesis. First, since the maps used here are certified, a successful episode on a cooperative or interdependent map necessarily contains cooperation, so the success rate is a direct measure of cooperation. Second, the exit rate alone can hide a failure to cooperate, which is why the success rate is reported as the main metric, and the exit rate only next to it.

#todo[check the horizon $t_max$ used when the maps of this thesis were generated, compared with the round limit]
#todo[rephrase]


== Large Language Models (LLMs)

A Large Language Model (LLM) is a neural network trained on a very large amount of text to predict the next token of a sequence @zhao2023survey. A token is a piece of text, often a word or a part of a word. Given the tokens already written, the model gives a probability for each possible next token. It then generates a text one token at a time, each new token being added to the input for the next one. Most current LLMs are based on the Transformer architecture @vaswani2017attention and have billions of parameters.

The text given to the model is called the *prompt*. The model can only read a limited number of tokens at once, called its *context window*, so the length of the prompt matters. The next token is sampled from the probabilities given by the model, and a *temperature* parameter controls how random this choice is. Because of this, the same prompt can give different answers, which is why each experiment of this thesis is repeated several times.

When they are large enough, LLMs can solve a new task only from a description and a few examples given in the prompt, without changing their weights. This is called *in-context learning* @brown2020language. Models are also fine-tuned to follow instructions written in natural language @ouyang2022training. These two properties make it possible to use an LLM as an agent: the rules of a game, the current state and the expected answer format are written in the prompt, and the model answers with an action.

// Explain : what is a LLM - What is a prompt, a context window and the temperature 
// Why an LLM can be an agent 

#todo[to be checked, rephrased and check references]


=== Reasoning and learning from experience 

==== Chain-of-Thought (CoT)

#figure(
  image("images/CoT.png", width: 80%), caption: [Example of Chain-of-Thought (CoT) prompting @wei2023chainofthought]
) <fig:layouts-training-500>


Chain-of-Thought (CoT) @wei2023chainofthought prompting is a method that encourages language models
to generate intermediate reasoning steps before arriving at a final answer. Rather
than immediately producing a solution, the model is prompted to reason through
the task step-by-step in natural language. This technique has been shown to signif-
icantly improve performance on complex tasks such as mathematical reasoning or
logic puzzles. 

It was shown to be effective for models with at least 100 billion parameters, as smaller models often lack the capacity to maintain coherent reasoning across multiple steps.

==== React : Synergizing reasoning and acting

#figure(
  image("images/ReAct.png", width: 80%), caption: [Example of Chain-of-Thought (CoT) prompting @wei2023chainofthought]
) <fig:layouts-training-500>


ReAct @yao2022react combines reasoning and acting in the same prompt. With CoT alone, the model reasons only with its own knowledge, without any contact with the environment, which can lead to hallucinated facts and to errors that propagate through the reasoning. On the other side, an agent that only generates actions does not reason about its goal or about what it has already done.

In ReAct, the LLM interacts with the environment step by step. At each step, it receives an observation and can write a *thought* before choosing an action. A thought does not change the environment, it is only added to the context of the agent. It is used to decompose the goal into a plan, to keep track of the progress, to extract the important information from an observation, or to adjust the plan when something unexpected happens.

The authors use a frozen PaLM-540B model prompted with one to six examples written by humans. They test it on question answering with a Wikipedia API (HotpotQA, Fever) and on two text-based interactive tasks (ALFWorld, a household game, and WebShop, an online shopping website). On ALFWorld, the best ReAct run reaches a success rate of 71%, against 45% for the same agent without thoughts (Act) and 37% for an imitation learning baseline. On ALFWorld and WebShop, ReAct outperforms imitation and reinforcement learning methods trained on $10^3$ to $10^5$ task instances.

The authors also report a frequent failure of ReAct: the model repeats its previous thoughts and actions and is not able to get out of this loop.

// The agent loop of this thesis follows the same idea. At each round, the agent receives an observation of the grid, and when chain-of-thought is enabled it writes a `Reasoning` section before its action. When it is disabled, the agent answers with an action only, which corresponds to the Act baseline of ReAct. Unlike ReAct, no example trajectories are given in the prompt.

#todo[rephrase]

==== Reflexion: Learning from verbal feedback

Reflexion @shinn2023reflexion lets an LLM-based agent improve over several trials of the same task, without updating the weights of the model. The authors call it *verbal reinforcement*: instead of a scalar reward used to update a policy, the agent receives a feedback written in natural language.

The framework uses three models. The *Actor* is the agent, based on ReAct, which produces a trajectory in the environment. The *Evaluator* gives a score to this trajectory, for example a success or failure signal from the environment. The *Self-Reflection* model, also an LLM, reads the trajectory and the score and writes a short text explaining what went wrong and what to do differently. This reflection is stored in a memory, the environment is reset, and the agent tries the same task again with the reflection in its prompt. The loop stops when the task is solved or after a maximum number of trials. To keep the prompt short, the memory only keeps the last one to three reflections.

// On ALFWorld, ReAct with Reflexion completes 130 of the 134 tasks after 12 trials, while ReAct alone stops improving after 6 or 7 trials. Reflexion also improves the results on HotpotQA by 20% and on the HumanEval coding benchmark, where it reaches 91% pass\@1. The authors note that it does not work on every task. On WebShop, the agent shows no improvement after four trials and does not produce useful reflections, which they relate to tasks that need a lot of exploration and very diverse behaviour.

// The reflections of Reflexion are specific to one task, since they are only used to retry this same task. The lesson memory of this thesis uses the same idea of a verbal feedback written by an LLM after an episode, but the agents do not retry the same task with it. The lessons are kept across episodes and maps, as in ExpeL.

==== Expel: Learning from past experience

#figure(
  image("images/expel.png", width: 50%), caption: [Example of Chain-of-Thought (CoT) prompting @wei2023chainofthought]
) <fig:layouts-training-500>


ExpeL @zhao2024expel is an LLM agent that learns from its own experience without updating the weights of the model. Fine-tuning a model is costly and needs access to its weights, which is not possible for models used through an API. Prompting methods do not have this problem, but the agent does not remember anything from one task to the next. ExpeL keeps what the agent learned in natural language, inside the prompt.

ExpeL works in three stages:
+ *Gathering experiences.* The agent, based on ReAct, attempts a set of training tasks. When it fails, it reflects on its failure and retries the task, using Reflexion @shinn2023reflexion. Successful and failed trajectories are stored in an experience pool.
+ *Extracting insights.* An LLM receives either a failed and a successful trajectory of the same task, or a list of successes from different tasks. It updates a list of *insights* (short rules in natural language) with four operations: ADD, EDIT, UPVOTE and DOWNVOTE. Each insight has an importance count that increases with UPVOTE and EDIT and decreases with DOWNVOTE, and it is removed when the count reaches zero. This protects the list against misleading insights, since even a successful trajectory can be suboptimal.
+ *Evaluation.* On new tasks, the agent has a single attempt. Its prompt contains the full list of insights and the most similar successful trajectories from the pool, used as examples.

The agent acts with gpt-3.5-turbo and the insights are extracted with gpt-4. On ALFWorld, the success rate goes from 40% with ReAct to 59% with ExpeL. Using only the insights or only the retrieved trajectories gives lower results than using both: the insights help more on HotpotQA (36% against 31%) and the trajectories more on ALFWorld (50% against 55%). The authors also observe that some insights change the behaviour of the agent, for example "reassess the situation and consider alternative actions" if "an attempt does not progress the task", after which the agent corrects its mistakes more often.

// The lesson memory of this thesis is based on the insight extraction of ExpeL (see @sec:lessons-memory). A coach LLM reviews a finished episode, or a pair of a failed and a successful episode, and updates a list of lessons that is added to the prompt of the agents. Unlike ExpeL, no trajectories are retrieved and the agents do not retry a task.

// Unlike ExpeL, the agents of this thesis do not retry a failed task: the failure/success pairs are taken from independent repetitions of the same map.

#todo[rephrase]


=== LLM-based agents 

A LLM-based agent is an agent empowered by  a Large Language Model, meaning that its are made by the LLM. 
To do so the LLM-based agent needs to be provide of a context to be able to make decisions

Unlike RL agents, which learn a policy through training, an LLM-based agent relies on the knowledge already contained in the model and on the instructions given in its prompt.

This context is given in the prompt. It usually contains a description of the environment and its rules, the goal of the agent, the actions it can take, and the format of the expected answer. At each step, the current observation is also converted into text and added to the prompt. The agent then works in a loop: it receives an observation, the LLM generates an answer, the answer is parsed into an action, and the action is executed in the environment. In a game like LLE, this conversion between the environment and the text is done by a text interface, as in Li et al. @Li2023tom.

A survey of LLM-based agents @wang2024survey describes them with four modules:
- *Profile:* the role of the agent, for example its name, its colour and its teammates.
- *Memory:* what the agent keeps from the past. Short-term memory is what is written in the current prompt, for example the last rounds. Long-term memory is kept outside the prompt and reused later, for example the insights of ExpeL @zhao2024expel or the reflections of Reflexion @shinn2023reflexion.
- *Planning:* how the agent decides what to do, for example by reasoning step by step with CoT @wei2023chainofthought or by alternating thoughts and actions with ReAct @yao2022react.
- *Action:* how the answer of the LLM becomes an action in the environment.

In the terms of the MMDP (@sec:mmdp), the LLM together with its prompt plays the role of the policy $pi_i$ of the agent. The policy is not learned from the reward but defined by the prompt: changing what is written in the prompt changes the behaviour of the agent, while the weights of the model stay the same.

This has advantages and drawbacks compared with RL agents. An LLM-based agent needs no training and can be given the rules of a new environment directly in natural language. Its decisions can also be read, since it can explain its reasoning in its answer. On the other hand, each decision is a call to the model, which is slow and costly compared with a forward pass of a small neural network. The answers are also not always correct: the model can hallucinate facts, misread the state, or produce an answer that does not follow the expected format or an action that is not allowed. The agent therefore needs a way to handle these answers. In this thesis, they end the episode, as described in the Method.

#todo[to be checked, rephrased and checked references]

== Cooperation between LLM-based agents related work

#figure(
  image("images/ToM_paper_framework.png", width: 80%), caption: [ framework consist of 3 LLM-based agents, a text game interface and the actual task environment. The natural language outputs of LLM are encoded into abstract actions by the text interface and then sent to task environment. The task environment then processes agent actions and returns observations via the text interface. Upon receiving environmental observations, LLM-based agents are prompted to update their beliefs and output action selections and messages. 3 agents in the team are coded as Alpha, Bravo, and Charlie and take turns to interact with the interface @Li2023tom]
) <fig:ToM_framework>


Modern Large Language Models (LLMs) show impressive reasoning and planning abilities in single-agent settings. However, their performance in multi-agent settings is less explored. 
Which lead to the question : How can LLMs be effectively utilized in multi-agent collaborative scenarios?

In the Li et al. @Li2023tom research, it explores whether LLM-based agents can plan, communicate, and coordinate in a team task and compares them to reinforcement learning baselines (MAPPO). 

They introduce a new text-based multi-agent environment which consists in a search and rescue mission: Three agents, Alpha, Bravo and Charlie, must find and defuse colour-coded bombs spread over five rooms connected as a graph #footnote[The nodes are the rooms and the edges are the hallways]. Each bomb has a sequence of one to three colours, and the agents must use the wire cutters in the right order to defuse it. The agents act sequentially (one after the other) choosing one of the following actions : move to adjacent room, inspect bomb, apply wire cutter or send a communication message. The models tested are GPT-3.5 (ChatGPT) and GPT-4. 

Each agent is reward periodically about the tream score, current room content, teammates location and possible communication messages. The team is rewarded 10 points per correctly defused bomb phase. 


There is some key constraints to this introduced environment : 
- Partial observability: each agent only see their current room 
- Communication: only through text message
- Turns : agents act one after the other 
- Coordination : each agent have different colored wire cutters, they must synchronize to finish the game. 


They compare the LLM-based agents with two baselines. MAPPO @yu2022mappo is an actor-critic MARL algorithm that follows the CTDE principle: each agent has its own policy, and a shared critic uses the global state during training. The CBS planner is based on Conflict-Based Search @sharon2015cbs, a multi-agent path finding algorithm, that Li et al. extend to also assign the bombs to the agents. It plans for the whole team with full information, so it gives an optimal reference rather than a fair competitor. #todo[rephrase]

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
  caption: [ask performance of LLM-based agents and baseline conditions. Score represent the average team score in all experiment trials. Length refers the average number of rounds the team took in completing the task. Percentages of valid action measures the proportion of LLM outputs that can be encoded into actions allowed by the task rules. Numbers after ± are 1 standard deviation. @Li2023tom],
) <tab:li-results>


The results are summarised in @tab:li-results. GPT-4 teams reach the maximum score, but almost at the round limit. With an explicit belief state (see @sec:belief-state-bg) they are more than twice as fast, close to MAPPO, which needed 45 million timesteps of training. The CBS planner stays the fastest, but it has centralised coordination and perfect information. ChatGPT teams never complete the task and score close to the random baseline. The authors also observe emergent collaborative behaviours: in one example, Alpha takes the role of team leader on its own and gives sub-tasks to the other agents. #todo[rephrase]


=== Decision loop and limitations

An LLM-based agent cannot read the state of the game directly. The environment has to be turned into text, and the answer of the LLM has to be turned back into an action. In Li et al. paper @Li2023tom, a rule-based text interface does both. For the observations, it fills templates with the current round, the team score, the feedback on the last action, the contents of the current room, the positions of the teammates and the messages received. For the actions, the LLM is asked to answer in a fixed format, and the action is found by keyword matching. If the answer cannot be encoded or the action is not allowed, the interface sends an error message, such as "There is no bomb in the current location, Room X, for you to inspect.", and the agent can correct itself.

At each round, the prompt contains the rules of the game and the interaction history. Because of the input size of the model, only the rules and the history of the last two rounds are kept (4096 tokens).

Two systematic failures of LLM-based agents were identified:

- *Long-horizon contexts.* The agents sometimes choose actions that break the rules, like moving to a room that is not connected to their current room, or using a cutter they do not have. The information is in the prompt, but the LLM overlooks it because it is far from the question at the end. GPT-4 makes fewer of these errors than ChatGPT: 71.8% of its actions are valid, against 62.5% for ChatGPT.
- *Hallucination.* The agents sometimes choose actions that are valid but useless, like searching for a bomb that was already defused, or claiming the sequence of a bomb they never inspected. These actions come from false beliefs about the state of the game. With messages, one agent's false belief can also be passed on to the whole team.


=== Belief state <sec:belief-state-bg>

The belief state is used as an externalized memory. One limitation of LLMs in multi-step environments is their lack of persistent memory. They can easily lose track of what has been observed or communicated previously. Due to input length constraints, the full interaction history cannot be included at every step. To overcome thisthe belief state technique is introduced. Each agent keeps a structured, compressed summary of its understanding of the world, encoded as a belief state and injected into the prompt at each round.

In their work, the belief state is written by the LLM itself. After each observation, the agent is asked to update a text describing the key information of the task, for example the location and the sequence of each bomb. When Alpha inspects bomb 1, it changes its belief about the sequence of this bomb from unknown to red, and keeps it until the next update. An initial belief state is given to show the format, but the update rules are zero-shot: the LLM relies only on its common sense and on the mission context. The idea is inspired by chain-of-thought prompting @wei2023chainofthought, where a complex task is split into intermediate steps. #todo[rephrase]

This design helps the agent reason coherently across steps, as it acts as an externalized memory that simulates state tracking. In their experiments, the belief state reduces invalid actions by 50.7% and makes the team 130% more efficient (@tab:li-results). It also improves the theory of mind of the agents, measured with questions asked during the mission: introspection (the agent describes its own state), first-order inferences (what a teammate knows) and second-order inferences (what a teammate believes the agent knows). The largest gains are for introspection and first-order inferences, while second-order inferences stay the hardest. #todo[rephrase]


=== Difference with LLE

Their setting is different from LLE on several points (@tab:li-vs-lle). In their game, cooperation is mostly about dividing the work between agents, an invalid action is corrected by feedback, and a mistake does not end the episode. In LLE, the agents move at the same time on a grid, one wrong step can kill an agent and end the episode, and the actions that make cooperation possible, like blocking a laser for a teammate, give no reward.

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
    [Runs], [3 trials per condition], [#todo[n] runs per configuration],
  ),
  caption: [Differences between the setting of Li et al. @Li2023tom and the setting of this thesis.],
) <tab:li-vs-lle>



While LLM-based agents have been tested in various multi-agent settings, their performance in the Laser Learning Environment (LLE) remains unexplored. This thesis aims to fill this gap by investigating how LLM-based agents perform in LLE, focusing on their ability to coordinate, collect gems, and reach exit tiles under different information and communication settings. #todo[rephrase]
//=====================================================================================================

#pagebreak()
= Problem formulation

#todo[rephrase ALL ]


== Research gap

The related work leaves two observations. First, MARL methods do not solve LLE. On Level 6, IQL, VDN and QMIX learn to block lasers for each other over a few steps, but never complete the task @Molinghen2024LLE. On small $5 times 5$ maps where cooperation is certified to be required, five MARL algorithms almost never get both agents out @molinghen2026certifying. In both cases, the difficulty comes from how RL agents learn: the cooperative actions give no reward, and they have to be discovered by exploration.

Second, LLM-based agents have been used for sequential decisions (@yao2022react, @zhao2024expel) and for cooperation between several agents (@Li2023tom). In these settings, however, the agents act one after the other, an invalid action is corrected by feedback, and a mistake does not end the episode. To our knowledge, LLM-based agents have not been tested in LLE, or in a setting that combines simultaneous moves, lethal mistakes and cooperative actions without reward.

An LLM-based agent does not need to discover the rules by exploration: they are written in its prompt. It is therefore an open question whether such agents can pass the bottlenecks that RL agents cannot, and, if they fail, where they fail.

== Objectives

The Laser Learning Environment (LLE) is a cooperative multi-agent task in which agents must coordinate their actions to collect gems and reach exit tiles while avoiding lethal hazards. The LLE paper characterizes the task as requiring perfect coordination and interdependence, and discusses zero-incentive dynamics. For a map with n agents and g  gems, the maximum score is n+g+1 : one point for each collected gem, one for each agent reaching an exit, and one additional point for completing the task 

This thesis investigates how LLM-based agents perform in selected LLE settings, focusing on their ability to coordinate, collect gems, and complete the task. Rather than assuming that LLM agents outperform reinforcement-learning methods or solve every map, the study examines their performance and the coordination difficulties observed under the chosen agent, information, and communication settings. The work also considers how results vary across the selected maps and experimental conditions.


How does LL-based agzents perform in the Laser Learning Environment (LLE) under different information and communication settings? Specifically, how do they coordinate to collect gems and reach exit tiles, and what are the observed difficulties in achieving maximum scores across various maps?

#todo[rephrase]

== Formal setting

LLE is a fully observable cooperative game, so it can be described as an MMDP $(n, S, A, T, R, s_0, s_f, gamma)$ (@sec:mmdp). The state $s_t$ contains the positions of the agents, the state of the lasers, the remaining gems and the exits. The joint action $a_t = (a_t^1, dots.c, a_t^n)$ is played by all agents at the same time, and each $a_t^i$ is one of NORTH, SOUTH, EAST, WEST or STAY.

In this thesis, each agent $i$ is controlled by its own instance of an LLM. The LLM is not trained: its weights stay fixed, and the policy of the agent is defined by the prompt it receives at each round:

$ a_t^i tilde pi_i (dot | p^i, b_t^i, m_(t-1)) $

where $p^i$ is the background prompt of agent $i$ (rules, objective, its name and colour, answer format), $b_t^i$ is its belief state, a text description of $s_t$ with the last $k$ rounds, and $m_(t-1)$ are the messages sent by the teammates at the previous round, when communication is enabled. All agents use the same model, and only the identity given in $p^i$ changes between them.

This corresponds to decentralised execution: each agent chooses its action alone, from its own prompt, without seeing the actions chosen by the others in the same round. Unlike CTDE (@sec:ctde), there is no centralised training. The only way for the agents to coordinate within a round is through what they can predict from the state and from the messages of the previous round.

The reward $R$ is not used to learn: the team score at the end of the episode is used only to evaluate the agents. An episode ends when all agents are on an exit, when an agent dies, or when the round limit is reached. In this implementation, it also ends when the answer of an agent cannot be parsed, or when it chooses an action that LLE does not allow.

== Research questions

The main question is divided into three sub-questions:

- *RQ1, task completion.* Can decentralised LLM-based agents complete LLE maps, and how does their success change when the map requires cooperation? Since the cooperative and interdependent maps are certified to require cooperation (@molinghen2026certifying), a success on these maps shows that the agents did cooperate. When they fail, the question is where: by dying, by stalling until the round limit, or because of an invalid answer.
- *RQ2, prompt information.* Which information in the prompt helps the agents: the list of available actions, chain-of-thought reasoning, communication between agents, and the number of past rounds in the belief state?
- *RQ3, learning from experience.* Can the agents improve doing something similar to training, with a list of lessons extracted from previous episodes and added to their prompt, compared with no memory and with a list of general rules written without experience?

== Scope

The following points are not studied in this thesis and are left for further research:
- *Comparison with MARL on equal terms.* The LLM-based agents are not trained, and they are not tested with the same protocol as the MARL baselines. The results of Molinghen et al. @Molinghen2024LLE on Level 6 are only used as a reference.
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
  caption: [Framework for LLM-based agents in the Laser Learning Environment (LLE). Each agent receives a system prompt and a belief state describing the current episode. The LLM generates an action and, when communication is enabled, a message to teammates. The belief state is updated after each round with the new observations, actions and messages.]
) <fig:framework>



Each player in the tested LLE environment is implement as one independent `ChatAgent`, those are our `LLM-based agents`. 

The system prompt or what we can also call `background prompt`  defines the map size, the agent role (name and color) as well as its teammates roles, the rules of the environment, the team objective, and the response format. This part is fixed and will be receive by the agent at each round. 

The belief state contains the agent's position, the current round, the team score and the current state of the map. 

At the beginning of an episode, the agents do not have previous observations and the belief state only describes the initial state. For the following rounds, `ChatAgent` keeps the belief states of the last round at least. The new belief is appended to a short history, so the agent can refer to earlier positions and interactions while deciding on its next action. The number of stored rounds can also be changed during verification experiments.

The agents act in rounds. In every round, the LLM is called for each agent and produces an action and, when communication is enabled, a message. The calls are made independently, but all actions are submitted to the LLE together at the end of the round. Therefore, the agents move synchronously in the environment. An agent that has reached an exit remains inactive: no API call is made for it, and it automatically continues to wait for the teammates.

Communication is implemented as delayed text message passing. A message generated by an agent is included in the belief states of the teammates at the start of the following round. The agents do not receive the planned actions of the other agents. Their teammates' beliefs and actions must therefore be inferred from their positions, observations and received messages.

== Calling the LLMs

The LLMs are called through the Python client of Ollama, as cloud models. At each round, one request is sent for each agent that has not reached an exit. It contains the background prompt as the system message and the belief state with its history as the user message (@fig:prompt-structure). The model keeps nothing from one call to the next, so everything the agent knows has to be in these two messages.

The calls are made one agent after the other, but the actions are only played in LLE once all answers are collected, so the agents still act at the same time. Each answer is received as a stream, put together, then parsed (@sec:answer-handling). Its duration and number of tokens are also saved for the analysis of the API usage.

No seed or temperature was set in the experiments, so each model uses its default sampling and the same prompt can give different answers. This is why each configuration is repeated several times.


== Prompt design and its iteration

One of the main experimental variables is the prompt design, several techniques are used to improve the prompt and make it more effective for the LLM-based agents. The prompt design is evaluated through a combination of three factors: available actions included or excluded, communication enabled or disabled, and chain-of-thought prompting enabled or disabled.

=== Prompt factors

To determine whether the prompt structure affects agent coordination and decision-making, the following three factors were evaluated:

- Available actions included or excluded :  This setting is useful for preventing obvious invalid moves, while the version without available actions requires the agent to derive legal moves from the position and map information it receives. It was also added to see if chain-of-thought has a real effect: without the list, a part of the reasoning can be used to find the legal moves, while with the list this work is already done.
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
```], caption: [Example of background prompt when all configurations are enable: communication, chain of thoughts and available actions included but not the lessons-memory],) <fig:background_prompt> 


When the lessons memory is enabled, the background prompt also contains a block of lessons, added just after the rules of the game. Without memory, this block is empty and the background prompt stays the same as in @fig:background_prompt. How these lessons are written and added to the prompt is explained later, in @sec:lessons-memory.


#pagebreak()
==== Background prompt design

The background prompt must be precise and unambiguous, since an LLM does not interpret implicit assumptions in the same way as a human. For example, a human may reasonably infer that two agents cannot occupy the same cell, whereas this rule must be explicitly stated for an LLM. Similarly, the prompt specifies that no other gems or map features are hidden and describes the map dimensions in an explicit format, such as `{height}x{width}`, with `(1,1)` defined as the top-left position and `({height},{width})` as the bottom-right position.

Using `(1,1)` rather than `(0,0)` as the origin improves the LLM's interpretation of the grid. When `(0,0)` was used, the model sometimes made coordinate errors and interpreted the map as larger than it is. Such errors can lead to invalid actions and unnecessary communication overhead. 

=== Belief state 

Following @Li2023tom (see @sec:belief-state-bg), each agent receives a belief state at every round (@fig:belief-state). It is a short text that describes the game from the point of view of the agent. It contains:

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


=== Prompt Construction 

The prompts are not written by hand for each map. They are built from fixed templates, with empty fields that are filled in depending on the state of the map and on the configuration.

The fields are filled in by the `Environment` class, which receives the LLE environment and its map as a parameter. At the beginning of an episode, it builds an initial belief state for each agent. Then, after each round, once the actions have been played in LLE, it builds a new belief state for each agent from the new state of the map. The positions given by LLE start at `(0,0)`, so they are converted to positions starting at `(1,1)` before being written in the prompt.

Some parts of the belief state depend on the configuration. The available actions are only added when this option is enabled. When communication is enabled, the agent's own message and the messages of its teammates from the last round are added. At the first round, no message has been sent yet, so these fields say it explicitly.

At each round, one request is sent to the LLM for each agent, with two messages (@fig:prompt-structure):
- the *system* message is the background prompt. It stays the same during the whole episode, and contains the lessons block when the lessons memory is enabled;
- the *user* message contains the past belief states kept in the history of the agent (see @sec:history-rounds), each one with its round number, then a short introduction and the current belief state.

#figure(block(stroke: 0.2pt, inset: 8pt)[
```text
system:  <background prompt> (+ lessons block)

user:    Run 3: <belief state of round 3>
         Run 4: <belief state of round 4>
         Below is your current belief about the game based on the
         observations and teammate interactions from the LAST round.
         <current belief state>
```], caption: [Structure of the request sent to the LLM for one agent at round 5, with two past rounds kept in the history.]) <fig:prompt-structure>

=== Prompt development through time <sec:prompt-evolution>

The final prompt (@fig:background_prompt) is the result of several iterations. Each time the agents made the same kind of mistake, the episodes were read to understand which part of the prompt was misunderstood, and the prompt was changed.

The first version was based on the prompt of Li et al. @Li2023tom: a long introduction ("Welcome to our interactive game…") in which the agent is a specialist of a search and rescue team, followed by the rules, the role, the map, the communication, the observations and the answer format. At that time, the goal was only to reach an exit tile, the map was always $5 times 5$ and the observation in the belief state was written by hand for one map.

@tab:prompt-iteration gives the main problems observed in the answers of the agents and the changes that were made to the prompt to fix them.

#figure(
  table(
    columns: (1fr, 1fr),
    align: (left, left),
    inset: 5pt,
    [*Problem observed*], [*Change in the prompt*],
    [The agent tries to go on the laser source to block the laser, which is not allowed.], [Blocking only happens on beam cells, not at the source, and the source cannot be stepped on.],
    [Two agents plan to go on the same cell.], [Two agents cannot occupy the same cell.],
    [The agent mixes up its own messages and the ones of its teammates.], ["Your messages" becomes "your message from last round".],
    [An agent on an exit tile is asked by its teammate to move, and moves.], [An agent who has reached an exit tile cannot move anymore.],
    [The agents try to coordinate a joint action within the same round.], [Messages have a one-round delay: a message sent at round $n$ is received at the start of round $n+1$, after the teammates have already chosen their action.],
    [The agents make coordinate errors and think the map is larger than it is.], [Positions start at `(1,1)` instead of `(0,0)`, and the size is given as `{height}x{width}` (rows $times$ columns).],
    [The agents invent diamonds, exits or lasers that do not exist.], [Only state what was observed or told, and say when unsure. No other diamonds or map features are hidden.],
  ),
  caption: [Main problems observed during the iterations of the prompt, and the changes made to fix them.],
) <tab:prompt-iteration>

The objective of the agents also changed. In the first versions, the goal was to reach an exit tile. It was then changed to maximise the team score, so that the agents also collect the gems. In the final version, all the elements of the score are given explicitly: +1 for each gem, +1 for each agent on an exit, +1 if all agents reach an exit and -1 for each dead agent.

Then, the structure of the prompt was changed. A new version was proposed with the help of an LLM (Perplexity) and then adapted: the long text was replaced by short sections with lists (game rules, role, actions, observations, communication), the size of the map and the observation became dynamic so that the same prompt can be used on any map, and instructions about what to write in the messages were added.

Finally, the prompt was made much shorter by removing the parts that were repeated or that did not change the behaviour of the agents. The background prompt went from about 586 tokens before the change of structure to about 378 tokens in the final version with communication enabled, so about 35% shorter. In the last version, the prompt also says that all the agents move at the same time, and its parts depend on the configuration: the messages, the available actions and the reasoning are only described when the corresponding option is enabled.


== Learning methods 

=== History rounds <sec:history-rounds>

Each call to the LLM is independent: at each round, the agent only receives the background prompt and its current belief state, so it cannot remember what happened in the previous rounds. To give the agents more information to analyse before acting, we added the history rounds. They allow the agents to keep track of the previous rounds, for example of the positions of their teammates and of the intentions announced in their messages.

Each agent keeps its own history of belief states. At the beginning of the episode, the history only contains the initial belief state. Then, after each round, once the actions of all agents have been played in LLE, a new belief state is built for each agent and added to its history. So the history is a list of the previous belief states of the agent, and not the full conversation with the LLM.

To build the prompt of the next round, the past belief states are put in chronological order, each one with its round number. They are followed by a short introduction and by the current belief state. The number of past rounds $k$ is the number of past belief states shown in addition to the current one: with $k = 0$, the agent only sees the current state. This way, the agent can look back at earlier positions, observations and messages, but the prompt does not grow without limit. Each past round makes the prompt longer, by about 200 tokens on the two-agent cooperative maps. As in Li et al. @Li2023tom, where the agents keep the history of the two previous rounds, only a limited number of past rounds is kept in the prompt. Here, this number $k$ is not fixed but varied in the experiments.

A past belief state has the same content as the current one: the position of the agent, the round, the team score, the observation and, when these options are enabled, the available actions and the messages of that round. It does not contain the reasoning of the agent (when chain-of-thought is enabled) nor the action it chose. The action can still be found from the change of position between two rounds, or from the message of the agent, since the agents usually say where they are going to move (see @sec:history-results).


=== Lessons memory <sec:lessons-memory>

// Here we explain the learn_from run part 


With the history rounds, the agents can see what happened in the previous rounds of the same episode. But each episode starts from zero: what the agents did in other runs is lost. The idea of the lessons memory is to keep what can be learned from previous runs and to give it to the agents in their next runs, without any training of the model.

To do so, we introduce the *Coach*, an LLM that reviews the runs and writes the lessons. After a run, the Coach receives a summary of it:

- the map: its size, the players and their colours, the lasers, the gems and the exits;
- the outcome: the score, the gems collected, the number of agents on an exit and the number of dead agents;
- a round-by-round story of the run: for each agent, its position, its action and the message it sent, and the laser beams that are active after the moves;
- and most importantly, the reason why the run ended, which can be one of the following:
  - all players reached an exit;
  - an agent $X$ stepped on a laser of another color in round $n$;
  - the round limit was reached.

The Coach also sees the current list of lessons. From this information, he is asked to analyse the run and to update the list with the following operations, inspired by ExpeL @zhao2024expel:

- `ADD`: add a new lesson;
- `EDIT`: change the text of an existing lesson;
- `AGREE/DISAGREE`: each lesson has a support number, which goes up by one with `AGREE` and down by one with `DISAGREE`. A new lesson starts with a support of 1, and a lesson is removed when its support reaches 0;
- `REMOVE`: remove a lesson from the list.

The Coach can combine several operations after one run, with a maximum of 4 operations, applied in the order he gives them. To avoid too many similar lessons, he is encouraged to improve an existing lesson rather than adding a new one, and to only use `AGREE/DISAGREE` if the run teaches nothing new. The list is limited to 15 lessons: when it is full, the Coach has to `REMOVE` or `EDIT` a lesson before he can add a new one.

The lessons are then added to the `BACKGROUND_PROMPT` of the agents, so every agent sees all the lessons at each round. They are sorted by support, so the lessons the Coach agreed with the most come first, but the agents do not see the support number. The support therefore creates a hierarchy between the lessons, without telling the agents how much to trust each one.

Different types of learning from other runs are possible, and several modes were tested to see which is the most efficient. 

==== Online 

#todo[add schema]

In the online training, the agents play with the lessons the Coach has already written. After each run, the Coach reviews it and updates the lessons, and the next run is played with the updated lessons. At the start, the list is empty, so the first run is played without any lesson.

That's why it is called online: the lessons change during the training, and the Coach learns from runs that were themselves influenced by his previous lessons. Runs that end with a parsing error or an invalid action are not reviewed, since they do not say anything about the game.


==== Offline 

In the offline training, the Coach learns from runs that already exist, and the lessons are then given to the agents in new runs. The existing runs come from the main experiments, so they were played without any lesson. Each run is replayed in LLE from its saved actions, which gives the Coach the same summary as in the online training, and he reviews it in the same way.

Unlike the online training, it is not dynamic: the Coach never sees runs where his lessons were already given. On the other hand, no new run has to be played, so it only costs one call to the Coach per run.

==== Failures/successes pairs 

This method is inspired by the comparison of a failed and a successful trajectory in ExpeL @zhao2024expel. Instead of one run, the Coach receives two runs played on the same map and with the same configuration: one run succeeded (all agents reached an exit) and the other one failed. He is asked to find what the successful team did differently, and to turn this difference into lessons. The operations and the update of the lessons are the same as before.

For each map and configuration, the failed and the successful runs are matched one to one, so each run is used in only one pair. A map with no successful run gives no pair. This is done in offline training, since we need runs that already exist.

To check whether comparing two runs really helps, the same runs are also given to the Coach one by one, as in the offline training. The two memories are then learned from exactly the same runs, and only the way they are shown to the Coach changes.

==== Rules-only 

The `rules-only` mode is a control, used to see if learning from the runs works. The Coach writes the lessons in a single call, without seeing any run: he only knows the rules of the game and gives lessons from the rules. He is asked for the same number of lessons as the learned memory it is compared with, so that only the content of the lessons changes, not their number.

If the agents do better with the learned lessons than with these ones, the gain comes from the experience of the Coach, and not only from having lessons in the prompt. The rules-only memory is written once and never changes: no run is ever reviewed with it. Like the learned memories during evaluation, it is only read by the agents.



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

A schema is given to Ollama with the request, so the coach is forced to answer with a JSON object that follows the structure in @fig:reflect-schema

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

This option of Ollama was only used when the coach was implemented, after the experiments with the agents had already started. The agents keep the text format and the parser, so that all the episodes are played with the same answer format and can be compared. Forcing a JSON structure could also change the answers of the agents, and with them the behaviour that is measured.



=== Invalid action handling

A parsed action can nevertheless be invalid in the LLE environment, for example because it would move an agent into a wall or another occupied cell. Invalid actions raised by LLE are also recorded and stop the episode. At the end of a run, the implementation records the number of rounds, collected gems, agents at exits, dead agents, total score and success status. It also records whether the run reached the round limit or ended because of a parsing or action failure.



==  End of an episode 

One episode is a complete run of the agents on a map, from the initial state until the episode ends. At each round, every agent chooses an action, and the actions are played together in LLE. The episode ends in one of the following cases:

- When all agents reached an exit tile: the episode is a success if no agent is dead.
- When an agent dies: LLE ends the episode as soon as an agent steps on a laser beam of another colour.
- When the round limit is reached: the agents did not finish the task in time.
- When there is a parsing error: the answer of an agent does not follow the expected format.
- When an invalid action has been chosen: LLE refuses the action, for example a move into a wall.
- When there is an error independent of us and happens in the API calls, for example when the server does not answer.

The first three cases are part of the game, they are decided by LLE or by the round limit. The parsing error and the invalid action come from the answer of the LLM. In these two cases, the episode is stopped directly and no other LLM call is made: the agent is not asked to answer again. The reason why the episode ended is recorded with its results.

An error in the API calls is different, since it does not depend on the agents. The episode is marked as failed and is not used in the analysis.


#todo[check if round limit is well explained]

// =====================================================================

#pagebreak()
= Experimental setup 

== The maps

Working with LLMs takes a lot of time, since each agent needs one call per round, and the budget for the API calls is limited. For these reasons, most of the experiments were done on small maps with only 2 agents.

All the maps with 2 agents were generated with the LLE generator. The agents start next to each other, and the exits are grouped on the opposite side of the map, so the agents have to cross the map to finish. The generator also makes sure that each map can be solved in a limited number of steps.

The maps are grouped into *map families* of 10 maps each. The maps of a family have the same number of agents, lasers and gems, and the name of the family gives these numbers: for example, 2A1L1G means 2 agents, 1 laser and 1 gem. There are three types of families, depending on the cooperation that is asked to the generator:

- *Independent maps:* each agent can reach an exit alone, without the help of its teammate.
- *Cooperative maps:* at least one agent has to block a laser to let its teammate cross.
- *Interdependent maps:* both agents need each other. One agent helps its teammate, and later needs help in return.

The only map with more than 2 agents is Level 6 of LLE (@fig:level-6), with 4 agents, 3 lasers and 4 gems. It was not generated: it is the map used by Molinghen et al. @Molinghen2024LLE, so the results can be compared with theirs.

Each episode has a round limit, so that a team that is blocked does not play forever. It depends on the maps, because some of them need more steps than others:

- *Independent maps:* 15 rounds;
- *Cooperative maps:* 30 rounds for the main experiments with `gpt-oss:120b-cloud`, 20 or 30 rounds with `gpt-oss:20b-cloud`, and 20 rounds with `deepseek-v4.1-flash` and for the history rounds and the lessons memory;
- *Interdependent maps:* 20 rounds;
- *Level 6:* 78 rounds, as in Molinghen et al. @Molinghen2024LLE.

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

In the other experiments, it is fixed: 4 past rounds when the prompt configurations and the models are compared, and for the lessons memory, 5 on the cooperative maps and 2 on the interdependent ones.

#todo[explain why it changes so much, explain that through time some realization were done but depending on the type of test on when it is done and because ones I just didn't see that the history was 5 (but already knew that 2 were enough)]

=== LLM-based agents 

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
- *Repetition:* each memory was only trained once.


== Data collection

All the results are collected at the end of an episode and saved in the output directory of the experiment. Three types of results are recorded: the outcome of the episode, given by the environment, the usage of the API calls made by the LLM-based agents, and the traces of the episode, which keep what happened at each round.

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
    [Exit rate], [88% [84, 92]], [41% [24, 58]],
    [Success], [85% [79, 90]], [20% [1, 39]],
    [Team score (max. 4)], [3.40 [3.23, 3.58]], [1.81 [1.25, 2.43]],
    [Agents dead per episode], [0], [0.03 [0, 0.06]],
    [Round limit reached], [3% [0, 7]], [69% [49, 86]],
  ),
  caption: [Outcomes on the 2A2L1G independent (320 episodes, round limit 15) and interdependent maps (160 episodes, round limit 20), `gpt-oss:120b-cloud`, ten maps per family. The 95% confidence intervals come from a bootstrap over the maps.],
) <tab:indep-inter>

On the independent maps, the task is easy for the agents: both of them reach an exit in 85% of the episodes and no agent dies (@tab:indep-inter). On the interdependent maps, the success rate drops to 20%. The agents still collect the gem as often (79% on the independent maps and 83% on the interdependent ones), so the difficulty is to get both agents to the exits. They rarely die, but they get stuck: 69% of the episodes end at the round limit, and only one agent exits in 41% of all the episodes. The confidence interval is wide because the result depends a lot on the map: 31 of the 32 successes come from three of the ten maps, and six maps are never solved. The exit rate on each map is given in @fig:maps-models.

However, the two families do not only differ by the need to cooperate. Eight of the ten interdependent maps are larger ($6 times 7$ instead of $5 times 5$), and the shortest path to the exits is longer, with 8.9 steps on average against 5.1. The 2A1L maps give a closer comparison, since they are all $5 times 5$ (@tab:indep-coop). The cooperative maps have only one laser, against two for the independent ones, and their shortest path is a bit longer (7.8 steps against 5.4). Even with twice as many rounds, the success rate goes from 84% to 22%, and most of the episodes end with one agent on an exit and the other one still in the map.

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
    [2A2L1G interdependent], [18%], [23%], [+0.05 [0.00, 0.10]],
  ),
  caption: [Success rate without and with communication, `gpt-oss:120b-cloud`. There are ten maps per family, except for 2A1L1G cooperative, where only the seven maps played in every configuration are kept. The rates are averaged over the maps, and the 95% confidence intervals of the difference come from a bootstrap over the maps.],
) <tab:communication>

On the independent maps, communication makes no clear difference. This is expected, since each agent can reach an exit without the help of its teammate. On the cooperative maps, the agents almost never succeed without messages, and the success rate rises to 40% on the 2A1L maps and 25% on the 2A1L1G maps. Communication therefore seems to help the agents to coordinate, and not just to play better in general.

The interdependent maps are less clear. The success rate only goes from 18% to 23%, but the exit rate increases more, from 33% to 49% (+0.16, [0.06, 0.28]). The messages help more agents to reach an exit, but often not the whole team.

The effect of communication with the two other models is presented in @sec:model-comparison.

#pagebreak()
=== Prompt configuration

This section only uses the results of `gpt-oss:120b-cloud`. @fig:success-config-120b shows its success rate for the eight prompt configurations, on the maps where the agents need each other.

#figure(
  image("images/success/success_by_configuration_gpt-oss-120b.png", width: 100%),
  caption: [Success rate of `gpt-oss:120b-cloud` by prompt configuration. A: available actions, C: chain-of-thought, M: communication (1 = enabled, 0 = disabled). The rates are averaged over the ten maps of each family, except for 2A1L1G cooperative, where only the seven maps played in every configuration are kept. The independent maps are shown in @fig:2A1L_independent and @fig:2A2L1G_independent.],
) <fig:success-config-120b>

On the three families, the highest success rate is obtained with the available actions and communication, but without chain-of-thought (A1 | C0 | M1).

The success rate alone does not show how each option changes the episodes. @tab:prompt-options compares the runs with and without each option.

#figure(
  table(
    columns: (1.3fr, 1.5fr, 1.5fr, 1.5fr),
    align: (left, center, center, center),
    inset: 4pt,
    [*Option*], [*Invalid action*], [*Round limit reached*], [*Success*],
    [Available actions], [14% → 2% \ [−0.15, −0.09]], [40% → 48% \ [+0.05, +0.12]], [43% → 47% \ [+0.02, +0.08]],
    [Chain-of-thought], [10% → 6% \ [−0.07, −0.01]], [42% → 47% \ [+0.02, +0.08]], [46% → 44% \ [−0.04, +0.02]],
    [Communication], [7% → 10% \ [−0.01, +0.06]], [53% → 35% \ [−0.22, −0.13]], [39% → 51% \ [+0.09, +0.17]],
  ),
  caption: [Share of the episodes without → with each prompt option, `gpt-oss:120b-cloud`, averaged over the five two-agent map families. The two other options are pooled. The brackets give the 95% confidence interval of the difference, from a bootstrap over the maps.],
) <tab:prompt-options>

*Available actions.* This option does what it was made for: the invalid actions, which end the episode, almost disappear. They decrease on all the map families. On the 2A2L1G independent maps, this is enough to raise the success rate from 78% to 92%. On the interdependent maps, the success rate does not improve, and the episodes reach the round limit more often instead (from 63% to 75%). The agents make fewer basic mistakes, but they still do not manage to coordinate.

*Communication.* The teams finish earlier when they can send messages. On the 2A1L cooperative maps, the episodes last 20 rounds on average instead of 27, and the round limit is reached in 49% of them instead of 89%. However, the messages do not make the agents safer: the share of episodes with a dead agent stays low, but goes from 1% to 4% on average.

*Chain-of-thought.* On average, this option does not improve the success rate (@tab:prompt-options). The available actions were also added to see if chain-of-thought has a real effect on the decisions, or if it only helps the agents to find their legal moves. @tab:cot-actions therefore separates the runs without and with the list of available actions.

#figure(
  table(
    columns: (1.3fr, 1.5fr, 1.5fr),
    align: (left, center, center),
    inset: 4pt,
    [*Measure*], [*Actions not given*], [*Actions given*],
    [Invalid action], [16% → 12% \ [−0.10, +0.01]], [4% → 1% \ [−0.06, 0.00]],
    [Success], [41% → 45% \ [−0.01, +0.09]], [50% → 44% \ [−0.11, −0.01]],
  ),
  caption: [Share of the episodes without → with chain-of-thought, depending on whether the available actions are given, `gpt-oss:120b-cloud`, averaged over the five two-agent map families, with communication pooled. The brackets give the 95% confidence interval of the difference, from a bootstrap over the maps.],
) <tab:cot-actions>

Without the list, chain-of-thought seems to help a little: there are fewer invalid actions and the success rate is slightly higher, although both confidence intervals include zero. When the list is given, the success rate goes down instead, and the effect of chain-of-thought is clearly lower than without the list (a difference of −0.10, 95% CI [−0.18, −0.02]). However, this mostly comes from the interdependent maps, where the success rate goes from 30% to 8% with the list and where there are few episodes.

The effect on the invalid actions also depends on communication. When the list is not given, chain-of-thought lowers the share of episodes that end with an invalid action from 16% to 5% without communication, but not with communication (from 17% to 20%). Writing a message may already push the agents to explain their plan, but this was not tested.

Chain-of-thought therefore seems to help mainly to find the legal moves, which the list of available actions does better. There is no sign that it helps the agents to coordinate.

#todo[check CoT 1 Act 0 and CoT 1 Act 1]

To answer the second research question for `gpt-oss:120b-cloud`, communication is the option that helps the most, but mainly on the maps where the agents need each other. The available actions remove most of the basic mistakes, but they are not enough to make the agents coordinate. Chain-of-thought adds little once the available actions are given. The effect of the past rounds is analysed in @sec:history-results.



=== Comparison of the models <sec:model-comparison>

The three models were all tested on the 2A1L1G cooperative and the 2A2L1G interdependent maps. @fig:success-config shows their success rate for the eight prompt configurations.

`deepseek-v4.1-flash` has the highest success rate in every configuration. On the 2A1L1G cooperative maps, it even had fewer rounds than `gpt-oss:120b-cloud` (a limit of 20 against 30, and 20 or 30 depending on the map for `gpt-oss:20b-cloud`). With the available actions and communication, but without chain-of-thought (A1 | C0 | M1), it succeeds in all its episodes on both families. The success rates of `gpt-oss:20b-cloud` are too low to say which configuration is the best.

#figure(
  image("images/success/success_by_configuration.png", width: 95%),
  caption: [Success rate by prompt configuration and model. A: available actions, C: chain-of-thought, M: communication (1 = enabled, 0 = disabled). The rates are averaged over the ten maps of each family, except for `gpt-oss:120b` on 2A1L1G cooperative, where only the seven maps played in every configuration are kept.],
) <fig:success-config>


*Results by map.* The interdependent maps are not equally difficult (@fig:maps-models). `gpt-oss:120b-cloud` has its best exit rates on worlds 2, 5 and 7, where almost all its successes come from. On worlds 8 and 9, its exit rate is 50%, but this is because one agent exits and the other one almost never does. `gpt-oss:20b-cloud` never gets an agent to an exit on five of the ten maps. `deepseek-v4.1-flash` has the highest exit rate on all the maps except world 2, and it succeeds at least once on each of them. The six maps that `gpt-oss:120b-cloud` never solves are therefore possible for LLM-based agents.

#figure(
  image("images/heatmaps/models_2A2L1G_interdependent.png", width: 95%),
  caption: [Exit rate on each 2A2L1G interdependent map, with the eight prompt configurations pooled (16 episodes per cell).],
) <fig:maps-models>

*Communication.* With `deepseek-v4.1-flash`, communication raises the success rate from 28% to 85% on the 2A1L1G cooperative maps and from 41% to 86% on the interdependent ones. There are also fewer episodes with a dead agent, from 18% to 0% and from 33% to 8%. With `gpt-oss:20b-cloud`, the average success rate stays at 6% or less on both families, with or without messages. Being able to communicate is thus not enough, the model also has to make use of the messages.

*Available actions.* The invalid actions decrease for the three models. `deepseek-v4.1-flash` benefits the most from this option, especially when it is combined with communication: on the 2A1L1G cooperative maps, its success rate then goes from 70% to 100%.

*Chain-of-thought.* The results of `deepseek-v4.1-flash` are close to those of `gpt-oss:120b-cloud`. Without the list of available actions, chain-of-thought lowers its share of episodes with an invalid action from 30% to 10%, and its success rate goes from 45% to 55%, but the confidence interval includes zero ([−0.01, 0.21]). With the list, there is no gain anymore (from 73% to 68%, [−0.11, 0.03]).

#todo[So we can see as it was expected, more the model is powerful, easier it is to get really good results, so the idea is to see if how we can get even better results with middle power models]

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

But the LLM team is less reliable: the results go from −1 to 9, and an agent dies in 7 of the 20 episodes. In 6 of these 7 episodes, an agent dies because its teammate stops blocking the laser in the same round. The two approaches therefore seem to have opposite difficulties. The MARL agents learn to block the lasers with the right timing, but they do not wait for the whole team. The LLM-based agents are able to bring the whole team to the exits, but they make mistakes in the timing.

This comparison has limits. The LLM-based agents receive the rules of the game and can send messages, while the MARL agents have to discover everything from the reward. The 20 seeds are also 20 different trained teams, while the 20 episodes are all played by the same model. And it is only one map.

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
    [2A2L1G interdependent], [20%], [69%], [3%], [8%],
    [Level 6], [7%], [51%], [21%], [21%],
  ),
  caption: [How the episodes of `gpt-oss:120b-cloud` end, with all the maps and the eight prompt configurations pooled. Each episode is counted once.],
) <tab:endings>

*Stalling.* When the agents need each other, most of the failures are due to the round limit. On the 2A1L and 2A1L1G cooperative maps, the 578 episodes that reach it all end in the same way: one agent is on an exit and the other one is still in the map. An agent that has reached an exit cannot move anymore, so it can no longer go and block a laser for its teammate. On the interdependent maps, there is also one agent on an exit in 61 of these 110 episodes, and none in the 49 others.

*Dying.* Deaths are rare on the small maps, but more frequent on Level 6. The death episodes were replayed to find the cause (@tab:death-causes). With `gpt-oss:120b-cloud`, almost all of them have the same one: the teammate was blocking the laser and left in the same round as the other agent was crossing. The agents understood that they had to cooperate, but they did not synchronise their moves. With `gpt-oss:20b-cloud`, the agents more often walk into a laser that is already active, which is a more basic mistake.

#figure(
  table(
    columns: (1.3fr, 1.9fr, 1.3fr),
    align: (left, center, center),
    inset: 4pt,
    [*Model*], [*Teammate stopped blocking \ in the same round*], [*Laser already active*],
    [`gpt-oss:20b`], [10], [26],
    [`gpt-oss:120b`], [52], [5],
    [`deepseek-v4.1-flash`], [37], [15],
  ),
  caption: [Number of deaths by cause in the main experiments. One death per model is not included, because its episode also ended with an invalid action and could not be replayed. The models did not play the same number of episodes, so only the share of each cause can be compared.],
) <tab:death-causes>

*Invalid actions and answers.* On the independent maps, the few failures come from the round limit and from invalid actions. The answers that cannot be read are almost only a problem of `gpt-oss:20b-cloud`, where they end 8% of the episodes on the cooperative and interdependent maps.

To answer the first research question, LLM-based agents can complete LLE maps without any training, and even Level 6 in some episodes. But their success strongly depends on the need to cooperate: for `gpt-oss:120b-cloud`, it goes from about 85% on the independent maps to between 15% and 22% on the small maps where cooperation is required. The successes on these maps show that the agents are able to cooperate. When they fail, it is mostly by stalling until the round limit, and not by dying or because of an invalid answer. The result also depends on the model, since `deepseek-v4.1-flash` succeeds much more often on the same maps.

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
    [None], [28%], [-], [0.54], [47%], [64%],
    [Rules-only], [30%], [+0.02 [−0.15, 0.22]], [0.60], [40%], [68%],
    [Online, 5 coop. maps], [48%], [+0.19 [−0.14, 0.52]], [0.61], [32%], [33%],
    [Online, 10 coop. maps], [40%], [+0.12 [−0.10, 0.33]], [0.55], [36%], [40%],
  ),
  caption: [Results on the ten 2A2L1G interdependent maps with lessons learned on the 2A1L1G cooperative maps, with 40 episodes per row (39 without lessons). The 95% confidence intervals come from a bootstrap over the maps.],
) <tab:lessons-inter>

The success rate is higher with the learned lessons, but the confidence intervals are wide and include zero. Training on more cooperative maps did not give better results.

*Results by map.* The effect changes a lot from one map to another (@fig:lessons-maps-inter). With the lessons of the five cooperative maps, the exit rate increases on six of the ten maps. But on worlds 2 and 7, where all the agents exit without lessons, it goes down with both memories. The lessons seem to help on the maps where the agents are stuck, and to disturb them where they already knew what to do. There are only 4 episodes per cell, so this has to be taken with caution.

#figure(
  image("images/heatmaps/lessons_2A2L1G_interdependent.png", width: 95%),
  caption: [Exit rate on each 2A2L1G interdependent map, for each type of lessons (4 episodes per cell, 3 for world 0 without lessons).],
) <fig:lessons-maps-inter>

*How the episodes ended.* As on the cooperative maps, the agents wait less and reach the round limit less often. But here, a part of these episodes ends with a dead agent instead of a success (@fig:lessons-outcomes-inter): 6 and 7 episodes with the two learned memories, against 2 without lessons and none with the rules-only lessons.

#figure(
  image("images/memory/outcomes_2A2L1G_interdependent.png", width: 95%),
  caption: [How the episodes ended on the ten 2A2L1G interdependent maps, for each type of lessons (40 episodes per row, 39 without lessons).],
) <fig:lessons-outcomes-inter>

In 10 of these 13 episodes, the agent dies because its teammate stops blocking the laser in the same round. All the agents move at the same time, so the beam comes back when the other one is crossing. For example, on world 7, Omega wrote "I am at (4,4) and still blocking the blue laser. You can now move east to (3,4) safely", but moved away in the same round. The lessons do ask to stay until the teammate has crossed, but the agents do not always follow them. The agents therefore try to cooperate more, but they do not always synchronise well.

*Training on the same family.* A memory was also trained online directly on five of the interdependent maps (worlds 0 to 4). It can only be compared with the other lessons on the five maps that were not used for this training (worlds 5 to 9). @fig:lessons-outcomes-inter-test shows how the episodes ended on these five maps.

#figure(
  image("images/memory/outcomes_2A2L1G_interdependent_worlds5-9.png", width: 95%),
  caption: [How the episodes ended on worlds 5 to 9 of the 2A2L1G interdependent maps, for each type of lessons (20 episodes per row, 19 with the lessons of the interdependent maps).],
) <fig:lessons-outcomes-inter-test>

The success rate is 42% with the lessons from the interdependent maps, against 30% without lessons and 50% with both memories from the cooperative maps. With the interdependent lessons no agent dies, but the episodes reach the round limit more often than with the cooperative ones (58% against 40% and 35%). The agents seem to be more careful, but they also stay blocked more often. With only five maps, these differences are not clear, so there is no sign that training on the same family is better here.

*Quality of the lessons or difficulty of the maps.* The lessons help less on the interdependent maps than on the cooperative ones. This can come from the lessons, which do not fit these maps, or from the maps, which are too difficult for the agents. @tab:lessons-families compares the lessons from the same family with the ones from the other family. The two memories were trained in the same way: online, with 20 runs on five maps.

#figure(
  table(
    columns: (1.4fr, 0.8fr, 1.5fr, 1.5fr),
    align: (left, center, center, center),
    inset: 4pt,
    [*Test maps*], [*No \ lessons*], [*Lessons from the \ same family*], [*Lessons from the \ other family*],
    [2A1L1G cooperative], [28%], [80% \ +0.53 [0.43, 0.63]], [75% \ +0.48 [0.35, 0.63]],
    [2A2L1G interdependent], [30%], [42% \ +0.13 [−0.12, 0.45]], [50% \ +0.20 [−0.20, 0.65]],
  ),
  caption: [Success rate on worlds 5 to 9 of each family, with lessons learned online on worlds 0 to 4 of the same family or of the other one. Below each rate, the difference with no lessons and its 95% confidence interval, from a bootstrap over the maps.],
) <tab:lessons-families>

Without lessons, the two families have almost the same success rate. But the lessons from their own family add 53 points on the cooperative maps, and only 13 on the interdependent ones. If the only problem was that the cooperative lessons do not fit the interdependent maps, the lessons from the interdependent maps should work better, and they do not. On worlds 6 and 9, no team succeeds with them, as without lessons. The interdependent lessons are not bad lessons either. On the cooperative maps, they raise the success rate from 28% to 75%, almost as much as the lessons learned on these maps (a difference of −0.05 [−0.25, 0.18]). The teams only need a bit more time, with 13.3 rounds on average instead of 10.7, against 17.4 without lessons.

The lessons can therefore help on another family of maps than the one of the training. The same lessons help a lot on the cooperative maps and much less on the interdependent ones, which suggests that the limit comes more from the difficulty of the interdependent maps than from the quality of the lessons.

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

The agents can improve with lessons learned from previous episodes, without any training of the model. On new maps of the same family, the improvement is large, and general rules written without experience do not give it. The lessons mostly teach the agents to block the lasers for each other and to stop waiting. The lessons can also help on another family of maps: the ones learned on the interdependent maps work almost as well on the cooperative maps as their own lessons. In the other direction, the improvement could not be confirmed, and the agents die a bit more often. Training directly on the interdependent maps did not give better results, which suggests that the limit is more the difficulty of these maps than the quality of the lessons. However, they do not help on a map with four agents (@sec:lessons-level6). These results only concern one model and one prompt configuration, and the cooperative results rely on five test maps.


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


== API usage

@tab:api-usage gives the usage of the API for the three models on the 2A2L1G interdependent maps, where they all played the same maps with the same round limit.

#figure(
  table(
    columns: (auto, 0.7fr, 1fr, 1.1fr, 1fr, 1fr),
    align: (left, center, center, center, center, center),
    inset: 4pt,
    [*Model*], [*Calls*], [*Time per \ call*], [*Time per \ episode*], [*Input \ tokens*], [*Output \ tokens*],
    [`gpt-oss:20b`], [32], [12.3 s], [6.6 min], [49~000], [58~000],
    [`gpt-oss:120b`], [30], [4.5 s], [2.3 min], [46~000], [47~000],
    [`deepseek-v4.1-flash`], [23], [7.2 s], [2.4 min], [41~000], [35~000],
  ),
  caption: [Mean API usage on the ten 2A2L1G interdependent maps (round limit 20), with the eight prompt configurations pooled. The calls and the tokens are given per episode.],
) <tab:api-usage>

=== Duration

The smallest model is also the slowest: a call to `gpt-oss:20b-cloud` takes almost three times longer than a call to `gpt-oss:120b-cloud`. The order is the same on the 2A1L1G cooperative maps. The models run on the servers of Ollama, so these times also depend on the load of the servers and not only on the size of the model. `deepseek-v4.1-flash` is slower than `gpt-oss:120b-cloud` for each call, but it finishes its episodes in fewer rounds, so an episode takes about the same time.


=== Cost

The cost is measured in tokens. Most of the output tokens are not in the answer itself. Without chain-of-thought and communication, the answer only contains the chosen action, but the models still generate between 1~650 and 2~000 tokens per call on these maps. They reason before they answer, even when the prompt does not ask for it. This may also explain why chain-of-thought adds little.

Communication makes each prompt longer, since the messages are added to the belief state and to its history. For `gpt-oss:120b-cloud` on the interdependent maps, a prompt goes from about 1~230 to 1~720 tokens. However, the episodes are shorter with communication, so the total number of tokens per episode does not clearly change (from 95~000 to 91~000), and an episode takes less time (2.0 minutes instead of 2.7). On the independent maps, where communication does not help, it only adds tokens.

In total, the main experiments, without the ones on the history rounds and the lesson memory, needed about 74~000 calls, 122 hours of generation and 225 million tokens.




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