# LLE experiment analysis

Generated 2026-12-28 19:04 by `tests/analysis/analyse_results.py`.

Configurations: **Act** = available actions shown, **CoT** = chain of thought, **Com** = communication, **Base** = none of them. Models are never pooled. Error bars and intervals are 95% CIs (t-interval for means, Wilson for rates).

## Data coverage and cleaning

| family | model | history_verification | rows | failed_server_error | completed | worlds | round_limits | history_rounds | repetitions_max | parse_bug_corrected | completed_without_chat_log | invalid_action_and_round_limit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L_independent | gpt-oss 120b | False | 320 | 0 | 320 | 10 | 15 | 5 | 4 | 0 | 0 | 0 |
| 2A2L1G_independent | gpt-oss 120b | False | 320 | 0 | 320 | 10 | 15 | 5 | 4 | 0 | 0 | 0 |
| 2A1L_cooperative | gpt-oss 120b | False | 320 | 1 | 319 | 10 | 30 | 5 | 4 | 0 | 0 | 0 |
| 2A1L1G_cooperative | gpt-oss 20b | False | 416 | 3 | 413 | 10 | 20, 30 | 5 | 8 | 34 | 0 | 0 |
| 2A1L1G_cooperative | gpt-oss 120b | False | 590 | 89 | 501 | 10 | 30 | 5 | 8 | 1 | 0 | 0 |
| 2A1L1G_cooperative | gpt-oss 120b | True | 260 | 1 | 259 | 10 | 20 | 0, 1, 2, 3, 4, 5 | 6 | 0 | 0 | 0 |
| 2A1L1G_cooperative | deepseek-v4.1-flash | False | 160 | 0 | 160 | 10 | 20 | 5 | 2 | 0 | 0 | 4 |
| 2A2L1G_interdependent | gpt-oss 20b | False | 160 | 0 | 160 | 10 | 20 | 5 | 2 | 13 | 0 | 0 |
| 2A2L1G_interdependent | gpt-oss 120b | False | 160 | 0 | 160 | 10 | 20 | 5 | 2 | 0 | 0 | 0 |
| 2A2L1G_interdependent | deepseek-v4.1-flash | False | 160 | 0 | 160 | 10 | 20 | 5 | 2 | 0 | 0 | 0 |
| 4A3L4G_interdependent | gpt-oss 120b | False | 61 | 0 | 61 | 1 | 78 | 5 | 8 | 1 | 0 | 0 |
| 4A3L4G_interdependent | gpt-oss 120b | True | 48 | 0 | 48 | 1 | 78 | 0, 1, 2, 3, 4 | 8 | 0 | 0 | 0 |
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
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | score_ratio | 70 | -0.327 | 0.006 | 0.134 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | success | 70 | -0.338 | 0.004 | 0.073 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | exit_rate | 70 | -0.383 | 0.001 | 0.034 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | death_rate | 70 | 0.260 | 0.030 | 0.032 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | gems_collected | 70 | -0.214 | 0.076 | 0.532 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | hit_round_limit | 70 | 0.205 | 0.089 | 0.328 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | mean_prompt_eval_count | 70 | 0.976 | 0.000 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | total_duration_min | 70 | 0.065 | 0.595 | 0.418 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | score_ratio | 189 | 0.107 | 0.143 | 0.408 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | success | 189 | 0.119 | 0.103 | 0.312 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | exit_rate | 189 | 0.091 | 0.211 | 0.450 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | death_rate | 189 | -0.021 | 0.772 | 0.863 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | gems_collected | 189 | 0.081 | 0.266 | 0.768 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | hit_round_limit | 189 | -0.108 | 0.139 | 0.448 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | mean_prompt_eval_count | 189 | 0.926 | 0.000 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | total_duration_min | 189 | -0.031 | 0.667 | 0.453 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | score_ratio | 259 | -0.013 | 0.838 | 0.514 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | success | 259 | -0.014 | 0.828 | 0.456 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | exit_rate | 259 | -0.035 | 0.577 | 0.491 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | death_rate | 259 | 0.021 | 0.733 | 0.934 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | gems_collected | 259 | 0.022 | 0.727 | 0.873 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | hit_round_limit | 259 | -0.012 | 0.852 | 0.679 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | mean_prompt_eval_count | 259 | 0.948 | 0.000 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | total_duration_min | 259 | -0.033 | 0.601 | 0.397 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | score_ratio | 24 | -0.174 | 0.417 | 0.107 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | success | 24 | 0.029 | 0.895 | 0.134 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | exit_rate | 24 | -0.119 | 0.580 | 0.133 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | death_rate | 24 | 0.050 | 0.818 | 0.690 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | gems_collected | 24 | -0.286 | 0.175 | 0.154 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | hit_round_limit | 24 | -0.232 | 0.274 | 0.299 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | mean_prompt_eval_count | 24 | 0.969 | 0.000 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | total_duration_min | 24 | -0.072 | 0.740 | 0.597 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | score_ratio | 24 | 0.414 | 0.044 | 0.193 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | success | 24 | -0.062 | 0.774 | 0.287 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | exit_rate | 24 | 0.141 | 0.511 | 0.435 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | death_rate | 24 | -0.200 | 0.348 | 0.814 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | gems_collected | 24 | 0.420 | 0.041 | 0.172 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | hit_round_limit | 24 | 0.191 | 0.372 | 0.511 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | mean_prompt_eval_count | 24 | 0.973 | 0.000 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | total_duration_min | 24 | 0.479 | 0.018 | 0.096 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | score_ratio | 48 | 0.089 | 0.549 | 0.736 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | success | 48 | 0.000 | 1.000 | 0.183 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | exit_rate | 48 | 0.002 | 0.992 | 0.894 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | death_rate | 48 | -0.078 | 0.598 | 0.714 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | gems_collected | 48 | 0.061 | 0.682 | 0.962 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | hit_round_limit | 48 | 0.000 | 1.000 | 0.356 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | mean_prompt_eval_count | 48 | 0.971 | 0.000 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | total_duration_min | 48 | 0.184 | 0.212 | 0.772 |


