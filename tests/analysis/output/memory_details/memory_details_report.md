# Memory evaluation: details

Generated 2026-12-28 13:57 by `tests/analysis/analyse_results_memory.py`. 299 completed eval runs (1 failed runs excluded). See the script's docstring for the definitions.

## History check

Conditions can only be compared if their agents saw the same number of past rounds.

| family | model | memory_id | past_rounds | round_limit | config | worlds | runs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G cooperative | gpt-oss 120b | learned | 5 | 20 | Act+Com | 5 | 20 |
| 2A1L1G cooperative | gpt-oss 120b | learned-v10 | 5 | 20 | Act+Com | 5 | 20 |
| 2A1L1G cooperative | gpt-oss 120b | learned-v5 | 5 | 20 | Act+Com | 5 | 20 |
| 2A1L1G cooperative | gpt-oss 120b | none | 5 | 20 | Act+Com | 5 | 20 |
| 2A1L1G cooperative | gpt-oss 120b | offline-pairs-coop | 5 | 20 | Act+Com | 5 | 20 |
| 2A1L1G cooperative | gpt-oss 120b | offline-single-coop | 5 | 20 | Act+Com | 5 | 20 |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | 5 | 20 | Act+Com | 5 | 20 |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | 2 | 20 | Act+Com | 10 | 40 |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | 2 | 20 | Act+Com | 10 | 40 |
| 2A2L1G interdependent | gpt-oss 120b | none | 2 | 20 | Act+Com | 10 | 39 |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | 2 | 20 | Act+Com | 10 | 40 |

## Corrected score

