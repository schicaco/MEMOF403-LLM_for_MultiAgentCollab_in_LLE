# History rounds: effect sizes and process metrics

Generated 2026-12-31 15:43 by `tests/analysis/analyse_results_history.py`.

History-rounds verification batches, completed runs. `diff` = mean with history (≥ 1 past round) − mean without (0 past rounds). `slope` = change per extra past round (OLS). 95% CIs from a bootstrap (5000 resamples) over worlds; with a single world, over runs within each history value. `diff_bound`: differences larger than ±bound are excluded at the 95% level. Rates are shares between 0 and 1.

## Coverage

| family | model | config | past=0 | past=1 | past=2 | past=3 | past=4 | past=5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | 20 | 10 | 10 | 10 | 10 | 10 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | 20 | 10 | 10 | 10 | 10 | 10 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | 8 | 4 | 4 | 4 | 4 | 0 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | 8 | 4 | 4 | 4 | 4 | 0 |


Run dates (from chat_log.csv) per history value:

| family | model | past_rounds | day |
| --- | --- | --- | --- |
| 2A1L1G_cooperative | gpt-oss 120b | 0.00 | 2026-12-16, 2026-12-22 |
| 2A1L1G_cooperative | gpt-oss 120b | 1.00 | 2026-12-16 |
| 2A1L1G_cooperative | gpt-oss 120b | 2.00 | 2026-12-16 |
| 2A1L1G_cooperative | gpt-oss 120b | 3.00 | 2026-12-16 |
| 2A1L1G_cooperative | gpt-oss 120b | 4.00 | 2026-12-16 |
| 2A1L1G_cooperative | gpt-oss 120b | 5.00 | 2026-12-23 |
| 4A3L4G_interdependent | gpt-oss 120b | 0.00 | 2026-12-16, 2026-12-17, 2026-12-22 |
| 4A3L4G_interdependent | gpt-oss 120b | 1.00 | 2026-12-17 |
| 4A3L4G_interdependent | gpt-oss 120b | 2.00 | 2026-12-17 |
| 4A3L4G_interdependent | gpt-oss 120b | 3.00 | 2026-12-17 |
| 4A3L4G_interdependent | gpt-oss 120b | 4.00 | 2026-12-17 |


## Effect sizes, all runs

Figures: `effects_<family>_<model>.png`.

