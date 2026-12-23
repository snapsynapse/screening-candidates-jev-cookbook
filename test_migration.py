"""Check model selection, cache isolation and the preserved migration evidence offline."""
import hashlib
import json
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest

import screening_candidates as screen


class MigrationTests(unittest.TestCase):
    def test_default_and_reviewed_sam_select_model_specific_caches(self):
        self.assertEqual(screen.TYPESAFE_MODEL, "jev-1.16.0")
        default = screen.parse_args([])
        sam = screen.parse_args(["--candidates", str(screen.HERE / "sam/candidate.json")])
        legacy = screen.parse_args(["--model", "jev-1.14.0"])
        self.assertEqual(default.cache, screen.HERE / "caches/jev-1.16.0/default.json")
        self.assertEqual(sam.cache, screen.HERE / "caches/jev-1.16.0/sam.json")
        self.assertEqual(legacy.cache, screen.HERE / "screening_candidates_cache.json")
        explicit = screen.parse_args(["--cache", "custom.json"])
        self.assertEqual(explicit.cache, Path("custom.json"))

    def test_old_cache_cannot_answer_active_model_requests(self):
        with TemporaryDirectory() as directory:
            target = Path(directory) / "results.json"
            env = {**os.environ, "COOKSAFE_REPLAY": "1"}
            env.pop("TYPESAFE_API_KEY", None)
            done = subprocess.run([sys.executable, str(screen.HERE / "screening_candidates.py"),
                                   "--cache", str(screen.HERE / "screening_candidates_cache.json"),
                                   "--out", str(target)], cwd=screen.HERE, env=env,
                                  capture_output=True, text=True)
            self.assertNotEqual(done.returncode, 0)
            rows = json.loads(target.read_text())
            self.assertEqual(rows["model"], "jev-1.16.0")
            self.assertTrue(all("cache miss" in row.get("error", "") for row in rows["results"].values()))

    def test_migration_retains_every_original_data_file(self):
        criteria = json.loads((screen.HERE / "evals/jev-1.16-migration-v1/criteria.json").read_text())
        for name, digest in criteria["retained_sha256"].items():
            with self.subTest(file=name):
                self.assertEqual(hashlib.sha256((screen.HERE / name).read_bytes()).hexdigest(), digest)

    def test_active_cache_copies_preserve_the_original_model_keyed_answers(self):
        for name in ("default", "sam"):
            archived = json.loads((screen.HERE / f"evals/jev-1.16-comparison-v1/cache-{name}.json").read_text())
            active = json.loads((screen.HERE / f"caches/jev-1.16.0/{name}.json").read_text())
            for key, value in archived.items():
                self.assertIn(key, active)
                self.assertEqual(active[key], value)

    def test_notebook_pin_and_default_cache_match_script(self):
        notebook = json.loads((screen.HERE / "screening_candidates.ipynb").read_text())
        code = '\n'.join(''.join(c['source']) for c in notebook['cells'] if c['cell_type'] == 'code')
        self.assertIn('TYPESAFE_MODEL = "jev-1.16.0"', code)
        self.assertIn('CACHE = Path("caches/jev-1.16.0/default.json")', code)
        self.assertIn('"--model", "jev-1.14.0", *args', code)


if __name__ == "__main__":
    unittest.main()
