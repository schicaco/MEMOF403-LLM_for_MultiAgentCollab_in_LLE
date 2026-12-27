# Agents' messages

Generated 2026-12-25 21:46 by `tests/analysis/analyse_results_message.py`.

A **claim** is a message in which the agent says, about itself, that it moves to or stays at a given cell. Only configurations with communication, completed runs, memory batches excluded. Models are never pooled.

# 1. Do messages describe what the agents did?

Each claim is checked against the agent's position at the next round.

Columns: `claim_share` = share of LLM replies with a claim (lower bound, the patterns are conservative); `move_target_reached` / `stay_claim_correct` = share of move / stay claims where the agent is at the named cell the next round; `other_miss_rate` = share of claims that end somewhere else for no visible reason (upper bound on real say/do mismatches); `blocked_move_rate` = share of all LLM move actions that left the agent in place.

Misses (claim not reached) are split into:

- `miss_blocked_move`: the announced move was taken, but the agent did not move (e.g. collision).
- `miss_stayed_named_other_cell`: the agent stayed and the cell was a plan for later (parser false positive).
- `miss_moved_toward_target`: the agent moved closer to a target several steps away.
- `miss_other`: the agent ended somewhere else (possible real mismatch).

## Main batches

| family | model | config | llm_replies | claim_share | move_claims | move_target_reached | stay_claims | stay_claim_correct | other_miss_rate | blocked_move_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L_independent | gpt-oss 120b | All configs | 1303 | 0.758 | 925 | 0.962 | 63 | 1.000 | 0.000 | 0.035 |
| 2A1L_independent | gpt-oss 120b | Com | 332 | 0.792 | 252 | 0.937 | 11 | 1.000 | 0.000 | 0.060 |
| 2A1L_independent | gpt-oss 120b | CoT+Com | 345 | 0.713 | 242 | 0.938 | 4 | 1.000 | 0.000 | 0.056 |
| 2A1L_independent | gpt-oss 120b | Act+Com | 216 | 0.787 | 153 | 1.000 | 17 | 1.000 | 0.000 | 0.000 |
| 2A1L_independent | gpt-oss 120b | Act+CoT+Com | 410 | 0.754 | 278 | 0.986 | 31 | 1.000 | 0.000 | 0.011 |
| 2A2L1G_independent | gpt-oss 120b | All configs | 1509 | 0.767 | 1119 | 0.935 | 39 | 1.000 | 0.001 | 0.044 |
| 2A2L1G_independent | gpt-oss 120b | Com | 402 | 0.803 | 318 | 0.931 | 5 | 1.000 | 0.003 | 0.066 |
| 2A2L1G_independent | gpt-oss 120b | CoT+Com | 395 | 0.701 | 273 | 0.883 | 4 | 1.000 | 0.000 | 0.077 |
| 2A2L1G_independent | gpt-oss 120b | Act+Com | 215 | 0.851 | 177 | 0.915 | 6 | 1.000 | 0.000 | 0.040 |
| 2A2L1G_independent | gpt-oss 120b | Act+CoT+Com | 497 | 0.755 | 351 | 0.989 | 24 | 1.000 | 0.000 | 0.000 |
| 2A1L_cooperative | gpt-oss 120b | All configs | 3759 | 0.685 | 1454 | 0.925 | 1121 | 0.999 | 0.000 | 0.031 |
| 2A1L_cooperative | gpt-oss 120b | Com | 851 | 0.690 | 344 | 0.939 | 243 | 1.000 | 0.002 | 0.036 |
| 2A1L_cooperative | gpt-oss 120b | CoT+Com | 1007 | 0.641 | 367 | 0.891 | 278 | 1.000 | 0.000 | 0.031 |
| 2A1L_cooperative | gpt-oss 120b | Act+Com | 768 | 0.732 | 321 | 0.947 | 241 | 1.000 | 0.000 | 0.023 |
| 2A1L_cooperative | gpt-oss 120b | Act+CoT+Com | 1133 | 0.689 | 422 | 0.927 | 359 | 0.997 | 0.000 | 0.033 |
| 2A1L1G_cooperative | gpt-oss 20b | All configs | 3453 | 0.291 | 434 | 0.811 | 571 | 0.993 | 0.005 | 0.118 |
| 2A1L1G_cooperative | gpt-oss 20b | Com | 293 | 0.324 | 74 | 0.811 | 21 | 1.000 | 0.000 | 0.188 |
| 2A1L1G_cooperative | gpt-oss 20b | CoT+Com | 1372 | 0.222 | 139 | 0.906 | 165 | 0.988 | 0.010 | 0.030 |
| 2A1L1G_cooperative | gpt-oss 20b | Act+Com | 294 | 0.388 | 55 | 0.727 | 59 | 1.000 | 0.000 | 0.197 |
| 2A1L1G_cooperative | gpt-oss 20b | Act+CoT+Com | 1494 | 0.329 | 166 | 0.759 | 326 | 0.994 | 0.004 | 0.154 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | 6095 | 0.692 | 2038 | 0.902 | 2178 | 1.000 | 0.003 | 0.052 |
| 2A1L1G_cooperative | gpt-oss 120b | Com | 1653 | 0.733 | 680 | 0.871 | 531 | 0.998 | 0.006 | 0.076 |
| 2A1L1G_cooperative | gpt-oss 120b | CoT+Com | 1478 | 0.696 | 468 | 0.893 | 560 | 1.000 | 0.002 | 0.074 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | 1141 | 0.676 | 322 | 0.894 | 449 | 1.000 | 0.001 | 0.039 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | 1823 | 0.662 | 568 | 0.952 | 638 | 1.000 | 0.002 | 0.013 |
| 2A1L1G_cooperative | deepseek-v4.1-flash | All configs | 19 | 0.158 | 3 | 0.333 | 0 |  | 0.000 | 0.278 |
| 2A1L1G_cooperative | deepseek-v4.1-flash | CoT+Com | 14 | 0.214 | 3 | 0.333 | 0 |  | 0.000 | 0.385 |
| 2A1L1G_cooperative | deepseek-v4.1-flash | Act+CoT+Com | 5 | 0.000 | 0 |  | 0 |  |  | 0.000 |
| 2A2L1G_interdependent | gpt-oss 20b | All configs | 1340 | 0.282 | 158 | 0.848 | 220 | 0.991 | 0.008 | 0.054 |
| 2A2L1G_interdependent | gpt-oss 20b | Com | 91 | 0.231 | 17 | 0.824 | 4 | 1.000 | 0.000 | 0.127 |
| 2A2L1G_interdependent | gpt-oss 20b | CoT+Com | 575 | 0.237 | 61 | 0.951 | 75 | 0.987 | 0.007 | 0.025 |
| 2A2L1G_interdependent | gpt-oss 20b | Act+Com | 120 | 0.400 | 23 | 0.565 | 25 | 1.000 | 0.000 | 0.260 |
| 2A2L1G_interdependent | gpt-oss 20b | Act+CoT+Com | 554 | 0.312 | 57 | 0.860 | 116 | 0.991 | 0.012 | 0.005 |
| 2A2L1G_interdependent | gpt-oss 120b | All configs | 1782 | 0.727 | 719 | 0.950 | 576 | 1.000 | 0.001 | 0.036 |
| 2A2L1G_interdependent | gpt-oss 120b | Com | 509 | 0.756 | 196 | 0.985 | 189 | 1.000 | 0.000 | 0.021 |
| 2A2L1G_interdependent | gpt-oss 120b | CoT+Com | 396 | 0.712 | 191 | 0.880 | 91 | 1.000 | 0.000 | 0.081 |
| 2A2L1G_interdependent | gpt-oss 120b | Act+Com | 287 | 0.791 | 90 | 0.978 | 137 | 1.000 | 0.004 | 0.000 |
| 2A2L1G_interdependent | gpt-oss 120b | Act+CoT+Com | 590 | 0.680 | 242 | 0.967 | 159 | 1.000 | 0.000 | 0.023 |
| 2A2L1G_interdependent | deepseek-v4.1-flash | All configs | 29 | 0.103 | 1 | 1.000 | 2 | 1.000 | 0.000 | 0.000 |
| 2A2L1G_interdependent | deepseek-v4.1-flash | CoT+Com | 15 | 0.067 | 0 |  | 1 | 1.000 | 0.000 | 0.000 |
| 2A2L1G_interdependent | deepseek-v4.1-flash | Act+CoT+Com | 14 | 0.143 | 1 | 1.000 | 1 | 1.000 | 0.000 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | 3120 | 0.804 | 1740 | 0.948 | 767 | 1.000 | 0.001 | 0.037 |
| 4A3L4G_interdependent | gpt-oss 120b | Com | 589 | 0.750 | 318 | 0.899 | 124 | 1.000 | 0.005 | 0.081 |
| 4A3L4G_interdependent | gpt-oss 120b | CoT+Com | 474 | 0.797 | 212 | 0.929 | 166 | 1.000 | 0.000 | 0.070 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | 1001 | 0.868 | 630 | 0.968 | 239 | 1.000 | 0.000 | 0.011 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | 1056 | 0.775 | 580 | 0.960 | 238 | 1.000 | 0.001 | 0.025 |
| 4A3L4G_interdependent | deepseek-v4.1-flash | All configs | 10 | 0.200 | 0 |  | 2 | 1.000 | 0.000 | 0.000 |
| 4A3L4G_interdependent | deepseek-v4.1-flash | CoT+Com | 7 | 0.000 | 0 |  | 0 |  |  | 0.000 |
| 4A3L4G_interdependent | deepseek-v4.1-flash | Act+CoT+Com | 3 | 0.667 | 0 |  | 2 | 1.000 | 0.000 | 0.000 |


