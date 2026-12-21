#figure(
  image("images/LLE_VDN_baseline.svg", width: 40%),
  caption: [Training score and exit rate over time for IQL, VDN and QMIX on Level 6 (@fig:level-6). @Molinghen2024LLE],
) <fig:lle-vdn-baseline>

=== Using Neural Networks

To address cooperative multi-agent environment challenges like the Laser Learning Environment (LLE), researchers have explored various reinforcement learning (RL) algorithms. Similar cooperative problems have been studied in environments such as Hanabi @bard2019Hanabi and Overcooked @sarah2020Overcook.

In these contexts, Q-learning-based methods have been used extensively to train agents. In this setup, agents learn action policies by maximizing expected rewards over time.

However, when multiple agents are involved, things get more complicated. Each agent influences the environment, so what one agent learns changes the experience of the others. This problem is known as *non-stationarity*, and it makes learning stable strategies much harder.

==== Value Decomposition Networks (VDN)

One way to deal with the non-stationarity problem in cooperative multi-agent environments is the Value Decomposition Network (VDN) @sunehag2017VDN. VDN introduces a simple yet effective idea: rather than learning a single joint Q-function for the entire team, the total team value is approximated as the sum of the individual Q-values of each agent.

Formally:

$
Q_"total"(s, a_1, dots, a_n) approx sum_(i=1)^n Q_i(s_i, a_i)
$


According to the results in @fig:lle-vdn-baseline from the original LLE paper @Molinghen2024LLE, VDN was the most successful among the tested baseline algorithms. While more advanced methods like QMIX @rashid2020QMIX were also evaluated, VDN performed better in terms of both score and exit rate, especially on Level 6, which has the highest level of interdependence among all the levels.

For this reason, VDN serves as a solid baseline to see if LLM-based agents can come close to or match the kind of performance learning-based methods achieve.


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

== Results on the two-agent maps

The results show that performance depends on the map and on the prompt configuration. The analysis separates the three models and the different map settings. For the standard comparisons, only runs with five history rounds are included; the additional history-round experiments are discussed separately below. Not every API attempt produced a completed run, so the number of observations differs between models and configurations.

For `gpt-oss:120b-cloud`, the two-agent map with one laser and no gem shows more runs reaching the maximum score when communication was enabled. Across the four communication-enabled configurations, maximum-score attainment ranged from 35% to 50%. Without communication, it ranged from 2.5% to 5%. A similar difference is visible on the two-agent map with one laser and one gem: maximum-score attainment was between 14.3% and 17.1% with communication, compared with 1.4% to 1.8% without it. The chain-of-thought and available-action settings did not remove this difference. This pattern suggests that messages were useful in these settings, although the results do not show that communication improves every outcome in every map.

#figure(
  image("../tests/results/analysis/comparisons/comparison_1_no_gem_vs_one_gem/max_score_attainment_comparison.png", width: 90%),
  caption: [Maximum-score attainment for gpt-oss:120b-cloud on the two-agent cooperative maps, by prompt configuration.],
) <fig:max-score-comparison>

The one-gem cooperative map also shows a difference between the models. In the standard runs, `deepseek-v4.1-flash:1214-cloud` completed 160 of 160 attempts and succeeded in 56.3% of completed runs. Its mean score was 2.39 and its mean exit rate was 67.2%. `gpt-oss:120b-cloud` completed 521 of 610 attempts, with a success rate of 15.0%, a mean score of 1.65 and a mean exit rate of 50.9%. `gpt-oss:20b-cloud` completed 413 of 416 attempts; its success rate was 3.1%, its mean score was 1.39 and its mean exit rate was 45.5%. These values are descriptive results for the tested runs, rather than evidence that the same ranking will hold for other maps or prompt settings.

== Independent and interdependent maps

A comparison is available between two maps with two agents, two lasers and one gem, where the agents' tasks are independent in one map and interdependent in the other. For `gpt-oss:120b-cloud`, the independent map produced higher scores and exit rates across the tested prompt configurations. Its mean score ranged from 2.60 to 3.63 out of 4, and its mean exit rate ranged from 68.8% to 97.5%. On the interdependent map, mean scores ranged from 1.10 to 2.00 and exit rates from 27.5% to 62.5%.

Gem collection was similar in the two settings: the mean number collected ranged from 0.65 to 0.88 on the independent map and from 0.75 to 0.90 on the interdependent map. However, the interdependent runs were more likely to reach the round limit. Depending on the prompt configuration, this happened in 0% to 7.5% of the independent runs and 40% to 95% of the interdependent runs. Deaths remained uncommon in both settings. This suggests that completing the coordinated route, rather than collecting the gem alone, was the more difficult part of the interdependent task. There were 40 runs per configuration on the independent map and 20 per configuration on the interdependent map.

