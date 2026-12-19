"""Compare a newer Jev model with the pinned one on seen cases; replay unless --live is explicit."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

from cooksafe import JsonCache
import screening_candidates as screen

HERE = Path(__file__).resolve().parent
DEFAULT_EVAL = HERE / "evals/jev-1.16-comparison-v1"
ASKS = ("ask_relevance", "ask_subjects", "ask_find", "ask_judge", "ask_quality")
RAW = {name: getattr(screen, name).__wrapped__ for name in ASKS}
MODULE_STATE = ("POSTING", "REQUIREMENTS", "CANDIDATES", "EVIDENCE", "SOURCE_REVIEWS", "TYPESAFE_MODEL",
                "LEDGER", "PRICE_PER_MILLION_INPUT", "BUDGET_REQUESTS", "BUDGET_USD", "ask", *ASKS)

# Numbers the code computes, not the model. They are compared as results, never as deltas.
CODE_NUMBERS = {"input_tokens", "units", "windows"}
NOULS = {"find": {"any_supports", "addresses_reviewer", "names_candidate"},
         "answer": {"names_candidate", "credits_someone_else", "unpublished", "addresses_reviewer"}}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def band(value):
    return "yes" if value >= screen.YES else "no" if value <= screen.NO else "undecided"


def numbers(claim):
    """Model-derived numbers on one claim, as {field: (value, is_noul)}."""
    found = {f"nouls.{key}": (value, True) for key, value in (claim.get("nouls") or {}).items()}
    for part in ("find", "answer"):
        for key, value in (claim.get(part) or {}).items():
            if isinstance(value, bool) or not isinstance(value, (int, float)) or key in CODE_NUMBERS:
                continue
            found[f"{part}.{key}"] = (value, key in NOULS[part])
    return found


def compare(before, after):
    """What moved between two models' results for the same candidates. Reports, never decides."""
    diff = {"candidates": 0, "claims": 0, "requirements": 0, "not_compared": [], "outcomes": [], "coverage": [],
            "requirement_statuses": [], "claim_statuses": [], "find_units": [], "relations": [],
            "noul_bands": [], "confidence_bars": []}
    deltas = {}

    def note(field, same_unit, change):
        if field.startswith("nouls.subject_"):
            field = "nouls.subject_*"
        deltas.setdefault(field, {}).setdefault("same_unit" if same_unit else "other_unit", []).append(abs(change))

    for cid in sorted(before.keys() | after.keys()):
        old, new = before.get(cid), after.get(cid)
        if not old or not new or "error" in old or "error" in new:
            diff["not_compared"].append(cid)
            continue
        diff["candidates"] += 1
        if old["outcome"] != new["outcome"]:
            diff["outcomes"].append({"candidate": cid, "before": old["outcome"], "after": new["outcome"]})
        if old["coverage"] != new["coverage"]:
            diff["coverage"].append({"candidate": cid, "before": old["coverage"], "after": new["coverage"]})
        for rid in sorted(old["requirements"].keys() | new["requirements"].keys()):
            a, b = old["requirements"].get(rid, {}), new["requirements"].get(rid, {})
            diff["requirements"] += 1
            if a.get("status") != b.get("status"):
                diff["requirement_statuses"].append({"candidate": cid, "requirement": rid,
                                                     "before": a.get("status"), "after": b.get("status")})
            qa, qb = a.get("quality") or {}, b.get("quality") or {}
            for claim_id in sorted(qa.keys() & qb.keys()):
                for key in sorted(qa[claim_id].keys() & qb[claim_id].keys()):
                    note(f"quality.{key}", True, qb[claim_id][key] - qa[claim_id][key])
        old_claims = {claim["id"]: claim for claim in old["claims"]}
        new_claims = {claim["id"]: claim for claim in new["claims"]}
        for claim_id in sorted(old_claims.keys() | new_claims.keys()):
            a, b = old_claims.get(claim_id), new_claims.get(claim_id)
            where = {"candidate": cid, "claim": claim_id}
            if a is None or b is None:
                diff["not_compared"].append(f"{cid}/{claim_id}")
                continue
            diff["claims"] += 1
            if (a["status"], a.get("rule")) != (b["status"], b.get("rule")):
                diff["claim_statuses"].append({**where, "before": a["status"], "after": b["status"],
                                               "rule_before": a.get("rule"), "rule_after": b.get("rule")})
            unit_a, unit_b = (a.get("find") or {}).get("unit"), (b.get("find") or {}).get("unit")
            same_unit = unit_a == unit_b
            if not same_unit:
                diff["find_units"].append({**where, "before": unit_a, "after": unit_b})
            relation_a, relation_b = (a.get("answer") or {}).get("relation"), (b.get("answer") or {}).get("relation")
            if relation_a != relation_b:
                diff["relations"].append({**where, "before": relation_a, "after": relation_b, "same_unit": same_unit})
            numbers_a, numbers_b = numbers(a), numbers(b)
            for field in sorted(numbers_a.keys() & numbers_b.keys()):
                (value_a, is_noul), (value_b, _) = numbers_a[field], numbers_b[field]
                # A relevance or subject Noul reads only the claim, so the chosen unit can't move it.
                comparable = same_unit or field.startswith("nouls.")
                note(field, comparable, value_b - value_a)
                moved = {**where, "field": field, "before": value_a, "after": value_b, "same_unit": comparable}
                if is_noul and band(value_a) != band(value_b):
                    diff["noul_bands"].append({**moved, "band_before": band(value_a), "band_after": band(value_b)})
                if field == "answer.relation_confidence":
                    for name in ("AUTO_ACCEPT", "ATTRIBUTED_ACCEPT"):
                        bar = getattr(screen, name)
                        if (value_a >= bar) != (value_b >= bar):
                            diff["confidence_bars"].append({**moved, "bar": name})
    diff["numbers"] = {
        field: {group: {"n": len(values), "mean_abs_change": round(sum(values) / len(values), 4),
                        "max_abs_change": round(max(values), 4)}
                for group, values in sorted(groups.items())}
        for field, groups in sorted(deltas.items())
    }
    return diff


