# Experiment analysis: 2A1G1L_cooperative

- Input: `/home/sofia/Documents/INFO/MA_2025-26/MEMO/MEMOF403-LLM_for_MultiAgentCollab_in_LLE/results/test_runs/2A1G1L_cooperative`
- Attempts: 590 (501 completed, 89 failed)
- Methods: 8
- Attempts without API metrics: 0

Performance rates and numeric game statistics use completed runs only. Failed attempts are included in run counts and excluded from game performance averages. API metric averages use available API records. Total-duration values use the source API-log units without conversion.

## Best mean score
- **gpt-oss:120b-cloud — Actions=on | CoT=off | Communication=on**: 2.14 (63 completed/72 attempts)

## Worst mean score
- **gpt-oss:120b-cloud — Actions=off | CoT=off | Communication=off**: 1.35 (72 completed/80 attempts)

## Best success rate
- **gpt-oss:120b-cloud — Actions=on | CoT=off | Communication=on**: 31.75% (63 completed/72 attempts)

## Worst success rate
- **gpt-oss:120b-cloud — Actions=on | CoT=on | Communication=off**: 1.56% (64 completed/72 attempts)

## Input coverage

| Run results file | Attempts | API metrics file |
| --- | ---: | :---: |
| `world0/20261212T010841.953461/run_results.csv` | 64 | yes |
| `world1/20261212T032204.103961/run_results.csv` | 64 | yes |
| `world2/20261212T055455.854728/run_results.csv` | 64 | yes |
| `world3/20261212T080710.872550/run_results.csv` | 64 | yes |
| `world4/20261212T111048.264755/run_results.csv` | 64 | yes |
| `world5/20261212T131009.783588/run_results.csv` | 14 | yes |
| `world6/20261212T135014.675306/run_results.csv` | 64 | yes |
| `world7/20261212T142020.113825/run_results.csv` | 64 | yes |
| `world8/20261212T145932.029530/run_results.csv` | 64 | yes |
| `world9/20261212T165005.633246/run_results.csv` | 64 | yes |

## Generated files

- `method_summary.csv`: score, success, gem, exit, round, and API statistics by method.
- `run_level_results.csv`: normalized individual results, including failed attempts.
- `method_performance.png`: mean score, success rate, and gem collection rate.
- `api_usage.png`: API calls and prompt/completion token metrics.

See `method_summary.csv` for mean, standard deviation, median, minimum, maximum, and sample counts. A low count can indicate a partial batch.