## Cross-episode memory

Memory batches (`memory-<id>-<train|eval>-<time>`) are analysed only here. Conditions are compared on the **eval** batches, where the memory is frozen. They are never compared with the main batches, which used older code and settings: the no-memory baseline is a `--memory-id none` batch.

### Coverage

| memory_phase | memory_id | memory_origin | lessons_from | model | family | rows | failed_server_error | completed | worlds | configs | round_limits | past_rounds | memory_versions | n_lessons | reflections_completed | reflections_failed | reflections_skipped |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| train | learned | learned | online, 2A1L1G coop world0-4 | gpt-oss 120b | 2A1L1G_cooperative | 20 | 0 | 20 | 5 | 1 | 20 | 5 | 0–18 | 0–12 | 19 | 0 | 1 |
| train | learned-coop-all | learned | online, 2A1L1G coop world0-9 | gpt-oss 120b | 2A1L1G_cooperative | 20 | 0 | 20 | 5 | 1 | 20 | 5 | 19–38 | 12–15 | 20 | 0 | 0 |
| eval | none |  |  | gpt-oss 120b | 2A1L1G_cooperative | 40 | 0 | 40 | 5 | 1 | 20 | 5 |  | 0–0 | 0 | 0 | 0 |
| eval | rules-only | rules-only | rules only | gpt-oss 120b | 2A1L1G_cooperative | 40 | 0 | 40 | 5 | 1 | 20 | 5 | 0–0 | 12–12 | 0 | 0 | 0 |
| eval | learned | learned | online, 2A1L1G coop world0-4 | gpt-oss 120b | 2A1L1G_cooperative | 40 | 0 | 40 | 5 | 1 | 20 | 5 | 19–19 | 12–12 | 0 | 0 | 0 |
| eval | learned-v10 | learned | online, 2A1L1G coop world0-4 | gpt-oss 120b | 2A1L1G_cooperative | 20 | 0 | 20 | 5 | 1 | 20 | 5 | 10–10 | 9–9 | 0 | 0 | 0 |
| eval | learned-v5 | learned | online, 2A1L1G coop world0-4 | gpt-oss 120b | 2A1L1G_cooperative | 20 | 0 | 20 | 5 | 1 | 20 | 5 | 5–5 | 6–6 | 0 | 0 | 0 |
| eval | offline-pairs-coop | offline-pairs | offline pairs, 2A1L1G coop world0-4 | gpt-oss 120b | 2A1L1G_cooperative | 40 | 0 | 40 | 5 | 1 | 20 | 5 | 13–13 | 12–12 | 0 | 0 | 0 |
| eval | offline-single-coop | offline | offline, 2A1L1G coop world0-4 | gpt-oss 120b | 2A1L1G_cooperative | 40 | 0 | 40 | 5 | 1 | 20 | 5 | 26–26 | 14–14 | 0 | 0 | 0 |
| train | learned-inter | learned | online, 2A2L1G inter world0-4 | gpt-oss 120b | 2A2L1G_interdependent | 20 | 0 | 20 | 5 | 1 | 20 | 2 | 0–18 | 0–15 | 19 | 0 | 1 |
| eval | none |  |  | gpt-oss 120b | 2A2L1G_interdependent | 40 | 1 | 39 | 10 | 1 | 20 | 2 |  | 0–0 | 0 | 0 | 0 |
| eval | rules-only-coop-all | rules-only | rules only | gpt-oss 120b | 2A2L1G_interdependent | 40 | 0 | 40 | 10 | 1 | 20 | 2 | 0–0 | 15–15 | 0 | 0 | 0 |
| eval | learned-coop-all | learned | online, 2A1L1G coop world0-9 | gpt-oss 120b | 2A2L1G_interdependent | 40 | 0 | 40 | 10 | 1 | 20 | 2 | 39–39 | 15–15 | 0 | 0 | 0 |
| eval | learned-inter | learned | online, 2A2L1G inter world0-4 | gpt-oss 120b | 2A2L1G_interdependent | 20 | 1 | 19 | 5 | 1 | 20 | 2 | 19–19 | 15–15 | 0 | 0 | 0 |
| eval | learned-v19 | learned | online, 2A1L1G coop world0-4 | gpt-oss 120b | 2A2L1G_interdependent | 40 | 0 | 40 | 10 | 1 | 20 | 2 | 19–19 | 12–12 | 0 | 0 | 0 |


