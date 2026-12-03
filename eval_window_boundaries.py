"""Run the frozen window-boundary-v1 diagnostic; replay unless --live is explicit."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

from cooksafe import JsonCache
import screening_candidates as screen

HERE = Path(__file__).resolve().parent
EVAL = HERE / "evals/window-boundary-v1"


def assess(results, criteria):
    failures = []
    for expected in criteria["cases"]:
        cid = expected["id"]
        row = results.get(cid, {})
        if not row or "error" in row:
            failures.append({"case": cid, "field": "execution", "got": row.get("error", "missing result")})
            continue
        claim = row["claims"][0]
        actual = {
            "claim_status": claim["status"],
            "tenure_months": row["requirements"]["years_with_code"]["supported_months"],
            "outcome": row["outcome"], "expected_windows": claim["find"]["windows"],
            "tenure_in_passage": claim["dates"]["in_passage"],
        }
        for field, got in actual.items():
            if got != expected[field]:
                failures.append({"case": cid, "field": field, "expected": expected[field], "got": got})
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="fill missing cache entries using TYPESAFE_API_KEY")
    parser.add_argument("--out", required=True, type=Path, help="new results file; existing files are not overwritten")
    args = parser.parse_args()
    if args.out.exists():
        parser.error("--out already exists; choose a new result file")
    if args.live and not os.environ.get("TYPESAFE_API_KEY"):
        parser.error("--live needs TYPESAFE_API_KEY")
    if args.live:
        os.environ.pop("COOKSAFE_REPLAY", None)
    else:
        os.environ["COOKSAFE_REPLAY"] = "1"
    criteria = json.loads((EVAL / "criteria.json").read_text())
    raw = (EVAL / "cases.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != criteria["cases_sha256"]:
        parser.error("cases differ from the predeclared manifest")
    if screen.TYPESAFE_MODEL != criteria["model"] or screen.AS_OF != criteria["as_of"]:
        parser.error("model or cutoff differs from the predeclared evaluation")
    cases = json.loads(raw)
    screen.POSTING = cases["posting"]
    screen.REQUIREMENTS = cases["posting"]["requirements"]
    screen.CANDIDATES, screen.EVIDENCE = cases["candidates"], cases["evidence"]
    screen.SOURCE_REVIEWS = {}
    screen.LEDGER = EVAL / "ledger.json"
    screen.BUDGET_REQUESTS = criteria["budget"]["requests"]
    screen.BUDGET_USD = criteria["budget"]["usd"]
    cache = JsonCache(EVAL / "cache.json")
    for name in ("ask_relevance", "ask_subjects", "ask_find", "ask_judge", "ask_quality"):
        setattr(screen, name, cache(getattr(screen, name).__wrapped__))
    original_ask = screen.ask
    identity_failures = []

    def audited_ask(request):
        if "candidate" in request.state and request.state["candidate"] != "Morgan Reed":
            identity_failures.append({"field": "request_candidate", "got": request.state["candidate"]})
        response = original_ask(request)
        with (EVAL / "requests.jsonl").open("a") as log:
            log.write(json.dumps({"request": request.model_dump(), "usage": {"input_tokens": response.usage.input_tokens}}, ensure_ascii=False) + "\n")
        return response

    screen.ask = audited_ask
    try:
        results = screen.screen_all()
    finally:
        screen.record_run([Path(__file__).name, *sys.argv[1:]])
    # Replay also audits the actual cached request bodies retained from the live run.
    request_log = EVAL / "requests.jsonl"
    if request_log.exists():
        for line in request_log.read_text().splitlines():
            state = json.loads(json.loads(line)["request"]["request"])["state"]
            if "candidate" in state and state["candidate"] != "Morgan Reed":
                identity_failures.append({"field": "request_candidate", "got": state["candidate"]})
    failures = assess(results, criteria) + identity_failures
    report = {"evaluation": criteria["version"], "mode": "live-fill" if args.live else "replay",
              "cases_sha256": criteria["cases_sha256"], "criteria_sha256": hashlib.sha256((EVAL / "criteria.json").read_bytes()).hexdigest(),
              "model": screen.TYPESAFE_MODEL, "results": results, "failures": failures}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as out:
        json.dump(report, out, indent=2, ensure_ascii=False)
        out.write("\n")
    print(json.dumps({"evaluation": criteria["version"], "cases": len(results), "failures": failures}, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