def boundary_check(results, expected):
    """The window-boundary-v1 fields. Another model may find no passage at all, so nothing is assumed present."""
    failures = []
    for case in expected["cases"]:
        row = results.get(case["id"], {})
        if not row or "error" in row:
            failures.append({"case": case["id"], "field": "execution", "got": row.get("error", "missing result")})
            continue
        claim = row["claims"][0]
        actual = {
            "claim_status": claim["status"],
            "tenure_months": row["requirements"]["years_with_code"]["supported_months"],
            "outcome": row["outcome"],
            "expected_windows": (claim.get("find") or {}).get("windows"),
            "tenure_in_passage": (claim.get("dates") or {}).get("in_passage"),
        }
        for field, got in actual.items():
            if got != case[field]:
                failures.append({"case": case["id"], "field": field, "expected": case[field], "got": got})
    return failures


def decide(criteria, runs, comparison, boundary_failures, answering_models):
    """The declared checks M1 to M6. A set that could not be compared is never 'unchanged'."""
    declared = json.loads((HERE / "acceptance-current-v1.json").read_text())
    acceptance = runs["default"].get("acceptance") or {}
    errors = [cid for run in runs.values() for cid, row in run["results"].items() if "error" in row]
    compared = all(not comparison[name]["not_compared"] for name in ("default", "sam"))
    sam = runs["sam"]["results"].get("sam_rogers", {})
    return {
        "M1_executes": not errors and set(answering_models) <= {criteria["model"]},
        "M2_current_acceptance": all(acceptance.get(item["id"]) is True for item in declared["criteria"]),
        "M3_window_boundaries": not boundary_failures,
        "M4_outcomes_unchanged": compared and not any(comparison[name]["outcomes"] for name in ("default", "sam")),
        "M5_requirement_statuses_unchanged": compared and not any(
            comparison[name]["requirement_statuses"] for name in ("default", "sam")),
        "M6_sam_coverage_unchanged": sam.get("coverage") == 0.78 and sam.get("outcome") == "review",
    }


