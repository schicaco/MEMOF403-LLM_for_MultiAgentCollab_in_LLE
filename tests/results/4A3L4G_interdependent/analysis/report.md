# Experiment analysis: 4A3L4G_interdependent

- Input: `/home/sofia/Documents/INFO/MA_2025-26/MEMO/MEMOF403-LLM_for_MultiAgentCollab_in_LLE/results/test_runs/4A3L4G_interdependent`
- Attempts: 130 (129 completed, 1 failed)
- Model/configuration methods: 21
- Attempts without API metrics: 0

Performance rates and numeric game statistics use completed runs only. Failed attempts are included in run counts and excluded from game performance averages. API summaries include per-run averages and call-weighted per-call averages. Raw total-duration metrics remain in source units; derived mean API-call durations convert nanoseconds to seconds. Model-wide averages pool the available configurations and are descriptive, not significance tests.

## Best mean score
- **deepseek-v4.1-flash:1214-cloud — Actions=off | CoT=on | Communication=on**: 9.00 (2 completed/2 attempts)
- **deepseek-v4.1-flash:1214-cloud — Actions=on | CoT=on | Communication=on**: 9.00 (2 completed/2 attempts)
- **kimi-k2.6:cloud — Actions=off | CoT=off | Communication=on**: 9.00 (1 completed/1 attempts)
- **kimi-k2.6:cloud — Actions=off | CoT=on | Communication=on**: 9.00 (1 completed/1 attempts)

## Worst mean score
- **deepseek-v4.1-flash:1214-cloud — Actions=off | CoT=on | Communication=off**: -1.00 (2 completed/2 attempts)
- **deepseek-v4.1-flash:1214-cloud — Actions=on | CoT=off | Communication=off**: -1.00 (2 completed/2 attempts)
- **kimi-k2.6:cloud — Actions=on | CoT=off | Communication=off**: -1.00 (1 completed/1 attempts)

## Best success rate
- **deepseek-v4.1-flash:1214-cloud — Actions=off | CoT=on | Communication=on**: 100.00% (2 completed/2 attempts)
- **deepseek-v4.1-flash:1214-cloud — Actions=on | CoT=on | Communication=on**: 100.00% (2 completed/2 attempts)
- **kimi-k2.6:cloud — Actions=off | CoT=off | Communication=on**: 100.00% (1 completed/1 attempts)
- **kimi-k2.6:cloud — Actions=off | CoT=on | Communication=on**: 100.00% (1 completed/1 attempts)

## Worst success rate
- **deepseek-v4.1-flash:1214-cloud — Actions=off | CoT=off | Communication=off**: 0.00% (2 completed/2 attempts)
- **deepseek-v4.1-flash:1214-cloud — Actions=off | CoT=off | Communication=on**: 0.00% (1 completed/2 attempts)
- **deepseek-v4.1-flash:1214-cloud — Actions=off | CoT=on | Communication=off**: 0.00% (2 completed/2 attempts)
- **deepseek-v4.1-flash:1214-cloud — Actions=on | CoT=off | Communication=off**: 0.00% (2 completed/2 attempts)
- **deepseek-v4.1-flash:1214-cloud — Actions=on | CoT=on | Communication=off**: 0.00% (2 completed/2 attempts)
- **gpt-oss:120b-cloud — Actions=off | CoT=off | Communication=off**: 0.00% (8 completed/8 attempts)
- **gpt-oss:120b-cloud — Actions=off | CoT=off | Communication=on**: 0.00% (8 completed/8 attempts)
- **gpt-oss:120b-cloud — Actions=off | CoT=on | Communication=off**: 0.00% (8 completed/8 attempts)
- **gpt-oss:120b-cloud — Actions=off | CoT=on | Communication=on**: 0.00% (5 completed/5 attempts)
- **gpt-oss:120b-cloud — Actions=on | CoT=off | Communication=off**: 0.00% (8 completed/8 attempts)
- **gpt-oss:120b-cloud — Actions=on | CoT=on | Communication=off**: 0.00% (8 completed/8 attempts)
- **kimi-k2.6:cloud — Actions=off | CoT=off | Communication=off**: 0.00% (1 completed/1 attempts)
- **kimi-k2.6:cloud — Actions=off | CoT=on | Communication=off**: 0.00% (1 completed/1 attempts)
- **kimi-k2.6:cloud — Actions=on | CoT=off | Communication=off**: 0.00% (1 completed/1 attempts)

## Model-wide comparison

| Model | Completed / attempts | Mean score | Success rate | Failure rate |
| --- | ---: | ---: | ---: | ---: |
| deepseek-v4.1-flash:1214-cloud | 15 / 16 | 2.87 | 33.33% | 6.25% |
| gpt-oss:120b-cloud | 109 / 109 | 2.62 | 11.93% | 0.00% |
| kimi-k2.6:cloud | 5 / 5 | 3.40 | 40.00% | 0.00% |

## Parse failures by model

Percentages use completed runs with a recorded parse flag as the denominator; attempts that failed before a parse result are listed separately.

| Model | Parse failures / recorded | Parse-failure rate | Completed without parse result | All attempts |
| --- | ---: | ---: | ---: | ---: |
| deepseek-v4.1-flash:1214-cloud | 0 / 15 | 0.00% | 0 | 16 |
| gpt-oss:120b-cloud | 2 / 109 | 1.83% | 0 | 109 |
| kimi-k2.6:cloud | 0 / 5 | 0.00% | 0 | 5 |

## Failure types

| Failure type | Attempts |
| --- | ---: |
| ResponseError | 1 |

## Input coverage

| World | Model | Results file | Attempts | Completed | Failed | API metrics file |
| --- | --- | --- | ---: | ---: | ---: | :---: |
| unknown | deepseek-v4.1-flash:1214-cloud | `level6/deepseek-v4.1-flash_1214-cloud/run_results.csv` | 16 | 15 | 1 | yes |
| unknown | gpt-oss:120b-cloud | `level6/gpt-oss_120b-cloud/history-rounds-verification-20261216T221502.828966/run_results.csv` | 48 | 48 | 0 | yes |
| unknown | gpt-oss:120b-cloud | `level6/gpt-oss_120b-cloud/run_results.csv` | 61 | 61 | 0 | yes |
| unknown | kimi-k2.6:cloud | `level6/kimi-k2.6_cloud/run_results.csv` | 5 | 5 | 0 | yes |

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