Misses by category (all configurations pooled):

| family | model | config | miss_blocked_move | miss_stayed_named_other_cell | miss_moved_toward_target | miss_other |
| --- | --- | --- | --- | --- | --- | --- |
| 2A1L_independent | gpt-oss 120b | All configs | 30 | 3 | 2 | 0 |
| 2A2L1G_independent | gpt-oss 120b | All configs | 51 | 19 | 2 | 1 |
| 2A1L_cooperative | gpt-oss 120b | All configs | 47 | 59 | 3 | 1 |
| 2A1L1G_cooperative | gpt-oss 20b | All configs | 60 | 15 | 6 | 5 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | 103 | 74 | 10 | 13 |
| 2A1L1G_cooperative | deepseek-v4.1-flash | All configs | 2 | 0 | 0 | 0 |
| 2A2L1G_interdependent | gpt-oss 20b | All configs | 12 | 6 | 5 | 3 |
| 2A2L1G_interdependent | gpt-oss 120b | All configs | 25 | 7 | 3 | 1 |
| 2A2L1G_interdependent | deepseek-v4.1-flash | All configs | 0 | 0 | 0 | 0 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | 64 | 20 | 3 | 3 |
| 4A3L4G_interdependent | deepseek-v4.1-flash | All configs | 0 | 0 | 0 | 0 |


