"""The model comparison reports what moved and never calls an uncompared set unchanged."""

import contextlib
import copy
import io
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

import eval_model_comparison as comparison
import screening_candidates as screen


def result(status="verified", unit="U001", confidence=0.9, names=0.9, outcome="advance"):
    return {"one": {
        "outcome": outcome, "coverage": 0.6,
        "requirements": {"years_with_code": {"status": "met", "supported_months": 49},
                         "technical_writing": {"status": "met", "quality": {"doc": {"quality": 2.0}}}},
        "claims": [{"id": "doc", "status": status, "rule": "supports, named in the evidence",
                    "nouls": {"is_checkable": 0.95, "subject_teaching_code": 0.9},
                    "dates": {"in_passage": True},
                    "find": {"unit": unit, "units": 12, "windows": 3, "probability": 0.8, "any_supports": 0.9,
                             "addresses_reviewer": 0.05, "names_candidate": names, "orders_agree": True},
                    "answer": {"relation": "supports", "relation_confidence": confidence, "names_candidate": names,
                               "credits_someone_else": 0.1, "unpublished": 0.1, "addresses_reviewer": 0.05,
                               "input_tokens": 900}}],
    }}


class ComparisonTests(unittest.TestCase):
    def test_identical_results_report_no_movement(self):
        diff = comparison.compare(result(), result())
        self.assertEqual((diff["candidates"], diff["claims"], diff["requirements"]), (1, 1, 2))
        for key in ("not_compared", "outcomes", "coverage", "requirement_statuses", "claim_statuses",
                    "find_units", "relations", "noul_bands", "confidence_bars"):
            self.assertEqual(diff[key], [], key)
        self.assertTrue(all(stats["max_abs_change"] == 0 for groups in diff["numbers"].values()
                            for stats in groups.values()))

    def test_code_numbers_and_token_counts_are_not_model_deltas(self):
        after = result()
        after["one"]["claims"][0]["answer"]["input_tokens"] = 5
        after["one"]["claims"][0]["find"]["units"] = 99
        fields = comparison.compare(result(), after)["numbers"]
        self.assertFalse({"answer.input_tokens", "find.units", "find.windows"} & fields.keys())

    def test_status_unit_band_and_bar_movements_are_each_reported(self):
        after = result(status="unattributed", unit="U007", confidence=0.75, names=0.4, outcome="review")
        after["one"]["requirements"]["years_with_code"]["status"] = "ask"
        diff = comparison.compare(result(), after)
        self.assertEqual(diff["outcomes"], [{"candidate": "one", "before": "advance", "after": "review"}])
        self.assertEqual([row["requirement"] for row in diff["requirement_statuses"]], ["years_with_code"])
        self.assertEqual(diff["claim_statuses"][0]["after"], "unattributed")
        self.assertEqual(diff["find_units"], [{"candidate": "one", "claim": "doc", "before": "U001", "after": "U007"}])
        self.assertEqual({row["field"] for row in diff["noul_bands"]}, {"find.names_candidate", "answer.names_candidate"})
        self.assertEqual([row["bar"] for row in diff["confidence_bars"]], ["AUTO_ACCEPT"])
        # The passage changed, so the judge answers are a different question and are grouped apart.
        self.assertEqual(list(diff["numbers"]["answer.relation_confidence"]), ["other_unit"])
        self.assertEqual(list(diff["numbers"]["nouls.is_checkable"]), ["same_unit"])

    def test_errors_and_missing_candidates_are_not_compared(self):
        self.assertEqual(comparison.compare(result(), {"one": {"id": "one", "error": "budget reached"}})["not_compared"], ["one"])
        self.assertEqual(comparison.compare(result(), {})["not_compared"], ["one"])

    def test_boundary_check_survives_a_claim_with_no_passage(self):
        expected = {"cases": [{"id": "one", "claim_status": "verified", "tenure_months": 49, "outcome": "advance",
                               "expected_windows": 3, "tenure_in_passage": True}]}
        self.assertEqual(comparison.boundary_check(result(), expected), [])
        after = result(status="not_checkable")
        after["one"]["claims"][0]["find"] = None
        fields = {failure["field"] for failure in comparison.boundary_check(after, expected)}
        self.assertEqual(fields, {"claim_status", "expected_windows"})
        self.assertEqual(comparison.boundary_check({}, expected)[0]["field"], "execution")


class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.criteria = json.loads((comparison.DEFAULT_EVAL / "criteria.json").read_text())
        declared = json.loads((comparison.HERE / "acceptance-current-v1.json").read_text())
        sam = result(outcome="review")
        sam["sam_rogers"] = {**sam.pop("one"), "coverage": 0.78}
        self.runs = {"default": {"results": result(), "acceptance": {item["id"]: True for item in declared["criteria"]}},
                     "sam": {"results": sam}, "boundary": {"results": result()}}
        self.same = {name: comparison.compare(run["results"], run["results"]) for name, run in self.runs.items()}

    def decide(self, runs=None, diff=None, failures=(), models=("jev-1.16.0",)):
        return comparison.decide(self.criteria, runs or self.runs, diff or self.same, list(failures), dict.fromkeys(models, 1))

    def test_all_checks_pass_when_nothing_moved(self):
        self.assertEqual(set(self.decide().values()), {True})
        self.assertEqual(list(self.decide()), [item["id"] for item in self.criteria["criteria"]])

    def test_another_answering_model_fails_execution(self):
        self.assertFalse(self.decide(models=("jev-1.16.0", "jev-1.14.0"))["M1_executes"])

    def test_an_uncompared_candidate_is_never_reported_unchanged(self):
        runs = copy.deepcopy(self.runs)
        runs["sam"]["results"]["sam_rogers"] = {"id": "sam_rogers", "error": "ValueError: flagged source"}
        diff = {**self.same, "sam": comparison.compare(self.runs["sam"]["results"], runs["sam"]["results"])}
        checks = self.decide(runs, diff)
        for name in ("M1_executes", "M4_outcomes_unchanged", "M5_requirement_statuses_unchanged", "M6_sam_coverage_unchanged"):
            self.assertFalse(checks[name], name)

    def test_a_missing_acceptance_check_or_boundary_failure_fails_its_check(self):
        runs = copy.deepcopy(self.runs)
        runs["default"]["acceptance"].pop("C6_order_stable")
        self.assertFalse(self.decide(runs)["M2_current_acceptance"])
        self.assertFalse(self.decide(failures=[{"case": "one", "field": "outcome"}])["M3_window_boundaries"])


class ManifestTests(unittest.TestCase):
    def test_declared_inputs_and_baselines_match_their_hashes(self):
        criteria = json.loads((comparison.DEFAULT_EVAL / "criteria.json").read_text())
        self.assertEqual(comparison.input_problems(criteria), [])
        self.assertEqual(criteria["baseline_model"], "jev-1.14.0")
        self.assertEqual(criteria["as_of"], screen.AS_OF)
        self.assertNotEqual(criteria["model"], criteria["baseline_model"])

    def test_replay_refuses_to_run_before_any_answer_is_saved_or_onto_an_existing_file(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            shutil.copy(comparison.DEFAULT_EVAL / "criteria.json", folder / "criteria.json")
            for out in ("out.json", "criteria.json"):
                with self.subTest(out=out), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                    comparison.main(["--eval", str(folder), "--out", str(folder / out)])
            self.assertEqual([path.name for path in folder.iterdir()], ["criteria.json"])


if __name__ == "__main__":
    unittest.main()
