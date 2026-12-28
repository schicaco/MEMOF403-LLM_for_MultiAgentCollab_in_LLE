# Memory evaluation: details

Generated 2026-12-28 18:38 by `tests/analysis/analyse_results_memory.py`. 418 completed eval runs (2 failed runs excluded). See the script's docstring for the definitions.

## History check

Conditions can only be compared if their agents saw the same number of past rounds.

| family | model | memory_id | past_rounds | round_limit | config | worlds | runs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G cooperative | gpt-oss 120b | learned | 5 | 20 | Act+Com | 5 | 40 |
| 2A1L1G cooperative | gpt-oss 120b | learned-v10 | 5 | 20 | Act+Com | 5 | 20 |
| 2A1L1G cooperative | gpt-oss 120b | learned-v5 | 5 | 20 | Act+Com | 5 | 20 |
| 2A1L1G cooperative | gpt-oss 120b | none | 5 | 20 | Act+Com | 5 | 40 |
| 2A1L1G cooperative | gpt-oss 120b | offline-pairs-coop | 5 | 20 | Act+Com | 5 | 40 |
| 2A1L1G cooperative | gpt-oss 120b | offline-single-coop | 5 | 20 | Act+Com | 5 | 40 |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | 5 | 20 | Act+Com | 5 | 40 |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | 2 | 20 | Act+Com | 10 | 40 |
| 2A2L1G interdependent | gpt-oss 120b | learned-inter | 2 | 20 | Act+Com | 5 | 19 |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | 2 | 20 | Act+Com | 10 | 40 |
| 2A2L1G interdependent | gpt-oss 120b | none | 2 | 20 | Act+Com | 10 | 39 |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | 2 | 20 | Act+Com | 10 | 40 |

## Corrected score