**Unbalanced comparisons:**

- 2A2L1G interdependent · gpt-oss 120b: the memory conditions were not run on the same worlds × configurations (learned-coop-all: 10 cells, learned-inter: 5 cells, learned-v19: 10 cells, none: 10 cells, rules-only-coop-all: 10 cells).

### Frozen-memory evaluation (Configuration: Act+Com)

| family | model | condition_a | condition_b | metric | n_a | n_b | mean_a | mean_b | difference_b_minus_a | test | p_value | p_holm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G_cooperative | gpt-oss 120b | none | rules-only | score_ratio | 40 | 40 | 0.556 | 0.519 | -0.037 | Mann-Whitney U | 0.417 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | rules-only | success | 40 | 40 | 0.275 | 0.225 | -0.050 | Fisher exact | 0.797 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | rules-only | exit_rate | 40 | 40 | 0.613 | 0.613 | 0.000 | Mann-Whitney U | 0.916 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | rules-only | death_rate | 40 | 40 | 0.013 | 0.000 | -0.013 | Mann-Whitney U | 0.330 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | rules-only | gems_collected | 40 | 40 | 0.950 | 0.750 | -0.200 | Mann-Whitney U | 0.013 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | rules-only | hit_round_limit | 40 | 40 | 0.675 | 0.775 | 0.100 | Fisher exact | 0.453 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned | score_ratio | 40 | 40 | 0.556 | 0.762 | 0.206 | Mann-Whitney U | 0.003 | 0.555 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned | success | 40 | 40 | 0.275 | 0.800 | 0.525 | Fisher exact | 0.000 | 0.001 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned | exit_rate | 40 | 40 | 0.613 | 0.850 | 0.237 | Mann-Whitney U | 0.000 | 0.011 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned | death_rate | 40 | 40 | 0.013 | 0.013 | 0.000 | Mann-Whitney U | 1.000 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned | gems_collected | 40 | 40 | 0.950 | 0.775 | -0.175 | Mann-Whitney U | 0.024 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned | hit_round_limit | 40 | 40 | 0.675 | 0.100 | -0.575 | Fisher exact | 0.000 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned-v10 | score_ratio | 40 | 20 | 0.556 | 0.575 | 0.019 | Mann-Whitney U | 0.915 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned-v10 | success | 40 | 20 | 0.275 | 0.500 | 0.225 | Fisher exact | 0.096 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned-v10 | exit_rate | 40 | 20 | 0.613 | 0.675 | 0.062 | Mann-Whitney U | 0.318 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned-v10 | death_rate | 40 | 20 | 0.013 | 0.050 | 0.038 | Mann-Whitney U | 0.220 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned-v10 | gems_collected | 40 | 20 | 0.950 | 0.650 | -0.300 | Mann-Whitney U | 0.002 | 0.399 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned-v10 | hit_round_limit | 40 | 20 | 0.675 | 0.300 | -0.375 | Fisher exact | 0.012 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned-v5 | score_ratio | 40 | 20 | 0.556 | 0.700 | 0.144 | Mann-Whitney U | 0.160 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned-v5 | success | 40 | 20 | 0.275 | 0.700 | 0.425 | Fisher exact | 0.002 | 0.386 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned-v5 | exit_rate | 40 | 20 | 0.613 | 0.825 | 0.212 | Mann-Whitney U | 0.004 | 0.661 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned-v5 | death_rate | 40 | 20 | 0.013 | 0.025 | 0.013 | Mann-Whitney U | 0.632 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned-v5 | gems_collected | 40 | 20 | 0.950 | 0.700 | -0.250 | Mann-Whitney U | 0.008 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | learned-v5 | hit_round_limit | 40 | 20 | 0.675 | 0.200 | -0.475 | Fisher exact | 0.001 | 0.138 |
| 2A1L1G_cooperative | gpt-oss 120b | none | offline-pairs-coop | score_ratio | 40 | 40 | 0.556 | 0.725 | 0.169 | Mann-Whitney U | 0.025 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | offline-pairs-coop | success | 40 | 40 | 0.275 | 0.750 | 0.475 | Fisher exact | 0.000 | 0.007 |
| 2A1L1G_cooperative | gpt-oss 120b | none | offline-pairs-coop | exit_rate | 40 | 40 | 0.613 | 0.838 | 0.225 | Mann-Whitney U | 0.000 | 0.031 |
| 2A1L1G_cooperative | gpt-oss 120b | none | offline-pairs-coop | death_rate | 40 | 40 | 0.013 | 0.013 | 0.000 | Mann-Whitney U | 1.000 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | offline-pairs-coop | gems_collected | 40 | 40 | 0.950 | 0.700 | -0.250 | Mann-Whitney U | 0.004 | 0.566 |
| 2A1L1G_cooperative | gpt-oss 120b | none | offline-pairs-coop | hit_round_limit | 40 | 40 | 0.675 | 0.175 | -0.500 | Fisher exact | 0.000 | 0.002 |
| 2A1L1G_cooperative | gpt-oss 120b | none | offline-single-coop | score_ratio | 40 | 40 | 0.556 | 0.637 | 0.081 | Mann-Whitney U | 0.289 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | offline-single-coop | success | 40 | 40 | 0.275 | 0.600 | 0.325 | Fisher exact | 0.006 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | offline-single-coop | exit_rate | 40 | 40 | 0.613 | 0.738 | 0.125 | Mann-Whitney U | 0.030 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | offline-single-coop | death_rate | 40 | 40 | 0.013 | 0.025 | 0.013 | Mann-Whitney U | 0.569 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | none | offline-single-coop | gems_collected | 40 | 40 | 0.950 | 0.675 | -0.275 | Mann-Whitney U | 0.002 | 0.294 |
| 2A1L1G_cooperative | gpt-oss 120b | none | offline-single-coop | hit_round_limit | 40 | 40 | 0.675 | 0.275 | -0.400 | Fisher exact | 0.001 | 0.116 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned | score_ratio | 40 | 40 | 0.519 | 0.762 | 0.244 | Mann-Whitney U | 0.001 | 0.126 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned | success | 40 | 40 | 0.225 | 0.800 | 0.575 | Fisher exact | 0.000 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned | exit_rate | 40 | 40 | 0.613 | 0.850 | 0.237 | Mann-Whitney U | 0.000 | 0.003 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned | death_rate | 40 | 40 | 0.000 | 0.013 | 0.013 | Mann-Whitney U | 0.330 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned | gems_collected | 40 | 40 | 0.750 | 0.775 | 0.025 | Mann-Whitney U | 0.799 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned | hit_round_limit | 40 | 40 | 0.775 | 0.100 | -0.675 | Fisher exact | 0.000 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned-v10 | score_ratio | 40 | 20 | 0.519 | 0.575 | 0.056 | Mann-Whitney U | 0.670 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned-v10 | success | 40 | 20 | 0.225 | 0.500 | 0.275 | Fisher exact | 0.042 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned-v10 | exit_rate | 40 | 20 | 0.613 | 0.675 | 0.062 | Mann-Whitney U | 0.242 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned-v10 | death_rate | 40 | 20 | 0.000 | 0.050 | 0.050 | Mann-Whitney U | 0.046 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned-v10 | gems_collected | 40 | 20 | 0.750 | 0.650 | -0.100 | Mann-Whitney U | 0.427 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned-v10 | hit_round_limit | 40 | 20 | 0.775 | 0.300 | -0.475 | Fisher exact | 0.001 | 0.105 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned-v5 | score_ratio | 40 | 20 | 0.519 | 0.700 | 0.181 | Mann-Whitney U | 0.068 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned-v5 | success | 40 | 20 | 0.225 | 0.700 | 0.475 | Fisher exact | 0.001 | 0.105 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned-v5 | exit_rate | 40 | 20 | 0.613 | 0.825 | 0.212 | Mann-Whitney U | 0.001 | 0.230 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned-v5 | death_rate | 40 | 20 | 0.000 | 0.025 | 0.025 | Mann-Whitney U | 0.168 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned-v5 | gems_collected | 40 | 20 | 0.750 | 0.700 | -0.050 | Mann-Whitney U | 0.690 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | learned-v5 | hit_round_limit | 40 | 20 | 0.775 | 0.200 | -0.575 | Fisher exact | 0.000 | 0.009 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | score_ratio | 40 | 40 | 0.519 | 0.725 | 0.206 | Mann-Whitney U | 0.006 | 0.929 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | success | 40 | 40 | 0.225 | 0.750 | 0.525 | Fisher exact | 0.000 | 0.001 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | exit_rate | 40 | 40 | 0.613 | 0.838 | 0.225 | Mann-Whitney U | 0.000 | 0.008 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | death_rate | 40 | 40 | 0.000 | 0.013 | 0.013 | Mann-Whitney U | 0.330 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | gems_collected | 40 | 40 | 0.750 | 0.700 | -0.050 | Mann-Whitney U | 0.623 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | hit_round_limit | 40 | 40 | 0.775 | 0.175 | -0.600 | Fisher exact | 0.000 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | offline-single-coop | score_ratio | 40 | 40 | 0.519 | 0.637 | 0.119 | Mann-Whitney U | 0.117 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | offline-single-coop | success | 40 | 40 | 0.225 | 0.600 | 0.375 | Fisher exact | 0.001 | 0.218 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | offline-single-coop | exit_rate | 40 | 40 | 0.613 | 0.738 | 0.125 | Mann-Whitney U | 0.016 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | offline-single-coop | death_rate | 40 | 40 | 0.000 | 0.025 | 0.025 | Mann-Whitney U | 0.160 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | offline-single-coop | gems_collected | 40 | 40 | 0.750 | 0.675 | -0.075 | Mann-Whitney U | 0.465 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | rules-only | offline-single-coop | hit_round_limit | 40 | 40 | 0.775 | 0.275 | -0.500 | Fisher exact | 0.000 | 0.003 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | learned-v10 | score_ratio | 40 | 20 | 0.762 | 0.575 | -0.188 | Mann-Whitney U | 0.172 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | learned-v10 | success | 40 | 20 | 0.800 | 0.500 | -0.300 | Fisher exact | 0.034 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | learned-v10 | exit_rate | 40 | 20 | 0.850 | 0.675 | -0.175 | Mann-Whitney U | 0.030 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | learned-v10 | death_rate | 40 | 20 | 0.013 | 0.050 | 0.038 | Mann-Whitney U | 0.220 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | learned-v10 | gems_collected | 40 | 20 | 0.775 | 0.650 | -0.125 | Mann-Whitney U | 0.311 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | learned-v10 | hit_round_limit | 40 | 20 | 0.100 | 0.300 | 0.200 | Fisher exact | 0.070 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | learned-v5 | score_ratio | 40 | 20 | 0.762 | 0.700 | -0.062 | Mann-Whitney U | 0.458 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | learned-v5 | success | 40 | 20 | 0.800 | 0.700 | -0.100 | Fisher exact | 0.519 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | learned-v5 | exit_rate | 40 | 20 | 0.850 | 0.825 | -0.025 | Mann-Whitney U | 0.504 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | learned-v5 | death_rate | 40 | 20 | 0.013 | 0.025 | 0.013 | Mann-Whitney U | 0.632 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | learned-v5 | gems_collected | 40 | 20 | 0.775 | 0.700 | -0.075 | Mann-Whitney U | 0.537 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | learned-v5 | hit_round_limit | 40 | 20 | 0.100 | 0.200 | 0.100 | Fisher exact | 0.422 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | offline-pairs-coop | score_ratio | 40 | 40 | 0.762 | 0.725 | -0.037 | Mann-Whitney U | 0.540 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | offline-pairs-coop | success | 40 | 40 | 0.800 | 0.750 | -0.050 | Fisher exact | 0.790 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | offline-pairs-coop | exit_rate | 40 | 40 | 0.850 | 0.838 | -0.012 | Mann-Whitney U | 0.678 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | offline-pairs-coop | death_rate | 40 | 40 | 0.013 | 0.013 | 0.000 | Mann-Whitney U | 1.000 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | offline-pairs-coop | gems_collected | 40 | 40 | 0.775 | 0.700 | -0.075 | Mann-Whitney U | 0.453 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | offline-pairs-coop | hit_round_limit | 40 | 40 | 0.100 | 0.175 | 0.075 | Fisher exact | 0.518 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | offline-single-coop | score_ratio | 40 | 40 | 0.762 | 0.637 | -0.125 | Mann-Whitney U | 0.156 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | offline-single-coop | success | 40 | 40 | 0.800 | 0.600 | -0.200 | Fisher exact | 0.087 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | offline-single-coop | exit_rate | 40 | 40 | 0.850 | 0.738 | -0.112 | Mann-Whitney U | 0.078 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | offline-single-coop | death_rate | 40 | 40 | 0.013 | 0.025 | 0.013 | Mann-Whitney U | 0.569 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | offline-single-coop | gems_collected | 40 | 40 | 0.775 | 0.675 | -0.100 | Mann-Whitney U | 0.323 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned | offline-single-coop | hit_round_limit | 40 | 40 | 0.100 | 0.275 | 0.175 | Fisher exact | 0.083 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | learned-v5 | score_ratio | 20 | 20 | 0.575 | 0.700 | 0.125 | Mann-Whitney U | 0.492 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | learned-v5 | success | 20 | 20 | 0.500 | 0.700 | 0.200 | Fisher exact | 0.333 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | learned-v5 | exit_rate | 20 | 20 | 0.675 | 0.825 | 0.150 | Mann-Whitney U | 0.176 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | learned-v5 | death_rate | 20 | 20 | 0.050 | 0.025 | -0.025 | Mann-Whitney U | 0.573 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | learned-v5 | gems_collected | 20 | 20 | 0.650 | 0.700 | 0.050 | Mann-Whitney U | 0.751 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | learned-v5 | hit_round_limit | 20 | 20 | 0.300 | 0.200 | -0.100 | Fisher exact | 0.716 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | offline-pairs-coop | score_ratio | 20 | 40 | 0.575 | 0.725 | 0.150 | Mann-Whitney U | 0.312 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | offline-pairs-coop | success | 20 | 40 | 0.500 | 0.750 | 0.250 | Fisher exact | 0.081 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | offline-pairs-coop | exit_rate | 20 | 40 | 0.675 | 0.838 | 0.162 | Mann-Whitney U | 0.060 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | offline-pairs-coop | death_rate | 20 | 40 | 0.050 | 0.013 | -0.038 | Mann-Whitney U | 0.220 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | offline-pairs-coop | gems_collected | 20 | 40 | 0.650 | 0.700 | 0.050 | Mann-Whitney U | 0.704 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | offline-pairs-coop | hit_round_limit | 20 | 40 | 0.300 | 0.175 | -0.125 | Fisher exact | 0.326 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | offline-single-coop | score_ratio | 20 | 40 | 0.575 | 0.637 | 0.062 | Mann-Whitney U | 0.698 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | offline-single-coop | success | 20 | 40 | 0.500 | 0.600 | 0.100 | Fisher exact | 0.582 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | offline-single-coop | exit_rate | 20 | 40 | 0.675 | 0.738 | 0.062 | Mann-Whitney U | 0.497 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | offline-single-coop | death_rate | 20 | 40 | 0.050 | 0.025 | -0.025 | Mann-Whitney U | 0.479 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | offline-single-coop | gems_collected | 20 | 40 | 0.650 | 0.675 | 0.025 | Mann-Whitney U | 0.855 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v10 | offline-single-coop | hit_round_limit | 20 | 40 | 0.300 | 0.275 | -0.025 | Fisher exact | 1.000 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v5 | offline-pairs-coop | score_ratio | 20 | 40 | 0.700 | 0.725 | 0.025 | Mann-Whitney U | 0.788 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v5 | offline-pairs-coop | success | 20 | 40 | 0.700 | 0.750 | 0.050 | Fisher exact | 0.760 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v5 | offline-pairs-coop | exit_rate | 20 | 40 | 0.825 | 0.838 | 0.013 | Mann-Whitney U | 0.753 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v5 | offline-pairs-coop | death_rate | 20 | 40 | 0.025 | 0.013 | -0.013 | Mann-Whitney U | 0.632 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v5 | offline-pairs-coop | gems_collected | 20 | 40 | 0.700 | 0.700 | 0.000 | Mann-Whitney U | 1.000 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v5 | offline-pairs-coop | hit_round_limit | 20 | 40 | 0.200 | 0.175 | -0.025 | Fisher exact | 1.000 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v5 | offline-single-coop | score_ratio | 20 | 40 | 0.700 | 0.637 | -0.062 | Mann-Whitney U | 0.667 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v5 | offline-single-coop | success | 20 | 40 | 0.700 | 0.600 | -0.100 | Fisher exact | 0.573 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v5 | offline-single-coop | exit_rate | 20 | 40 | 0.825 | 0.738 | -0.087 | Mann-Whitney U | 0.392 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v5 | offline-single-coop | death_rate | 20 | 40 | 0.025 | 0.025 | 0.000 | Mann-Whitney U | 1.000 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v5 | offline-single-coop | gems_collected | 20 | 40 | 0.700 | 0.675 | -0.025 | Mann-Whitney U | 0.853 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | learned-v5 | offline-single-coop | hit_round_limit | 20 | 40 | 0.200 | 0.275 | 0.075 | Fisher exact | 0.753 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | offline-pairs-coop | offline-single-coop | score_ratio | 40 | 40 | 0.725 | 0.637 | -0.088 | Mann-Whitney U | 0.388 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | offline-pairs-coop | offline-single-coop | success | 40 | 40 | 0.750 | 0.600 | -0.150 | Fisher exact | 0.232 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | offline-pairs-coop | offline-single-coop | exit_rate | 40 | 40 | 0.838 | 0.738 | -0.100 | Mann-Whitney U | 0.160 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | offline-pairs-coop | offline-single-coop | death_rate | 40 | 40 | 0.013 | 0.025 | 0.013 | Mann-Whitney U | 0.569 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | offline-pairs-coop | offline-single-coop | gems_collected | 40 | 40 | 0.700 | 0.675 | -0.025 | Mann-Whitney U | 0.815 | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | offline-pairs-coop | offline-single-coop | hit_round_limit | 40 | 40 | 0.175 | 0.275 | 0.100 | Fisher exact | 0.422 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | rules-only-coop-all | score_ratio | 39 | 40 | 0.455 | 0.500 | 0.045 | Mann-Whitney U | 0.642 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | rules-only-coop-all | success | 39 | 40 | 0.282 | 0.300 | 0.018 | Fisher exact | 1.000 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | rules-only-coop-all | exit_rate | 39 | 40 | 0.551 | 0.625 | 0.074 | Mann-Whitney U | 0.349 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | rules-only-coop-all | death_rate | 39 | 40 | 0.026 | 0.000 | -0.026 | Mann-Whitney U | 0.155 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | rules-only-coop-all | gems_collected | 39 | 40 | 0.821 | 0.850 | 0.029 | Mann-Whitney U | 0.731 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | rules-only-coop-all | hit_round_limit | 39 | 40 | 0.641 | 0.675 | 0.034 | Fisher exact | 0.815 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-coop-all | score_ratio | 39 | 40 | 0.455 | 0.456 | 0.001 | Mann-Whitney U | 0.916 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-coop-all | success | 39 | 40 | 0.282 | 0.400 | 0.118 | Fisher exact | 0.344 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-coop-all | exit_rate | 39 | 40 | 0.551 | 0.600 | 0.049 | Mann-Whitney U | 0.500 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-coop-all | death_rate | 39 | 40 | 0.026 | 0.087 | 0.062 | Mann-Whitney U | 0.087 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-coop-all | gems_collected | 39 | 40 | 0.821 | 0.775 | -0.046 | Mann-Whitney U | 0.622 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-coop-all | hit_round_limit | 39 | 40 | 0.641 | 0.400 | -0.241 | Fisher exact | 0.043 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-inter | score_ratio | 39 | 19 | 0.455 | 0.539 | 0.084 | Mann-Whitney U | 0.319 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-inter | success | 39 | 19 | 0.282 | 0.421 | 0.139 | Fisher exact | 0.374 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-inter | exit_rate | 39 | 19 | 0.551 | 0.684 | 0.133 | Mann-Whitney U | 0.165 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-inter | death_rate | 39 | 19 | 0.026 | 0.000 | -0.026 | Mann-Whitney U | 0.332 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-inter | gems_collected | 39 | 19 | 0.821 | 0.947 | 0.127 | Mann-Whitney U | 0.197 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-inter | hit_round_limit | 39 | 19 | 0.641 | 0.579 | -0.062 | Fisher exact | 0.775 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-v19 | score_ratio | 39 | 40 | 0.455 | 0.519 | 0.064 | Mann-Whitney U | 0.400 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-v19 | success | 39 | 40 | 0.282 | 0.475 | 0.193 | Fisher exact | 0.105 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-v19 | exit_rate | 39 | 40 | 0.551 | 0.625 | 0.074 | Mann-Whitney U | 0.304 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-v19 | death_rate | 39 | 40 | 0.026 | 0.075 | 0.049 | Mann-Whitney U | 0.151 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-v19 | gems_collected | 39 | 40 | 0.821 | 0.875 | 0.054 | Mann-Whitney U | 0.508 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | none | learned-v19 | hit_round_limit | 39 | 40 | 0.641 | 0.325 | -0.316 | Fisher exact | 0.007 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | score_ratio | 40 | 40 | 0.500 | 0.456 | -0.044 | Mann-Whitney U | 0.729 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | success | 40 | 40 | 0.300 | 0.400 | 0.100 | Fisher exact | 0.482 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | exit_rate | 40 | 40 | 0.625 | 0.600 | -0.025 | Mann-Whitney U | 0.936 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | death_rate | 40 | 40 | 0.000 | 0.087 | 0.087 | Mann-Whitney U | 0.006 | 0.957 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | gems_collected | 40 | 40 | 0.850 | 0.775 | -0.075 | Mann-Whitney U | 0.397 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | hit_round_limit | 40 | 40 | 0.675 | 0.400 | -0.275 | Fisher exact | 0.024 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | score_ratio | 40 | 19 | 0.500 | 0.539 | 0.039 | Mann-Whitney U | 0.539 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | success | 40 | 19 | 0.300 | 0.421 | 0.121 | Fisher exact | 0.390 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | exit_rate | 40 | 19 | 0.625 | 0.684 | 0.059 | Mann-Whitney U | 0.421 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | death_rate | 40 | 19 | 0.000 | 0.000 | 0.000 | Mann-Whitney U | 1.000 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | gems_collected | 40 | 19 | 0.850 | 0.947 | 0.097 | Mann-Whitney U | 0.291 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | hit_round_limit | 40 | 19 | 0.675 | 0.579 | -0.096 | Fisher exact | 0.564 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | score_ratio | 40 | 40 | 0.500 | 0.519 | 0.019 | Mann-Whitney U | 0.708 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | success | 40 | 40 | 0.300 | 0.475 | 0.175 | Fisher exact | 0.168 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | exit_rate | 40 | 40 | 0.625 | 0.625 | 0.000 | Mann-Whitney U | 0.716 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | death_rate | 40 | 40 | 0.000 | 0.075 | 0.075 | Mann-Whitney U | 0.012 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | gems_collected | 40 | 40 | 0.850 | 0.875 | 0.025 | Mann-Whitney U | 0.753 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | hit_round_limit | 40 | 40 | 0.675 | 0.325 | -0.350 | Fisher exact | 0.003 | 0.549 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-coop-all | learned-inter | score_ratio | 40 | 19 | 0.456 | 0.539 | 0.083 | Mann-Whitney U | 0.528 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-coop-all | learned-inter | success | 40 | 19 | 0.400 | 0.421 | 0.021 | Fisher exact | 1.000 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-coop-all | learned-inter | exit_rate | 40 | 19 | 0.600 | 0.684 | 0.084 | Mann-Whitney U | 0.485 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-coop-all | learned-inter | death_rate | 40 | 19 | 0.087 | 0.000 | -0.087 | Mann-Whitney U | 0.056 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-coop-all | learned-inter | gems_collected | 40 | 19 | 0.775 | 0.947 | 0.172 | Mann-Whitney U | 0.105 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-coop-all | learned-inter | hit_round_limit | 40 | 19 | 0.400 | 0.579 | 0.179 | Fisher exact | 0.266 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-coop-all | learned-v19 | score_ratio | 40 | 40 | 0.456 | 0.519 | 0.063 | Mann-Whitney U | 0.521 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-coop-all | learned-v19 | success | 40 | 40 | 0.400 | 0.475 | 0.075 | Fisher exact | 0.652 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-coop-all | learned-v19 | exit_rate | 40 | 40 | 0.600 | 0.625 | 0.025 | Mann-Whitney U | 0.713 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-coop-all | learned-v19 | death_rate | 40 | 40 | 0.087 | 0.075 | -0.012 | Mann-Whitney U | 0.769 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-coop-all | learned-v19 | gems_collected | 40 | 40 | 0.775 | 0.875 | 0.100 | Mann-Whitney U | 0.245 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-coop-all | learned-v19 | hit_round_limit | 40 | 40 | 0.400 | 0.325 | -0.075 | Fisher exact | 0.642 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-inter | learned-v19 | score_ratio | 19 | 40 | 0.539 | 0.519 | -0.021 | Mann-Whitney U | 0.987 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-inter | learned-v19 | success | 19 | 40 | 0.421 | 0.475 | 0.054 | Fisher exact | 0.784 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-inter | learned-v19 | exit_rate | 19 | 40 | 0.684 | 0.625 | -0.059 | Mann-Whitney U | 0.751 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-inter | learned-v19 | death_rate | 19 | 40 | 0.000 | 0.075 | 0.075 | Mann-Whitney U | 0.080 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-inter | learned-v19 | gems_collected | 19 | 40 | 0.947 | 0.875 | -0.072 | Mann-Whitney U | 0.403 | 1.000 |
| 2A2L1G_interdependent | gpt-oss 120b | learned-inter | learned-v19 | hit_round_limit | 19 | 40 | 0.579 | 0.325 | -0.254 | Fisher exact | 0.090 | 1.000 |


