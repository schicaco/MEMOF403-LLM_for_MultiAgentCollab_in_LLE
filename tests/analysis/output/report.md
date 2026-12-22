# LLE experiment analysis

Generated 2026-12-22 19:11 by `tests/analysis/analyse_results.py`.

Configurations: **Act** = available actions shown, **CoT** = chain of thought, **Com** = communication, **Base** = none of them. Models are never pooled. Error bars and intervals are 95% CIs (t-interval for means, Wilson for rates).

## Data coverage and cleaning

| family | model | history_verification | rows | failed_server_error | completed | worlds | round_limits | history_rounds | repetitions_max | parse_bug_corrected | completed_without_chat_log | invalid_action_and_round_limit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L_independent | gpt-oss 120b | False | 320 | 0 | 320 | 10 | 15 | 5 | 4 | 0 | 0 | 0 |
| 2A2L1G_independent | gpt-oss 120b | False | 320 | 0 | 320 | 10 | 15 | 5 | 4 | 0 | 0 | 0 |
| 2A1L_cooperative | gpt-oss 120b | False | 320 | 1 | 319 | 10 | 30 | 5 | 4 | 0 | 0 | 0 |
| 2A1L1G_cooperative | gpt-oss 20b | False | 416 | 3 | 413 | 10 | 20, 30 | 5 | 8 | 34 | 0 | 0 |
| 2A1L1G_cooperative | gpt-oss 120b | True | 120 | 0 | 120 | 10 | 20 | 0, 1, 2, 3, 4, 5 | 1 | 0 | 0 | 0 |
| 2A1L1G_cooperative | gpt-oss 120b | False | 590 | 89 | 501 | 10 | 30 | 5 | 8 | 1 | 0 | 0 |
| 2A1L1G_cooperative | deepseek-v4.1-flash | False | 160 | 0 | 160 | 10 | 20 | 5 | 2 | 0 | 0 | 4 |
| 2A2L1G_interdependent | gpt-oss 20b | False | 160 | 0 | 160 | 10 | 20 | 5 | 2 | 13 | 0 | 0 |
| 2A2L1G_interdependent | gpt-oss 120b | False | 160 | 0 | 160 | 10 | 20 | 5 | 2 | 0 | 0 | 0 |
| 2A2L1G_interdependent | deepseek-v4.1-flash | False | 160 | 0 | 160 | 10 | 20 | 5 | 2 | 0 | 0 | 0 |
| 4A3L4G_interdependent | gpt-oss 120b | True | 48 | 0 | 48 | 1 | 78 | 0, 1, 2, 3, 4, 5 | 4 | 1 | 0 | 0 |
| 4A3L4G_interdependent | gpt-oss 120b | False | 61 | 0 | 61 | 1 | 78 | 5 | 8 | 1 | 0 | 0 |
| 4A3L4G_interdependent | deepseek-v4.1-flash | False | 16 | 1 | 15 | 1 | 78 | 5 | 2 | 0 | 0 | 0 |

- `failed_server_error` runs (Ollama server errors, no result) are excluded from every statistic.
- `parse_bug_corrected`: runs affected by the old parse-failure loop bug. `hit_round_limit` was set to False, and their `n_rounds` and API metrics are excluded. Score, gems, exits, deaths and the parse-failure rate are kept.
- `invalid_action_and_round_limit`: runs recorded with both an invalid action and the round limit. They are kept as recorded; before the fix, an invalid action let the episode continue for extra rounds.
- gpt-oss 20b on 2A1L1G cooperative pools round limit 30 (world0-2, 8 reps) and 20 (world3-9, 4 reps).
- `prompt_eval_duration` and `eval_duration` are empty in every chat log, so only `total_duration` is analysed.
- Round limits differ between world types, which affects round-limit rates when comparing world types.
- 4A3L4G interdependent has a single world (level6), so its results describe one map only.

## Overall comparison of world types

Figures: `overall/world_type_comparison.png`, `overall/outcome_breakdown_by_world_type.png`.

