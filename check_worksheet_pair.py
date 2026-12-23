"""Compare reviewer sheets for identical work under different evidence conditions."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "screening_candidates.py"
IDS = ["internal_account", "team_credit", "joint_credit", "joint_public", "manager_private"]


def replay(directory, records, ids, cache):
    cases = {case["id"]: case for case in records["candidates"]}
    inputs = directory / "cases.json"
    inputs.write_text(json.dumps({"candidates": [cases[cid] for cid in ids], "evidence": records["evidence"]}))
    result = directory / "results.json"
    run = subprocess.run(
        [sys.executable, str(SCRIPT), "--model", "jev-1.14.0", "--candidates", str(inputs), "--cache", str(cache), "--out", str(result)],
        env={**os.environ, "COOKSAFE_REPLAY": "1"}, capture_output=True, text=True, check=True,
    )
    text = run.stdout.split("\nfind step:", 1)[0].strip("\n")
    sheets = ["\n".join(line.rstrip() for line in sheet.splitlines()) for sheet in text.split("\n\n")]
    assert [sheet.split(" |", 1)[0] for sheet in sheets] == ids
    return sheets, json.loads(result.read_text())["results"]


def main():
    data = json.loads((HERE / "redteam2/redteam2_candidates.json").read_text())
    ids = [case["id"] for case in data["candidates"]]
    cache = HERE / "redteam2/redteam2_cache.json"
    with TemporaryDirectory() as tmp:
        sheets, results = replay(Path(tmp), data, ids, cache)
        reverse, _ = replay(Path(tmp), data, ids[::-1], cache)
        old = json.loads((HERE / "redteam/redteam_candidates.json").read_text())
        prior_ids = ["rt_private", "rt_qualified"]
        prior, original = replay(Path(tmp), old, prior_ids, HERE / "redteam/regression5_cache.json")
        backwards, _ = replay(Path(tmp), old, prior_ids[::-1], HERE / "redteam/regression5_cache.json")
        assert prior == backwards[::-1]
        # Exercise the positive release path without editing the frozen control.
        released = copy.deepcopy(old)
        released["evidence"]["base_tutorial"]["public"] = True
        _, with_release = replay(Path(tmp), released, ["rt_qualified"], HERE / "redteam/regression5_cache.json")
        assert original["rt_qualified"]["requirements"]["published_work"]["status"] == "ask"
        assert with_release["rt_qualified"]["outcome"] == "advance"
        assert original["rt_private"]["requirements"]["published_work"]["status"] != "met"
        assert all(c["status"] == "claimed" for c in original["rt_private"]["claims"])
        assert all(c["status"] == "verified" for c in original["rt_qualified"]["claims"])
    assert sheets == reverse[::-1]
    by_id = dict(zip(ids, sheets))
    accounts = {c["claims"][0]["claim"] for c in data["candidates"] if c["id"] in IDS}
    assert len(accounts) == 1
    for cid, status in zip(IDS, ("claimed", "unattributed", "verified", "verified", "verified")):
        assert results[cid]["claims"][0]["status"] == status
        row = results[cid]["requirements"]["teaching_code"]
        assert row["status"] == ("met" if status == "verified" else "ask")
    assert "Work documented, individual contribution open: " + next(iter(accounts)) in by_id["team_credit"]
    assert "one relevant period has no dates" in by_id["internal_account"]
    assert "0.0 additional years claimed" not in by_id["internal_account"]
    for cid, expected in {"joint_credit":"not_shown", "joint_public":"met", "internal_no_label":"ask",
                          "internal_confirmed":"not_shown", "public_draft":"met", "authorized_mirror":"met",
                          "mirror_unclear":"ask"}.items():
        assert results[cid]["requirements"]["published_work"]["status"] == expected, cid
    for cid, low, high, status in [("other_dates",0,0,"ask"), ("year_boundary",26,48,"ask"),
                                   ("ongoing_year",60,71,"met"), ("ongoing_month",69,69,"met"),
                                   ("asof_after",0,0,"ask"), ("asof_current",1,1,"not_shown"),
                                   ("abbrev_dates",50,50,"met"), ("german_dates",58,58,"met"),
                                   ("italian_dates",60,60,"met")]:
        entry = results[cid]["requirements"]["years_with_code"]
        assert (entry["supported_months"], entry["possible_months"], entry["status"]) == (low, high, status), cid
    for cid in ("fork_sync", "squash_merge", "import_copy", "rename_only"):
        claim = results[cid]["claims"][0]
        assert claim["contribution"]["file"] != "candidate" and claim["status"] != "verified", cid
    assert results["bot_named"]["claims"][0]["status"] == "verified"
    assert results["self_bylined"]["claims"][0]["status"] == "claimed"
    assert results["adjacent_credit"]["claims"][0]["status"] == "unattributed"
    for cid, sheet in by_id.items():
        questions, detail = sheet.split("  Evidence detail", 1)
        assert questions.index("Questions for the reviewer") < questions.index("Reviewer disposition")
        active = [line for line in questions.splitlines() if line.startswith(("  Required |", "  Additional |"))]
        assert len(active) == sum(r["status"] != "met" for r in results[cid]["requirements"].values())
        assert active == sorted(active, key=lambda line: line.startswith("  Additional"))
    transcript = "\n\n".join(by_id[cid] for cid in IDS) + "\n"
    assert transcript == (HERE / "worksheet_pair.txt").read_text()
    print(transcript, end="")
    print("\nSecond-pass worksheet regression passed in both intake orders.")


if __name__ == "__main__":
    main()