| family | model | config | metric | n | n_worlds | mean_h0 | mean_h1plus | diff | diff_ci_low | diff_ci_high | diff_bound | slope | slope_ci_low | slope_ci_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | score_ratio | 140 | 10 | 0.625 | 0.580 | -0.045 | -0.112 | 0.025 | 0.112 | -0.017 | -0.038 | 0.006 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | success | 140 | 10 | 0.300 | 0.240 | -0.060 | -0.185 | 0.050 | 0.185 | -0.018 | -0.044 | 0.011 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | exit_rate | 140 | 10 | 0.637 | 0.595 | -0.042 | -0.117 | 0.032 | 0.117 | -0.015 | -0.033 | 0.007 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | death_rate | 140 | 10 | 0.025 | 0.025 | 0.000 | -0.048 | 0.050 | 0.050 | 0.003 | -0.008 | 0.016 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | gem_rate | 140 | 10 | 0.975 | 0.940 | -0.035 | -0.140 | 0.055 | 0.140 | -0.015 | -0.040 | 0.008 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | hit_round_limit | 140 | 10 | 0.650 | 0.700 | 0.050 | -0.115 | 0.250 | 0.250 | 0.007 | -0.027 | 0.046 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | stay_share | 140 | 10 | 0.469 | 0.506 | 0.037 | -0.050 | 0.129 | 0.129 | 0.007 | -0.007 | 0.023 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | blocked_rate | 140 | 10 | 0.000 | 0.014 | 0.014 | 0.005 | 0.025 | 0.025 | 0.003 | -0.000 | 0.008 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | oscillation_rate | 140 | 10 | 0.180 | 0.126 | -0.054 | -0.082 | -0.025 | 0.082 | -0.008 | -0.015 | -0.001 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | revisit_rate | 140 | 10 | 0.186 | 0.110 | -0.076 | -0.121 | -0.035 | 0.121 | -0.014 | -0.022 | -0.005 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | longest_stay_streak | 140 | 10 | 7.975 | 9.960 | 1.985 | -0.670 | 4.525 | 4.525 | 0.519 | 0.059 | 0.959 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | score_ratio | 70 | 10 | 0.775 | 0.565 | -0.210 | -0.300 | -0.120 | 0.300 | -0.060 | -0.092 | -0.030 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | success | 70 | 10 | 0.550 | 0.200 | -0.350 | -0.540 | -0.160 | 0.540 | -0.083 | -0.119 | -0.048 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | exit_rate | 70 | 10 | 0.775 | 0.580 | -0.195 | -0.290 | -0.105 | 0.290 | -0.054 | -0.081 | -0.029 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | death_rate | 70 | 10 | 0.000 | 0.020 | 0.020 | 0.000 | 0.050 | 0.050 | 0.013 | 0.000 | 0.031 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | gem_rate | 70 | 10 | 1.000 | 0.940 | -0.060 | -0.160 | 0.000 | 0.160 | -0.024 | -0.061 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | hit_round_limit | 70 | 10 | 0.450 | 0.740 | 0.290 | 0.080 | 0.500 | 0.500 | 0.050 | 0.003 | 0.098 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | stay_share | 70 | 10 | 0.422 | 0.537 | 0.114 | 0.033 | 0.199 | 0.199 | 0.016 | 0.002 | 0.030 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | blocked_rate | 70 | 10 | 0.000 | 0.011 | 0.011 | 0.002 | 0.020 | 0.020 | 0.002 | -0.002 | 0.008 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | oscillation_rate | 70 | 10 | 0.163 | 0.107 | -0.057 | -0.080 | -0.032 | 0.080 | -0.003 | -0.012 | 0.008 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | revisit_rate | 70 | 10 | 0.164 | 0.098 | -0.066 | -0.094 | -0.037 | 0.094 | -0.008 | -0.020 | 0.004 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | longest_stay_streak | 70 | 10 | 5.950 | 10.520 | 4.570 | 2.380 | 6.650 | 6.650 | 0.887 | 0.353 | 1.414 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | score_ratio | 70 | 10 | 0.475 | 0.595 | 0.120 | 0.025 | 0.225 | 0.225 | 0.026 | 0.000 | 0.058 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | success | 70 | 10 | 0.050 | 0.280 | 0.230 | 0.120 | 0.340 | 0.340 | 0.048 | 0.012 | 0.092 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | exit_rate | 70 | 10 | 0.500 | 0.610 | 0.110 | 0.025 | 0.210 | 0.210 | 0.025 | 0.001 | 0.057 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | death_rate | 70 | 10 | 0.050 | 0.030 | -0.020 | -0.100 | 0.060 | 0.100 | -0.006 | -0.020 | 0.006 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | gem_rate | 70 | 10 | 0.950 | 0.940 | -0.010 | -0.140 | 0.130 | 0.140 | -0.006 | -0.032 | 0.021 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | hit_round_limit | 70 | 10 | 0.850 | 0.660 | -0.190 | -0.400 | 0.020 | 0.400 | -0.036 | -0.070 | 0.003 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | stay_share | 70 | 10 | 0.516 | 0.476 | -0.041 | -0.160 | 0.073 | 0.160 | -0.001 | -0.022 | 0.021 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | blocked_rate | 70 | 10 | 0.000 | 0.017 | 0.017 | 0.000 | 0.040 | 0.040 | 0.005 | 0.000 | 0.012 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | oscillation_rate | 70 | 10 | 0.196 | 0.145 | -0.052 | -0.104 | 0.008 | 0.104 | -0.013 | -0.028 | 0.003 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | revisit_rate | 70 | 10 | 0.209 | 0.122 | -0.087 | -0.166 | -0.012 | 0.166 | -0.020 | -0.039 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | longest_stay_streak | 70 | 10 | 10.000 | 9.400 | -0.600 | -4.320 | 2.930 | 4.320 | 0.150 | -0.548 | 0.910 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | score_ratio | 48 | 1 | 0.299 | 0.365 | 0.066 | -0.174 | 0.295 | 0.295 | 0.007 | -0.065 | 0.074 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | success | 48 | 1 | 0.062 | 0.188 | 0.125 | -0.062 | 0.281 | 0.281 | -0.006 | -0.050 | 0.031 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | exit_rate | 48 | 1 | 0.281 | 0.320 | 0.039 | -0.188 | 0.266 | 0.266 | -0.008 | -0.075 | 0.061 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | death_rate | 48 | 1 | 0.109 | 0.117 | 0.008 | -0.070 | 0.086 | 0.086 | -0.009 | -0.032 | 0.014 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | gem_rate | 48 | 1 | 0.484 | 0.570 | 0.086 | -0.164 | 0.328 | 0.328 | 0.016 | -0.063 | 0.095 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | hit_round_limit | 48 | 1 | 0.312 | 0.188 | -0.125 | -0.406 | 0.125 | 0.406 | 0.006 | -0.081 | 0.097 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | stay_share | 48 | 1 | 0.266 | 0.300 | 0.035 | -0.011 | 0.080 | 0.080 | 0.013 | -0.002 | 0.027 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | blocked_rate | 48 | 1 | 0.080 | 0.051 | -0.029 | -0.126 | 0.039 | 0.126 | -0.001 | -0.026 | 0.020 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | oscillation_rate | 46 | 1 | 0.259 | 0.230 | -0.028 | -0.086 | 0.036 | 0.086 | -0.001 | -0.020 | 0.021 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | revisit_rate | 48 | 1 | 0.290 | 0.288 | -0.001 | -0.078 | 0.080 | 0.080 | 0.009 | -0.015 | 0.034 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | longest_stay_streak | 48 | 1 | 10.125 | 11.562 | 1.438 | -4.282 | 7.156 | 7.156 | 0.734 | -1.113 | 2.719 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | score_ratio | 24 | 1 | 0.417 | 0.347 | -0.069 | -0.396 | 0.250 | 0.396 | -0.057 | -0.144 | 0.034 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | success | 24 | 1 | 0.125 | 0.312 | 0.188 | -0.125 | 0.438 | 0.438 | 0.000 | -0.081 | 0.069 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | exit_rate | 24 | 1 | 0.375 | 0.344 | -0.031 | -0.344 | 0.281 | 0.344 | -0.050 | -0.134 | 0.036 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | death_rate | 24 | 1 | 0.094 | 0.125 | 0.031 | -0.078 | 0.125 | 0.125 | 0.003 | -0.031 | 0.034 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | gem_rate | 24 | 1 | 0.625 | 0.484 | -0.141 | -0.453 | 0.188 | 0.453 | -0.075 | -0.164 | 0.019 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | hit_round_limit | 24 | 1 | 0.375 | 0.062 | -0.312 | -0.688 | 0.000 | 0.688 | -0.050 | -0.156 | 0.069 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | stay_share | 24 | 1 | 0.288 | 0.261 | -0.027 | -0.090 | 0.034 | 0.090 | -0.001 | -0.021 | 0.017 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | blocked_rate | 24 | 1 | 0.109 | 0.052 | -0.057 | -0.235 | 0.056 | 0.235 | -0.001 | -0.049 | 0.034 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | oscillation_rate | 23 | 1 | 0.220 | 0.228 | 0.008 | -0.059 | 0.081 | 0.081 | 0.015 | -0.015 | 0.052 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | revisit_rate | 24 | 1 | 0.261 | 0.289 | 0.028 | -0.072 | 0.134 | 0.134 | 0.020 | -0.019 | 0.055 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | longest_stay_streak | 24 | 1 | 11.000 | 7.062 | -3.938 | -11.127 | 2.250 | 11.127 | -1.106 | -3.044 | 0.644 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | score_ratio | 24 | 1 | 0.181 | 0.382 | 0.201 | -0.097 | 0.465 | 0.465 | 0.070 | -0.019 | 0.149 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | success | 24 | 1 | 0.000 | 0.062 | 0.062 | 0.000 | 0.188 | 0.188 | -0.013 | -0.037 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | exit_rate | 24 | 1 | 0.188 | 0.297 | 0.109 | -0.188 | 0.375 | 0.375 | 0.034 | -0.061 | 0.128 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | death_rate | 24 | 1 | 0.125 | 0.109 | -0.016 | -0.125 | 0.094 | 0.125 | -0.020 | -0.050 | 0.013 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | gem_rate | 24 | 1 | 0.344 | 0.656 | 0.312 | -0.016 | 0.609 | 0.609 | 0.106 | 0.006 | 0.195 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | hit_round_limit | 24 | 1 | 0.250 | 0.312 | 0.062 | -0.312 | 0.375 | 0.375 | 0.062 | -0.069 | 0.188 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | stay_share | 24 | 1 | 0.244 | 0.340 | 0.096 | 0.038 | 0.158 | 0.158 | 0.027 | 0.010 | 0.045 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | blocked_rate | 24 | 1 | 0.051 | 0.050 | -0.001 | -0.064 | 0.047 | 0.064 | -0.000 | -0.017 | 0.014 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | oscillation_rate | 23 | 1 | 0.298 | 0.233 | -0.065 | -0.142 | 0.022 | 0.142 | -0.018 | -0.034 | -0.001 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | revisit_rate | 24 | 1 | 0.318 | 0.288 | -0.030 | -0.139 | 0.085 | 0.139 | -0.002 | -0.030 | 0.028 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | longest_stay_streak | 24 | 1 | 9.250 | 16.062 | 6.812 | -1.939 | 14.938 | 14.938 | 2.575 | -0.231 | 5.431 |