## History verification batches

| family | model | config | llm_replies | claim_share | move_claims | move_target_reached | stay_claims | stay_claim_correct | other_miss_rate | blocked_move_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | 2773 | 0.665 | 1019 | 0.949 | 825 | 0.999 | 0.002 | 0.015 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | 1049 | 0.687 | 345 | 0.962 | 376 | 1.000 | 0.000 | 0.014 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | 1724 | 0.651 | 674 | 0.942 | 449 | 0.998 | 0.004 | 0.016 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | 4930 | 0.775 | 2738 | 0.953 | 1083 | 1.000 | 0.001 | 0.028 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | 2423 | 0.830 | 1447 | 0.955 | 565 | 1.000 | 0.001 | 0.025 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | 2507 | 0.722 | 1291 | 0.950 | 518 | 1.000 | 0.001 | 0.030 |


Misses by category (all configurations pooled):

| family | model | config | miss_blocked_move | miss_stayed_named_other_cell | miss_moved_toward_target | miss_other |
| --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | 17 | 26 | 6 | 4 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | 80 | 35 | 10 | 5 |


# 2. Do the agents keep their plans?

Pairs of consecutive rounds in which the same agent makes a claim. Each pair falls in one category (shares add up to 1 per episode): `moving_kept` (same cell or same direction while moving), `waiting_kept` (staying at the same cell), `target_kept_mixed` (same cell, once moving and once staying), `reversal` (opposite directions), `turn` (perpendicular), `switch` (moving <-> staying, other cell), `stay_elsewhere` (staying at different cells). `plan_kept` = moving_kept + waiting_kept + target_kept_mixed. Values are means over episodes.