`p_holm`: Holm correction across every memory-evaluation test of the same model. Figures: `memory/memory_eval_<model>.png`, numbers per configuration in `memory/memory_eval_summary.csv`.

### Training curves

| memory_id | model | family | metric | episodes | spearman_rho | p_value |
| --- | --- | --- | --- | --- | --- | --- |
| learned | gpt-oss 120b | 2A1L1G_cooperative | score_ratio | 20 | 0.248 | 0.291 |
| learned | gpt-oss 120b | 2A1L1G_cooperative | success | 20 | 0.195 | 0.410 |
| learned-coop-all | gpt-oss 120b | 2A1L1G_cooperative | score_ratio | 20 | -0.466 | 0.038 |
| learned-coop-all | gpt-oss 120b | 2A1L1G_cooperative | success | 20 | 0.020 | 0.934 |
| learned-inter | gpt-oss 120b | 2A2L1G_interdependent | score_ratio | 20 | 0.035 | 0.883 |
| learned-inter | gpt-oss 120b | 2A2L1G_interdependent | success | 20 | 0.235 | 0.318 |


Spearman ρ between the play order and the outcome. The order also changes the map and the configuration, so this is descriptive only. Figures: `memory/memory_training_<id>_<model>.png`.

## Output files

- `api_usage/`: API time, calls and tokens by configuration (+ CSV).
- `lle_outcomes/`: outcome metrics by configuration, deaths vs gems, round-limit analyses, outcome breakdowns.
- `overall/`: world-type comparison.
- `comparisons/`: comparisons 1–3.
- `history_rounds/`: effect of the number of history rounds.
- `factor_effects/`: main effect of each option.
- `per_world/`: per-world difficulty heatmaps.
- `memory/`: cross-episode memory (coverage, frozen-memory evaluation, training curves).
- `stats/statistical_tests.csv`: every test, with Holm-adjusted p-values per analysis × model.
- `data/runs_clean.csv`: one row per run after cleaning (input to everything above).