## Sensitivity: main batch day only

Same analysis without the runs made on another day than the main batch (the new history-0 runs and, for 2A1L1G cooperative, the history-5 runs). Here history 0 is only the old history-1 runs, which also showed 0 past rounds.

| family | model | config | metric | n | n_worlds | mean_h0 | mean_h1plus | diff | diff_ci_low | diff_ci_high | diff_bound | slope | slope_ci_low | slope_ci_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | score_ratio | 100 | 10 | 0.600 | 0.594 | -0.006 | -0.091 | 0.078 | 0.091 | -0.007 | -0.025 | 0.015 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | success | 100 | 10 | 0.200 | 0.250 | 0.050 | -0.112 | 0.212 | 0.212 | 0.005 | -0.035 | 0.045 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | exit_rate | 100 | 10 | 0.600 | 0.606 | 0.006 | -0.075 | 0.081 | 0.081 | -0.003 | -0.020 | 0.020 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | death_rate | 100 | 10 | 0.000 | 0.019 | 0.019 | 0.000 | 0.044 | 0.044 | 0.005 | 0.000 | 0.013 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | gem_rate | 100 | 10 | 1.000 | 0.950 | -0.050 | -0.125 | 0.000 | 0.125 | -0.020 | -0.050 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | hit_round_limit | 100 | 10 | 0.800 | 0.700 | -0.100 | -0.263 | 0.075 | 0.263 | -0.025 | -0.065 | 0.015 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | stay_share | 100 | 10 | 0.502 | 0.504 | 0.002 | -0.084 | 0.090 | 0.090 | -0.000 | -0.024 | 0.022 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | blocked_rate | 100 | 10 | 0.000 | 0.011 | 0.011 | 0.004 | 0.020 | 0.020 | 0.001 | -0.002 | 0.005 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | oscillation_rate | 100 | 10 | 0.210 | 0.120 | -0.089 | -0.130 | -0.037 | 0.130 | -0.019 | -0.033 | -0.001 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | revisit_rate | 100 | 10 | 0.207 | 0.104 | -0.103 | -0.149 | -0.047 | 0.149 | -0.024 | -0.037 | -0.005 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | longest_stay_streak | 100 | 10 | 9.100 | 9.688 | 0.588 | -2.325 | 3.375 | 3.375 | 0.180 | -0.560 | 0.875 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | score_ratio | 50 | 10 | 0.650 | 0.600 | -0.050 | -0.188 | 0.088 | 0.188 | -0.022 | -0.055 | 0.005 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | success | 50 | 10 | 0.300 | 0.225 | -0.075 | -0.350 | 0.175 | 0.350 | -0.030 | -0.080 | 0.020 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | exit_rate | 50 | 10 | 0.650 | 0.613 | -0.037 | -0.175 | 0.100 | 0.175 | -0.015 | -0.040 | 0.005 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | death_rate | 50 | 10 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | gem_rate | 50 | 10 | 1.000 | 0.950 | -0.050 | -0.150 | 0.000 | 0.150 | -0.030 | -0.090 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | hit_round_limit | 50 | 10 | 0.700 | 0.750 | 0.050 | -0.200 | 0.325 | 0.325 | 0.010 | -0.040 | 0.060 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | stay_share | 50 | 10 | 0.490 | 0.549 | 0.058 | -0.046 | 0.177 | 0.177 | 0.011 | -0.007 | 0.033 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | blocked_rate | 50 | 10 | 0.000 | 0.009 | 0.009 | 0.002 | 0.018 | 0.018 | -0.000 | -0.005 | 0.006 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | oscillation_rate | 50 | 10 | 0.195 | 0.090 | -0.105 | -0.197 | -0.013 | 0.197 | -0.020 | -0.042 | 0.003 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | revisit_rate | 50 | 10 | 0.184 | 0.084 | -0.100 | -0.176 | -0.022 | 0.176 | -0.023 | -0.042 | -0.002 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | longest_stay_streak | 50 | 10 | 7.600 | 10.425 | 2.825 | 0.050 | 5.600 | 5.600 | 0.540 | 0.230 | 0.870 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | score_ratio | 50 | 10 | 0.550 | 0.588 | 0.037 | -0.013 | 0.088 | 0.088 | 0.007 | -0.025 | 0.045 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | success | 50 | 10 | 0.100 | 0.275 | 0.175 | 0.075 | 0.275 | 0.275 | 0.040 | -0.010 | 0.100 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | exit_rate | 50 | 10 | 0.550 | 0.600 | 0.050 | 0.000 | 0.100 | 0.100 | 0.010 | -0.015 | 0.045 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | death_rate | 50 | 10 | 0.000 | 0.037 | 0.037 | 0.000 | 0.087 | 0.087 | 0.010 | 0.000 | 0.025 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | gem_rate | 50 | 10 | 1.000 | 0.950 | -0.050 | -0.125 | 0.000 | 0.125 | -0.010 | -0.060 | 0.030 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | hit_round_limit | 50 | 10 | 0.900 | 0.650 | -0.250 | -0.450 | -0.100 | 0.450 | -0.060 | -0.130 | 0.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | stay_share | 50 | 10 | 0.514 | 0.460 | -0.054 | -0.182 | 0.048 | 0.182 | -0.012 | -0.054 | 0.027 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | blocked_rate | 50 | 10 | 0.000 | 0.013 | 0.013 | 0.000 | 0.033 | 0.033 | 0.003 | 0.000 | 0.009 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | oscillation_rate | 50 | 10 | 0.225 | 0.151 | -0.074 | -0.150 | 0.015 | 0.150 | -0.017 | -0.050 | 0.023 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | revisit_rate | 50 | 10 | 0.231 | 0.125 | -0.106 | -0.189 | -0.022 | 0.189 | -0.026 | -0.055 | 0.006 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | longest_stay_streak | 50 | 10 | 10.600 | 8.950 | -1.650 | -5.776 | 1.725 | 5.776 | -0.180 | -1.590 | 1.170 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | score_ratio | 40 | 1 | 0.389 | 0.365 | -0.024 | -0.347 | 0.292 | 0.347 | -0.018 | -0.101 | 0.065 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | success | 40 | 1 | 0.125 | 0.188 | 0.062 | -0.219 | 0.281 | 0.281 | -0.037 | -0.100 | 0.013 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | exit_rate | 40 | 1 | 0.375 | 0.320 | -0.055 | -0.359 | 0.250 | 0.359 | -0.034 | -0.113 | 0.050 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | death_rate | 40 | 1 | 0.062 | 0.117 | 0.055 | -0.039 | 0.133 | 0.133 | -0.003 | -0.031 | 0.022 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | gem_rate | 40 | 1 | 0.531 | 0.570 | 0.039 | -0.320 | 0.383 | 0.383 | 0.000 | -0.094 | 0.091 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | hit_round_limit | 40 | 1 | 0.375 | 0.188 | -0.188 | -0.562 | 0.156 | 0.562 | 0.013 | -0.087 | 0.113 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | stay_share | 40 | 1 | 0.280 | 0.300 | 0.020 | -0.046 | 0.089 | 0.089 | 0.010 | -0.008 | 0.028 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | blocked_rate | 40 | 1 | 0.127 | 0.051 | -0.076 | -0.250 | 0.043 | 0.250 | -0.007 | -0.044 | 0.022 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | oscillation_rate | 38 | 1 | 0.278 | 0.230 | -0.047 | -0.116 | 0.023 | 0.116 | -0.000 | -0.023 | 0.025 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | revisit_rate | 40 | 1 | 0.273 | 0.288 | 0.015 | -0.093 | 0.145 | 0.145 | 0.015 | -0.014 | 0.046 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | longest_stay_streak | 40 | 1 | 11.875 | 11.562 | -0.312 | -8.845 | 7.438 | 8.845 | 0.438 | -1.863 | 2.875 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | score_ratio | 20 | 1 | 0.611 | 0.347 | -0.264 | -0.618 | 0.174 | 0.618 | -0.106 | -0.197 | -0.003 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | success | 20 | 1 | 0.250 | 0.312 | 0.062 | -0.438 | 0.438 | 0.438 | -0.050 | -0.150 | 0.050 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | exit_rate | 20 | 1 | 0.562 | 0.344 | -0.219 | -0.594 | 0.203 | 0.594 | -0.100 | -0.188 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | death_rate | 20 | 1 | 0.000 | 0.125 | 0.125 | 0.062 | 0.188 | 0.188 | 0.019 | -0.013 | 0.050 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | gem_rate | 20 | 1 | 0.750 | 0.484 | -0.266 | -0.609 | 0.250 | 0.609 | -0.106 | -0.206 | 0.019 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | hit_round_limit | 20 | 1 | 0.500 | 0.062 | -0.438 | -0.938 | 0.062 | 0.938 | -0.050 | -0.150 | 0.100 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | stay_share | 20 | 1 | 0.307 | 0.261 | -0.046 | -0.135 | 0.048 | 0.135 | -0.002 | -0.025 | 0.020 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | blocked_rate | 20 | 1 | 0.173 | 0.052 | -0.121 | -0.447 | 0.073 | 0.447 | -0.007 | -0.071 | 0.043 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | oscillation_rate | 19 | 1 | 0.237 | 0.228 | -0.009 | -0.075 | 0.061 | 0.075 | 0.017 | -0.020 | 0.061 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | revisit_rate | 20 | 1 | 0.248 | 0.289 | 0.041 | -0.105 | 0.215 | 0.215 | 0.025 | -0.023 | 0.074 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | longest_stay_streak | 20 | 1 | 13.500 | 7.062 | -6.438 | -16.439 | 2.625 | 16.439 | -1.450 | -3.775 | 0.726 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | score_ratio | 20 | 1 | 0.167 | 0.382 | 0.215 | -0.194 | 0.535 | 0.535 | 0.069 | -0.033 | 0.164 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | success | 20 | 1 | 0.000 | 0.062 | 0.062 | 0.000 | 0.188 | 0.188 | -0.025 | -0.075 | 0.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | exit_rate | 20 | 1 | 0.188 | 0.297 | 0.109 | -0.297 | 0.422 | 0.422 | 0.031 | -0.087 | 0.144 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | death_rate | 20 | 1 | 0.125 | 0.109 | -0.016 | -0.156 | 0.125 | 0.156 | -0.025 | -0.062 | 0.019 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | gem_rate | 20 | 1 | 0.312 | 0.656 | 0.344 | -0.125 | 0.688 | 0.688 | 0.106 | -0.006 | 0.206 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | hit_round_limit | 20 | 1 | 0.250 | 0.312 | 0.062 | -0.438 | 0.438 | 0.438 | 0.075 | -0.075 | 0.225 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | stay_share | 20 | 1 | 0.253 | 0.340 | 0.087 | 0.009 | 0.182 | 0.182 | 0.022 | 0.001 | 0.046 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | blocked_rate | 20 | 1 | 0.081 | 0.050 | -0.031 | -0.145 | 0.044 | 0.145 | -0.006 | -0.030 | 0.012 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | oscillation_rate | 19 | 1 | 0.318 | 0.233 | -0.086 | -0.179 | 0.011 | 0.179 | -0.018 | -0.036 | 0.001 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | revisit_rate | 20 | 1 | 0.298 | 0.288 | -0.010 | -0.149 | 0.191 | 0.191 | 0.005 | -0.025 | 0.045 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | longest_stay_streak | 20 | 1 | 10.250 | 16.062 | 5.812 | -7.562 | 16.812 | 16.812 | 2.325 | -1.201 | 5.726 |


