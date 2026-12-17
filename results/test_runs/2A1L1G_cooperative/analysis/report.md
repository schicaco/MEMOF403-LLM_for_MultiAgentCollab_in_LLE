# Experiment analysis: 2A1G1L_cooperative

- Input: `/home/sofia/Documents/INFO/MA_2025-26/MEMO/MEMOF403-LLM_for_MultiAgentCollab_in_LLE/results/test_runs/2A1G1L_cooperative`
- Attempts: 1166 (1074 completed, 92 failed)
- Model/configuration methods: 24
- Attempts without API metrics: 0

Performance rates and numeric game statistics use completed runs only. Failed attempts are included in run counts and excluded from game performance averages. API summaries include per-run averages and call-weighted per-call averages. Raw total-duration metrics remain in source units; derived mean API-call durations convert nanoseconds to seconds. Model-wide averages pool the available configurations and are descriptive, not significance tests.

## Best mean score
- **deepseek-v4.1-flash:1214-cloud — Actions=on | CoT=off | Communication=on**: 3.70 (20 completed/20 attempts)
- **deepseek-v4.1-flash:1214-cloud — Actions=on | CoT=on | Communication=on**: 3.70 (20 completed/20 attempts)

## Worst mean score
- **deepseek-v4.1-flash:1214-cloud — Actions=off | CoT=off | Communication=off**: 1.00 (20 completed/20 attempts)

## Best success rate
- **deepseek-v4.1-flash:1214-cloud — Actions=on | CoT=off | Communication=on**: 100.00% (20 completed/20 attempts)
- **deepseek-v4.1-flash:1214-cloud — Actions=on | CoT=on | Communication=on**: 100.00% (20 completed/20 attempts)

## Worst success rate
- **gpt-oss:20b-cloud — Actions=off | CoT=on | Communication=off**: 0.00% (52 completed/52 attempts)
- **gpt-oss:20b-cloud — Actions=on | CoT=off | Communication=off**: 0.00% (51 completed/52 attempts)
- **gpt-oss:20b-cloud — Actions=on | CoT=on | Communication=off**: 0.00% (50 completed/52 attempts)

## Model-wide comparison

| Model | Completed / attempts | Mean score | Success rate | Failure rate |
| --- | ---: | ---: | ---: | ---: |
| deepseek-v4.1-flash:1214-cloud | 160 / 160 | 2.39 | 56.25% | 0.00% |
| gpt-oss:120b-cloud | 501 / 590 | 1.64 | 14.77% | 15.08% |
| gpt-oss:20b-cloud | 413 / 416 | 1.39 | 3.15% | 0.72% |

## Parse failures by model

Percentages use completed runs with a recorded parse flag as the denominator; attempts that failed before a parse result are listed separately.

| Model | Parse failures / recorded | Parse-failure rate | Completed without parse result | All attempts |
| --- | ---: | ---: | ---: | ---: |
| deepseek-v4.1-flash:1214-cloud | 0 / 160 | 0.00% | 0 | 160 |
| gpt-oss:120b-cloud | 1 / 501 | 0.20% | 0 | 590 |
| gpt-oss:20b-cloud | 34 / 413 | 8.23% | 0 | 416 |

## Failure types

| Failure type | Attempts |
| --- | ---: |
| ResponseError | 92 |

## Input coverage