| model | family | n | success | score_ratio | exit_rate | death_rate | hit_round_limit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-oss 120b | 2A1L_independent | 320 | 0.84 | 0.88 | 0.89 | 0.00 | 0.08 |
| gpt-oss 120b | 2A2L1G_independent | 320 | 0.85 | 0.83 | 0.88 | 0.00 | 0.03 |
| gpt-oss 120b | 2A1L_cooperative | 319 | 0.22 | 0.44 | 0.57 | 0.02 | 0.69 |
| gpt-oss 20b | 2A1L1G_cooperative | 413 | 0.03 | 0.35 | 0.46 | 0.03 | 0.77 |
| gpt-oss 120b | 2A1L1G_cooperative | 501 | 0.15 | 0.41 | 0.51 | 0.03 | 0.71 |
| deepseek-v4.1-flash | 2A1L1G_cooperative | 160 | 0.56 | 0.60 | 0.67 | 0.04 | 0.24 |
| gpt-oss 20b | 2A2L1G_interdependent | 160 | 0.04 | 0.23 | 0.22 | 0.03 | 0.76 |
| gpt-oss 120b | 2A2L1G_interdependent | 160 | 0.20 | 0.37 | 0.41 | 0.02 | 0.69 |
| deepseek-v4.1-flash | 2A2L1G_interdependent | 160 | 0.64 | 0.61 | 0.69 | 0.10 | 0.10 |
| gpt-oss 120b | 4A3L4G_interdependent | 61 | 0.07 | 0.22 | 0.14 | 0.06 | 0.51 |
| deepseek-v4.1-flash | 4A3L4G_interdependent | 15 | 0.33 | 0.32 | 0.38 | 0.12 | 0.07 |


## Best configuration per world type (mean score / max score)

| family | model | best_config | best_mean | n | worst_config | worst_mean |
| --- | --- | --- | --- | --- | --- | --- |
| 2A1L_independent | gpt-oss 120b | Act+CoT | 0.92 | 40 | Com | 0.79 |
| 2A2L1G_independent | gpt-oss 120b | Act+CoT+Com | 0.91 | 40 | Base | 0.65 |
| 2A1L_cooperative | gpt-oss 120b | Act+Com | 0.65 | 40 | Base | 0.27 |
| 2A1L1G_cooperative | gpt-oss 20b | CoT | 0.37 | 52 | Act | 0.31 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | 0.54 | 63 | Base | 0.34 |
| 2A1L1G_cooperative | deepseek-v4.1-flash | Act+CoT+Com | 0.93 | 20 | Base | 0.25 |
| 2A2L1G_interdependent | gpt-oss 20b | Base | 0.29 | 20 | Com | 0.19 |
| 2A2L1G_interdependent | gpt-oss 120b | Act+Com | 0.50 | 20 | Act+CoT | 0.28 |
| 2A2L1G_interdependent | deepseek-v4.1-flash | Act+Com | 0.93 | 20 | Base | 0.29 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | 0.51 | 8 | CoT | 0.07 |
| 4A3L4G_interdependent | deepseek-v4.1-flash | CoT+Com | 1.00 | 2 | CoT | -0.11 |


## Comparisons 1–3 (all configurations pooled)

### Comparison 1: 2A1L cooperative (no gem) vs 2A1L1G cooperative (one gem)

Is the maximum score reached more easily without a gem? Are there fewer deaths without a gem?

| model | metric | 2A1L_cooperative | 2A1L1G_cooperative | difference_b_minus_a | test | p_value | p_holm |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-oss 120b | max_score_reached | 0.219 | 0.092 | -0.128 | Fisher exact | 0.000 | 0.000 |
| gpt-oss 120b | score_ratio | 0.439 | 0.409 | -0.030 | Mann-Whitney U | 0.436 | 1.000 |
| gpt-oss 120b | n_agents_dead | 0.038 | 0.054 | 0.016 | Mann-Whitney U | 0.286 | 1.000 |
| gpt-oss 120b | any_death | 0.038 | 0.054 | 0.016 | Fisher exact | 0.317 | 1.000 |

Round limit · 2A1L cooperative: gpt-oss 120b 30 | 2A1L1G cooperative: gpt-oss 20b 20/30, gpt-oss 120b 30, deepseek-v4.1-flash 20

`p_holm`: Holm correction across every test of this comparison and model (pooled + 8 configurations × metrics), so it is conservative.

Figures: `comparisons/comparison_1_no_gem_vs_gem_<model>.png`. Per-configuration tests are in `stats/statistical_tests.csv`.

### Comparison 2: 2A2L1G independent vs 2A2L1G interdependent

Exit rate, gems, score, round-limit rate and deaths.

| model | metric | 2A2L1G_independent | 2A2L1G_interdependent | difference_b_minus_a | test | p_value | p_holm |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-oss 120b | exit_rate | 0.881 | 0.406 | -0.475 | Mann-Whitney U | 0.000 | 0.000 |
| gpt-oss 120b | gems_collected | 0.794 | 0.831 | 0.038 | Mann-Whitney U | 0.328 | 1.000 |
| gpt-oss 120b | score | 3.309 | 1.462 | -1.847 | Mann-Whitney U | 0.000 | 0.000 |
| gpt-oss 120b | hit_round_limit | 0.034 | 0.688 | 0.653 | Fisher exact | 0.000 | 0.000 |
| gpt-oss 120b | n_agents_dead | 0.000 | 0.031 | 0.031 | Mann-Whitney U | 0.002 | 0.031 |