## Main batches

All main batches showed 4 past rounds.

| family | model | config | past_rounds | runs_with_pairs | plan_pairs | plan_kept | moving_kept | waiting_kept | target_kept_mixed | reversal | turn | switch | stay_elsewhere |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L_independent | gpt-oss 120b | All configs | 4.000 | 148 | 667 | 0.515 | 0.469 | 0.035 | 0.011 | 0.081 | 0.387 | 0.017 | 0.000 |
| 2A1L_independent | gpt-oss 120b | Com | 4.000 | 38 | 188 | 0.533 | 0.512 | 0.011 | 0.011 | 0.046 | 0.408 | 0.013 | 0.000 |
| 2A1L_independent | gpt-oss 120b | CoT+Com | 4.000 | 37 | 180 | 0.423 | 0.415 | 0.000 | 0.008 | 0.027 | 0.533 | 0.017 | 0.000 |
| 2A1L_independent | gpt-oss 120b | Act+Com | 4.000 | 33 | 78 | 0.609 | 0.518 | 0.081 | 0.010 | 0.169 | 0.182 | 0.040 | 0.000 |
| 2A1L_independent | gpt-oss 120b | Act+CoT+Com | 4.000 | 40 | 221 | 0.505 | 0.437 | 0.053 | 0.015 | 0.091 | 0.402 | 0.002 | 0.000 |
| 2A2L1G_independent | gpt-oss 120b | All configs | 4.000 | 142 | 789 | 0.498 | 0.477 | 0.010 | 0.011 | 0.079 | 0.401 | 0.022 | 0.000 |
| 2A2L1G_independent | gpt-oss 120b | Com | 4.000 | 39 | 247 | 0.390 | 0.387 | 0.000 | 0.003 | 0.101 | 0.493 | 0.016 | 0.000 |
| 2A2L1G_independent | gpt-oss 120b | CoT+Com | 4.000 | 35 | 200 | 0.501 | 0.497 | 0.004 | 0.000 | 0.032 | 0.444 | 0.023 | 0.000 |
| 2A2L1G_independent | gpt-oss 120b | Act+Com | 4.000 | 28 | 73 | 0.612 | 0.600 | 0.000 | 0.012 | 0.084 | 0.274 | 0.030 | 0.000 |
| 2A2L1G_independent | gpt-oss 120b | Act+CoT+Com | 4.000 | 40 | 269 | 0.520 | 0.460 | 0.032 | 0.027 | 0.096 | 0.364 | 0.021 | 0.000 |
| 2A1L_cooperative | gpt-oss 120b | All configs | 4.000 | 154 | 1783 | 0.658 | 0.284 | 0.302 | 0.071 | 0.061 | 0.151 | 0.129 | 0.001 |
| 2A1L_cooperative | gpt-oss 120b | Com | 4.000 | 37 | 397 | 0.654 | 0.286 | 0.292 | 0.075 | 0.067 | 0.174 | 0.106 | 0.000 |
| 2A1L_cooperative | gpt-oss 120b | CoT+Com | 4.000 | 38 | 473 | 0.671 | 0.334 | 0.270 | 0.067 | 0.050 | 0.172 | 0.107 | 0.000 |
| 2A1L_cooperative | gpt-oss 120b | Act+Com | 4.000 | 39 | 334 | 0.631 | 0.274 | 0.308 | 0.048 | 0.061 | 0.139 | 0.170 | 0.000 |
| 2A1L_cooperative | gpt-oss 120b | Act+CoT+Com | 4.000 | 40 | 579 | 0.675 | 0.245 | 0.336 | 0.094 | 0.068 | 0.123 | 0.131 | 0.003 |
| 2A1L1G_cooperative | gpt-oss 20b | All configs | 4.000 | 107 | 404 | 0.682 | 0.148 | 0.434 | 0.099 | 0.077 | 0.137 | 0.105 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 20b | Com | 4.000 | 15 | 20 | 0.422 | 0.289 | 0.133 | 0.000 | 0.111 | 0.289 | 0.178 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 20b | CoT+Com | 4.000 | 37 | 116 | 0.599 | 0.101 | 0.426 | 0.073 | 0.120 | 0.227 | 0.054 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 20b | Act+Com | 4.000 | 11 | 20 | 0.924 | 0.409 | 0.394 | 0.121 | 0.000 | 0.000 | 0.076 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 20b | Act+CoT+Com | 4.000 | 44 | 248 | 0.778 | 0.075 | 0.553 | 0.150 | 0.048 | 0.044 | 0.130 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | 4.000 | 239 | 2982 | 0.697 | 0.212 | 0.405 | 0.080 | 0.052 | 0.146 | 0.104 | 0.002 |
| 2A1L1G_cooperative | gpt-oss 120b | Com | 4.000 | 62 | 915 | 0.614 | 0.253 | 0.301 | 0.059 | 0.060 | 0.201 | 0.123 | 0.002 |
| 2A1L1G_cooperative | gpt-oss 120b | CoT+Com | 4.000 | 54 | 799 | 0.739 | 0.242 | 0.428 | 0.068 | 0.057 | 0.126 | 0.078 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | 4.000 | 61 | 371 | 0.724 | 0.168 | 0.466 | 0.090 | 0.031 | 0.110 | 0.135 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | 4.000 | 62 | 897 | 0.716 | 0.186 | 0.429 | 0.100 | 0.060 | 0.142 | 0.078 | 0.005 |
| 2A2L1G_interdependent | gpt-oss 20b | All configs | 4.000 | 36 | 148 | 0.704 | 0.098 | 0.560 | 0.046 | 0.035 | 0.094 | 0.165 | 0.002 |
| 2A2L1G_interdependent | gpt-oss 20b | Com | 4.000 | 1 | 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | 0.000 |
| 2A2L1G_interdependent | gpt-oss 20b | CoT+Com | 4.000 | 15 | 50 | 0.700 | 0.133 | 0.511 | 0.056 | 0.067 | 0.119 | 0.114 | 0.000 |
| 2A2L1G_interdependent | gpt-oss 20b | Act+Com | 4.000 | 5 | 8 | 0.433 | 0.067 | 0.367 | 0.000 | 0.000 | 0.000 | 0.567 | 0.000 |
| 2A2L1G_interdependent | gpt-oss 20b | Act+CoT+Com | 4.000 | 15 | 89 | 0.845 | 0.080 | 0.711 | 0.053 | 0.018 | 0.040 | 0.094 | 0.004 |
| 2A2L1G_interdependent | gpt-oss 120b | All configs | 4.000 | 76 | 978 | 0.710 | 0.248 | 0.418 | 0.044 | 0.051 | 0.182 | 0.057 | 0.000 |
| 2A2L1G_interdependent | gpt-oss 120b | Com | 4.000 | 18 | 304 | 0.765 | 0.252 | 0.455 | 0.058 | 0.032 | 0.127 | 0.076 | 0.000 |
| 2A2L1G_interdependent | gpt-oss 120b | CoT+Com | 4.000 | 19 | 227 | 0.542 | 0.310 | 0.195 | 0.038 | 0.090 | 0.312 | 0.056 | 0.000 |
| 2A2L1G_interdependent | gpt-oss 120b | Act+Com | 4.000 | 19 | 136 | 0.863 | 0.219 | 0.618 | 0.026 | 0.012 | 0.112 | 0.013 | 0.000 |
| 2A2L1G_interdependent | gpt-oss 120b | Act+CoT+Com | 4.000 | 20 | 311 | 0.676 | 0.215 | 0.407 | 0.054 | 0.068 | 0.174 | 0.082 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | 4.000 | 29 | 1850 | 0.601 | 0.331 | 0.193 | 0.077 | 0.103 | 0.186 | 0.110 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Com | 4.000 | 8 | 332 | 0.545 | 0.374 | 0.126 | 0.046 | 0.109 | 0.229 | 0.115 | 0.002 |
| 4A3L4G_interdependent | gpt-oss 120b | CoT+Com | 4.000 | 5 | 308 | 0.629 | 0.265 | 0.303 | 0.061 | 0.096 | 0.152 | 0.123 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | 4.000 | 8 | 636 | 0.642 | 0.363 | 0.202 | 0.076 | 0.086 | 0.174 | 0.098 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | 4.000 | 8 | 574 | 0.596 | 0.297 | 0.181 | 0.118 | 0.119 | 0.175 | 0.110 | 0.000 |