| World | Model | Results file | Attempts | Completed | Failed | API metrics file |
| --- | --- | --- | ---: | ---: | ---: | :---: |
| world0 | deepseek-v4.1-flash:1214-cloud | `world0/deepseek-v4.1-flash_1214-cloud/run_results.csv` | 16 | 16 | 0 | yes |
| world0 | gpt-oss:120b-cloud | `world0/gpt-oss_120b-cloud/run_results.csv` | 64 | 63 | 1 | yes |
| world0 | gpt-oss:20b-cloud | `world0/gpt-oss_20b-cloud/20261214T190921.647207/run_results.csv` | 64 | 64 | 0 | yes |
| world1 | deepseek-v4.1-flash:1214-cloud | `world1/deepseek-v4.1-flash_1214-cloud/run_results.csv` | 16 | 16 | 0 | yes |
| world1 | gpt-oss:120b-cloud | `world1/gpt-oss_120b-cloud/run_results.csv` | 64 | 64 | 0 | yes |
| world1 | gpt-oss:20b-cloud | `world1/gpt-oss_20b-cloud/20261215T011040.776121/run_results.csv` | 64 | 64 | 0 | yes |
| world2 | deepseek-v4.1-flash:1214-cloud | `world2/deepseek-v4.1-flash_1214-cloud/run_results.csv` | 16 | 16 | 0 | yes |
| world2 | gpt-oss:120b-cloud | `world2/gpt-oss_120b-cloud/run_results.csv` | 64 | 64 | 0 | yes |
| world2 | gpt-oss:20b-cloud | `world2/gpt-oss_20b-cloud/20261215T075153.750322/run_results.csv` | 64 | 61 | 3 | yes |
| world3 | deepseek-v4.1-flash:1214-cloud | `world3/deepseek-v4.1-flash_1214-cloud/run_results.csv` | 16 | 16 | 0 | yes |
| world3 | gpt-oss:120b-cloud | `world3/gpt-oss_120b-cloud/run_results.csv` | 64 | 64 | 0 | yes |
| world3 | gpt-oss:20b-cloud | `world3/gpt-oss_20b-cloud/20261215T161649.542229/run_results.csv` | 32 | 32 | 0 | yes |
| world4 | deepseek-v4.1-flash:1214-cloud | `world4/deepseek-v4.1-flash_1214-cloud/run_results.csv` | 16 | 16 | 0 | yes |
| world4 | gpt-oss:120b-cloud | `world4/gpt-oss_120b-cloud/run_results.csv` | 64 | 64 | 0 | yes |
| world4 | gpt-oss:20b-cloud | `world4/gpt-oss_20b-cloud/20261215T193826.278577/run_results.csv` | 32 | 32 | 0 | yes |
| world5 | deepseek-v4.1-flash:1214-cloud | `world5/deepseek-v4.1-flash_1214-cloud/run_results.csv` | 16 | 16 | 0 | yes |
| world5 | gpt-oss:120b-cloud | `world5/gpt-oss_120b-cloud/run_results.csv` | 14 | 14 | 0 | yes |
| world5 | gpt-oss:20b-cloud | `world5/gpt-oss_20b-cloud/20261215T224737.554359/run_results.csv` | 32 | 32 | 0 | yes |
| world6 | deepseek-v4.1-flash:1214-cloud | `world6/deepseek-v4.1-flash_1214-cloud/run_results.csv` | 16 | 16 | 0 | yes |
| world6 | gpt-oss:120b-cloud | `world6/gpt-oss_120b-cloud/run_results.csv` | 64 | 17 | 47 | yes |
| world6 | gpt-oss:20b-cloud | `world6/gpt-oss_20b-cloud/20261216T013511.309493/run_results.csv` | 32 | 32 | 0 | yes |
| world7 | deepseek-v4.1-flash:1214-cloud | `world7/deepseek-v4.1-flash_1214-cloud/run_results.csv` | 16 | 16 | 0 | yes |
| world7 | gpt-oss:120b-cloud | `world7/gpt-oss_120b-cloud/run_results.csv` | 64 | 23 | 41 | yes |
| world7 | gpt-oss:20b-cloud | `world7/gpt-oss_20b-cloud/20261216T031657.032862/run_results.csv` | 32 | 32 | 0 | yes |
| world8 | deepseek-v4.1-flash:1214-cloud | `world8/deepseek-v4.1-flash_1214-cloud/run_results.csv` | 16 | 16 | 0 | yes |
| world8 | gpt-oss:120b-cloud | `world8/gpt-oss_120b-cloud/run_results.csv` | 64 | 64 | 0 | yes |
| world8 | gpt-oss:20b-cloud | `world8/gpt-oss_20b-cloud/20261216T050033.822268/run_results.csv` | 32 | 32 | 0 | yes |
| world9 | deepseek-v4.1-flash:1214-cloud | `world9/deepseek-v4.1-flash_1214-cloud/run_results.csv` | 16 | 16 | 0 | yes |
| world9 | gpt-oss:120b-cloud | `world9/gpt-oss_120b-cloud/run_results.csv` | 64 | 64 | 0 | yes |
| world9 | gpt-oss:20b-cloud | `world9/gpt-oss_20b-cloud/20261216T071352.353884/run_results.csv` | 32 | 32 | 0 | yes |

## Generated files

- `method_summary.csv`: model/configuration statistics across worlds.
- `world_method_summary.csv`: the same statistics split by world.
- `model_summary.csv`: model-level totals pooled across configurations.
- `world_model_summary.csv`: per-world model comparison.
- `failure_summary.csv`: failure counts/rates by world, model, and configuration.
- `source_summary.csv`: record coverage for every input CSV.
- `run_level_results.csv`: normalized individual results.
- `parse_failure_by_model.csv` and `parse_failure_by_model.png`.
- `invalid_action_by_configuration.png`, `configuration_outcomes.png`, and `round_limit_by_configuration.csv` / `.png`.
- `api_usage.png` and `api_duration_by_configuration.png`.
- `method_performance.png`, `world_variation.png`, and `failure_types.png`.

Configuration plots separate models and label the Actions/CoT/Communication settings. API response durations are call-weighted and converted from nanoseconds to seconds. Summary CSVs retain sample sizes; partial batches are included.