## History 0: the two sources

History 0 merges runs from the main batch day (old history-1, 0 past rounds) and runs made later (after the history fix). A clear difference between them would mean that the history-0 point, and trends that depend on it, partly reflect the run date.

| family | model | config | metric | main_day_dates | other_dates | n_main_day | mean_main_day | n_other | mean_other | difference_other_minus_main | test | p_value |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | score_ratio | 2026-12-16 | 2026-12-22 | 20 | 0.600 | 20 | 0.650 | 0.050 | Mann-Whitney U | 0.447 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | success | 2026-12-16 | 2026-12-22 | 20 | 0.200 | 20 | 0.400 | 0.200 | Fisher exact | 0.301 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | exit_rate | 2026-12-16 | 2026-12-22 | 20 | 0.600 | 20 | 0.675 | 0.075 | Mann-Whitney U | 0.296 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | death_rate | 2026-12-16 | 2026-12-22 | 20 | 0.000 | 20 | 0.050 | 0.050 | Mann-Whitney U | 0.162 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | gem_rate | 2026-12-16 | 2026-12-22 | 20 | 1.000 | 20 | 0.950 | -0.050 | Mann-Whitney U | 0.342 |
| 2A1L1G_cooperative | gpt-oss 120b | All configs | hit_round_limit | 2026-12-16 | 2026-12-22 | 20 | 0.800 | 20 | 0.500 | -0.300 | Fisher exact | 0.096 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | score_ratio | 2026-12-16 | 2026-12-22 | 10 | 0.650 | 10 | 0.900 | 0.250 | Mann-Whitney U | 0.032 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | success | 2026-12-16 | 2026-12-22 | 10 | 0.300 | 10 | 0.800 | 0.500 | Fisher exact | 0.070 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | exit_rate | 2026-12-16 | 2026-12-22 | 10 | 0.650 | 10 | 0.900 | 0.250 | Mann-Whitney U | 0.032 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | death_rate | 2026-12-16 | 2026-12-22 | 10 | 0.000 | 10 | 0.000 | 0.000 | Mann-Whitney U | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | gem_rate | 2026-12-16 | 2026-12-22 | 10 | 1.000 | 10 | 1.000 | 0.000 | Mann-Whitney U | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+Com | hit_round_limit | 2026-12-16 | 2026-12-22 | 10 | 0.700 | 10 | 0.200 | -0.500 | Fisher exact | 0.070 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | score_ratio | 2026-12-16 | 2026-12-22 | 10 | 0.550 | 10 | 0.400 | -0.150 | Mann-Whitney U | 0.100 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | success | 2026-12-16 | 2026-12-22 | 10 | 0.100 | 10 | 0.000 | -0.100 | Fisher exact | 1.000 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | exit_rate | 2026-12-16 | 2026-12-22 | 10 | 0.550 | 10 | 0.450 | -0.100 | Mann-Whitney U | 0.192 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | death_rate | 2026-12-16 | 2026-12-22 | 10 | 0.000 | 10 | 0.100 | 0.100 | Mann-Whitney U | 0.167 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | gem_rate | 2026-12-16 | 2026-12-22 | 10 | 1.000 | 10 | 0.900 | -0.100 | Mann-Whitney U | 0.368 |
| 2A1L1G_cooperative | gpt-oss 120b | Act+CoT+Com | hit_round_limit | 2026-12-16 | 2026-12-22 | 10 | 0.900 | 10 | 0.800 | -0.100 | Fisher exact | 1.000 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | score_ratio | 2026-12-16, 2026-12-17 | 2026-12-22 | 8 | 0.389 | 8 | 0.208 | -0.181 | Mann-Whitney U | 0.668 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | success | 2026-12-16, 2026-12-17 | 2026-12-22 | 8 | 0.125 | 8 | 0.000 | -0.125 | Fisher exact | 1.000 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | exit_rate | 2026-12-16, 2026-12-17 | 2026-12-22 | 8 | 0.375 | 8 | 0.188 | -0.188 | Mann-Whitney U | 0.361 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | death_rate | 2026-12-16, 2026-12-17 | 2026-12-22 | 8 | 0.062 | 8 | 0.156 | 0.094 | Mann-Whitney U | 0.161 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | gem_rate | 2026-12-16, 2026-12-17 | 2026-12-22 | 8 | 0.531 | 8 | 0.438 | -0.094 | Mann-Whitney U | 0.739 |
| 4A3L4G_interdependent | gpt-oss 120b | All configs | hit_round_limit | 2026-12-16, 2026-12-17 | 2026-12-22 | 8 | 0.375 | 8 | 0.250 | -0.125 | Fisher exact | 1.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | score_ratio | 2026-12-16, 2026-12-17 | 2026-12-22 | 4 | 0.611 | 4 | 0.222 | -0.389 | Mann-Whitney U | 0.381 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | success | 2026-12-16, 2026-12-17 | 2026-12-22 | 4 | 0.250 | 4 | 0.000 | -0.250 | Fisher exact | 1.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | exit_rate | 2026-12-16, 2026-12-17 | 2026-12-22 | 4 | 0.562 | 4 | 0.188 | -0.375 | Mann-Whitney U | 0.278 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | death_rate | 2026-12-16, 2026-12-17 | 2026-12-22 | 4 | 0.000 | 4 | 0.188 | 0.188 | Mann-Whitney U | 0.060 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | gem_rate | 2026-12-16, 2026-12-17 | 2026-12-22 | 4 | 0.750 | 4 | 0.500 | -0.250 | Mann-Whitney U | 0.436 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+Com | hit_round_limit | 2026-12-16, 2026-12-17 | 2026-12-22 | 4 | 0.500 | 4 | 0.250 | -0.250 | Fisher exact | 1.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | score_ratio | 2026-12-17 | 2026-12-22 | 4 | 0.167 | 4 | 0.194 | 0.028 | Mann-Whitney U | 0.881 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | success | 2026-12-17 | 2026-12-22 | 4 | 0.000 | 4 | 0.000 | 0.000 | Fisher exact | 1.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | exit_rate | 2026-12-17 | 2026-12-22 | 4 | 0.188 | 4 | 0.188 | 0.000 | Mann-Whitney U | 1.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | death_rate | 2026-12-17 | 2026-12-22 | 4 | 0.125 | 4 | 0.125 | 0.000 | Mann-Whitney U | 1.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | gem_rate | 2026-12-17 | 2026-12-22 | 4 | 0.312 | 4 | 0.375 | 0.062 | Mann-Whitney U | 1.000 |
| 4A3L4G_interdependent | gpt-oss 120b | Act+CoT+Com | hit_round_limit | 2026-12-17 | 2026-12-22 | 4 | 0.250 | 4 | 0.250 | 0.000 | Fisher exact | 1.000 |