#figure(
  image("../tests/results/analysis/comparisons/comparison_2_independent_vs_interdependent/score_comparison.png", width: 90%),
  caption: [Score distributions for gpt-oss:120b-cloud on the independent and interdependent maps.],
) <fig:independent-interdependent-scores>

#figure(
  image("../tests/results/analysis/comparisons/comparison_2_independent_vs_interdependent/hit_round_limit_comparison.png", width: 90%),
  caption: [Share of completed gpt-oss:120b-cloud runs reaching the round limit on the independent and interdependent maps.],
) <fig:independent-interdependent-limits>

== Four-agent interdependent map

The four-agent, three-laser and four-gem map was more difficult. In the standard results, `deepseek-v4.1-flash:1214-cloud` completed 15 of 16 attempts and succeeded in 5 of those runs. Its mean score was 2.87 out of a maximum of 9, with a mean exit rate of 38.3%. `gpt-oss:120b-cloud` completed all 69 attempts, but only 4 runs were successful. Its mean score was 2.03 and its mean exit rate was 14.5%. For this model, 50.7% of completed runs reached the round limit, while 20.3% contained an invalid action. The number of runs was not balanced between the models, so the results on this map should be interpreted with caution.

#figure(
  image("../tests/results/4A3L4G_interdependent/analysis/score_by_configuration.png", width: 90%),
  caption: [Score by prompt configuration on the four-agent interdependent map.],
) <fig:four-agent-scores>

== Prompt settings and history length

The effect of the prompt settings was not the same for every map. Communication was associated with higher maximum-score attainment on the two-agent cooperative maps, while the independent/interdependent comparison shows that the best configuration depended on the task. For example, on the two-agent interdependent map, the highest mean exit rate for `gpt-oss:120b-cloud` was 62.5%, with available actions and communication enabled but chain-of-thought disabled. Adding chain-of-thought did not consistently improve the outcomes across the configurations.

The history-round experiments also show no consistent increase in performance as more previous beliefs were included. On the two-agent cooperative map, each tested history length from zero to four had ten runs for each of two prompt configurations. Across these runs, mean scores varied between 1.8 and 2.5 and mean exit rates between 55% and 70%, without a monotonic trend. The four-agent history experiment had only four runs per configuration and history length, and its results varied considerably. It is therefore not possible to draw a strong conclusion about the effect of history length from these experiments.

#figure(
  image("../tests/results/2A1L1G_cooperative/analysis/history_rounds_comparison.png", width: 100%),
  caption: [Outcomes by history length for two configurations on the two-agent cooperative map.],
) <fig:history-rounds-results>

The number of completed runs also varied by model. On the one-gem cooperative map, all 160 `deepseek-v4.1-flash:1214-cloud` attempts completed, compared with 521 of 610 attempts for `gpt-oss:120b-cloud` and 413 of 416 for `gpt-oss:20b-cloud`. Among completed runs, parse failures were recorded for 0, 1 and 34 runs respectively. These failures are distinct from attempts that did not complete. They also show that a model's results depend not only on its decisions in the environment, but on whether its responses can be used by the runner.

#figure(
  table(
    columns: (1fr, 1.5fr, 0.5fr, 0.8fr, 1fr, 0.8fr, 0.8fr),
    align: (center, left, center, center, center, center, center),
    inset: 4pt,
    [*History rounds*], [*Configuration*], [*Runs*], [*Mean score*],
    [*Mean exit rate*], [*Mean deaths*], [*Mean gems*],
    [1], [A1 | C0 | M1], [10], [2.2], [65%], [0.0], [0.9],
    [1], [A1 | C1 | M1], [10], [2.1], [60%], [0.0], [1.0],
    [2], [A1 | C0 | M1], [10], [2.3], [65%], [0.0], [1.0],
    [2], [A1 | C1 | M1], [10], [1.9], [55%], [0.0], [1.0],
    [3], [A1 | C0 | M1], [10], [2.1], [60%], [0.0], [1.0],
    [3], [A1 | C1 | M1], [10], [1.8], [55%], [0.1], [0.9],
    [4], [A1 | C0 | M1], [10], [2.3], [65%], [0.0], [1.0],
    [4], [A1 | C1 | M1], [10], [2.5], [70%], [0.0], [1.0],
    [5], [A1 | C0 | M1], [10], [2.2], [65%], [0.0], [0.9],
    [5], [A1 | C1 | M1], [10], [1.9], [55%], [0.1], [1.0],
  ),
  caption: [Mean outcomes by history length and prompt configuration on the two-agent cooperative map.],
) <fig:history-rounds-results>

