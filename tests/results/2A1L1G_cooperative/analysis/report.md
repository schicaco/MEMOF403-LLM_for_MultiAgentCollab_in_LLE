# Results analysis: 2A1L1G_cooperative

- Total input attempts: 1286
- Standard comparisons (`history_rounds=5`): 1186
- Separate history-round attempts: 100
- Models analyzed separately: deepseek-v4.1-flash:1214-cloud, gpt-oss:120b-cloud, gpt-oss:20b-cloud
- Non-default history_rounds values: 0.0, 1.0, 2.0, 3.0, 4.0

Standard outcome and API plots use only runs with history_rounds=5. Runs with other history_rounds values are excluded from those plots and summarized separately. Configuration labels use A/C/M binary codes, and comparison charts show models together with distinct colors without pooling their results. Outcome distributions remain boxplots.

API plots use run-level API summaries from `api_metrics.csv`. API duration is the call-weighted mean `total_duration`, converted from nanoseconds to minutes per response. Mean API calls are averaged per run; token counts are weighted by API call count. `prompt_eval_duration` and `eval_duration` are not populated in the existing API logs and therefore cannot be plotted.

API calls are not estimated as rounds multiplied by agents: agents that have reached an exit no longer make API requests.

## Generated outputs

- `api_duration_by_configuration.png`
- `mean_api_call_by_configuration.png`
- `mean_prompt_eval_count_by_configuration.png`
- `mean_eval_count_by_configuration.png`
- `exit_rate_by_configuration.png`, `score_by_configuration.png`, `n_agents_dead_by_configuration.png`, and `gems_collected_by_configuration.png`.
- `parse_failure_by_configuration.png`, `invalid_action_taken_by_configuration.png`, and `hit_round_limit_by_configuration.png`.
- `round_limit_by_outcome.csv`, `round_limit_by_exit_rate.png`, and `round_limit_by_gems_collected.png`.
- `gems_collected_vs_deaths.csv` and `gems_collected_vs_deaths.png`.
- For non-default history runs: `history_rounds_comparison.csv`, `history_rounds_runs.csv`, and `history_rounds_comparison.png`.