## Process metrics by number of past rounds (all configurations pooled)

Figures: `process_<family>_<model>.png`. Full table: `process_summary.csv`.

| family | model | past_rounds | stay_share | blocked_rate | oscillation_rate | revisit_rate | longest_stay_streak |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G_cooperative | gpt-oss 120b | 0.000 | 0.469 | 0.000 | 0.180 | 0.186 | 7.975 |
| 2A1L1G_cooperative | gpt-oss 120b | 1.000 | 0.522 | 0.012 | 0.142 | 0.131 | 10.000 |
| 2A1L1G_cooperative | gpt-oss 120b | 2.000 | 0.480 | 0.013 | 0.105 | 0.092 | 8.400 |
| 2A1L1G_cooperative | gpt-oss 120b | 3.000 | 0.509 | 0.014 | 0.096 | 0.087 | 10.700 |
| 2A1L1G_cooperative | gpt-oss 120b | 4.000 | 0.506 | 0.006 | 0.139 | 0.108 | 9.650 |
| 2A1L1G_cooperative | gpt-oss 120b | 5.000 | 0.513 | 0.025 | 0.146 | 0.132 | 11.050 |
| 4A3L4G_interdependent | gpt-oss 120b | 0.000 | 0.266 | 0.080 | 0.259 | 0.290 | 10.125 |
| 4A3L4G_interdependent | gpt-oss 120b | 1.000 | 0.298 | 0.008 | 0.181 | 0.239 | 11.625 |
| 4A3L4G_interdependent | gpt-oss 120b | 2.000 | 0.254 | 0.059 | 0.283 | 0.315 | 8.125 |
| 4A3L4G_interdependent | gpt-oss 120b | 3.000 | 0.341 | 0.075 | 0.202 | 0.261 | 13.250 |
| 4A3L4G_interdependent | gpt-oss 120b | 4.000 | 0.308 | 0.061 | 0.256 | 0.337 | 13.250 |

