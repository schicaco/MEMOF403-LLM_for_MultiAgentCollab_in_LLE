import csv
import tempfile
import unittest
from pathlib import Path

from tests.analysis.analysis import (
    _api_efficiency_rows,
    _conditional_round_limit_rows,
    _failure_summary,
    _load_records,
    _configuration_label,
    _parse_failure_summary,
    _round_limit_summary,
    _summarize,
)


class AnalysisTests(unittest.TestCase):
    def test_configuration_label_uses_binary_action_cot_communication_codes(self):
        self.assertEqual(_configuration_label((False, True, False)), "A0 | C1 | M0")

    def test_load_and_summarize_results_with_partial_failures(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            batch = root / "world0" / "batch"
            batch.mkdir(parents=True)
            result_path = batch / "run_results.csv"
            with result_path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(
                    file,
                    fieldnames=[
                        "run_id",
                        "status",
                        "model",
                        "repetition",
                        "history_rounds",
                        "show_available_actions",
                        "chain_of_thoughts",
                        "communication",
                        "max_score",
                        "score",
                        "gems_collected",
                        "gems_total",
                        "exit_rate",
                        "n_rounds",
                        "n_agents_exited",
                        "n_agents_dead",
                        "success",
                        "hit_round_limit",
                        "parse_failure",
                        "invalid_action_taken",
                        "failure_type",
                    ],
                )
                writer.writeheader()
                writer.writerows(
                    [
                        {
                            "run_id": "run-1",
                            "status": "completed",
                            "model": "model-a",
                            "repetition": 1,
                            "history_rounds": 5,
                            "show_available_actions": "True",
                            "chain_of_thoughts": "False",
                            "communication": "True",
                            "max_score": 5,
                            "score": 4,
                            "gems_collected": 1,
                            "gems_total": 1,
                            "exit_rate": 1,
                            "n_rounds": 8,
                            "n_agents_exited": 2,
                            "n_agents_dead": 0,
                            "success": "True",
                            "hit_round_limit": "False",
                            "parse_failure": "False",
                            "invalid_action_taken": "False",
                        },
                        {
                            "run_id": "run-2",
                            "status": "failed",
                            "model": "model-a",
                            "repetition": 2,
                            "history_rounds": 5,
                            "show_available_actions": "True",
                            "chain_of_thoughts": "False",
                            "communication": "True",
                            "failure_type": "ResponseError",
                        },
                        {
                            "run_id": "run-3",
                            "status": "completed",
                            "model": "model-a",
                            "repetition": 3,
                            "history_rounds": 5,
                            "show_available_actions": "False",
                            "chain_of_thoughts": "True",
                            "communication": "False",
                            "max_score": 5,
                            "score": 1,
                            "gems_collected": 0,
                            "gems_total": 1,
                            "exit_rate": 0,
                            "n_rounds": 10,
                            "n_agents_exited": 0,
                            "n_agents_dead": 1,
                            "success": "False",
                            "hit_round_limit": "True",
                            "parse_failure": "True",
                            "invalid_action_taken": "True",
                        },
                    ]
                )

            api_path = batch / "api_metrics.csv"
            with api_path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(
                    file,
                    fieldnames=[
                        "run_id",
                        "api_call_count",
                        "mean_total_duration",
                        "mean_prompt_eval_count",
                        "mean_eval_count",
                        "duration_units",
                    ],
                )
                writer.writeheader()
                writer.writerows(
                    [
                        {
                            "run_id": "run-1",
                            "api_call_count": 3,
                            "mean_total_duration": 120,
                            "mean_prompt_eval_count": 12,
                            "mean_eval_count": 20,
                            "duration_units": "raw",
                        },
                        {
                            "run_id": "run-3",
                            "api_call_count": 1,
                            "mean_total_duration": 200,
                            "mean_prompt_eval_count": 15,
                            "mean_eval_count": 25,
                            "duration_units": "raw",
                        },
                    ]
                )

            records, sources = _load_records(root)
            method_summaries = _summarize(records)
            summary = method_summaries[0]
            world_summary = _summarize(records, ("world", "model"))[0]
            failures = _failure_summary(records)
            parse_failure = _parse_failure_summary(records)[0]
            round_limits = _round_limit_summary(method_summaries)
            model_summary = _summarize(records, ("model",))[0]
            by_exit_rate = _conditional_round_limit_rows(records, "exit_rate")
            efficiency_rows = _api_efficiency_rows(records)

            self.assertEqual(len(records), 3)
            self.assertEqual(sources[0]["records"], 3)
            self.assertEqual(records[0]["world"], "world0")
            self.assertNotIn("metrics_status", records[0])
            self.assertEqual(summary["completed_runs"], 1)
            self.assertEqual(summary["failed_runs"], 1)
            self.assertEqual(summary["score_mean"], 4)
            self.assertEqual(summary["score_over_max_mean"], 0.8)
            self.assertEqual(summary["success_rate"], 1)
            self.assertEqual(summary["gem_collection_rate_mean"], 1)
            self.assertEqual(summary["mean_prompt_eval_count_weighted_mean"], 12)
            self.assertEqual(world_summary["total_runs"], 3)
            self.assertEqual(parse_failure["parse_failure_denominator"], 2)
            self.assertEqual(parse_failure["parse_failure_count"], 1)
            self.assertEqual(parse_failure["parse_failure_percentage"], 50)
            self.assertTrue(any(row["round_limit_hits"] == 1 for row in round_limits))
            self.assertTrue(any(row["condition_value"] == 0 for row in by_exit_rate))
            self.assertEqual(model_summary["mean_total_duration_seconds_per_call"], 140 / 1e9)
            self.assertEqual(failures[0]["failure_type"], "ResponseError")
            self.assertEqual(records[0]["api_call_count"], 3)
            self.assertEqual(records[0]["duration_units"], "raw")
            self.assertEqual(len(efficiency_rows), 2)
            run_one_efficiency = next(
                row for row in efficiency_rows if row["run_id"] == "run-1"
            )
            self.assertEqual(run_one_efficiency["api_call_count"], 3)
            self.assertEqual(run_one_efficiency["total_prompt_tokens"], 36)
            self.assertEqual(run_one_efficiency["total_generated_tokens"], 60)
            self.assertAlmostEqual(
                run_one_efficiency["total_api_duration_minutes"],
                360 / 60_000_000_000,
            )


if __name__ == "__main__":
    unittest.main()
