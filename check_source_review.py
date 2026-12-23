"""Replay the 48 reviewed cases and check the source-review boundary offline."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "screening_candidates.py"


def load(path):
    return json.loads(path.read_text())


def main():
    with TemporaryDirectory() as directory:
        temp = Path(directory)
        def run(folder, *args, ok=True):
            proc = subprocess.run([sys.executable, str(SCRIPT), "--model", "jev-1.14.0", "--candidates", str(folder / "heldout_candidates.json"),
                                   "--cache", str(folder / "regression5_cache.json"), "--out", str(temp / "results.json"), *args],
                                  cwd=HERE, env={**os.environ, "COOKSAFE_REPLAY": "1"}, capture_output=True, text=True)
            assert (proc.returncode == 0) == ok, proc.stderr or proc.stdout[-2000:]
            return proc.stdout

        counts = []
        for folder in sorted(HERE.glob("heldout*")):
            review = folder / "source-review.json"
            run(folder, "--source-review", str(review))
            rows = load(temp / "results.json")["results"]
            inputs = load(folder / "heldout_candidates.json")["candidates"]
            assert list(rows) == [c["id"] for c in inputs]
            advances = [r for r in rows.values() if r["reviewed_outcome"] == "advance"]
            assert all(not r["candidate_questions"] for r in advances)
            counts.append((len(rows), len(advances)))
        assert counts == [(14, 2), (10, 0), (12, 2), (12, 5)]
        folder = HERE / "heldout"
        ledger = load(folder / "source-review.json")
        packet = temp / "packet.json"
        run(folder, "--prepare-source-review", str(packet))
        blank = load(packet)
        assert all(not v["reviewer"] and ledger[k]["fingerprint"] == v["fingerprint"] for k,v in blank.items())
        run(folder, "--prepare-source-review", str(packet), ok=False)
        def invalid(record, expected):
            changed = dict(ledger, held_ekstrom=record)
            packet.write_text(json.dumps(changed))
            run(folder, "--source-review", str(packet), ok=False)
            assert expected in load(temp / "results.json")["results"]["held_ekstrom"]["error"]
        bad = copy.deepcopy(ledger["held_ekstrom"])
        bad["fingerprint"] = "stale"
        invalid(bad, "stale")
        bad = copy.deepcopy(ledger["held_ekstrom"])
        bad["findings"]["years_with_code"]["periods"][0]["end"] = "2099-12"
        invalid(bad, "invalid reviewed period")
        folder = HERE / "heldout4"
        bad = load(folder / "source-review.json")
        pub = bad["held4_barrow_internal"]["findings"]["published_work"]
        records = load(folder / "heldout_candidates.json")
        candidate = next(c for c in records["candidates"] if c["id"] == "held4_barrow_internal")
        private_work = candidate["claims"][0]["evidence"]
        assert records["evidence"][private_work]["public"] is False
        pub.update(work=private_work, sources=[private_work])
        packet.write_text(json.dumps(bad))
        run(folder, "--source-review", str(packet), ok=False)
        assert "shareable work" in load(temp / "results.json")["results"][candidate["id"]]["error"]
    print("All 48 cases, intake order, packet preparation and rejection checks passed.")


if __name__ == "__main__":
    main()