Round limit · 2A2L1G independent: gpt-oss 120b 15 | 2A2L1G interdependent: gpt-oss 20b 20, gpt-oss 120b 20, deepseek-v4.1-flash 20

`p_holm`: Holm correction across every test of this comparison and model (pooled + 8 configurations × metrics), so it is conservative.

Figures: `comparisons/comparison_2_independent_vs_interdependent_<model>.png`. Per-configuration tests are in `stats/statistical_tests.csv`.

### Comparison 3: 2A1L1G cooperative vs 2A2L1G interdependent

Exit rate, gems, score, round-limit rate and deaths.

| model | metric | 2A1L1G_cooperative | 2A2L1G_interdependent | difference_b_minus_a | test | p_value | p_holm |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-oss 20b | exit_rate | 0.455 | 0.222 | -0.233 | Mann-Whitney U | 0.000 | 0.000 |
| gpt-oss 20b | gems_collected | 0.797 | 0.825 | 0.028 | Mann-Whitney U | 0.443 | 1.000 |
| gpt-oss 20b | score | 1.392 | 0.900 | -0.492 | Mann-Whitney U | 0.000 | 0.000 |
| gpt-oss 20b | hit_round_limit | 0.772 | 0.762 | -0.010 | Fisher exact | 0.825 | 1.000 |
| gpt-oss 20b | n_agents_dead | 0.063 | 0.069 | 0.006 | Mann-Whitney U | 0.801 | 1.000 |
| gpt-oss 120b | exit_rate | 0.506 | 0.406 | -0.100 | Mann-Whitney U | 0.000 | 0.006 |
| gpt-oss 120b | gems_collected | 0.884 | 0.831 | -0.053 | Mann-Whitney U | 0.082 | 1.000 |
| gpt-oss 120b | score | 1.637 | 1.462 | -0.174 | Mann-Whitney U | 0.014 | 0.608 |
| gpt-oss 120b | hit_round_limit | 0.715 | 0.688 | -0.027 | Fisher exact | 0.549 | 1.000 |
| gpt-oss 120b | n_agents_dead | 0.054 | 0.031 | -0.023 | Mann-Whitney U | 0.246 | 1.000 |
| deepseek-v4.1-flash | exit_rate | 0.672 | 0.694 | 0.022 | Mann-Whitney U | 0.428 | 1.000 |
| deepseek-v4.1-flash | gems_collected | 0.863 | 0.894 | 0.031 | Mann-Whitney U | 0.394 | 1.000 |
| deepseek-v4.1-flash | score | 2.394 | 2.438 | 0.044 | Mann-Whitney U | 0.759 | 1.000 |
| deepseek-v4.1-flash | hit_round_limit | 0.237 | 0.100 | -0.137 | Fisher exact | 0.002 | 0.070 |
| deepseek-v4.1-flash | n_agents_dead | 0.087 | 0.200 | 0.113 | Mann-Whitney U | 0.004 | 0.185 |

Round limit · 2A1L1G cooperative: gpt-oss 20b 20/30, gpt-oss 120b 30, deepseek-v4.1-flash 20 | 2A2L1G interdependent: gpt-oss 20b 20, gpt-oss 120b 20, deepseek-v4.1-flash 20

`p_holm`: Holm correction across every test of this comparison and model (pooled + 8 configurations × metrics), so it is conservative.

Figures: `comparisons/comparison_3_cooperative_vs_interdependent_<model>.png`. Per-configuration tests are in `stats/statistical_tests.csv`.

## Factor main effects with Holm-adjusted p < 0.05

Effect = mean with the option on − mean with it off (other options pooled). Full table: `factor_effects/factor_main_effects.csv`.

