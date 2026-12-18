# Experiment analysis: 2A1L_independent

- Input: `/home/sofia/Documents/INFO/MA_2025-26/MEMO/MEMOF403-LLM_for_MultiAgentCollab_in_LLE/tests/results/2A1L_independent`
- Attempts: 320 (320 completed, 0 failed)
- Model/configuration methods: 8
- Attempts without API metrics: 0

Performance rates and numeric game statistics use completed runs only. Failed attempts are included in run counts and excluded from game performance averages. API summaries include per-run averages and call-weighted per-call averages. Raw total-duration metrics remain in source units; derived mean API-call durations convert nanoseconds to seconds. Model-wide averages pool the available configurations and are descriptive, not significance tests.

## Best mean score
- **gpt-oss:120b-cloud — Actions=on | CoT=off | Communication=on**: 2.75 (40 completed/40 attempts)
- **gpt-oss:120b-cloud — Actions=on | CoT=on | Communication=off**: 2.75 (40 completed/40 attempts)

## Worst mean score
- **gpt-oss:120b-cloud — Actions=off | CoT=off | Communication=on**: 2.38 (40 completed/40 attempts)

## Best success rate
- **gpt-oss:120b-cloud — Actions=on | CoT=off | Communication=on**: 87.50% (40 completed/40 attempts)
- **gpt-oss:120b-cloud — Actions=on | CoT=on | Communication=off**: 87.50% (40 completed/40 attempts)
- **gpt-oss:120b-cloud — Actions=on | CoT=on | Communication=on**: 87.50% (40 completed/40 attempts)

## Worst success rate
- **gpt-oss:120b-cloud — Actions=off | CoT=off | Communication=on**: 77.50% (40 completed/40 attempts)

## Model-wide comparison

| Model | Completed / attempts | Mean score | Success rate | Failure rate |
| --- | ---: | ---: | ---: | ---: |
| gpt-oss:120b-cloud | 320 / 320 | 2.63 | 84.38% | 0.00% |

## Parse failures by model

Percentages use completed runs with a recorded parse flag as the denominator; attempts that failed before a parse result are listed separately.

| Model | Parse failures / recorded | Parse-failure rate | Completed without parse result | All attempts |
| --- | ---: | ---: | ---: | ---: |
| gpt-oss:120b-cloud | 0 / 320 | 0.00% | 0 | 320 |

## Failure types

| Failure type | Attempts |
| --- | ---: |
| None | 0 |

## Input coverage

| World | Model | Results file | Attempts | Completed | Failed | API metrics file |
| --- | --- | --- | ---: | ---: | ---: | :---: |
| world0 | gpt-oss:120b-cloud | `world0/gpt-oss_120b-cloud/run_results.csv` | 32 | 32 | 0 | yes |
| world1 | gpt-oss:120b-cloud | `world1/gpt-oss_120b-cloud/run_results.csv` | 32 | 32 | 0 | yes |
| world2 | gpt-oss:120b-cloud | `world2/gpt-oss_120b-cloud/run_results.csv` | 32 | 32 | 0 | yes |
| world3 | gpt-oss:120b-cloud | `world3/gpt-oss_120b-cloud/run_results.csv` | 32 | 32 | 0 | yes |
| world4 | gpt-oss:120b-cloud | `world4/gpt-oss_120b-cloud/run_results.csv` | 32 | 32 | 0 | yes |
| world5 | gpt-oss:120b-cloud | `world5/gpt-oss_120b-cloud/run_results.csv` | 32 | 32 | 0 | yes |
| world6 | gpt-oss:120b-cloud | `world6/gpt-oss_120b-cloud/run_results.csv` | 32 | 32 | 0 | yes |
| world7 | gpt-oss:120b-cloud | `world7/gpt-oss_120b-cloud/run_results.csv` | 32 | 32 | 0 | yes |
| world8 | gpt-oss:120b-cloud | `world8/gpt-oss_120b-cloud/run_results.csv` | 32 | 32 | 0 | yes |
| world9 | gpt-oss:120b-cloud | `world9/gpt-oss_120b-cloud/run_results.csv` | 32 | 32 | 0 | yes |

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
