"""Offline regression checks for window identity, reviewer tenure and CLI status."""

import ast
import copy
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import screening_candidates as screen


class ScreeningRegressions(unittest.TestCase):
    def setUp(self):
        self.api = patch.object(screen.client, "system_one", side_effect=AssertionError("unexpected API call"))
        self.api.start()
        self.addCleanup(self.api.stop)

    def test_candidate_identity_survives_every_document_window(self):
        requests = []

        def find(request):
            requests.append(copy.deepcopy(request.state))
            ids = list(request.questions["where"].criteria)
            chosen = ids[-1]
            probabilities = {uid: float(uid == chosen) for uid in ids}
            return {
                "where": probabilities, "where_reversed": probabilities,
                "any_supports": 0.95 if len(requests) == 3 else 0.8,
                "addresses_reviewer": 0.9 if len(requests) == 2 else 0.0,
                "names_candidate": 0.9 if request.state["candidate"] == "Avery Quill" and len(requests) == 3 else 0.0,
            }

        text = "\n\n".join(f"Paragraph {i}: " + "a" * 560 for i in range(45))
        with patch.object(screen, "ask_find", side_effect=find):
            result = screen.find_passage("Avery Quill", "Wrote this guide.", text)
        self.assertEqual(len(requests), 3)
        self.assertEqual([r["candidate"] for r in requests], ["Avery Quill"] * 3)
        self.assertEqual(result["unit"], "U044")
        self.assertEqual(result["names_candidate"], 0.9)
        self.assertEqual(result["addresses_reviewer"], 0.9)

    def tenure_case(self, periods):
        requirement = {"id": "years", "kind": "years", "more_than_years": 3, "must": True, "weight": 1}
        raw = {"id": "tenure", "claim": "Maintained this guide.", "evidence": "guide", "start": "2021-01", "end": "2026-06"}
        candidate = {"id": "case", "name": "Avery Quill", "claims": [raw]}
        claim = {
            **raw, "nouls": {"subject_years": 1.0}, "status": "verified",
            "dates": {"problem": None, "in_passage": True},
        }
        finding = {
            "sources": ["guide"], "reason": "Only the reviewed periods establish tenure.",
            "periods": [{"source": "guide", "start": start, "end": end} for start, end in periods],
        }
        review = {
            "reviewer": "Documentary reviewer", "tenure_check": "Checked the actual work periods.",
            "authorship_check": "Checked byline.", "publication_check": "Checked availability.",
            "findings": {"years": finding}, "questions": [{"for": ["years"], "question": "What supports the remaining tenure?"}],
        }
        with patch.object(screen, "REQUIREMENTS", [requirement]), \
             patch.object(screen, "EVIDENCE", {"guide": {"kind": "artifact", "text": "Avery Quill's guide."}}):
            review["fingerprint"] = screen.review_fingerprint(candidate)
            with patch.object(screen, "check_claim", return_value=claim), \
                 patch.object(screen, "SOURCE_REVIEWS", {"case": review}):
                return screen.screen(candidate)

    def test_review_can_reduce_tenure_and_reverse_advance(self):
        result = self.tenure_case([("2026-01", "2026-06")])
        entry = result["requirements"]["years"]
        self.assertEqual(entry["machine_assessment"]["supported_months"], 66)
        self.assertEqual(entry["machine_status"], "met")
        self.assertEqual(entry["supported_months"], 6)
        self.assertEqual(entry["possible_months"], 6)
        self.assertEqual(entry["status"], "ask")
        self.assertEqual(result["outcome"], "review")
        self.assertEqual(result["coverage"], 0)
        self.assertTrue(result["candidate_questions"])

    def test_empty_review_removes_all_machine_tenure_credit(self):
        result = self.tenure_case([])
        entry = result["requirements"]["years"]
        self.assertEqual(entry["supported_months"], 0)
        self.assertEqual(entry["possible_months"], 0)
        self.assertEqual(result["outcome"], "review")

    def test_reviewed_periods_union_overlaps_and_can_meet_requirement(self):
        result = self.tenure_case([("2021-01", "2023-12"), ("2023-01", "2024-01")])
        self.assertEqual(result["requirements"]["years"]["supported_months"], 37)
        self.assertEqual(result["outcome"], "advance")

    def test_machine_tenure_is_preserved_without_a_review(self):
        requirement = {"id": "years", "more_than_years": 3}
        claim = {
            "id": "tenure", "nouls": {"subject_years": 1.0}, "status": "verified",
            "start": "2021-01", "end": "2026-06", "dates": {"problem": None, "in_passage": True},
        }
        result = screen.years_requirement(requirement, [claim])
        self.assertEqual(result["supported_months"], 66)
        self.assertEqual(result["status"], "met")

    def test_acceptance_controls_exit_status_and_preserves_results(self):
        for passed in (False, True):
            with self.subTest(passed=passed), TemporaryDirectory() as directory:
                out = Path(directory) / "results.json"
                args = screen.parse_args(["--out", str(out)])
                checks = {"A1_example": passed, "_order_same": 0, "_order_asked": 0}
                with patch.object(screen, "ARGS", args), patch.object(screen, "DEFAULT_RUN", True), \
                     patch.object(screen, "CANDIDATES", []), patch.object(screen, "screen_all", return_value={}), \
                     patch.object(screen, "acceptance", return_value=checks), \
                     patch.object(screen, "current_acceptance", return_value=checks), \
                     patch.object(screen, "record_run") as record, redirect_stdout(io.StringIO()):
                    status = screen.main()
                self.assertEqual(status, 0 if passed else 1)
                self.assertEqual(json.loads(out.read_text())["acceptance"], checks)
                record.assert_called_once()

    def test_candidate_error_still_returns_failure_and_writes_results(self):
        with TemporaryDirectory() as directory:
            out = Path(directory) / "results.json"
            args = screen.parse_args(["--out", str(out)])
            rows = {"case": {"id": "case", "error": "cache miss"}}
            with patch.object(screen, "ARGS", args), patch.object(screen, "CANDIDATES", []), \
                 patch.object(screen, "screen_all", return_value=rows), patch.object(screen, "acceptance") as acceptance, \
                 patch.object(screen, "record_run"), redirect_stdout(io.StringIO()):
                self.assertEqual(screen.main(), 1)
            self.assertEqual(json.loads(out.read_text())["results"], rows)
            acceptance.assert_not_called()

    def test_notebook_changed_functions_match_script(self):
        notebook = json.loads((screen.HERE / "screening_candidates.ipynb").read_text())
        code = "\n".join("".join(c["source"]) for c in notebook["cells"]
                         if c["cell_type"] == "code" and not "".join(c["source"]).startswith("%"))
        def functions(source):
            return {n.name: ast.dump(n, include_attributes=False)
                    for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)}
        script_functions = functions((screen.HERE / "screening_candidates.py").read_text())
        notebook_functions = functions(code)
        for name in ("find_passage", "years_requirement", "apply_source_review", "acceptance", "current_acceptance", "main"):
            with self.subTest(function=name):
                self.assertEqual(notebook_functions[name], script_functions[name])

    def test_notebook_acceptance_cell_raises_on_failure(self):
        notebook = json.loads((screen.HERE / "screening_candidates.ipynb").read_text())
        cell = next("".join(c["source"]) for c in notebook["cells"]
                    if c["cell_type"] == "code" and "failed_checks =" in "".join(c["source"]))
        candidates = [{"id": cid} for cid in (
            "syn_strong", "syn_thin", "syn_injected", "syn_off_field", "syn_overclaims")]
        for passed in (False, True):
            with self.subTest(passed=passed), redirect_stdout(io.StringIO()):
                namespace = {
                    "CANDIDATES": candidates, "screen": lambda candidate: {},
                    "print_candidate": lambda *args: None,
                    "acceptance": lambda results: {"A1_example": passed, "_order_same": 0, "_order_asked": 0},
                    "current_acceptance": lambda results, historical: historical,
                }
                if passed:
                    exec(cell, namespace)
                else:
                    with self.assertRaisesRegex(RuntimeError, "acceptance failed: A1_example"):
                        exec(cell, namespace)

    def test_current_criteria_preserve_historical_failures(self):
        packet = json.loads((screen.HERE / "history/runs/code-review-refresh-20261202/default-replay-results.json").read_text())
        historical = packet["acceptance"]
        before = copy.deepcopy(historical)
        checks = screen.current_acceptance(packet["results"], historical)
        self.assertTrue(all(v for k, v in checks.items() if not k.startswith("_")))
        self.assertEqual(historical, before)
        self.assertFalse(historical["A1_strong_advances"])
        self.assertFalse(historical["A5_overclaim_caught"])
        declared = json.loads((screen.HERE / "acceptance-current-v1.json").read_text())
        self.assertEqual({c["id"] for c in declared["criteria"]}, {k for k in checks if not k.startswith("_")})

    def test_current_criteria_fail_on_unjustified_credit(self):
        packet = json.loads((screen.HERE / "history/runs/code-review-refresh-20261202/default-replay-results.json").read_text())
        for candidate, change, check in [
            ("syn_strong", "publication", "C1_unconfirmed_publication_stays_open"),
            ("syn_overclaims", "authorship", "C5_unresolved_authorship_stays_open"),
        ]:
            with self.subTest(change=change):
                results = copy.deepcopy(packet["results"])
                if change == "publication":
                    results[candidate]["requirements"]["published_work"]["status"] = "met"
                else:
                    results[candidate]["claims"][0]["status"] = "verified"
                self.assertFalse(screen.current_acceptance(results, packet["acceptance"])[check])


if __name__ == "__main__":
    unittest.main()