## History verification batches

Figures: `plan_<family>_<model>.png`.

| family | model | config | past_rounds | runs_with_pairs | plan_pairs | plan_kept | moving_kept | waiting_kept | target_kept_mixed | reversal | turn | switch | stay_elsewhere |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | 0.000 | 39 | 290 | 0.580 | 0.209 | 0.309 | 0.063 | 0.067 | 0.199 | 0.153 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | 1.000 | 20 | 199 | 0.765 | 0.152 | 0.545 | 0.069 | 0.060 | 0.111 | 0.063 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | 2.000 | 20 | 189 | 0.627 | 0.156 | 0.432 | 0.039 | 0.096 | 0.184 | 0.094 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | 3.000 | 19 | 195 | 0.685 | 0.213 | 0.419 | 0.053 | 0.077 | 0.172 | 0.061 | 0.004 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | 4.000 | 20 | 154 | 0.710 | 0.213 | 0.376 | 0.120 | 0.032 | 0.145 | 0.113 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | 5.000 | 20 | 204 | 0.702 | 0.176 | 0.477 | 0.050 | 0.080 | 0.182 | 0.035 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | 0.000 | 19 | 84 | 0.584 | 0.214 | 0.339 | 0.031 | 0.013 | 0.152 | 0.251 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | 1.000 | 10 | 73 | 0.921 | 0.125 | 0.733 | 0.064 | 0.009 | 0.049 | 0.020 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | 2.000 | 10 | 58 | 0.665 | 0.097 | 0.524 | 0.044 | 0.067 | 0.174 | 0.095 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | 3.000 | 9 | 64 | 0.692 | 0.194 | 0.447 | 0.051 | 0.065 | 0.171 | 0.072 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | 4.000 | 10 | 49 | 0.738 | 0.267 | 0.373 | 0.099 | 0.010 | 0.138 | 0.113 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | 5.000 | 10 | 54 | 0.689 | 0.146 | 0.521 | 0.022 | 0.090 | 0.208 | 0.013 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | 0.000 | 20 | 206 | 0.577 | 0.204 | 0.280 | 0.093 | 0.119 | 0.243 | 0.061 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | 1.000 | 10 | 126 | 0.609 | 0.179 | 0.357 | 0.074 | 0.111 | 0.173 | 0.106 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | 2.000 | 10 | 131 | 0.589 | 0.215 | 0.339 | 0.035 | 0.125 | 0.194 | 0.093 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | 3.000 | 10 | 131 | 0.679 | 0.230 | 0.394 | 0.055 | 0.088 | 0.173 | 0.052 | 0.008 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | 4.000 | 10 | 105 | 0.681 | 0.159 | 0.380 | 0.141 | 0.055 | 0.152 | 0.112 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | 5.000 | 10 | 150 | 0.715 | 0.206 | 0.432 | 0.077 | 0.070 | 0.157 | 0.058 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | 0.000 | 15 | 903 | 0.517 | 0.284 | 0.162 | 0.071 | 0.154 | 0.230 | 0.099 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | 1.000 | 8 | 433 | 0.568 | 0.298 | 0.185 | 0.085 | 0.120 | 0.187 | 0.125 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | 2.000 | 8 | 511 | 0.531 | 0.313 | 0.126 | 0.093 | 0.164 | 0.177 | 0.126 | 0.002 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | 3.000 | 8 | 393 | 0.686 | 0.361 | 0.257 | 0.068 | 0.053 | 0.142 | 0.118 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | 4.000 | 8 | 450 | 0.598 | 0.265 | 0.202 | 0.130 | 0.097 | 0.181 | 0.122 | 0.002 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | 0.000 | 8 | 498 | 0.549 | 0.308 | 0.180 | 0.062 | 0.109 | 0.227 | 0.115 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | 1.000 | 4 | 191 | 0.514 | 0.285 | 0.151 | 0.078 | 0.174 | 0.219 | 0.092 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | 2.000 | 4 | 339 | 0.623 | 0.353 | 0.162 | 0.108 | 0.097 | 0.160 | 0.120 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | 3.000 | 4 | 162 | 0.628 | 0.345 | 0.211 | 0.073 | 0.060 | 0.150 | 0.162 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | 4.000 | 4 | 241 | 0.523 | 0.256 | 0.104 | 0.163 | 0.124 | 0.230 | 0.123 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | 0.000 | 7 | 405 | 0.481 | 0.257 | 0.142 | 0.082 | 0.205 | 0.234 | 0.080 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | 1.000 | 4 | 242 | 0.622 | 0.311 | 0.219 | 0.092 | 0.066 | 0.154 | 0.158 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | 2.000 | 4 | 172 | 0.439 | 0.272 | 0.089 | 0.078 | 0.231 | 0.195 | 0.132 | 0.004 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | 3.000 | 4 | 231 | 0.744 | 0.377 | 0.303 | 0.064 | 0.047 | 0.135 | 0.075 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | 4.000 | 4 | 209 | 0.673 | 0.274 | 0.301 | 0.098 | 0.070 | 0.133 | 0.121 | 0.004 |