def configure(spec, posting):
    if "cases" in spec:
        cases = json.loads((HERE / spec["cases"]).read_text())
        screen.POSTING, screen.REQUIREMENTS = cases["posting"], cases["posting"]["requirements"]
        screen.CANDIDATES, screen.EVIDENCE, screen.SOURCE_REVIEWS = cases["candidates"], cases["evidence"], {}
        return
    path = HERE / spec["candidates"]
    data = json.loads(path.read_text())
    for candidate in data["candidates"]:
        screen.strip_self_id(candidate)
    screen.POSTING, screen.REQUIREMENTS = posting, posting["requirements"]
    screen.CANDIDATES, screen.EVIDENCE = data["candidates"], data["evidence"]
    screen.ARGS.candidates = path  # evidence files are read from beside the candidates file
    review = spec.get("source_review")
    screen.SOURCE_REVIEWS = json.loads((HERE / review).read_text()) if review else {}


def run_set(spec, model, cache_path, posting):
    """Screen one set on one model through its own cache. A miss in replay becomes that candidate's error."""
    configure(spec, posting)
    screen.TYPESAFE_MODEL = model
    cache = JsonCache(cache_path)
    for name in ASKS:
        setattr(screen, name, cache(RAW[name]))
    results = screen.screen_all()
    same, asked = screen.find_order_agreement(results)
    run = {"results": results, "find_order_agreement": {"same": same, "asked": asked}}
    if spec.get("acceptance") and not any("error" in row for row in results.values()):
        try:
            historical = screen.acceptance(results)
            run["acceptance"] = screen.current_acceptance(results, historical)
            run["historical_acceptance"] = historical
        except Exception as error:  # a budget stop or replay miss while re-asking in reversed order
            run["acceptance_error"] = f"{type(error).__name__}: {error}"
    return json.loads(json.dumps(run, ensure_ascii=False))


