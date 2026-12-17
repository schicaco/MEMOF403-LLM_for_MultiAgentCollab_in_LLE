# MEMOF403-LLM_for_MultiAgentCollab_in_LLE

## Analyzing experiment results

Run `python3 analysis.py` to analyze the results in
`results/test_runs/2A1G1L_cooperative`. The script reads each batch's
`run_results.csv` and matching `api_metrics.csv`, then writes an `analysis/`
directory containing:

- `report.md` with the best and worst methods by mean score and success rate,
  plus run coverage and notes about incomplete batches.
- `method_summary.csv` with sample counts and descriptive statistics by
  available-actions, chain-of-thought, and communication settings.
- `run_level_results.csv` with normalized per-run data.
- `method_performance.png` and `api_usage.png` for visual comparisons.

To analyze another result set, pass its directory with
`python3 analysis.py --input results/test_runs/<result-set>`. Use `--output
<directory>` to choose where analysis files are written. Performance statistics
exclude failed runs but report their counts; partial batches remain included and
are identified by their sample counts. Plot generation requires `matplotlib`.