## Effect of history on plan consistency (verification batches)

`diff` = mean with history (>= 1 past round) − mean without (0); `slope` = change per extra past round. 95% CIs from a bootstrap over worlds (over runs within each history value when there is a single world), as in `analyse_results_history.py`. Full table: `plan_effects.csv`.

| family | model | config | metric | n | mean_h0 | mean_h1plus | diff | diff_ci_low | diff_ci_high | slope | slope_ci_low | slope_ci_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | plan_kept | 138 | 0.580 | 0.698 | 0.117 | -0.016 | 0.227 | 0.020 | -0.008 | 0.041 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | moving_kept | 138 | 0.209 | 0.182 | -0.027 | -0.084 | 0.026 | -0.000 | -0.016 | 0.020 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | waiting_kept | 138 | 0.309 | 0.450 | 0.141 | 0.011 | 0.248 | 0.018 | -0.010 | 0.041 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | reversal | 138 | 0.067 | 0.069 | 0.002 | -0.044 | 0.053 | -0.001 | -0.010 | 0.010 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | switch | 138 | 0.153 | 0.073 | -0.080 | -0.132 | -0.027 | -0.016 | -0.025 | -0.008 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | plan_kept | 68 | 0.584 | 0.742 | 0.158 | 0.004 | 0.291 | 0.012 | -0.026 | 0.042 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | moving_kept | 68 | 0.214 | 0.165 | -0.049 | -0.136 | 0.038 | 0.000 | -0.019 | 0.029 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | waiting_kept | 68 | 0.339 | 0.521 | 0.181 | 0.005 | 0.302 | 0.008 | -0.033 | 0.038 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | reversal | 68 | 0.013 | 0.048 | 0.035 | -0.006 | 0.094 | 0.011 | -0.003 | 0.029 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | switch | 68 | 0.251 | 0.062 | -0.188 | -0.296 | -0.083 | -0.034 | -0.054 | -0.016 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | plan_kept | 70 | 0.577 | 0.655 | 0.078 | -0.060 | 0.209 | 0.028 | 0.002 | 0.055 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | moving_kept | 70 | 0.204 | 0.198 | -0.007 | -0.060 | 0.046 | -0.001 | -0.018 | 0.015 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | waiting_kept | 70 | 0.280 | 0.381 | 0.101 | -0.014 | 0.213 | 0.027 | 0.006 | 0.048 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | reversal | 70 | 0.119 | 0.090 | -0.029 | -0.095 | 0.032 | -0.012 | -0.024 | -0.001 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | switch | 70 | 0.061 | 0.084 | 0.023 | -0.022 | 0.067 | 0.001 | -0.010 | 0.011 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | plan_kept | 47 | 0.517 | 0.596 | 0.078 | 0.005 | 0.151 | 0.029 | 0.006 | 0.051 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | moving_kept | 47 | 0.284 | 0.309 | 0.025 | -0.043 | 0.093 | 0.004 | -0.017 | 0.025 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | waiting_kept | 47 | 0.162 | 0.193 | 0.030 | -0.034 | 0.094 | 0.014 | -0.009 | 0.038 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | reversal | 47 | 0.154 | 0.109 | -0.045 | -0.093 | 0.004 | -0.018 | -0.031 | -0.005 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | switch | 47 | 0.099 | 0.123 | 0.024 | -0.007 | 0.054 | 0.005 | -0.005 | 0.016 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | plan_kept | 24 | 0.549 | 0.572 | 0.023 | -0.072 | 0.115 | 0.007 | -0.026 | 0.038 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | moving_kept | 24 | 0.308 | 0.310 | 0.002 | -0.114 | 0.108 | -0.003 | -0.037 | 0.031 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | waiting_kept | 24 | 0.180 | 0.157 | -0.023 | -0.110 | 0.066 | -0.009 | -0.035 | 0.017 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | reversal | 24 | 0.109 | 0.114 | 0.005 | -0.037 | 0.050 | -0.006 | -0.020 | 0.009 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | switch | 24 | 0.115 | 0.124 | 0.009 | -0.034 | 0.052 | 0.007 | -0.007 | 0.023 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | plan_kept | 23 | 0.481 | 0.619 | 0.138 | 0.049 | 0.230 | 0.051 | 0.032 | 0.072 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | moving_kept | 23 | 0.257 | 0.309 | 0.052 | -0.011 | 0.129 | 0.012 | -0.007 | 0.034 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | waiting_kept | 23 | 0.142 | 0.228 | 0.086 | -0.001 | 0.166 | 0.039 | 0.011 | 0.067 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | reversal | 23 | 0.205 | 0.103 | -0.102 | -0.167 | -0.038 | -0.031 | -0.047 | -0.017 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | switch | 23 | 0.080 | 0.121 | 0.041 | 0.005 | 0.075 | 0.003 | -0.009 | 0.017 |