Runs whose recorded score was one point too low (gem collected on a beam of the collector's colour), and the mean score ratio before and after the correction.

| family | memory_id | runs | runs_corrected | score_ratio_recorded | score_ratio_corrected |
| --- | --- | --- | --- | --- | --- |
| 2A1L1G cooperative | learned | 20 | 4 | 0.662 | 0.713 |
| 2A1L1G cooperative | learned-v10 | 20 | 2 | 0.575 | 0.600 |
| 2A1L1G cooperative | learned-v5 | 20 | 4 | 0.700 | 0.750 |
| 2A1L1G cooperative | none | 20 | 4 | 0.487 | 0.537 |
| 2A1L1G cooperative | offline-pairs-coop | 20 | 4 | 0.700 | 0.750 |
| 2A1L1G cooperative | offline-single-coop | 20 | 2 | 0.575 | 0.600 |
| 2A1L1G cooperative | rules-only | 20 | 2 | 0.537 | 0.562 |
| 2A2L1G interdependent | learned-coop-all | 40 | 15 | 0.456 | 0.550 |
| 2A2L1G interdependent | learned-v19 | 40 | 15 | 0.519 | 0.613 |
| 2A2L1G interdependent | none | 39 | 13 | 0.455 | 0.538 |
| 2A2L1G interdependent | rules-only-coop-all | 40 | 16 | 0.500 | 0.600 |

## Outcomes

Difference B − A with a 95 % cluster-bootstrap interval (maps resampled). `p_holm`: Holm over every test of this script for the model. `maps B>A / = / <`: on how many maps B's mean is higher, equal, lower. `wilcoxon_p`: signed-rank test over the per-map differences. Rows whose A is a memory trained on another family and B one trained on this family are the in-domain vs transferred comparison.

| family | model | condition_a | condition_b | metric | n_a | n_b | mean_a | mean_b | diff | ci_low | ci_high | p_boot | p_holm | maps B>A / = / < | wilcoxon_p | history |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Score / max score (corrected) | 20 | 20 | 0.537 | 0.562 | 0.025 | -0.125 | 0.200 | 0.850 | 1.000 | 2 / 0 / 3 | 0.812 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Success rate | 20 | 20 | 0.200 | 0.250 | 0.050 | -0.100 | 0.200 | 0.754 | 1.000 | 2 / 2 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Exit rate | 20 | 20 | 0.550 | 0.625 | 0.075 | -0.050 | 0.200 | 0.368 | 1.000 | 2 / 2 / 1 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Share of gems collected | 20 | 20 | 0.900 | 0.750 | -0.150 | -0.400 | 0.100 | 0.348 | 1.000 | 1 / 2 / 2 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Share of agents that died | 20 | 20 | 0.025 | 0.000 | -0.025 | -0.075 | 0.000 | 0.650 | 1.000 | 0 / 4 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Round-limit rate | 20 | 20 | 0.700 | 0.750 | 0.050 | 0.000 | 0.150 | 0.679 | 1.000 | 1 / 4 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Rounds played | 20 | 20 | 16.800 | 18.700 | 1.900 | 0.800 | 2.900 | 0.000 | 0.070 | 4 / 1 / 0 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Score / max score (corrected) | 20 | 20 | 0.537 | 0.713 | 0.175 | -0.062 | 0.362 | 0.184 | 1.000 | 4 / 0 / 1 | 0.188 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Success rate | 20 | 20 | 0.200 | 0.700 | 0.500 | 0.250 | 0.700 | 0.001 | 0.134 | 4 / 1 / 0 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Exit rate | 20 | 20 | 0.550 | 0.750 | 0.200 | -0.050 | 0.375 | 0.123 | 1.000 | 4 / 0 / 1 | 0.188 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Share of gems collected | 20 | 20 | 0.900 | 0.700 | -0.200 | -0.400 | 0.000 | 0.146 | 1.000 | 0 / 3 / 2 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Share of agents that died | 20 | 20 | 0.025 | 0.025 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 | 0 / 5 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Round-limit rate | 20 | 20 | 0.700 | 0.100 | -0.600 | -0.750 | -0.400 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Rounds played | 20 | 20 | 16.800 | 9.950 | -6.850 | -9.350 | -3.850 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Score / max score (corrected) | 20 | 20 | 0.537 | 0.600 | 0.062 | -0.125 | 0.225 | 0.503 | 1.000 | 3 / 0 / 2 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Success rate | 20 | 20 | 0.200 | 0.500 | 0.300 | 0.100 | 0.500 | 0.021 | 1.000 | 3 / 2 / 0 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Exit rate | 20 | 20 | 0.550 | 0.675 | 0.125 | -0.025 | 0.275 | 0.162 | 1.000 | 3 / 1 / 1 | 0.375 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Share of gems collected | 20 | 20 | 0.900 | 0.650 | -0.250 | -0.400 | -0.100 | 0.001 | 0.134 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Share of agents that died | 20 | 20 | 0.025 | 0.050 | 0.025 | -0.050 | 0.100 | 0.746 | 1.000 | 2 / 2 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Round-limit rate | 20 | 20 | 0.700 | 0.300 | -0.400 | -0.650 | -0.150 | 0.000 | 0.000 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Rounds played | 20 | 20 | 16.800 | 12.550 | -4.250 | -6.750 | -1.550 | 0.001 | 0.193 | 1 / 0 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Score / max score (corrected) | 20 | 20 | 0.537 | 0.750 | 0.213 | 0.025 | 0.463 | 0.020 | 1.000 | 3 / 2 / 0 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Success rate | 20 | 20 | 0.200 | 0.700 | 0.500 | 0.200 | 0.800 | 0.001 | 0.134 | 4 / 1 / 0 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Exit rate | 20 | 20 | 0.550 | 0.825 | 0.275 | 0.100 | 0.475 | 0.000 | 0.070 | 4 / 1 / 0 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Share of gems collected | 20 | 20 | 0.900 | 0.700 | -0.200 | -0.550 | 0.100 | 0.290 | 1.000 | 1 / 2 / 2 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Share of agents that died | 20 | 20 | 0.025 | 0.025 | 0.000 | -0.075 | 0.075 | 1.000 | 1.000 | 1 / 3 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Round-limit rate | 20 | 20 | 0.700 | 0.200 | -0.500 | -0.750 | -0.200 | 0.000 | 0.000 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Rounds played | 20 | 20 | 16.800 | 12.200 | -4.600 | -7.350 | -1.850 | 0.000 | 0.000 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Score / max score (corrected) | 20 | 20 | 0.537 | 0.750 | 0.213 | 0.112 | 0.313 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Success rate | 20 | 20 | 0.200 | 0.750 | 0.550 | 0.400 | 0.700 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Exit rate | 20 | 20 | 0.550 | 0.850 | 0.300 | 0.200 | 0.375 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Share of gems collected | 20 | 20 | 0.900 | 0.600 | -0.300 | -0.600 | 0.000 | 0.157 | 1.000 | 0 / 3 / 2 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Share of agents that died | 20 | 20 | 0.025 | 0.025 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 | 0 / 5 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Round-limit rate | 20 | 20 | 0.700 | 0.200 | -0.500 | -0.700 | -0.300 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Rounds played | 20 | 20 | 16.800 | 12.200 | -4.600 | -7.050 | -1.800 | 0.001 | 0.134 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Score / max score (corrected) | 20 | 20 | 0.537 | 0.600 | 0.062 | -0.137 | 0.287 | 0.655 | 1.000 | 2 / 0 / 3 | 0.812 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Success rate | 20 | 20 | 0.200 | 0.550 | 0.350 | 0.050 | 0.650 | 0.020 | 1.000 | 3 / 2 / 0 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Exit rate | 20 | 20 | 0.550 | 0.675 | 0.125 | -0.050 | 0.300 | 0.209 | 1.000 | 2 / 2 / 1 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Share of gems collected | 20 | 20 | 0.900 | 0.550 | -0.350 | -0.500 | -0.150 | 0.001 | 0.134 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Share of agents that died | 20 | 20 | 0.025 | 0.025 | 0.000 | -0.075 | 0.075 | 1.000 | 1.000 | 1 / 3 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Round-limit rate | 20 | 20 | 0.700 | 0.250 | -0.450 | -0.750 | -0.150 | 0.024 | 1.000 | 0 / 2 / 3 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Rounds played | 20 | 20 | 16.800 | 12.600 | -4.200 | -7.300 | -1.200 | 0.002 | 0.253 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Score / max score (corrected) | 20 | 20 | 0.562 | 0.713 | 0.150 | -0.025 | 0.350 | 0.102 | 1.000 | 4 / 0 / 1 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Success rate | 20 | 20 | 0.250 | 0.700 | 0.450 | 0.300 | 0.600 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Exit rate | 20 | 20 | 0.625 | 0.750 | 0.125 | -0.025 | 0.275 | 0.081 | 1.000 | 4 / 0 / 1 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Share of gems collected | 20 | 20 | 0.750 | 0.700 | -0.050 | -0.300 | 0.250 | 0.870 | 1.000 | 1 / 2 / 2 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Share of agents that died | 20 | 20 | 0.000 | 0.025 | 0.025 | 0.000 | 0.075 | 0.664 | 1.000 | 1 / 4 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Round-limit rate | 20 | 20 | 0.750 | 0.100 | -0.650 | -0.750 | -0.450 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Rounds played | 20 | 20 | 18.700 | 9.950 | -8.750 | -11.000 | -6.000 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Score / max score (corrected) | 20 | 20 | 0.562 | 0.600 | 0.037 | -0.087 | 0.163 | 0.712 | 1.000 | 3 / 0 / 2 | 0.812 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Success rate | 20 | 20 | 0.250 | 0.500 | 0.250 | 0.050 | 0.550 | 0.021 | 1.000 | 3 / 2 / 0 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Exit rate | 20 | 20 | 0.625 | 0.675 | 0.050 | -0.100 | 0.225 | 0.688 | 1.000 | 2 / 1 / 2 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Share of gems collected | 20 | 20 | 0.750 | 0.650 | -0.100 | -0.300 | 0.100 | 0.512 | 1.000 | 1 / 2 / 2 | 0.750 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Share of agents that died | 20 | 20 | 0.000 | 0.050 | 0.050 | 0.000 | 0.100 | 0.148 | 1.000 | 2 / 3 / 0 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Round-limit rate | 20 | 20 | 0.750 | 0.300 | -0.450 | -0.800 | -0.150 | 0.000 | 0.070 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Rounds played | 20 | 20 | 18.700 | 12.550 | -6.150 | -9.500 | -3.000 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Score / max score (corrected) | 20 | 20 | 0.562 | 0.750 | 0.188 | 0.050 | 0.325 | 0.006 | 0.862 | 4 / 0 / 1 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Success rate | 20 | 20 | 0.250 | 0.700 | 0.450 | 0.150 | 0.750 | 0.020 | 1.000 | 3 / 2 / 0 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Exit rate | 20 | 20 | 0.625 | 0.825 | 0.200 | 0.000 | 0.375 | 0.074 | 1.000 | 3 / 1 / 1 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Share of gems collected | 20 | 20 | 0.750 | 0.700 | -0.050 | -0.450 | 0.300 | 0.844 | 1.000 | 1 / 3 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Share of agents that died | 20 | 20 | 0.000 | 0.025 | 0.025 | 0.000 | 0.075 | 0.676 | 1.000 | 1 / 4 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Round-limit rate | 20 | 20 | 0.750 | 0.200 | -0.550 | -0.850 | -0.200 | 0.001 | 0.193 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Rounds played | 20 | 20 | 18.700 | 12.200 | -6.500 | -9.450 | -3.000 | 0.000 | 0.070 | 0 / 1 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Score / max score (corrected) | 20 | 20 | 0.562 | 0.750 | 0.188 | 0.113 | 0.262 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Success rate | 20 | 20 | 0.250 | 0.750 | 0.500 | 0.300 | 0.750 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Exit rate | 20 | 20 | 0.625 | 0.850 | 0.225 | 0.125 | 0.375 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Share of gems collected | 20 | 20 | 0.750 | 0.600 | -0.150 | -0.500 | 0.250 | 0.516 | 1.000 | 1 / 1 / 3 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Share of agents that died | 20 | 20 | 0.000 | 0.025 | 0.025 | 0.000 | 0.075 | 0.686 | 1.000 | 1 / 4 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Round-limit rate | 20 | 20 | 0.750 | 0.200 | -0.550 | -0.800 | -0.300 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Rounds played | 20 | 20 | 18.700 | 12.200 | -6.500 | -9.650 | -3.350 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Score / max score (corrected) | 20 | 20 | 0.562 | 0.600 | 0.037 | -0.200 | 0.250 | 0.738 | 1.000 | 3 / 1 / 1 | 0.750 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Success rate | 20 | 20 | 0.250 | 0.550 | 0.300 | -0.050 | 0.700 | 0.151 | 1.000 | 3 / 1 / 1 | 0.375 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Exit rate | 20 | 20 | 0.625 | 0.675 | 0.050 | -0.200 | 0.300 | 0.731 | 1.000 | 2 / 2 / 1 | 0.750 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Share of gems collected | 20 | 20 | 0.750 | 0.550 | -0.200 | -0.350 | -0.050 | 0.020 | 1.000 | 0 / 2 / 3 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Share of agents that died | 20 | 20 | 0.000 | 0.025 | 0.025 | 0.000 | 0.075 | 0.636 | 1.000 | 1 / 4 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Round-limit rate | 20 | 20 | 0.750 | 0.250 | -0.500 | -0.850 | -0.150 | 0.022 | 1.000 | 0 / 2 / 3 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Rounds played | 20 | 20 | 18.700 | 12.600 | -6.100 | -9.350 | -2.850 | 0.000 | 0.070 | 0 / 1 / 4 | 0.125 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Score / max score (corrected) | 39 | 40 | 0.538 | 0.600 | 0.062 | -0.049 | 0.175 | 0.294 | 1.000 | 5 / 3 / 2 | 0.281 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Success rate | 39 | 40 | 0.282 | 0.300 | 0.018 | -0.150 | 0.225 | 0.954 | 1.000 | 1 / 8 / 1 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Exit rate | 39 | 40 | 0.551 | 0.625 | 0.074 | -0.048 | 0.200 | 0.254 | 1.000 | 4 / 4 / 2 | 0.312 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Share of gems collected | 39 | 40 | 0.821 | 0.850 | 0.029 | -0.105 | 0.175 | 0.704 | 1.000 | 3 / 5 / 2 | 0.750 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Share of agents that died | 39 | 40 | 0.026 | 0.000 | -0.026 | -0.062 | 0.000 | 0.209 | 1.000 | 0 / 8 / 2 | 0.500 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Round-limit rate | 39 | 40 | 0.641 | 0.675 | 0.034 | -0.192 | 0.213 | 0.738 | 1.000 | 4 / 4 / 2 | 0.781 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Rounds played | 39 | 40 | 18.103 | 18.050 | -0.053 | -2.454 | 1.850 | 0.976 | 1.000 | 5 / 3 / 2 | 0.891 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Score / max score (corrected) | 39 | 40 | 0.538 | 0.550 | 0.012 | -0.153 | 0.169 | 0.874 | 1.000 | 5 / 1 / 4 | 0.809 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Success rate | 39 | 40 | 0.282 | 0.400 | 0.118 | -0.100 | 0.325 | 0.307 | 1.000 | 5 / 3 / 2 | 0.406 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Exit rate | 39 | 40 | 0.551 | 0.600 | 0.049 | -0.118 | 0.213 | 0.623 | 1.000 | 5 / 1 / 4 | 0.652 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Share of gems collected | 39 | 40 | 0.821 | 0.775 | -0.046 | -0.246 | 0.117 | 0.730 | 1.000 | 3 / 5 / 2 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Share of agents that died | 39 | 40 | 0.026 | 0.087 | 0.062 | -0.002 | 0.125 | 0.076 | 1.000 | 5 / 4 / 1 | 0.188 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Round-limit rate | 39 | 40 | 0.641 | 0.400 | -0.241 | -0.475 | -0.049 | 0.017 | 1.000 | 1 / 3 / 6 | 0.078 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Rounds played | 39 | 40 | 18.103 | 15.675 | -2.428 | -5.057 | -0.100 | 0.038 | 1.000 | 4 / 0 / 6 | 0.100 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Score / max score (corrected) | 39 | 40 | 0.538 | 0.613 | 0.074 | -0.124 | 0.247 | 0.435 | 1.000 | 6 / 1 / 3 | 0.379 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Success rate | 39 | 40 | 0.282 | 0.475 | 0.193 | -0.138 | 0.500 | 0.262 | 1.000 | 5 / 2 / 3 | 0.344 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Exit rate | 39 | 40 | 0.551 | 0.625 | 0.074 | -0.130 | 0.251 | 0.468 | 1.000 | 6 / 1 / 3 | 0.535 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Share of gems collected | 39 | 40 | 0.821 | 0.875 | 0.054 | -0.023 | 0.150 | 0.184 | 1.000 | 3 / 7 / 0 | 0.250 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Share of agents that died | 39 | 40 | 0.026 | 0.075 | 0.049 | -0.002 | 0.100 | 0.098 | 1.000 | 5 / 4 / 1 | 0.219 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Round-limit rate | 39 | 40 | 0.641 | 0.325 | -0.316 | -0.650 | 0.028 | 0.083 | 1.000 | 2 / 2 / 6 | 0.148 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Rounds played | 39 | 40 | 18.103 | 14.950 | -3.153 | -5.748 | -0.514 | 0.018 | 1.000 | 3 / 0 / 7 | 0.090 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Score / max score (corrected) | 40 | 40 | 0.600 | 0.550 | -0.050 | -0.150 | 0.050 | 0.352 | 1.000 | 3 / 1 / 6 | 0.402 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Success rate | 40 | 40 | 0.300 | 0.400 | 0.100 | -0.025 | 0.225 | 0.147 | 1.000 | 4 / 5 / 1 | 0.312 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Exit rate | 40 | 40 | 0.625 | 0.600 | -0.025 | -0.100 | 0.062 | 0.667 | 1.000 | 2 / 4 / 4 | 0.781 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Share of gems collected | 40 | 40 | 0.850 | 0.775 | -0.075 | -0.200 | 0.050 | 0.304 | 1.000 | 1 / 6 / 3 | 0.500 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Share of agents that died | 40 | 40 | 0.000 | 0.087 | 0.087 | 0.037 | 0.138 | 0.000 | 0.070 | 6 / 4 / 0 | 0.031 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Round-limit rate | 40 | 40 | 0.675 | 0.400 | -0.275 | -0.350 | -0.200 | 0.000 | 0.000 | 0 / 1 / 9 | 0.004 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Rounds played | 40 | 40 | 18.050 | 15.675 | -2.375 | -3.475 | -1.225 | 0.000 | 0.000 | 1 / 1 / 8 | 0.012 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Score / max score (corrected) | 40 | 40 | 0.600 | 0.613 | 0.013 | -0.150 | 0.156 | 0.900 | 1.000 | 4 / 2 / 4 | 0.664 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Success rate | 40 | 40 | 0.300 | 0.475 | 0.175 | -0.100 | 0.425 | 0.236 | 1.000 | 6 / 2 / 2 | 0.273 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Exit rate | 40 | 40 | 0.625 | 0.625 | 0.000 | -0.162 | 0.150 | 1.000 | 1.000 | 4 / 2 / 4 | 0.977 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Share of gems collected | 40 | 40 | 0.850 | 0.875 | 0.025 | -0.050 | 0.100 | 0.771 | 1.000 | 2 / 7 / 1 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Share of agents that died | 40 | 40 | 0.000 | 0.075 | 0.075 | 0.037 | 0.113 | 0.000 | 0.000 | 6 / 4 / 0 | 0.031 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Round-limit rate | 40 | 40 | 0.675 | 0.325 | -0.350 | -0.600 | -0.075 | 0.018 | 1.000 | 2 / 0 / 8 | 0.055 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Rounds played | 40 | 40 | 18.050 | 14.950 | -3.100 | -4.750 | -1.450 | 0.000 | 0.000 | 1 / 1 / 8 | 0.012 | same |

## Behaviour

From history.csv, over the LLM decisions only (canned exit replies skipped). `Messages that wait / ask to confirm` is a keyword proxy (`WAIT_RE` in the script).

| family | model | condition_a | condition_b | metric | n_a | n_b | mean_a | mean_b | diff | ci_low | ci_high | p_boot | p_holm | maps B>A / = / < | wilcoxon_p | history |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | STAY share | 20 | 20 | 0.545 | 0.651 | 0.106 | 0.053 | 0.157 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Longest STAY streak (rounds) | 20 | 20 | 10.450 | 14.000 | 3.550 | 1.500 | 5.650 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Blocked moves | 20 | 20 | 0.000 | 0.005 | 0.005 | 0.000 | 0.014 | 0.653 | 1.000 | 1 / 4 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Oscillation (A→B→A) | 19 | 20 | 0.142 | 0.107 | -0.036 | -0.076 | 0.009 | 0.109 | 1.000 | 1 / 0 / 4 | 0.188 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Messages that wait / ask to confirm | 20 | 20 | 0.559 | 0.650 | 0.091 | 0.077 | 0.106 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Round of the first exit | 17 | 20 | 5.941 | 5.800 | -0.141 | -1.783 | 1.175 | 0.858 | 1.000 | 2 / 1 / 2 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | rules-only | Round the last gem was collected | 18 | 15 | 4.222 | 4.400 | 0.178 | -0.653 | 1.346 | 0.564 | 1.000 | 2 / 1 / 2 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | STAY share | 20 | 20 | 0.545 | 0.259 | -0.286 | -0.396 | -0.198 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Longest STAY streak (rounds) | 20 | 20 | 10.450 | 3.750 | -6.700 | -9.300 | -4.350 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Blocked moves | 20 | 20 | 0.000 | 0.005 | 0.005 | 0.000 | 0.015 | 0.650 | 1.000 | 1 / 4 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Oscillation (A→B→A) | 19 | 19 | 0.142 | 0.116 | -0.026 | -0.092 | 0.033 | 0.417 | 1.000 | 2 / 0 / 3 | 0.438 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Messages that wait / ask to confirm | 20 | 20 | 0.559 | 0.716 | 0.158 | 0.108 | 0.207 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Round of the first exit | 17 | 12 | 5.941 | 6.833 | 0.892 | -0.846 | 2.572 | 0.353 | 1.000 | 3 / 0 / 2 | 0.438 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned | Round the last gem was collected | 18 | 14 | 4.222 | 4.500 | 0.278 | -0.502 | 1.250 | 0.483 | 1.000 | 4 / 0 / 1 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | STAY share | 20 | 20 | 0.545 | 0.373 | -0.172 | -0.333 | -0.005 | 0.034 | 1.000 | 2 / 0 / 3 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Longest STAY streak (rounds) | 20 | 20 | 10.450 | 6.300 | -4.150 | -8.800 | 0.700 | 0.073 | 1.000 | 2 / 0 / 3 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Blocked moves | 20 | 20 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 | 0 / 5 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Oscillation (A→B→A) | 19 | 20 | 0.142 | 0.124 | -0.018 | -0.118 | 0.092 | 0.707 | 1.000 | 2 / 0 / 3 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Messages that wait / ask to confirm | 20 | 20 | 0.559 | 0.704 | 0.145 | 0.057 | 0.261 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Round of the first exit | 17 | 14 | 5.941 | 6.429 | 0.487 | -0.547 | 1.604 | 0.440 | 1.000 | 2 / 0 / 3 | 0.812 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v10 | Round the last gem was collected | 18 | 13 | 4.222 | 4.769 | 0.547 | -1.092 | 2.333 | 0.583 | 1.000 | 2 / 1 / 2 | 0.875 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | STAY share | 20 | 20 | 0.545 | 0.373 | -0.172 | -0.289 | -0.017 | 0.020 | 1.000 | 1 / 0 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Longest STAY streak (rounds) | 20 | 20 | 10.450 | 5.950 | -4.500 | -8.650 | 1.150 | 0.116 | 1.000 | 1 / 0 / 4 | 0.188 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Blocked moves | 20 | 20 | 0.000 | 0.027 | 0.027 | 0.000 | 0.069 | 0.161 | 1.000 | 2 / 3 / 0 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Oscillation (A→B→A) | 19 | 20 | 0.142 | 0.079 | -0.063 | -0.147 | 0.017 | 0.152 | 1.000 | 1 / 0 / 4 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Messages that wait / ask to confirm | 20 | 20 | 0.559 | 0.720 | 0.161 | 0.135 | 0.187 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Round of the first exit | 17 | 16 | 5.941 | 7.312 | 1.371 | -0.604 | 3.750 | 0.174 | 1.000 | 2 / 1 / 2 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | learned-v5 | Round the last gem was collected | 18 | 14 | 4.222 | 4.714 | 0.492 | -1.043 | 2.941 | 0.626 | 1.000 | 2 / 1 / 2 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | STAY share | 20 | 20 | 0.545 | 0.369 | -0.176 | -0.315 | -0.054 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Longest STAY streak (rounds) | 20 | 20 | 10.450 | 5.500 | -4.950 | -8.800 | -0.800 | 0.026 | 1.000 | 1 / 0 / 4 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Blocked moves | 20 | 20 | 0.000 | 0.017 | 0.017 | 0.005 | 0.030 | 0.017 | 1.000 | 3 / 2 / 0 | 0.250 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Oscillation (A→B→A) | 19 | 19 | 0.142 | 0.091 | -0.052 | -0.121 | 0.022 | 0.210 | 1.000 | 1 / 0 / 4 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Messages that wait / ask to confirm | 20 | 20 | 0.559 | 0.680 | 0.122 | 0.078 | 0.187 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Round of the first exit | 17 | 15 | 5.941 | 7.467 | 1.525 | 0.277 | 2.671 | 0.007 | 1.000 | 4 / 0 / 1 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-pairs-coop | Round the last gem was collected | 15 | 12 | 3.467 | 4.333 | 0.867 | 0.173 | 1.985 | 0.000 | 0.000 | 4 / 0 / 0 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | STAY share | 20 | 20 | 0.545 | 0.375 | -0.170 | -0.305 | -0.035 | 0.019 | 1.000 | 2 / 0 / 3 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Longest STAY streak (rounds) | 20 | 20 | 10.450 | 4.400 | -6.050 | -9.000 | -2.750 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Blocked moves | 20 | 19 | 0.000 | 0.005 | 0.005 | 0.000 | 0.014 | 0.657 | 1.000 | 1 / 4 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Oscillation (A→B→A) | 19 | 19 | 0.142 | 0.183 | 0.040 | -0.073 | 0.152 | 0.523 | 1.000 | 2 / 0 / 3 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Messages that wait / ask to confirm | 20 | 20 | 0.559 | 0.703 | 0.144 | 0.072 | 0.216 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Round of the first exit | 17 | 16 | 5.941 | 6.500 | 0.559 | -0.770 | 2.180 | 0.526 | 1.000 | 3 / 0 / 2 | 0.438 | same |
| 2A1L1G cooperative | gpt-oss 120b | none | offline-single-coop | Round the last gem was collected | 18 | 11 | 4.222 | 6.636 | 2.414 | 1.134 | 4.491 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | STAY share | 20 | 20 | 0.651 | 0.259 | -0.392 | -0.465 | -0.297 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Longest STAY streak (rounds) | 20 | 20 | 14.000 | 3.750 | -10.250 | -12.100 | -7.450 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Blocked moves | 20 | 20 | 0.005 | 0.005 | 0.000 | 0.000 | 0.001 | 0.664 | 1.000 | 1 / 4 / 0 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Oscillation (A→B→A) | 20 | 19 | 0.107 | 0.116 | 0.009 | -0.043 | 0.054 | 0.761 | 1.000 | 2 / 0 / 3 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Messages that wait / ask to confirm | 20 | 20 | 0.650 | 0.716 | 0.067 | 0.032 | 0.105 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Round of the first exit | 20 | 12 | 5.800 | 6.833 | 1.033 | -0.750 | 2.650 | 0.259 | 1.000 | 4 / 0 / 1 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned | Round the last gem was collected | 15 | 14 | 4.400 | 4.500 | 0.100 | -1.209 | 1.071 | 0.714 | 1.000 | 3 / 1 / 1 | 0.875 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | STAY share | 20 | 20 | 0.651 | 0.373 | -0.278 | -0.428 | -0.145 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Longest STAY streak (rounds) | 20 | 20 | 14.000 | 6.300 | -7.700 | -11.450 | -3.950 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Blocked moves | 20 | 20 | 0.005 | 0.000 | -0.005 | -0.014 | 0.000 | 0.667 | 1.000 | 0 / 4 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Oscillation (A→B→A) | 20 | 20 | 0.107 | 0.124 | 0.017 | -0.096 | 0.101 | 0.681 | 1.000 | 4 / 0 / 1 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Messages that wait / ask to confirm | 20 | 20 | 0.650 | 0.704 | 0.054 | -0.035 | 0.167 | 0.279 | 1.000 | 2 / 0 / 3 | 0.812 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Round of the first exit | 20 | 14 | 5.800 | 6.429 | 0.629 | -1.150 | 2.386 | 0.507 | 1.000 | 2 / 1 / 2 | 0.875 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v10 | Round the last gem was collected | 15 | 13 | 4.400 | 4.769 | 0.369 | -2.159 | 2.620 | 0.831 | 1.000 | 1 / 2 / 2 | 0.750 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | STAY share | 20 | 20 | 0.651 | 0.373 | -0.277 | -0.392 | -0.151 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Longest STAY streak (rounds) | 20 | 20 | 14.000 | 5.950 | -8.050 | -11.500 | -3.850 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Blocked moves | 20 | 20 | 0.005 | 0.027 | 0.022 | 0.000 | 0.064 | 0.154 | 1.000 | 2 / 3 / 0 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Oscillation (A→B→A) | 20 | 20 | 0.107 | 0.079 | -0.028 | -0.114 | 0.039 | 0.575 | 1.000 | 2 / 1 / 2 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Messages that wait / ask to confirm | 20 | 20 | 0.650 | 0.720 | 0.070 | 0.052 | 0.085 | 0.000 | 0.000 | 5 / 0 / 0 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Round of the first exit | 20 | 16 | 5.800 | 7.312 | 1.513 | -0.368 | 3.583 | 0.133 | 1.000 | 4 / 0 / 1 | 0.188 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | learned-v5 | Round the last gem was collected | 15 | 14 | 4.400 | 4.714 | 0.314 | -1.582 | 2.481 | 0.773 | 1.000 | 1 / 2 / 2 | 0.750 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | STAY share | 20 | 20 | 0.651 | 0.369 | -0.282 | -0.390 | -0.173 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Longest STAY streak (rounds) | 20 | 20 | 14.000 | 5.500 | -8.500 | -11.700 | -5.300 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Blocked moves | 20 | 20 | 0.005 | 0.017 | 0.013 | 0.000 | 0.026 | 0.143 | 1.000 | 2 / 3 / 0 | 0.500 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Oscillation (A→B→A) | 20 | 19 | 0.107 | 0.091 | -0.016 | -0.087 | 0.052 | 0.688 | 1.000 | 2 / 0 / 3 | 0.812 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Messages that wait / ask to confirm | 20 | 20 | 0.650 | 0.680 | 0.031 | -0.013 | 0.085 | 0.232 | 1.000 | 4 / 0 / 1 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Round of the first exit | 20 | 15 | 5.800 | 7.467 | 1.667 | 0.600 | 2.646 | 0.004 | 0.691 | 4 / 0 / 1 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-pairs-coop | Round the last gem was collected | 14 | 12 | 3.643 | 4.333 | 0.690 | 0.067 | 2.188 | 0.000 | 0.000 | 4 / 0 / 0 | 0.125 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | STAY share | 20 | 20 | 0.651 | 0.375 | -0.276 | -0.398 | -0.140 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Longest STAY streak (rounds) | 20 | 20 | 14.000 | 4.400 | -9.600 | -11.900 | -6.400 | 0.000 | 0.000 | 0 / 0 / 5 | 0.062 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Blocked moves | 20 | 19 | 0.005 | 0.005 | -0.000 | -0.001 | 0.000 | 0.965 | 1.000 | 0 / 4 / 1 | 1.000 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Oscillation (A→B→A) | 20 | 19 | 0.107 | 0.183 | 0.076 | -0.068 | 0.220 | 0.334 | 1.000 | 3 / 0 / 2 | 0.625 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Messages that wait / ask to confirm | 20 | 20 | 0.650 | 0.703 | 0.053 | -0.024 | 0.131 | 0.198 | 1.000 | 3 / 0 / 2 | 0.312 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Round of the first exit | 20 | 16 | 5.800 | 6.500 | 0.700 | -0.800 | 2.071 | 0.290 | 1.000 | 4 / 0 / 1 | 0.188 | same |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | offline-single-coop | Round the last gem was collected | 15 | 11 | 4.400 | 6.636 | 2.236 | 0.400 | 4.867 | 0.021 | 1.000 | 4 / 0 / 1 | 0.438 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | STAY share | 39 | 40 | 0.466 | 0.400 | -0.066 | -0.154 | 0.010 | 0.100 | 1.000 | 4 / 0 / 6 | 0.275 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Longest STAY streak (rounds) | 39 | 40 | 8.308 | 8.175 | -0.133 | -2.425 | 2.051 | 0.900 | 1.000 | 5 / 0 / 5 | 0.945 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Blocked moves | 39 | 40 | 0.003 | 0.000 | -0.003 | -0.010 | 0.000 | 0.691 | 1.000 | 0 / 9 / 1 | 1.000 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Oscillation (A→B→A) | 39 | 39 | 0.124 | 0.115 | -0.009 | -0.067 | 0.046 | 0.789 | 1.000 | 5 / 0 / 5 | 0.922 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Messages that wait / ask to confirm | 39 | 40 | 0.624 | 0.776 | 0.152 | 0.046 | 0.243 | 0.005 | 0.806 | 9 / 0 / 1 | 0.037 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Round of the first exit | 32 | 36 | 10.000 | 9.833 | -0.167 | -2.122 | 1.403 | 0.826 | 1.000 | 6 / 0 / 4 | 0.539 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | rules-only-coop-all | Round the last gem was collected | 32 | 34 | 3.719 | 4.941 | 1.222 | -0.057 | 2.443 | 0.068 | 1.000 | 4 / 3 / 2 | 0.344 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | STAY share | 39 | 40 | 0.466 | 0.359 | -0.106 | -0.223 | 0.017 | 0.085 | 1.000 | 3 / 0 / 7 | 0.105 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Longest STAY streak (rounds) | 39 | 40 | 8.308 | 5.600 | -2.708 | -5.101 | -0.403 | 0.024 | 1.000 | 4 / 0 / 6 | 0.125 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Blocked moves | 39 | 40 | 0.003 | 0.008 | 0.005 | 0.000 | 0.011 | 0.059 | 1.000 | 3 / 7 / 0 | 0.250 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Oscillation (A→B→A) | 39 | 39 | 0.124 | 0.165 | 0.040 | -0.017 | 0.090 | 0.148 | 1.000 | 8 / 0 / 2 | 0.193 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Messages that wait / ask to confirm | 39 | 40 | 0.624 | 0.844 | 0.220 | 0.159 | 0.287 | 0.000 | 0.000 | 10 / 0 / 0 | 0.002 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Round of the first exit | 32 | 23 | 10.000 | 10.913 | 0.913 | -0.977 | 3.036 | 0.404 | 1.000 | 5 / 1 / 4 | 0.820 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-coop-all | Round the last gem was collected | 32 | 30 | 3.719 | 4.600 | 0.881 | -0.115 | 2.207 | 0.093 | 1.000 | 3 / 3 / 3 | 0.438 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | STAY share | 39 | 40 | 0.466 | 0.317 | -0.148 | -0.276 | -0.005 | 0.041 | 1.000 | 3 / 0 / 7 | 0.027 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Longest STAY streak (rounds) | 39 | 40 | 8.308 | 4.475 | -3.833 | -6.428 | -1.025 | 0.006 | 0.862 | 3 / 0 / 7 | 0.027 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Blocked moves | 39 | 40 | 0.003 | 0.014 | 0.011 | 0.002 | 0.020 | 0.010 | 1.000 | 4 / 6 / 0 | 0.125 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Oscillation (A→B→A) | 39 | 39 | 0.124 | 0.124 | -0.000 | -0.056 | 0.049 | 0.998 | 1.000 | 6 / 0 / 4 | 0.770 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Messages that wait / ask to confirm | 39 | 40 | 0.624 | 0.727 | 0.104 | 0.026 | 0.169 | 0.009 | 1.000 | 7 / 0 / 3 | 0.064 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Round of the first exit | 32 | 28 | 10.000 | 11.821 | 1.821 | 0.028 | 3.241 | 0.047 | 1.000 | 6 / 0 / 4 | 0.375 | same |
| 2A2L1G interdependent | gpt-oss 120b | none | learned-v19 | Round the last gem was collected | 32 | 34 | 3.719 | 5.176 | 1.458 | 0.353 | 2.751 | 0.001 | 0.193 | 6 / 2 / 1 | 0.062 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | STAY share | 40 | 40 | 0.400 | 0.359 | -0.040 | -0.099 | 0.024 | 0.222 | 1.000 | 3 / 0 / 7 | 0.322 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Longest STAY streak (rounds) | 40 | 40 | 8.175 | 5.600 | -2.575 | -4.200 | -0.950 | 0.001 | 0.134 | 2 / 1 / 7 | 0.031 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Blocked moves | 40 | 40 | 0.000 | 0.008 | 0.008 | 0.000 | 0.017 | 0.058 | 1.000 | 3 / 7 / 0 | 0.250 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Oscillation (A→B→A) | 39 | 39 | 0.115 | 0.165 | 0.050 | 0.002 | 0.097 | 0.038 | 1.000 | 6 / 0 / 4 | 0.084 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Messages that wait / ask to confirm | 40 | 40 | 0.776 | 0.844 | 0.068 | 0.012 | 0.133 | 0.014 | 1.000 | 7 / 0 / 3 | 0.084 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Round of the first exit | 36 | 23 | 9.833 | 10.913 | 1.080 | -0.374 | 2.469 | 0.134 | 1.000 | 7 / 1 / 2 | 0.203 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-coop-all | Round the last gem was collected | 34 | 30 | 4.941 | 4.600 | -0.341 | -1.243 | 0.678 | 0.572 | 1.000 | 3 / 4 / 2 | 0.438 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | STAY share | 40 | 40 | 0.400 | 0.317 | -0.082 | -0.168 | 0.008 | 0.075 | 1.000 | 3 / 0 / 7 | 0.131 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Longest STAY streak (rounds) | 40 | 40 | 8.175 | 4.475 | -3.700 | -6.601 | -1.050 | 0.004 | 0.691 | 3 / 0 / 7 | 0.043 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Blocked moves | 40 | 40 | 0.000 | 0.014 | 0.014 | 0.002 | 0.027 | 0.016 | 1.000 | 4 / 6 / 0 | 0.125 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Oscillation (A→B→A) | 39 | 39 | 0.115 | 0.124 | 0.009 | -0.032 | 0.041 | 0.614 | 1.000 | 8 / 0 / 2 | 0.432 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Messages that wait / ask to confirm | 40 | 40 | 0.776 | 0.727 | -0.049 | -0.107 | 0.010 | 0.110 | 1.000 | 3 / 0 / 7 | 0.275 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Round of the first exit | 36 | 28 | 9.833 | 11.821 | 1.988 | 0.865 | 3.055 | 0.000 | 0.070 | 8 / 0 / 2 | 0.010 | same |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | learned-v19 | Round the last gem was collected | 34 | 34 | 4.941 | 5.176 | 0.235 | -0.683 | 1.300 | 0.678 | 1.000 | 4 / 3 / 2 | 0.438 | same |

## How the runs ended

| family | model | memory_id | n | all exited, every gem | all exited, gem missed | round limit | agent died | invalid action | parse failure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G cooperative | gpt-oss 120b | learned | 20 | 0.60 | 0.10 | 0.10 | 0.05 | 0.15 | 0.00 |
| 2A1L1G cooperative | gpt-oss 120b | learned-v10 | 20 | 0.45 | 0.05 | 0.30 | 0.10 | 0.10 | 0.00 |
| 2A1L1G cooperative | gpt-oss 120b | learned-v5 | 20 | 0.45 | 0.25 | 0.20 | 0.05 | 0.05 | 0.00 |
| 2A1L1G cooperative | gpt-oss 120b | none | 20 | 0.20 | 0.00 | 0.70 | 0.05 | 0.05 | 0.00 |
| 2A1L1G cooperative | gpt-oss 120b | offline-pairs-coop | 20 | 0.45 | 0.30 | 0.20 | 0.05 | 0.00 | 0.00 |
| 2A1L1G cooperative | gpt-oss 120b | offline-single-coop | 20 | 0.40 | 0.15 | 0.25 | 0.05 | 0.05 | 0.10 |
| 2A1L1G cooperative | gpt-oss 120b | rules-only | 20 | 0.25 | 0.00 | 0.75 | 0.00 | 0.00 | 0.00 |
| 2A2L1G interdependent | gpt-oss 120b | learned-coop-all | 40 | 0.35 | 0.05 | 0.40 | 0.17 | 0.03 | 0.00 |
| 2A2L1G interdependent | gpt-oss 120b | learned-v19 | 40 | 0.47 | 0.00 | 0.33 | 0.15 | 0.05 | 0.00 |
| 2A2L1G interdependent | gpt-oss 120b | none | 39 | 0.28 | 0.00 | 0.64 | 0.05 | 0.03 | 0.00 |
| 2A2L1G interdependent | gpt-oss 120b | rules-only-coop-all | 40 | 0.28 | 0.03 | 0.68 | 0.00 | 0.03 | 0.00 |


## Amount of training (memory version)

Version 0 = no memory. Mean with a 95 % interval from resampling maps; `rules_only_mean` for reference.

| family | model | metric | version | memory_ids | n | mean | ci_low | ci_high | rules_only_mean | past_rounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G cooperative | gpt-oss 120b | Success rate | 0 | none | 20 | 0.200 | 0.050 | 0.350 | 0.250 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Success rate | 5 | learned-v5 | 20 | 0.700 | 0.350 | 0.950 | 0.250 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Success rate | 10 | learned-v10 | 20 | 0.500 | 0.200 | 0.800 | 0.250 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Success rate | 19 | learned | 20 | 0.700 | 0.450 | 0.900 | 0.250 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Score / max score (corrected) | 0 | none | 20 | 0.537 | 0.412 | 0.637 | 0.562 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Score / max score (corrected) | 5 | learned-v5 | 20 | 0.750 | 0.600 | 0.887 | 0.562 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Score / max score (corrected) | 10 | learned-v10 | 20 | 0.600 | 0.400 | 0.850 | 0.562 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Score / max score (corrected) | 19 | learned | 20 | 0.713 | 0.525 | 0.900 | 0.562 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Round-limit rate | 0 | none | 20 | 0.700 | 0.450 | 0.900 | 0.750 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Round-limit rate | 5 | learned-v5 | 20 | 0.200 | 0.000 | 0.600 | 0.750 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Round-limit rate | 10 | learned-v10 | 20 | 0.300 | 0.000 | 0.600 | 0.750 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Round-limit rate | 19 | learned | 20 | 0.100 | 0.000 | 0.200 | 0.750 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | STAY share | 0 | none | 20 | 0.545 | 0.421 | 0.645 | 0.651 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | STAY share | 5 | learned-v5 | 20 | 0.373 | 0.219 | 0.609 | 0.651 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | STAY share | 10 | learned-v10 | 20 | 0.373 | 0.186 | 0.572 | 0.651 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | STAY share | 19 | learned | 20 | 0.259 | 0.166 | 0.352 | 0.651 | 5 |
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
| 2A1L1G cooperative | gpt-oss 120b | Success rate | 0, 5, 10, 19 | 80 | 0.201 | 0.060 | 0.319 | 0.002 | 0.291 | 0.009 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Score / max score (corrected) | 0, 5, 10, 19 | 80 | 0.060 | -0.044 | 0.158 | 0.280 | 0.178 | 0.114 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | Round-limit rate | 0, 5, 10, 19 | 80 | -0.261 | -0.354 | -0.171 | 0.000 | -0.406 | 0.000 | 5 |
| 2A1L1G cooperative | gpt-oss 120b | STAY share | 0, 5, 10, 19 | 80 | -0.135 | -0.191 | -0.089 | 0.000 | -0.366 | 0.001 | 5 |
| 2A2L1G interdependent | gpt-oss 120b | Success rate | 0, 19, 39 | 119 | 0.029 | -0.025 | 0.087 | 0.300 | 0.097 | 0.293 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | Score / max score (corrected) | 0, 19, 39 | 119 | 0.003 | -0.037 | 0.043 | 0.900 | 0.022 | 0.812 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | Round-limit rate | 0, 19, 39 | 119 | -0.060 | -0.118 | -0.009 | 0.015 | -0.195 | 0.033 | 2 |
| 2A2L1G interdependent | gpt-oss 120b | STAY share | 0, 19, 39 | 119 | -0.027 | -0.056 | 0.005 | 0.095 | -0.145 | 0.115 | 2 |

Figures: `memory_effects_*.png` (effects), `memory_per_world_*.png` (per map), `memory_outcomes_*.png` (how the runs ended), `memory_versions_*.png` (amount of training).
