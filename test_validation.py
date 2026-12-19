"""Validation gates distinguish historical failures, changed results and execution errors."""

import copy
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import eval_window_boundaries as boundary
import screening_candidates as screen
import validate


class ValidationTests(unittest.TestCase):
    def test_missing_or_partial_current_acceptance_cannot_silently_pass(self):
        for payload in ({}, {"acceptance_version": "current-v1", "acceptance": {"C1": True}}):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                validate.current_failures(payload)
        declared = json.loads((validate.HERE / "acceptance-current-v1.json").read_text())
        checks = {item["id"]: True for item in declared["criteria"]}
        self.assertEqual(validate.current_failures({"acceptance_version": "current-v1", "acceptance": checks}), [])

    def test_historical_failure_is_visible_without_treating_counts_as_checks(self):
        self.assertEqual(validate.failed_criteria({"H1": True, "H2": False, "_count": 0}), ["H2"])

    def test_regression_comparison_ignores_acceptance_metadata_but_detects_lost_candidates(self):
        before = {"results": {"one": {"outcome": "review"}}, "acceptance": {"old": False}}
        after = {"results": copy.deepcopy(before["results"]), "acceptance": {"current": True}}
        self.assertEqual(validate.regression_changes(before, after), [])
        after["results"]["one"]["outcome"] = "advance"
        self.assertEqual(validate.regression_changes(before, after), ["one"])
        after["results"] = {}
        self.assertEqual(validate.regression_changes(before, after), ["one"])

    def test_model_comparison_replay_must_match_the_retained_report(self):
        retained = {"model": "new", "baseline_model": "old", "criteria_sha256": "abc", "checks": {"M1": True, "M5": False},
                    "boundary_failures": [], "comparison": {"default": {"outcomes": []}}, "results": {"default": {}},
                    "mode": "live-fill", "usage": {"requests": 349}}
        replayed = {**copy.deepcopy(retained), "mode": "replay"}
        self.assertEqual(validate.comparison_drift(retained, replayed), [])
        replayed["checks"]["M5"] = True
        replayed["results"] = {}
        self.assertEqual(validate.comparison_drift(retained, replayed), ["checks", "results"])
        self.assertIn("evals/jev-1.16-comparison-v1/live-results.json", validate.historical_hashes())

    def test_boundary_fixtures_match_predeclared_hash_and_three_window_geometry(self):
        raw = (boundary.EVAL / "cases.json").read_bytes()
        criteria = json.loads((boundary.EVAL / "criteria.json").read_text())
        self.assertEqual(hashlib.sha256(raw).hexdigest(), criteria["cases_sha256"])
        data = json.loads(raw)
        for expected in criteria["cases"]:
            with self.subTest(case=expected["id"]):
                units = screen.split_units(data["evidence"][expected["id"]]["text"])
                spans = screen.windows(units)
                self.assertEqual(len(spans), 3)
                self.assertEqual(len(units), 60)
                signal_window = next(i for i, span in enumerate(spans) if expected["signal_unit"] in span)
                self.assertEqual(signal_window, {"first": 0, "middle": 1, "last": 2}[expected["id"].split("_")[-1]])

    def test_boundary_scorer_detects_status_tenure_and_execution_failures(self):
        expected = {"id": "case", "claim_status": "verified", "tenure_months": 49, "outcome": "advance",
                    "expected_windows": 3, "tenure_in_passage": True}
        result = {"case": {"claims": [{"status": "verified", "find": {"windows": 3}, "dates": {"in_passage": True}}],
                           "requirements": {"years_with_code": {"supported_months": 49}}, "outcome": "advance"}}
        self.assertEqual(boundary.assess(result, {"cases": [expected]}), [])
        result["case"]["claims"][0]["status"] = "unattributed"
        result["case"]["requirements"]["years_with_code"]["supported_months"] = 0
        failures = boundary.assess(result, {"cases": [expected]})
        self.assertEqual({f["field"] for f in failures}, {"claim_status", "tenure_months"})
        self.assertEqual(boundary.assess({}, {"cases": [expected]})[0]["field"], "execution")

    def test_notebook_execution_stops_at_errors_and_retains_failed_output(self):
        import nbformat
        with TemporaryDirectory() as directory:
            root = Path(directory)
            notebook = nbformat.v4.new_notebook(cells=[
                nbformat.v4.new_code_cell("raise ValueError('deliberate failure')"),
                nbformat.v4.new_code_cell("print('must not execute')"),
            ])
            nbformat.write(notebook, root / "screening_candidates.ipynb")
            destination = root / "executed.ipynb"
            result = validate.execute_notebook(root, destination)
            self.assertFalse(result["passed"])
            self.assertEqual(result["executed_cells"], 1)
            self.assertEqual(result["errors"][0]["type"], "ValueError")
            saved = nbformat.read(destination, as_version=4)
            self.assertIsNone(saved.cells[1].execution_count)


if __name__ == "__main__":
    unittest.main()