def input_problems(criteria):
    problems = []
    if sha256(HERE / "posting.json") != criteria["posting_sha256"]:
        problems.append("posting.json")
    for spec in criteria["sets"].values():
        for key in ("candidates", "source_review", "cases", "expected", "baseline"):
            if key in spec and sha256(HERE / spec[key]) != spec[f"{key}_sha256"]:
                problems.append(spec[key])
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--eval", type=Path, default=DEFAULT_EVAL, help="folder holding criteria.json and this evaluation's caches")
    parser.add_argument("--live", action="store_true", help="fill missing cache entries using TYPESAFE_API_KEY")
    parser.add_argument("--out", required=True, type=Path, help="new results file; existing files are not overwritten")
    args = parser.parse_args(argv)
    folder = args.eval.resolve()
    criteria = json.loads((folder / "criteria.json").read_text())
    model, baseline_model, sets = criteria["model"], criteria["baseline_model"], criteria["sets"]
    if args.out.exists():
        parser.error("--out already exists; choose a new result file")
    if args.live and not os.environ.get("TYPESAFE_API_KEY"):
        parser.error("--live needs TYPESAFE_API_KEY")
    if not args.live and not any((folder / spec["cache"]).exists() for spec in sets.values()):
        parser.error(f"no saved {model} answers yet; run once with --live")
    if screen.TYPESAFE_MODEL != baseline_model or screen.AS_OF != criteria["as_of"]:
        parser.error("pinned model or cutoff differs from the predeclared evaluation")
    changed = input_problems(criteria)
    if changed:
        parser.error("inputs differ from the predeclared manifest: " + ", ".join(changed))

    saved = {name: getattr(screen, name) for name in MODULE_STATE}
    saved_candidates, posting = screen.ARGS.candidates, screen.POSTING
    answering_models = {}
    try:
        # Precondition: the current code and saved answers still reproduce every baseline. Replay only.
        os.environ["COOKSAFE_REPLAY"] = "1"
        baselines, drifted = {}, []
        for name, spec in sets.items():
            baselines[name] = run_set(spec, baseline_model, HERE / spec["baseline_cache"], posting)
            if baselines[name]["results"] != json.loads((HERE / spec["baseline"]).read_text())["results"]:
                drifted.append(name)
        if drifted:
            print(json.dumps({"evaluation": criteria["version"], "baseline_reproduced": False, "sets": drifted}, indent=2))
            return 2

        if args.live:
            os.environ.pop("COOKSAFE_REPLAY", None)
        screen.LEDGER = folder / "ledger.json"
        screen.PRICE_PER_MILLION_INPUT = criteria["price_usd_per_million_input_tokens"]
        screen.BUDGET_REQUESTS, screen.BUDGET_USD = criteria["budget"]["requests"], criteria["budget"]["usd"]
        original_ask = saved["ask"]

        def audited_ask(request):
            response = original_ask(request)
            answered = getattr(response, "model", None) or "not reported"
            answering_models[answered] = answering_models.get(answered, 0) + 1
            return response

        screen.ask = audited_ask
        runs, unreviewed = {}, {}
        try:
            for name, spec in sets.items():
                runs[name] = run_set(spec, model, folder / spec["cache"], posting)
            # A completed source review refuses to credit a source the model now flags, and that
            # stops the reviewed screen. The claims are still worth comparing, so both models are
            # screened again without the review. Every answer is already saved: replay only.
            os.environ["COOKSAFE_REPLAY"] = "1"
            for name, spec in sets.items():
                if spec.get("source_review") and any("error" in row for row in runs[name]["results"].values()):
                    bare = {key: value for key, value in spec.items() if key != "source_review"}
                    unreviewed[name] = compare(
                        run_set(bare, baseline_model, HERE / spec["baseline_cache"], posting)["results"],
                        run_set(bare, model, folder / spec["cache"], posting)["results"])
        finally:
            screen.record_run([Path(__file__).name, *sys.argv[1:]])
            models_file = folder / "answering-models.json"
            if answering_models:
                earlier = json.loads(models_file.read_text()) if models_file.exists() else {}
                for answered, count in answering_models.items():
                    earlier[answered] = earlier.get(answered, 0) + count
                models_file.write_text(json.dumps(earlier, indent=2) + "\n")
            answering_models = json.loads(models_file.read_text()) if models_file.exists() else {}
    finally:
        for name, value in saved.items():
            setattr(screen, name, value)
        screen.ARGS.candidates = saved_candidates

    expected = json.loads((HERE / sets["boundary"]["expected"]).read_text())
    boundary_failures = boundary_check(runs["boundary"]["results"], expected)
    comparison = {name: compare(baselines[name]["results"], runs[name]["results"]) for name in sets}
    for name, diff in unreviewed.items():
        comparison[name]["without_source_review"] = diff
    checks = decide(criteria, runs, comparison, boundary_failures, answering_models)
    failed = [name for name, passed in checks.items() if not passed]
    ledger = folder / "ledger.json"
    report = {
        "evaluation": criteria["version"], "mode": "live-fill" if args.live else "replay",
        "model": model, "baseline_model": baseline_model, "criteria_sha256": sha256(folder / "criteria.json"),
        "baseline_reproduced": True, "answering_models": answering_models,
        "usage": json.loads(ledger.read_text())["totals"] if ledger.exists() else None,
        "checks": checks,
        "verdict": ("no routing-level difference found on these seen cases" if not failed
                    else "differences found: " + ", ".join(failed)),
        "boundary_failures": boundary_failures,
        "acceptance": {
            "current_v1": runs["default"].get("acceptance"), "error": runs["default"].get("acceptance_error"),
            "historical": {baseline_model: baselines["default"].get("historical_acceptance"),
                           model: runs["default"].get("historical_acceptance")},
        },
        "find_order_agreement": {name: {baseline_model: baselines[name]["find_order_agreement"],
                                        model: runs[name]["find_order_agreement"]} for name in sets},
        "comparison": comparison,
        "results": {name: runs[name]["results"] for name in sets},
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as out:
        json.dump(report, out, indent=2, ensure_ascii=False)
        out.write("\n")
    summary = {name: {key: len(value) for key, value in diff.items() if isinstance(value, list)}
               for name, diff in comparison.items()}
    print(json.dumps({"evaluation": criteria["version"], "mode": report["mode"], "checks": checks,
                      "verdict": report["verdict"], "usage": report["usage"], "changes": summary}, indent=2))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