Runs whose recorded score was one point too low (gem collected on a beam of the collector's colour), and the mean score ratio before and after the correction.

| family | memory_id | runs | runs_corrected | score_ratio_recorded | score_ratio_corrected |
| --- | --- | --- | --- | --- | --- |
| 2A1L1G cooperative | learned | 40 | 8 | 0.762 | 0.812 |
| 2A1L1G cooperative | learned-v10 | 20 | 2 | 0.575 | 0.600 |
| 2A1L1G cooperative | learned-v5 | 20 | 4 | 0.700 | 0.750 |
| 2A1L1G cooperative | none | 40 | 8 | 0.556 | 0.606 |
| 2A1L1G cooperative | offline-pairs-coop | 40 | 8 | 0.725 | 0.775 |
| 2A1L1G cooperative | offline-single-coop | 40 | 6 | 0.637 | 0.675 |
| 2A1L1G cooperative | rules-only | 40 | 5 | 0.519 | 0.550 |
| 2A2L1G interdependent | learned-coop-all | 40 | 15 | 0.456 | 0.550 |
| 2A2L1G interdependent | learned-inter | 19 | 11 | 0.539 | 0.684 |
| 2A2L1G interdependent | learned-v19 | 40 | 15 | 0.519 | 0.613 |
| 2A2L1G interdependent | none | 39 | 13 | 0.455 | 0.538 |
| 2A2L1G interdependent | rules-only-coop-all | 40 | 16 | 0.500 | 0.600 |

## Outcomes

Difference B − A with a 95 % cluster-bootstrap interval (maps resampled). `p_holm`: Holm over every test of this script for the model. `maps B>A / = / <`: on how many maps B's mean is higher, equal, lower. `wilcoxon_p`: signed-rank test over the per-map differences. Rows whose A is a memory trained on another family and B one trained on this family are the in-domain vs transferred comparison.

| family | model | condition_a | condition_b | metric | n_a | n_b | mean_a | mean_b | diff | ci_low | ci_high | p_boot | p_holm | maps B>A / = / < | wilcoxon_p | history |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Score / max score (corrected) | 40 | 40 | 0.606 | 0.550 | -0.056 | -0.163 | 0.044 | 0.313 | 1.000 | 2 / 0 / 3 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Success rate | 40 | 40 | 0.275 | 0.225 | -0.050 | -0.100 | 0.000 | 0.147 | 1.000 | 0 / 3 / 2 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Exit rate | 40 | 40 | 0.613 | 0.613 | 0.000 | -0.050 | 0.050 | 1.000 | 1.000 | 2 / 1 / 2 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Share of gems collected | 40 | 40 | 0.950 | 0.750 | -0.200 | -0.525 | 0.050 | 0.170 | 1.000 | 1 / 2 / 2 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Share of agents that died | 40 | 40 | 0.013 | 0.000 | -0.013 | -0.037 | 0.000 | 0.650 | 1.000 | 0 / 4 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Round-limit rate | 40 | 40 | 0.675 | 0.775 | 0.100 | 0.050 | 0.125 | 0.001 | 0.238 | 4 / 1 / 0 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Rounds played | 40 | 40 | 17.400 | 18.825 | 1.425 | 0.550 | 2.350 | 0.000 | 0.085 | 4 / 1 / 0 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Score / max score (corrected) | 40 | 40 | 0.606 | 0.812 | 0.206 | 0.113 | 0.294 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Success rate | 40 | 40 | 0.275 | 0.800 | 0.525 | 0.425 | 0.625 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Exit rate | 40 | 40 | 0.613 | 0.850 | 0.237 | 0.150 | 0.300 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Share of gems collected | 40 | 40 | 0.950 | 0.775 | -0.175 | -0.375 | 0.000 | 0.146 | 1.000 | 0 / 3 / 2 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Share of agents that died | 40 | 40 | 0.013 | 0.013 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 | 0 / 5 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Round-limit rate | 40 | 40 | 0.675 | 0.100 | -0.575 | -0.700 | -0.400 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Rounds played | 40 | 40 | 17.400 | 10.725 | -6.675 | -8.350 | -4.750 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Score / max score (corrected) | 40 | 20 | 0.606 | 0.600 | -0.006 | -0.144 | 0.131 | 0.931 | 1.000 | 2 / 0 / 3 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Success rate | 40 | 20 | 0.275 | 0.500 | 0.225 | 0.050 | 0.400 | 0.021 | 1.000 | 3 / 2 / 0 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Exit rate | 40 | 20 | 0.613 | 0.675 | 0.062 | -0.075 | 0.200 | 0.491 | 1.000 | 2 / 1 / 2 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Share of gems collected | 40 | 20 | 0.950 | 0.650 | -0.300 | -0.425 | -0.150 | 0.001 | 0.164 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Share of agents that died | 40 | 20 | 0.013 | 0.050 | 0.038 | -0.025 | 0.100 | 0.362 | 1.000 | 2 / 2 / 1 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Round-limit rate | 40 | 20 | 0.675 | 0.300 | -0.375 | -0.600 | -0.150 | 0.000 | 0.000 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Rounds played | 40 | 20 | 17.400 | 12.550 | -4.850 | -7.825 | -2.075 | 0.001 | 0.238 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Score / max score (corrected) | 40 | 20 | 0.606 | 0.750 | 0.144 | 0.006 | 0.325 | 0.020 | 1.000 | 3 / 2 / 0 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Success rate | 40 | 20 | 0.275 | 0.700 | 0.425 | 0.150 | 0.700 | 0.001 | 0.164 | 4 / 1 / 0 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Exit rate | 40 | 20 | 0.613 | 0.825 | 0.212 | 0.050 | 0.375 | 0.016 | 1.000 | 3 / 2 / 0 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Share of gems collected | 40 | 20 | 0.950 | 0.700 | -0.250 | -0.575 | 0.050 | 0.144 | 1.000 | 1 / 2 / 2 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Share of agents that died | 40 | 20 | 0.013 | 0.025 | 0.013 | -0.037 | 0.075 | 0.881 | 1.000 | 1 / 3 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Round-limit rate | 40 | 20 | 0.675 | 0.200 | -0.475 | -0.725 | -0.200 | 0.000 | 0.000 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Rounds played | 40 | 20 | 17.400 | 12.200 | -5.200 | -7.650 | -2.400 | 0.000 | 0.000 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Score / max score (corrected) | 40 | 40 | 0.606 | 0.775 | 0.169 | 0.125 | 0.244 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Success rate | 40 | 40 | 0.275 | 0.750 | 0.475 | 0.325 | 0.625 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Exit rate | 40 | 40 | 0.613 | 0.838 | 0.225 | 0.150 | 0.300 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Share of gems collected | 40 | 40 | 0.950 | 0.700 | -0.250 | -0.500 | 0.000 | 0.157 | 1.000 | 0 / 3 / 2 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Share of agents that died | 40 | 40 | 0.013 | 0.013 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 | 0 / 5 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Round-limit rate | 40 | 40 | 0.675 | 0.175 | -0.500 | -0.675 | -0.325 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Rounds played | 40 | 40 | 17.400 | 12.125 | -5.275 | -7.125 | -3.400 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Score / max score (corrected) | 40 | 40 | 0.606 | 0.675 | 0.069 | -0.037 | 0.169 | 0.229 | 1.000 | 3 / 0 / 2 | 0.438 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Success rate | 40 | 40 | 0.275 | 0.600 | 0.325 | 0.150 | 0.525 | 0.000 | 0.085 | 4 / 1 / 0 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Exit rate | 40 | 40 | 0.613 | 0.738 | 0.125 | 0.012 | 0.237 | 0.029 | 1.000 | 4 / 0 / 1 | 0.188 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Share of gems collected | 40 | 40 | 0.950 | 0.675 | -0.275 | -0.400 | -0.150 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Share of agents that died | 40 | 40 | 0.013 | 0.025 | 0.013 | 0.000 | 0.038 | 0.640 | 1.000 | 1 / 4 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Round-limit rate | 40 | 40 | 0.675 | 0.275 | -0.400 | -0.600 | -0.175 | 0.000 | 0.085 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Rounds played | 40 | 40 | 17.400 | 13.125 | -4.275 | -5.925 | -2.375 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Score / max score (corrected) | 40 | 40 | 0.550 | 0.812 | 0.262 | 0.156 | 0.369 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Success rate | 40 | 40 | 0.225 | 0.800 | 0.575 | 0.450 | 0.675 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Exit rate | 40 | 40 | 0.613 | 0.850 | 0.237 | 0.175 | 0.300 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Share of gems collected | 40 | 40 | 0.750 | 0.775 | 0.025 | -0.200 | 0.250 | 0.891 | 1.000 | 2 / 1 / 2 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Share of agents that died | 40 | 40 | 0.000 | 0.013 | 0.013 | 0.000 | 0.037 | 0.643 | 1.000 | 1 / 4 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Round-limit rate | 40 | 40 | 0.775 | 0.100 | -0.675 | -0.800 | -0.525 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Rounds played | 40 | 40 | 18.825 | 10.725 | -8.100 | -9.650 | -6.550 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Score / max score (corrected) | 40 | 20 | 0.550 | 0.600 | 0.050 | -0.081 | 0.181 | 0.631 | 1.000 | 3 / 0 / 2 | 0.375 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Success rate | 40 | 20 | 0.225 | 0.500 | 0.275 | 0.100 | 0.475 | 0.000 | 0.085 | 4 / 1 / 0 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Exit rate | 40 | 20 | 0.613 | 0.675 | 0.062 | -0.088 | 0.213 | 0.498 | 1.000 | 3 / 0 / 2 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Share of gems collected | 40 | 20 | 0.750 | 0.650 | -0.100 | -0.350 | 0.175 | 0.496 | 1.000 | 1 / 1 / 3 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Share of agents that died | 40 | 20 | 0.000 | 0.050 | 0.050 | 0.000 | 0.100 | 0.146 | 1.000 | 2 / 3 / 0 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Round-limit rate | 40 | 20 | 0.775 | 0.300 | -0.475 | -0.725 | -0.225 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Rounds played | 40 | 20 | 18.825 | 12.550 | -6.275 | -9.200 | -3.125 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Score / max score (corrected) | 40 | 20 | 0.550 | 0.750 | 0.200 | 0.044 | 0.369 | 0.001 | 0.164 | 4 / 1 / 0 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Success rate | 40 | 20 | 0.225 | 0.700 | 0.475 | 0.175 | 0.775 | 0.000 | 0.085 | 4 / 1 / 0 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Exit rate | 40 | 20 | 0.613 | 0.825 | 0.212 | 0.037 | 0.387 | 0.025 | 1.000 | 3 / 1 / 1 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Share of gems collected | 40 | 20 | 0.750 | 0.700 | -0.050 | -0.425 | 0.225 | 0.866 | 1.000 | 2 / 2 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Share of agents that died | 40 | 20 | 0.000 | 0.025 | 0.025 | 0.000 | 0.075 | 0.674 | 1.000 | 1 / 4 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Round-limit rate | 40 | 20 | 0.775 | 0.200 | -0.575 | -0.850 | -0.250 | 0.001 | 0.164 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Rounds played | 40 | 20 | 18.825 | 12.200 | -6.625 | -9.250 | -3.075 | 0.000 | 0.085 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Score / max score (corrected) | 40 | 40 | 0.550 | 0.775 | 0.225 | 0.144 | 0.325 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Success rate | 40 | 40 | 0.225 | 0.750 | 0.525 | 0.325 | 0.725 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Exit rate | 40 | 40 | 0.613 | 0.838 | 0.225 | 0.125 | 0.325 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Share of gems collected | 40 | 40 | 0.750 | 0.700 | -0.050 | -0.375 | 0.225 | 0.841 | 1.000 | 2 / 1 / 2 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Share of agents that died | 40 | 40 | 0.000 | 0.013 | 0.013 | 0.000 | 0.037 | 0.658 | 1.000 | 1 / 4 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Round-limit rate | 40 | 40 | 0.775 | 0.175 | -0.600 | -0.800 | -0.375 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Rounds played | 40 | 40 | 18.825 | 12.125 | -6.700 | -8.550 | -4.450 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Score / max score (corrected) | 40 | 40 | 0.550 | 0.675 | 0.125 | 0.000 | 0.231 | 0.078 | 1.000 | 4 / 0 / 1 | 0.188 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Success rate | 40 | 40 | 0.225 | 0.600 | 0.375 | 0.150 | 0.600 | 0.001 | 0.164 | 4 / 1 / 0 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Exit rate | 40 | 40 | 0.613 | 0.738 | 0.125 | -0.025 | 0.275 | 0.068 | 1.000 | 4 / 0 / 1 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Share of gems collected | 40 | 40 | 0.750 | 0.675 | -0.075 | -0.275 | 0.125 | 0.545 | 1.000 | 2 / 0 / 3 | 0.688 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Share of agents that died | 40 | 40 | 0.000 | 0.025 | 0.025 | 0.000 | 0.050 | 0.154 | 1.000 | 2 / 3 / 0 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Round-limit rate | 40 | 40 | 0.775 | 0.275 | -0.500 | -0.725 | -0.275 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Rounds played | 40 | 40 | 18.825 | 13.125 | -5.700 | -7.300 | -3.900 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Score / max score (corrected) | 39 | 40 | 0.538 | 0.600 | 0.062 | -0.050 | 0.170 | 0.302 | 1.000 | 5 / 3 / 2 | 0.281 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Success rate | 39 | 40 | 0.282 | 0.300 | 0.018 | -0.150 | 0.225 | 0.944 | 1.000 | 1 / 8 / 1 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Exit rate | 39 | 40 | 0.551 | 0.625 | 0.074 | -0.045 | 0.200 | 0.258 | 1.000 | 4 / 4 / 2 | 0.312 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Share of gems collected | 39 | 40 | 0.821 | 0.850 | 0.029 | -0.105 | 0.175 | 0.700 | 1.000 | 3 / 5 / 2 | 0.750 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Share of agents that died | 39 | 40 | 0.026 | 0.000 | -0.026 | -0.062 | 0.000 | 0.211 | 1.000 | 0 / 8 / 2 | 0.500 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Round-limit rate | 39 | 40 | 0.641 | 0.675 | 0.034 | -0.192 | 0.216 | 0.732 | 1.000 | 4 / 4 / 2 | 0.781 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Rounds played | 39 | 40 | 18.103 | 18.050 | -0.053 | -2.466 | 1.850 | 0.991 | 1.000 | 5 / 3 / 2 | 0.891 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Score / max score (corrected) | 39 | 40 | 0.538 | 0.550 | 0.012 | -0.152 | 0.169 | 0.892 | 1.000 | 5 / 1 / 4 | 0.809 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Success rate | 39 | 40 | 0.282 | 0.400 | 0.118 | -0.100 | 0.325 | 0.297 | 1.000 | 5 / 3 / 2 | 0.406 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Exit rate | 39 | 40 | 0.551 | 0.600 | 0.049 | -0.118 | 0.213 | 0.613 | 1.000 | 5 / 1 / 4 | 0.652 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Share of gems collected | 39 | 40 | 0.821 | 0.775 | -0.046 | -0.247 | 0.116 | 0.734 | 1.000 | 3 / 5 / 2 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Share of agents that died | 39 | 40 | 0.026 | 0.087 | 0.062 | -0.001 | 0.125 | 0.075 | 1.000 | 5 / 4 / 1 | 0.188 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Round-limit rate | 39 | 40 | 0.641 | 0.400 | -0.241 | -0.473 | -0.047 | 0.014 | 1.000 | 1 / 3 / 6 | 0.078 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Rounds played | 39 | 40 | 18.103 | 15.675 | -2.428 | -5.061 | -0.059 | 0.044 | 1.000 | 4 / 0 / 6 | 0.100 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-inter | Score / max score (corrected) | 20 | 19 | 0.550 | 0.684 | 0.134 | -0.025 | 0.300 | 0.130 | 1.000 | 4 / 0 / 1 | 0.312 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-inter | Success rate | 20 | 19 | 0.300 | 0.421 | 0.121 | -0.121 | 0.450 | 0.529 | 1.000 | 2 / 2 / 1 | 0.750 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-inter | Exit rate | 20 | 19 | 0.550 | 0.684 | 0.134 | -0.089 | 0.328 | 0.218 | 1.000 | 3 / 1 / 1 | 0.375 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-inter | Share of gems collected | 20 | 19 | 0.850 | 0.947 | 0.097 | -0.100 | 0.301 | 0.524 | 1.000 | 2 / 2 / 1 | 0.750 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-inter | Share of agents that died | 20 | 19 | 0.025 | 0.000 | -0.025 | -0.075 | 0.000 | 0.662 | 1.000 | 0 / 4 / 1 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-inter | Round-limit rate | 20 | 19 | 0.600 | 0.579 | -0.021 | -0.400 | 0.229 | 0.922 | 1.000 | 3 / 1 / 1 | 0.875 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-inter | Rounds played | 20 | 19 | 18.000 | 17.474 | -0.526 | -4.300 | 2.165 | 0.699 | 1.000 | 3 / 1 / 1 | 0.875 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Score / max score (corrected) | 39 | 40 | 0.538 | 0.613 | 0.074 | -0.128 | 0.250 | 0.432 | 1.000 | 6 / 1 / 3 | 0.379 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Success rate | 39 | 40 | 0.282 | 0.475 | 0.193 | -0.140 | 0.523 | 0.270 | 1.000 | 5 / 2 / 3 | 0.344 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Exit rate | 39 | 40 | 0.551 | 0.625 | 0.074 | -0.125 | 0.253 | 0.469 | 1.000 | 6 / 1 / 3 | 0.535 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Share of gems collected | 39 | 40 | 0.821 | 0.875 | 0.054 | -0.030 | 0.150 | 0.185 | 1.000 | 3 / 7 / 0 | 0.250 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Share of agents that died | 39 | 40 | 0.026 | 0.075 | 0.049 | -0.003 | 0.100 | 0.107 | 1.000 | 5 / 4 / 1 | 0.219 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Round-limit rate | 39 | 40 | 0.641 | 0.325 | -0.316 | -0.647 | 0.043 | 0.086 | 1.000 | 2 / 2 / 6 | 0.148 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Rounds played | 39 | 40 | 18.103 | 14.950 | -3.153 | -5.755 | -0.525 | 0.020 | 1.000 | 3 / 0 / 7 | 0.090 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Score / max score (corrected) | 40 | 40 | 0.600 | 0.550 | -0.050 | -0.150 | 0.050 | 0.361 | 1.000 | 3 / 1 / 6 | 0.402 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Success rate | 40 | 40 | 0.300 | 0.400 | 0.100 | -0.025 | 0.225 | 0.156 | 1.000 | 4 / 5 / 1 | 0.312 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Exit rate | 40 | 40 | 0.625 | 0.600 | -0.025 | -0.100 | 0.062 | 0.673 | 1.000 | 2 / 4 / 4 | 0.781 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Share of gems collected | 40 | 40 | 0.850 | 0.775 | -0.075 | -0.200 | 0.050 | 0.296 | 1.000 | 1 / 6 / 3 | 0.500 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Share of agents that died | 40 | 40 | 0.000 | 0.087 | 0.087 | 0.037 | 0.138 | 0.000 | 0.000 | 6 / 4 / 0 | 0.031 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Round-limit rate | 40 | 40 | 0.675 | 0.400 | -0.275 | -0.350 | -0.200 | 0.000 | 0.000 | 0 / 1 / 9 | 0.004 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Rounds played | 40 | 40 | 18.050 | 15.675 | -2.375 | -3.475 | -1.225 | 0.000 | 0.000 | 1 / 1 / 8 | 0.012 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | Score / max score (corrected) | 20 | 19 | 0.650 | 0.684 | 0.034 | 0.000 | 0.088 | 0.150 | 1.000 | 2 / 3 / 0 | 0.500 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | Success rate | 20 | 19 | 0.350 | 0.421 | 0.071 | 0.000 | 0.179 | 0.148 | 1.000 | 2 / 3 / 0 | 0.500 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | Exit rate | 20 | 19 | 0.650 | 0.684 | 0.034 | 0.000 | 0.115 | 0.652 | 1.000 | 1 / 4 / 0 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | Share of gems collected | 20 | 19 | 0.950 | 0.947 | -0.003 | -0.011 | 0.000 | 1.000 | 1.000 | 0 / 5 / 0 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | Share of agents that died | 20 | 19 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 | 0 / 5 / 0 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | Round-limit rate | 20 | 19 | 0.650 | 0.579 | -0.071 | -0.179 | 0.000 | 0.158 | 1.000 | 0 / 3 / 2 | 0.500 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | Rounds played | 20 | 19 | 17.800 | 17.474 | -0.326 | -1.324 | 0.300 | 0.648 | 1.000 | 2 / 2 / 1 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Score / max score (corrected) | 40 | 40 | 0.600 | 0.613 | 0.013 | -0.150 | 0.156 | 0.898 | 1.000 | 4 / 2 / 4 | 0.664 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Success rate | 40 | 40 | 0.300 | 0.475 | 0.175 | -0.100 | 0.425 | 0.242 | 1.000 | 6 / 2 / 2 | 0.273 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Exit rate | 40 | 40 | 0.625 | 0.625 | 0.000 | -0.162 | 0.150 | 1.000 | 1.000 | 4 / 2 / 4 | 0.977 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Share of gems collected | 40 | 40 | 0.850 | 0.875 | 0.025 | -0.050 | 0.100 | 0.779 | 1.000 | 2 / 7 / 1 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Share of agents that died | 40 | 40 | 0.000 | 0.075 | 0.075 | 0.037 | 0.113 | 0.000 | 0.000 | 6 / 4 / 0 | 0.031 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Round-limit rate | 40 | 40 | 0.675 | 0.325 | -0.350 | -0.600 | -0.075 | 0.016 | 1.000 | 2 / 0 / 8 | 0.055 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Rounds played | 40 | 40 | 18.050 | 14.950 | -3.100 | -4.751 | -1.425 | 0.000 | 0.000 | 1 / 1 / 8 | 0.012 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | learned-inter | Score / max score (corrected) | 20 | 19 | 0.625 | 0.684 | 0.059 | -0.135 | 0.244 | 0.590 | 1.000 | 3 / 0 / 2 | 0.500 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | learned-inter | Success rate | 20 | 19 | 0.500 | 0.421 | -0.079 | -0.300 | 0.172 | 0.613 | 1.000 | 2 / 1 / 2 | 0.750 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | learned-inter | Exit rate | 20 | 19 | 0.675 | 0.684 | 0.009 | -0.150 | 0.158 | 0.911 | 1.000 | 3 / 0 / 2 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | learned-inter | Share of gems collected | 20 | 19 | 0.800 | 0.947 | 0.147 | 0.000 | 0.342 | 0.151 | 1.000 | 2 / 3 / 0 | 0.500 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | learned-inter | Share of agents that died | 20 | 19 | 0.075 | 0.000 | -0.075 | -0.125 | -0.025 | 0.018 | 1.000 | 0 / 2 / 3 | 0.250 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | learned-inter | Round-limit rate | 20 | 19 | 0.350 | 0.579 | 0.229 | 0.078 | 0.395 | 0.000 | 0.000 | 4 / 1 / 0 | 0.125 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | learned-inter | Rounds played | 20 | 19 | 15.650 | 17.474 | 1.824 | 0.666 | 2.982 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | learned-inter | Score / max score (corrected) | 20 | 19 | 0.675 | 0.684 | 0.009 | -0.162 | 0.181 | 0.922 | 1.000 | 3 / 0 / 2 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | learned-inter | Success rate | 20 | 19 | 0.500 | 0.421 | -0.079 | -0.345 | 0.203 | 0.578 | 1.000 | 1 / 2 / 2 | 0.750 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | learned-inter | Exit rate | 20 | 19 | 0.675 | 0.684 | 0.009 | -0.150 | 0.190 | 0.935 | 1.000 | 2 / 1 / 2 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | learned-inter | Share of gems collected | 20 | 19 | 0.950 | 0.947 | -0.003 | -0.150 | 0.150 | 0.887 | 1.000 | 1 / 3 / 1 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | learned-inter | Share of agents that died | 20 | 19 | 0.050 | 0.000 | -0.050 | -0.100 | 0.000 | 0.167 | 1.000 | 0 / 3 / 2 | 0.500 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | learned-inter | Round-limit rate | 20 | 19 | 0.400 | 0.579 | 0.179 | -0.129 | 0.400 | 0.250 | 1.000 | 4 / 0 / 1 | 0.500 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | learned-inter | Rounds played | 20 | 19 | 15.950 | 17.474 | 1.524 | -0.200 | 3.300 | 0.087 | 1.000 | 4 / 0 / 1 | 0.125 | same |

## Behaviour

From history.csv, over the LLM decisions only (canned exit replies skipped). `Messages that wait / ask to confirm` is a keyword proxy (`WAIT_RE` in the script).

| family | model | condition_a | condition_b | metric | n_a | n_b | mean_a | mean_b | diff | ci_low | ci_high | p_boot | p_holm | maps B>A / = / < | wilcoxon_p | history |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | STAY share | 40 | 40 | 0.550 | 0.649 | 0.100 | 0.041 | 0.167 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Longest STAY streak (rounds) | 40 | 40 | 10.725 | 14.200 | 3.475 | 1.675 | 5.275 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Blocked moves | 40 | 40 | 0.004 | 0.002 | -0.002 | -0.005 | 0.000 | 0.653 | 1.000 | 0 / 4 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Oscillation (A→B→A) | 39 | 40 | 0.114 | 0.123 | 0.010 | -0.047 | 0.066 | 0.708 | 1.000 | 3 / 0 / 2 | 0.812 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Messages that wait / ask to confirm | 40 | 40 | 0.585 | 0.632 | 0.047 | 0.006 | 0.100 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Round of the first exit | 36 | 40 | 6.583 | 5.850 | -0.733 | -2.447 | 0.747 | 0.392 | 1.000 | 1 / 0 / 4 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Round the last gem was collected | 38 | 30 | 4.158 | 4.000 | -0.158 | -0.850 | 0.858 | 0.757 | 1.000 | 2 / 1 / 2 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | STAY share | 40 | 40 | 0.550 | 0.290 | -0.260 | -0.334 | -0.198 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Longest STAY streak (rounds) | 40 | 40 | 10.725 | 4.025 | -6.700 | -8.625 | -4.725 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Blocked moves | 40 | 40 | 0.004 | 0.012 | 0.008 | 0.001 | 0.014 | 0.023 | 1.000 | 3 / 2 / 0 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Oscillation (A→B→A) | 39 | 39 | 0.114 | 0.093 | -0.020 | -0.056 | 0.006 | 0.171 | 1.000 | 1 / 1 / 3 | 0.375 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Messages that wait / ask to confirm | 40 | 40 | 0.585 | 0.702 | 0.116 | 0.067 | 0.176 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Round of the first exit | 36 | 28 | 6.583 | 7.357 | 0.774 | -0.750 | 2.045 | 0.370 | 1.000 | 3 / 0 / 2 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Round the last gem was collected | 38 | 31 | 4.158 | 5.258 | 1.100 | 0.017 | 2.277 | 0.037 | 1.000 | 4 / 0 / 1 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | STAY share | 40 | 20 | 0.550 | 0.373 | -0.177 | -0.319 | -0.027 | 0.014 | 1.000 | 1 / 0 / 4 | 0.188 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Longest STAY streak (rounds) | 40 | 20 | 10.725 | 6.300 | -4.425 | -8.700 | 0.025 | 0.058 | 1.000 | 2 / 0 / 3 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Blocked moves | 40 | 20 | 0.004 | 0.000 | -0.004 | -0.012 | 0.000 | 0.656 | 1.000 | 0 / 4 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Oscillation (A→B→A) | 39 | 20 | 0.114 | 0.124 | 0.010 | -0.094 | 0.109 | 0.855 | 1.000 | 3 / 0 / 2 | 0.812 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Messages that wait / ask to confirm | 40 | 20 | 0.585 | 0.704 | 0.119 | 0.028 | 0.251 | 0.001 | 0.164 | 4 / 0 / 1 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Round of the first exit | 36 | 14 | 6.583 | 6.429 | -0.155 | -1.309 | 1.018 | 0.638 | 1.000 | 1 / 0 / 4 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Round the last gem was collected | 38 | 13 | 4.158 | 4.769 | 0.611 | -1.026 | 2.421 | 0.521 | 1.000 | 2 / 1 / 2 | 0.875 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | STAY share | 40 | 20 | 0.550 | 0.373 | -0.176 | -0.272 | -0.052 | 0.006 | 1.000 | 1 / 0 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Longest STAY streak (rounds) | 40 | 20 | 10.725 | 5.950 | -4.775 | -8.275 | 0.200 | 0.077 | 1.000 | 1 / 0 / 4 | 0.188 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Blocked moves | 40 | 20 | 0.004 | 0.027 | 0.023 | 0.000 | 0.065 | 0.161 | 1.000 | 2 / 3 / 0 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Oscillation (A→B→A) | 39 | 20 | 0.114 | 0.079 | -0.035 | -0.118 | 0.040 | 0.431 | 1.000 | 2 / 0 / 3 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Messages that wait / ask to confirm | 40 | 20 | 0.585 | 0.720 | 0.134 | 0.105 | 0.167 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Round of the first exit | 36 | 16 | 6.583 | 7.312 | 0.729 | -0.761 | 2.533 | 0.380 | 1.000 | 2 / 1 / 2 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Round the last gem was collected | 38 | 14 | 4.158 | 4.714 | 0.556 | -1.002 | 2.987 | 0.626 | 1.000 | 2 / 1 / 2 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | STAY share | 40 | 40 | 0.550 | 0.364 | -0.186 | -0.285 | -0.087 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Longest STAY streak (rounds) | 40 | 40 | 10.725 | 5.425 | -5.300 | -8.375 | -2.000 | 0.003 | 0.624 | 1 / 0 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Blocked moves | 40 | 40 | 0.004 | 0.022 | 0.018 | 0.003 | 0.036 | 0.017 | 1.000 | 3 / 2 / 0 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Oscillation (A→B→A) | 39 | 38 | 0.114 | 0.069 | -0.045 | -0.108 | 0.030 | 0.227 | 1.000 | 1 / 0 / 4 | 0.438 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Messages that wait / ask to confirm | 40 | 40 | 0.585 | 0.685 | 0.100 | 0.031 | 0.186 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Round of the first exit | 36 | 32 | 6.583 | 7.375 | 0.792 | -0.153 | 1.665 | 0.144 | 1.000 | 4 / 0 / 1 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Round the last gem was collected | 38 | 28 | 4.158 | 5.214 | 1.056 | 0.176 | 2.587 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | STAY share | 40 | 40 | 0.550 | 0.394 | -0.156 | -0.247 | -0.063 | 0.000 | 0.000 | 1 / 0 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Longest STAY streak (rounds) | 40 | 40 | 10.725 | 5.525 | -5.200 | -7.400 | -2.925 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Blocked moves | 40 | 39 | 0.004 | 0.012 | 0.008 | -0.005 | 0.029 | 0.650 | 1.000 | 1 / 3 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Oscillation (A→B→A) | 39 | 39 | 0.114 | 0.172 | 0.058 | 0.006 | 0.128 | 0.029 | 1.000 | 3 / 0 / 2 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Messages that wait / ask to confirm | 40 | 40 | 0.585 | 0.722 | 0.137 | 0.080 | 0.183 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Round of the first exit | 36 | 33 | 6.583 | 7.121 | 0.538 | -0.232 | 1.316 | 0.208 | 1.000 | 3 / 0 / 2 | 0.438 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Round the last gem was collected | 38 | 27 | 4.158 | 5.963 | 1.805 | 0.628 | 3.014 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | STAY share | 40 | 40 | 0.649 | 0.290 | -0.359 | -0.416 | -0.291 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Longest STAY streak (rounds) | 40 | 40 | 14.200 | 4.025 | -10.175 | -12.325 | -7.975 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Blocked moves | 40 | 40 | 0.002 | 0.012 | 0.009 | 0.003 | 0.016 | 0.017 | 1.000 | 3 / 2 / 0 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Oscillation (A→B→A) | 40 | 39 | 0.123 | 0.093 | -0.030 | -0.065 | -0.002 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Messages that wait / ask to confirm | 40 | 40 | 0.632 | 0.702 | 0.069 | 0.054 | 0.085 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Round of the first exit | 40 | 28 | 5.850 | 7.357 | 1.507 | -0.608 | 2.729 | 0.132 | 1.000 | 4 / 0 / 1 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Round the last gem was collected | 30 | 31 | 4.000 | 5.258 | 1.258 | 0.552 | 2.263 | 0.002 | 0.314 | 3 / 1 / 1 | 0.875 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | STAY share | 40 | 20 | 0.649 | 0.373 | -0.276 | -0.392 | -0.166 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Longest STAY streak (rounds) | 40 | 20 | 14.200 | 6.300 | -7.900 | -10.975 | -4.950 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Blocked moves | 40 | 20 | 0.002 | 0.000 | -0.002 | -0.007 | 0.000 | 0.660 | 1.000 | 0 / 4 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Oscillation (A→B→A) | 40 | 20 | 0.123 | 0.124 | 0.001 | -0.125 | 0.113 | 0.931 | 1.000 | 2 / 0 / 3 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Messages that wait / ask to confirm | 40 | 20 | 0.632 | 0.704 | 0.072 | -0.011 | 0.164 | 0.101 | 1.000 | 3 / 0 / 2 | 0.438 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Round of the first exit | 40 | 14 | 5.850 | 6.429 | 0.579 | -1.750 | 2.675 | 0.657 | 1.000 | 3 / 0 / 2 | 0.812 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Round the last gem was collected | 30 | 13 | 4.000 | 4.769 | 0.769 | -0.667 | 2.688 | 0.607 | 1.000 | 2 / 1 / 2 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | STAY share | 40 | 20 | 0.649 | 0.373 | -0.276 | -0.387 | -0.139 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Longest STAY streak (rounds) | 40 | 20 | 14.200 | 5.950 | -8.250 | -11.700 | -4.225 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Blocked moves | 40 | 20 | 0.002 | 0.027 | 0.025 | 0.000 | 0.067 | 0.150 | 1.000 | 2 / 3 / 0 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Oscillation (A→B→A) | 40 | 20 | 0.123 | 0.079 | -0.044 | -0.140 | 0.051 | 0.386 | 1.000 | 2 / 0 / 3 | 0.812 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Messages that wait / ask to confirm | 40 | 20 | 0.632 | 0.720 | 0.087 | 0.059 | 0.116 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Round of the first exit | 40 | 16 | 5.850 | 7.312 | 1.463 | -0.900 | 3.708 | 0.153 | 1.000 | 4 / 0 / 1 | 0.188 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Round the last gem was collected | 30 | 14 | 4.000 | 4.714 | 0.714 | -0.811 | 2.808 | 0.566 | 1.000 | 1 / 1 / 3 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | STAY share | 40 | 40 | 0.649 | 0.364 | -0.285 | -0.374 | -0.197 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Longest STAY streak (rounds) | 40 | 40 | 14.200 | 5.425 | -8.775 | -11.400 | -6.100 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Blocked moves | 40 | 40 | 0.002 | 0.022 | 0.020 | 0.003 | 0.038 | 0.019 | 1.000 | 3 / 2 / 0 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Oscillation (A→B→A) | 40 | 38 | 0.123 | 0.069 | -0.054 | -0.154 | 0.038 | 0.262 | 1.000 | 2 / 0 / 3 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Messages that wait / ask to confirm | 40 | 40 | 0.632 | 0.685 | 0.052 | 0.009 | 0.097 | 0.005 | 0.993 | 4 / 0 / 1 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Round of the first exit | 40 | 32 | 5.850 | 7.375 | 1.525 | -0.315 | 2.900 | 0.100 | 1.000 | 4 / 0 / 1 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Round the last gem was collected | 30 | 28 | 4.000 | 5.214 | 1.214 | 0.703 | 3.080 | 0.004 | 0.849 | 4 / 0 / 1 | 0.438 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | STAY share | 40 | 40 | 0.649 | 0.394 | -0.256 | -0.322 | -0.162 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Longest STAY streak (rounds) | 40 | 40 | 14.200 | 5.525 | -8.675 | -10.525 | -5.825 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Blocked moves | 40 | 39 | 0.002 | 0.012 | 0.010 | -0.000 | 0.030 | 0.634 | 1.000 | 1 / 3 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Oscillation (A→B→A) | 40 | 39 | 0.123 | 0.172 | 0.049 | -0.016 | 0.114 | 0.147 | 1.000 | 3 / 0 / 2 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Messages that wait / ask to confirm | 40 | 40 | 0.632 | 0.722 | 0.090 | 0.042 | 0.138 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Round of the first exit | 40 | 33 | 5.850 | 7.121 | 1.271 | -0.456 | 2.698 | 0.160 | 1.000 | 4 / 0 / 1 | 0.188 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Round the last gem was collected | 30 | 27 | 4.000 | 5.963 | 1.963 | 1.227 | 3.035 | 0.004 | 0.776 | 4 / 0 / 1 | 0.625 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | STAY share | 39 | 40 | 0.466 | 0.400 | -0.066 | -0.154 | 0.009 | 0.094 | 1.000 | 4 / 0 / 6 | 0.275 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Longest STAY streak (rounds) | 39 | 40 | 8.308 | 8.175 | -0.133 | -2.451 | 2.008 | 0.898 | 1.000 | 5 / 0 / 5 | 0.945 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Blocked moves | 39 | 40 | 0.003 | 0.000 | -0.003 | -0.010 | 0.000 | 0.694 | 1.000 | 0 / 9 / 1 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Oscillation (A→B→A) | 39 | 39 | 0.124 | 0.115 | -0.009 | -0.066 | 0.047 | 0.798 | 1.000 | 5 / 0 / 5 | 0.922 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Messages that wait / ask to confirm | 39 | 40 | 0.624 | 0.776 | 0.152 | 0.046 | 0.242 | 0.005 | 0.993 | 9 / 0 / 1 | 0.037 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Round of the first exit | 32 | 36 | 10.000 | 9.833 | -0.167 | -2.118 | 1.424 | 0.828 | 1.000 | 6 / 0 / 4 | 0.539 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Round the last gem was collected | 32 | 34 | 3.719 | 4.941 | 1.222 | -0.072 | 2.434 | 0.076 | 1.000 | 4 / 3 / 2 | 0.344 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | STAY share | 39 | 40 | 0.466 | 0.359 | -0.106 | -0.221 | 0.016 | 0.083 | 1.000 | 3 / 0 / 7 | 0.105 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Longest STAY streak (rounds) | 39 | 40 | 8.308 | 5.600 | -2.708 | -5.154 | -0.403 | 0.024 | 1.000 | 4 / 0 / 6 | 0.125 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Blocked moves | 39 | 40 | 0.003 | 0.008 | 0.005 | 0.000 | 0.011 | 0.060 | 1.000 | 3 / 7 / 0 | 0.250 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Oscillation (A→B→A) | 39 | 39 | 0.124 | 0.165 | 0.040 | -0.016 | 0.088 | 0.142 | 1.000 | 8 / 0 / 2 | 0.193 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Messages that wait / ask to confirm | 39 | 40 | 0.624 | 0.844 | 0.220 | 0.157 | 0.286 | 0.000 | 0.000 | 10 / 0 / 0 | 0.002 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Round of the first exit | 32 | 23 | 10.000 | 10.913 | 0.913 | -0.979 | 3.069 | 0.398 | 1.000 | 5 / 1 / 4 | 0.820 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Round the last gem was collected | 32 | 30 | 3.719 | 4.600 | 0.881 | -0.116 | 2.238 | 0.092 | 1.000 | 3 / 3 / 3 | 0.438 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-inter | STAY share | 20 | 19 | 0.469 | 0.380 | -0.089 | -0.267 | 0.065 | 0.302 | 1.000 | 2 / 0 / 3 | 0.625 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-inter | Longest STAY streak (rounds) | 20 | 19 | 8.050 | 5.947 | -2.103 | -4.950 | 0.489 | 0.130 | 1.000 | 2 / 0 / 3 | 0.312 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-inter | Blocked moves | 20 | 19 | 0.000 | 0.012 | 0.012 | 0.000 | 0.030 | 0.146 | 1.000 | 2 / 3 / 0 | 0.500 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-inter | Oscillation (A→B→A) | 20 | 19 | 0.158 | 0.183 | 0.025 | -0.103 | 0.134 | 0.662 | 1.000 | 3 / 0 / 2 | 0.812 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-inter | Messages that wait / ask to confirm | 20 | 19 | 0.623 | 0.886 | 0.262 | 0.115 | 0.389 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-inter | Round of the first exit | 16 | 16 | 8.938 | 9.750 | 0.812 | -2.293 | 3.223 | 0.621 | 1.000 | 3 / 0 / 2 | 0.812 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-inter | Round the last gem was collected | 17 | 18 | 3.941 | 5.056 | 1.114 | 0.079 | 2.500 | 0.016 | 1.000 | 3 / 2 / 0 | 0.250 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | STAY share | 39 | 40 | 0.466 | 0.317 | -0.148 | -0.281 | -0.008 | 0.039 | 1.000 | 3 / 0 / 7 | 0.027 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Longest STAY streak (rounds) | 39 | 40 | 8.308 | 4.475 | -3.833 | -6.387 | -1.000 | 0.009 | 1.000 | 3 / 0 / 7 | 0.027 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Blocked moves | 39 | 40 | 0.003 | 0.014 | 0.011 | 0.002 | 0.020 | 0.015 | 1.000 | 4 / 6 / 0 | 0.125 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Oscillation (A→B→A) | 39 | 39 | 0.124 | 0.124 | -0.000 | -0.057 | 0.049 | 0.992 | 1.000 | 6 / 0 / 4 | 0.770 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Messages that wait / ask to confirm | 39 | 40 | 0.624 | 0.727 | 0.104 | 0.023 | 0.169 | 0.014 | 1.000 | 7 / 0 / 3 | 0.064 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Round of the first exit | 32 | 28 | 10.000 | 11.821 | 1.821 | 0.025 | 3.227 | 0.048 | 1.000 | 6 / 0 / 4 | 0.375 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Round the last gem was collected | 32 | 34 | 3.719 | 5.176 | 1.458 | 0.362 | 2.770 | 0.005 | 0.922 | 6 / 2 / 1 | 0.062 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | STAY share | 40 | 40 | 0.400 | 0.359 | -0.040 | -0.098 | 0.027 | 0.214 | 1.000 | 3 / 0 / 7 | 0.322 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Longest STAY streak (rounds) | 40 | 40 | 8.175 | 5.600 | -2.575 | -4.225 | -0.950 | 0.001 | 0.164 | 2 / 1 / 7 | 0.031 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Blocked moves | 40 | 40 | 0.000 | 0.008 | 0.008 | 0.000 | 0.017 | 0.052 | 1.000 | 3 / 7 / 0 | 0.250 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Oscillation (A→B→A) | 39 | 39 | 0.115 | 0.165 | 0.050 | 0.003 | 0.095 | 0.038 | 1.000 | 6 / 0 / 4 | 0.084 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Messages that wait / ask to confirm | 40 | 40 | 0.776 | 0.844 | 0.068 | 0.013 | 0.133 | 0.009 | 1.000 | 7 / 0 / 3 | 0.084 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Round of the first exit | 36 | 23 | 9.833 | 10.913 | 1.080 | -0.417 | 2.469 | 0.145 | 1.000 | 7 / 1 / 2 | 0.203 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Round the last gem was collected | 34 | 30 | 4.941 | 4.600 | -0.341 | -1.234 | 0.644 | 0.576 | 1.000 | 3 / 4 / 2 | 0.438 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | STAY share | 20 | 19 | 0.379 | 0.380 | 0.002 | -0.041 | 0.046 | 0.952 | 1.000 | 2 / 0 / 3 | 0.625 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | Longest STAY streak (rounds) | 20 | 19 | 6.350 | 5.947 | -0.403 | -1.750 | 0.639 | 0.632 | 1.000 | 3 / 0 / 2 | 0.812 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | Blocked moves | 20 | 19 | 0.000 | 0.012 | 0.012 | 0.000 | 0.030 | 0.147 | 1.000 | 2 / 3 / 0 | 0.500 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | Oscillation (A→B→A) | 20 | 19 | 0.159 | 0.183 | 0.025 | -0.008 | 0.060 | 0.144 | 1.000 | 3 / 0 / 2 | 0.438 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | Messages that wait / ask to confirm | 20 | 19 | 0.721 | 0.886 | 0.165 | 0.115 | 0.208 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | Round of the first exit | 17 | 16 | 9.118 | 9.750 | 0.632 | -0.921 | 2.989 | 0.658 | 1.000 | 3 / 0 / 2 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-inter | Round the last gem was collected | 19 | 18 | 5.211 | 5.056 | -0.155 | -0.791 | 0.611 | 0.793 | 1.000 | 3 / 1 / 1 | 0.375 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | STAY share | 40 | 40 | 0.400 | 0.317 | -0.082 | -0.168 | 0.006 | 0.070 | 1.000 | 3 / 0 / 7 | 0.131 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Longest STAY streak (rounds) | 40 | 40 | 8.175 | 4.475 | -3.700 | -6.500 | -0.975 | 0.006 | 1.000 | 3 / 0 / 7 | 0.043 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Blocked moves | 40 | 40 | 0.000 | 0.014 | 0.014 | 0.002 | 0.027 | 0.012 | 1.000 | 4 / 6 / 0 | 0.125 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Oscillation (A→B→A) | 39 | 39 | 0.115 | 0.124 | 0.009 | -0.032 | 0.042 | 0.619 | 1.000 | 8 / 0 / 2 | 0.432 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Messages that wait / ask to confirm | 40 | 40 | 0.776 | 0.727 | -0.049 | -0.110 | 0.010 | 0.110 | 1.000 | 3 / 0 / 7 | 0.275 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Round of the first exit | 36 | 28 | 9.833 | 11.821 | 1.988 | 0.855 | 3.045 | 0.000 | 0.085 | 8 / 0 / 2 | 0.010 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Round the last gem was collected | 34 | 34 | 4.941 | 5.176 | 0.235 | -0.667 | 1.371 | 0.661 | 1.000 | 4 / 3 / 2 | 0.438 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | learned-inter | STAY share | 20 | 19 | 0.367 | 0.380 | 0.013 | -0.078 | 0.081 | 0.778 | 1.000 | 3 / 0 / 2 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | learned-inter | Longest STAY streak (rounds) | 20 | 19 | 5.500 | 5.947 | 0.447 | -0.687 | 1.582 | 0.547 | 1.000 | 3 / 0 / 2 | 0.688 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | learned-inter | Blocked moves | 20 | 19 | 0.009 | 0.012 | 0.004 | -0.017 | 0.026 | 0.884 | 1.000 | 2 / 1 / 2 | 0.625 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | learned-inter | Oscillation (A→B→A) | 20 | 19 | 0.193 | 0.183 | -0.010 | -0.076 | 0.064 | 0.766 | 1.000 | 2 / 0 / 3 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | learned-inter | Messages that wait / ask to confirm | 20 | 19 | 0.826 | 0.886 | 0.060 | -0.018 | 0.126 | 0.112 | 1.000 | 4 / 0 / 1 | 0.188 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | learned-inter | Round of the first exit | 11 | 16 | 10.000 | 9.750 | -0.250 | -1.412 | 0.746 | 0.605 | 1.000 | 3 / 0 / 2 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | learned-inter | Round the last gem was collected | 16 | 18 | 4.188 | 5.056 | 0.868 | 0.188 | 1.353 | 0.008 | 1.000 | 3 / 1 / 1 | 0.875 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | learned-inter | STAY share | 20 | 19 | 0.333 | 0.380 | 0.047 | -0.025 | 0.116 | 0.214 | 1.000 | 3 / 0 / 2 | 0.625 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | learned-inter | Longest STAY streak (rounds) | 20 | 19 | 5.350 | 5.947 | 0.597 | -0.168 | 1.300 | 0.111 | 1.000 | 4 / 0 / 1 | 0.375 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | learned-inter | Blocked moves | 20 | 19 | 0.011 | 0.012 | 0.001 | 0.000 | 0.005 | 0.673 | 1.000 | 1 / 4 / 0 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | learned-inter | Oscillation (A→B→A) | 20 | 19 | 0.153 | 0.183 | 0.030 | -0.028 | 0.107 | 0.466 | 1.000 | 2 / 0 / 3 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | learned-inter | Messages that wait / ask to confirm | 20 | 19 | 0.701 | 0.886 | 0.184 | 0.116 | 0.261 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | learned-inter | Round of the first exit | 14 | 16 | 10.857 | 9.750 | -1.107 | -1.912 | 0.385 | 0.166 | 1.000 | 1 / 0 / 4 | 0.312 | same |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | learned-inter | Round the last gem was collected | 19 | 18 | 5.526 | 5.056 | -0.471 | -1.541 | 0.235 | 0.631 | 1.000 | 2 / 2 / 1 | 1.000 | same |

## How the runs ended

| family | model | memory_id | n | all exited, every gem | all exited, gem missed | round limit | agent died | invalid action | parse failure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G cooperative | gpt-oss 120b | learned | 40 | 0.68 | 0.12 | 0.10 | 0.03 | 0.07 | 0.00 |
| 2A1L1G cooperative | gpt-oss 120b | learned-v10 | 20 | 0.45 | 0.05 | 0.30 | 0.10 | 0.10 | 0.00 |
| 2A1L1G cooperative | gpt-oss 120b | learned-v5 | 20 | 0.45 | 0.25 | 0.20 | 0.05 | 0.05 | 0.00 |
| 2A1L1G cooperative | gpt-oss 120b | none | 40 | 0.28 | 0.00 | 0.68 | 0.03 | 0.03 | 0.00 |
| 2A1L1G cooperative | gpt-oss 120b | offline-pairs-coop | 40 | 0.53 | 0.23 | 0.17 | 0.03 | 0.05 | 0.00 |
| 2A1L1G cooperative | gpt-oss 120b | offline-single-coop | 40 | 0.47 | 0.12 | 0.28 | 0.05 | 0.03 | 0.05 |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | 40 | 0.23 | 0.00 | 0.78 | 0.00 | 0.00 | 0.00 |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | 40 | 0.35 | 0.05 | 0.40 | 0.17 | 0.03 | 0.00 |
| 2A2L1G interdependent | gpt-oss 120b | learned-inter | 19 | 0.37 | 0.05 | 0.58 | 0.00 | 0.00 | 0.00 |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | 40 | 0.47 | 0.00 | 0.33 | 0.15 | 0.05 | 0.00 |
| 2A2L1G interdependent | gpt-oss 120b | none | 39 | 0.28 | 0.00 | 0.64 | 0.05 | 0.03 | 0.00 |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | 40 | 0.28 | 0.03 | 0.68 | 0.00 | 0.03 | 0.00 |


## Amount of training (memory version)

Version 0 = no memory. Mean with a 95 % interval from resampling maps; `rules_only_mean` for reference.

| family | model | metric | version | memory_ids | n | mean | ci_low | ci_high | rules_only_mean | past_rounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G cooperative | gpt-oss 120b | Success rate | 0 | none | 40 | 0.275 | 0.100 | 0.475 | 0.225 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Success rate | 5 | learned-v5 | 20 | 0.700 | 0.350 | 0.950 | 0.225 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Success rate | 10 | learned-v10 | 20 | 0.500 | 0.200 | 0.800 | 0.225 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Success rate | 19 | learned | 40 | 0.800 | 0.675 | 0.925 | 0.225 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Score / max score (corrected) | 0 | none | 40 | 0.606 | 0.531 | 0.700 | 0.550 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Score / max score (corrected) | 5 | learned-v5 | 20 | 0.750 | 0.600 | 0.887 | 0.550 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Score / max score (corrected) | 10 | learned-v10 | 20 | 0.600 | 0.400 | 0.850 | 0.550 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Score / max score (corrected) | 19 | learned | 40 | 0.812 | 0.725 | 0.919 | 0.550 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Round-limit rate | 0 | none | 40 | 0.675 | 0.450 | 0.875 | 0.775 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Round-limit rate | 5 | learned-v5 | 20 | 0.200 | 0.000 | 0.600 | 0.775 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Round-limit rate | 10 | learned-v10 | 20 | 0.300 | 0.000 | 0.600 | 0.775 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Round-limit rate | 19 | learned | 40 | 0.100 | 0.000 | 0.250 | 0.775 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | STAY share | 0 | none | 40 | 0.550 | 0.422 | 0.667 | 0.649 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | STAY share | 5 | learned-v5 | 20 | 0.373 | 0.219 | 0.609 | 0.649 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | STAY share | 10 | learned-v10 | 20 | 0.373 | 0.186 | 0.572 | 0.649 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | STAY share | 19 | learned | 40 | 0.290 | 0.204 | 0.410 | 0.649 | 5 |
| 2A2L1G interdependent | gpt-oss 120b | Success rate | 0 | none | 39 | 0.282 | 0.053 | 0.550 | 0.300 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | Success rate | 19 | learned-v19 | 40 | 0.475 | 0.275 | 0.675 | 0.300 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | Success rate | 39 | learned-coop-all | 40 | 0.400 | 0.250 | 0.550 | 0.300 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | Score / max score (corrected) | 0 | none | 39 | 0.538 | 0.397 | 0.706 | 0.600 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | Score / max score (corrected) | 19 | learned-v19 | 40 | 0.613 | 0.463 | 0.750 | 0.600 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | Score / max score (corrected) | 39 | learned-coop-all | 40 | 0.550 | 0.438 | 0.644 | 0.600 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | Round-limit rate | 0 | none | 39 | 0.641 | 0.375 | 0.895 | 0.675 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | Round-limit rate | 19 | learned-v19 | 40 | 0.325 | 0.150 | 0.500 | 0.675 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | Round-limit rate | 39 | learned-coop-all | 40 | 0.400 | 0.250 | 0.550 | 0.675 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | STAY share | 0 | none | 39 | 0.466 | 0.274 | 0.639 | 0.400 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | STAY share | 19 | learned-v19 | 40 | 0.317 | 0.246 | 0.398 | 0.400 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | STAY share | 39 | learned-coop-all | 40 | 0.359 | 0.269 | 0.454 | 0.400 | 2 |

Trend: OLS slope of the run outcome on the version, per 10 reflections, with a 95 % interval from resampling maps (each map keeps its runs of every version); Spearman over runs.

| family | model | metric | versions | n | slope_per_10 | ci_low | ci_high | p_boot | spearman_rho | spearman_p | past_rounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G cooperative | gpt-oss 120b | Success rate | 0, 5, 10, 19 | 120 | 0.246 | 0.198 | 0.295 | 0.000 | 0.405 | 0.000 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Score / max score (corrected) | 0, 5, 10, 19 | 120 | 0.096 | 0.049 | 0.136 | 0.000 | 0.293 | 0.001 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Round-limit rate | 0, 5, 10, 19 | 120 | -0.272 | -0.328 | -0.194 | 0.000 | -0.477 | 0.000 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | STAY share | 0, 5, 10, 19 | 120 | -0.127 | -0.161 | -0.097 | 0.000 | -0.383 | 0.000 | 5 |
| 2A2L1G interdependent | gpt-oss 120b | Success rate | 0, 19, 39 | 119 | 0.029 | -0.025 | 0.087 | 0.300 | 0.097 | 0.293 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | Score / max score (corrected) | 0, 19, 39 | 119 | 0.003 | -0.037 | 0.043 | 0.900 | 0.022 | 0.812 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | Round-limit rate | 0, 19, 39 | 119 | -0.060 | -0.118 | -0.009 | 0.015 | -0.195 | 0.033 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | STAY share | 0, 19, 39 | 119 | -0.027 | -0.056 | 0.005 | 0.095 | -0.145 | 0.115 | 2 |

Figures: `memory_effects_*.png` (effects), `memory_per_world_*.png` (per map), `memory_outcomes_*.png` (how the runs ended), `memory_versions_*.png` (amount of training).