| family | model | factor | metric | mean_off | mean_on | effect_on_minus_off | p_holm |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2A2L1G_independent | gpt-oss 120b | show_available_actions | success | 0.775 | 0.919 | 0.144 | 0.009 |
| 2A2L1G_independent | gpt-oss 120b | show_available_actions | exit_rate | 0.806 | 0.956 | 0.150 | 0.002 |
| 2A1L_cooperative | gpt-oss 120b | communication | score_ratio | 0.323 | 0.556 | 0.233 | 0.000 |
| 2A1L_cooperative | gpt-oss 120b | communication | success | 0.037 | 0.403 | 0.365 | 0.000 |
| 2A1L_cooperative | gpt-oss 120b | communication | exit_rate | 0.481 | 0.654 | 0.173 | 0.000 |
| 2A1L_cooperative | gpt-oss 120b | communication | hit_round_limit | 0.887 | 0.491 | -0.397 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 20b | chain_of_thoughts | hit_round_limit | 0.700 | 0.845 | 0.144 | 0.011 |
| 2A1L1G_cooperative | gpt-oss 20b | communication | success | 0.005 | 0.058 | 0.053 | 0.048 |
| 2A1L1G_cooperative | gpt-oss 20b | communication | hit_round_limit | 0.854 | 0.692 | -0.161 | 0.002 |
| 2A1L1G_cooperative | gpt-oss 120b | show_available_actions | exit_rate | 0.471 | 0.543 | 0.072 | 0.034 |
| 2A1L1G_cooperative | gpt-oss 120b | show_available_actions | gems_collected | 0.835 | 0.935 | 0.100 | 0.007 |
| 2A1L1G_cooperative | gpt-oss 120b | chain_of_thoughts | gems_collected | 0.843 | 0.929 | 0.086 | 0.034 |
| 2A1L1G_cooperative | gpt-oss 120b | communication | score_ratio | 0.360 | 0.457 | 0.097 | 0.007 |
| 2A1L1G_cooperative | gpt-oss 120b | communication | success | 0.028 | 0.266 | 0.238 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | communication | exit_rate | 0.462 | 0.550 | 0.088 | 0.003 |
| 2A1L1G_cooperative | gpt-oss 120b | communication | hit_round_limit | 0.867 | 0.563 | -0.304 | 0.000 |
| 2A1L1G_cooperative | deepseek-v4.1-flash | show_available_actions | exit_rate | 0.569 | 0.775 | 0.206 | 0.029 |
| 2A1L1G_cooperative | deepseek-v4.1-flash | chain_of_thoughts | hit_round_limit | 0.125 | 0.350 | 0.225 | 0.018 |
| 2A1L1G_cooperative | deepseek-v4.1-flash | communication | score_ratio | 0.397 | 0.800 | 0.403 | 0.000 |
| 2A1L1G_cooperative | deepseek-v4.1-flash | communication | success | 0.275 | 0.850 | 0.575 | 0.000 |
| 2A1L1G_cooperative | deepseek-v4.1-flash | communication | exit_rate | 0.487 | 0.856 | 0.369 | 0.000 |
| 2A1L1G_cooperative | deepseek-v4.1-flash | communication | death_rate | 0.087 | 0.000 | -0.087 | 0.001 |
| 2A1L1G_cooperative | deepseek-v4.1-flash | communication | hit_round_limit | 0.412 | 0.062 | -0.350 | 0.000 |
| 2A2L1G_interdependent | deepseek-v4.1-flash | communication | score_ratio | 0.434 | 0.784 | 0.350 | 0.000 |
| 2A2L1G_interdependent | deepseek-v4.1-flash | communication | success | 0.412 | 0.863 | 0.450 | 0.000 |
| 2A2L1G_interdependent | deepseek-v4.1-flash | communication | exit_rate | 0.525 | 0.863 | 0.338 | 0.000 |
| 2A2L1G_interdependent | deepseek-v4.1-flash | communication | death_rate | 0.163 | 0.037 | -0.125 | 0.001 |
| 2A2L1G_interdependent | deepseek-v4.1-flash | communication | hit_round_limit | 0.200 | 0.000 | -0.200 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | show_available_actions | score_ratio | 0.119 | 0.306 | 0.187 | 0.044 |
| 4A3L4G_interdependent | gpt-oss 120b | show_available_actions | gems_collected | 1.103 | 2.000 | 0.897 | 0.032 |
| 4A3L4G_interdependent | gpt-oss 120b | communication | exit_rate | 0.000 | 0.284 | 0.284 | 0.003 |
| 4A3L4G_interdependent | gpt-oss 120b | communication | gems_collected | 0.938 | 2.276 | 1.338 | 0.018 |
| 4A3L4G_interdependent | gpt-oss 120b | communication | hit_round_limit | 0.781 | 0.207 | -0.574 | 0.000 |


## History rounds (verification batches)

Only configurations Act+Com and Act+CoT+Com were run with 0–5 history rounds. Spearman ρ between history rounds and the metric, and Kruskal-Wallis across the six history values.

**What the history values mean.** The analysis uses the number of past rounds the model actually saw. Before the ChatAgent history fix, setting k showed k−1 past rounds and setting 0 showed *all* of them (`list[-0:]`), so old setting 0 is plotted as 'all' and old setting k as k−1. Runs made after the fix record `past_rounds_shown`, which is used directly. Spearman ρ uses the numeric values only ('all' excluded). Kruskal-Wallis uses every group. Main batches (old setting 5) saw 4 past rounds.

| family | model | config | metric | n | spearman_rho | spearman_p | kruskal_p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | score_ratio | 60 | -0.077 | 0.594 | 0.963 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | success | 60 | -0.099 | 0.492 | 0.871 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | exit_rate | 60 | -0.099 | 0.492 | 0.871 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | death_rate | 60 |  |  |  |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | gems_collected | 60 | -0.217 | 0.131 | 0.684 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | hit_round_limit | 60 | 0.032 | 0.824 | 0.985 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | mean_prompt_eval_count | 60 | 0.980 | 0.000 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | total_duration_min | 60 | -0.135 | 0.349 | 0.421 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | score_ratio | 60 | 0.074 | 0.609 | 0.857 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | success | 60 | 0.132 | 0.359 | 0.711 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | exit_rate | 60 | 0.068 | 0.637 | 0.744 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | death_rate | 60 | 0.119 | 0.410 | 0.684 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | gems_collected | 60 | -0.072 | 0.618 | 0.540 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | hit_round_limit | 60 | -0.185 | 0.198 | 0.652 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | mean_prompt_eval_count | 60 | 0.923 | 0.000 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | total_duration_min | 60 | -0.189 | 0.188 | 0.743 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | score_ratio | 120 | 0.004 | 0.971 | 0.874 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | success | 120 | 0.017 | 0.870 | 0.870 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | exit_rate | 120 | -0.009 | 0.931 | 0.790 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | death_rate | 120 | 0.083 | 0.412 | 0.692 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | gems_collected | 120 | -0.144 | 0.152 | 0.621 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | hit_round_limit | 120 | -0.079 | 0.436 | 0.928 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | mean_prompt_eval_count | 120 | 0.951 | 0.000 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | total_duration_min | 120 | -0.174 | 0.083 | 0.361 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | score_ratio | 24 | -0.315 | 0.176 | 0.086 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | success | 24 | -0.154 | 0.516 | 0.347 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | exit_rate | 24 | -0.293 | 0.210 | 0.158 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | death_rate | 24 | 0.217 | 0.359 | 0.385 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | gems_collected | 24 | -0.397 | 0.083 | 0.085 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | hit_round_limit | 24 | -0.198 | 0.403 | 0.331 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | mean_prompt_eval_count | 24 | 0.975 | 0.000 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | total_duration_min | 24 | -0.153 | 0.519 | 0.574 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | score_ratio | 24 | 0.401 | 0.080 | 0.345 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | success | 24 | -0.162 | 0.494 | 0.524 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | exit_rate | 24 | 0.114 | 0.633 | 0.614 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | death_rate | 24 | -0.231 | 0.327 | 0.905 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | gems_collected | 24 | 0.415 | 0.069 | 0.288 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | hit_round_limit | 24 | 0.231 | 0.326 | 0.402 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | mean_prompt_eval_count | 23 | 0.981 | 0.000 | 0.001 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | total_duration_min | 23 | 0.368 | 0.111 | 0.315 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | score_ratio | 48 | -0.010 | 0.951 | 0.880 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | success | 48 | -0.140 | 0.390 | 0.491 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | exit_rate | 48 | -0.103 | 0.528 | 0.898 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | death_rate | 48 | -0.014 | 0.930 | 0.656 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | gems_collected | 48 | -0.009 | 0.954 | 0.964 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | hit_round_limit | 48 | 0.042 | 0.795 | 0.364 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | mean_prompt_eval_count | 47 | 0.979 | 0.000 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | total_duration_min | 47 | 0.077 | 0.639 | 0.996 |


## Output files

- `api_usage/`: API time, calls and tokens by configuration (+ CSV).
- `lle_outcomes/`: outcome metrics by configuration, deaths vs gems, round-limit analyses, outcome breakdowns.
- `overall/`: world-type comparison.
- `comparisons/`: comparisons 1–3.
- `history_rounds/`: effect of the number of history rounds.
- `factor_effects/`: main effect of each option.
- `per_world/`: per-world difficulty heatmaps.
- `stats/statistical_tests.csv`: every test, with Holm-adjusted p-values per analysis × model.
- `data/runs_clean.csv`: one row per run after cleaning (input to everything above).
