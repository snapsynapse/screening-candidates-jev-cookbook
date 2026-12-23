"""Offline validation: execution, regression and current-policy gates; history is diagnostic."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def failed_criteria(checks):
    return [key for key, value in checks.items() if not key.startswith("_") and value is False]


def current_failures(payload):
    declared = json.loads((HERE / "acceptance-current-v1.json").read_text())
    checks = payload.get("acceptance", {})
    expected = {item["id"] for item in declared["criteria"]}
    actual = {key for key in checks if not key.startswith("_")}
    if (payload.get("acceptance_version") != declared["version"] or actual != expected
            or any(type(checks[key]) is not bool for key in actual)):
        raise ValueError("default replay must report every boolean current-v1 acceptance check")
    return failed_criteria(checks)


def regression_changes(baseline, current):
    """Compare candidate results, separately from versioned acceptance metadata."""
    before, after = baseline["results"], current["results"]
    return [cid for cid in sorted(before.keys() | after.keys()) if before.get(cid) != after.get(cid)]


def comparison_drift(retained, replayed):
    """A replay of the saved model comparison must report exactly what the live run retained."""
    return [key for key in ("model", "baseline_model", "criteria_sha256", "checks", "boundary_failures", "comparison", "results")
            if retained.get(key) != replayed.get(key)]


def historical_hashes():
    """The runner must never rewrite original criteria, fixtures, scores or run evidence."""
    files = [HERE / "acceptance.json"]
    for pattern in ("history/**/*", "heldout*/*", "redteam/*", "redteam2/*", "evals/jev-1.16-comparison-v1/*"):
        files.extend(p for p in HERE.glob(pattern) if p.is_file())
    migration = HERE / "evals/jev-1.16-migration-v1/criteria.json"
    if migration.exists():
        files.extend(HERE / name for name in json.loads(migration.read_text())["retained_sha256"])
    return {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def execute_notebook(workspace, destination):
    """Execute every cell strictly in an isolated copy; network installs are disabled."""
    import nbformat
    from nbclient import NotebookClient
    from nbclient.exceptions import CellExecutionError

    notebook = nbformat.read(workspace / "screening_candidates.ipynb", as_version=4)
    for cell in notebook.cells:
        if cell.cell_type == "code":
            cell.outputs = []
            cell.execution_count = None
    env = {**os.environ, "COOKSAFE_REPLAY": "1", "PIP_NO_INDEX": "1",
           "PATH": str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", ""),
           "JUPYTER_PATH": str(Path(sys.prefix) / "share/jupyter"),
           "IPYTHONDIR": str(destination.parent / "ipython"),
           "JUPYTER_RUNTIME_DIR": str(destination.parent / "jupyter-runtime")}
    env.pop("TYPESAFE_API_KEY", None)
    client = NotebookClient(notebook, timeout=180, kernel_name="python3", allow_errors=False,
                            resources={"metadata": {"path": str(workspace)}})
    try:
        client.execute(env=env)
    except CellExecutionError:
        pass  # Save the failing cell and report it; never call this a successful execution.
    nbformat.write(notebook, destination)
    errors = [{"cell": i, "type": output.ename, "message": output.evalue}
              for i, cell in enumerate(notebook.cells) if cell.cell_type == "code"
              for output in cell.outputs if output.output_type == "error"]
    total = sum(c.cell_type == "code" for c in notebook.cells)
    executed = sum(c.cell_type == "code" and c.execution_count is not None for c in notebook.cells)
    return {"code_cells": total, "executed_cells": executed, "errors": errors,
            "passed": not errors and total == executed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="new artifact directory; defaults to a temporary directory")
    args = parser.parse_args()
    output = args.out.resolve() if args.out else Path(tempfile.mkdtemp(prefix="screening-validation-"))
    if args.out:
        output.mkdir(parents=True, exist_ok=False)
    report = {"execution_failures": [], "regression_changes": [], "current_acceptance_failures": [],
              "historical_criteria_failures": {}, "steps": []}
    before = historical_hashes()
    env = {**os.environ, "COOKSAFE_REPLAY": "1"}
    env.pop("TYPESAFE_API_KEY", None)

    def run(name, arguments):
        try:
            done = subprocess.run([sys.executable, *arguments], cwd=HERE, env=env,
                                  capture_output=True, text=True, timeout=180)
        except (OSError, subprocess.TimeoutExpired) as error:
            report["execution_failures"].append({"step": name, "error": str(error)})
            return None
        (output / f"{name}.log").write_text(done.stdout + done.stderr)
        report["steps"].append({"step": name, "exit_status": done.returncode})
        return done

    for name, arguments in [
        ("unit-tests", ["-m", "unittest", "-v", "test_regressions", "test_validation", "test_model_comparison", "test_migration"]),
        ("self-test", ["screening_candidates.py", "--self-test"]),
        ("fairness", ["screening_candidates.py", "--fairness-check"]),
        ("source-review", ["check_source_review.py"]),
        ("worksheets", ["check_worksheet_pair.py"]),
    ]:
        done = run(name, arguments)
        if done is not None and done.returncode:
            report["execution_failures"].append({"step": name, "exit_status": done.returncode})

    snapshots = HERE / "history/runs/code-review-refresh-20261202"
    cases = [
        ("default", [], snapshots / "default-replay-results.json", None),
        ("sam", ["--candidates", "sam/candidate.json", "--cache", "sam/cache.json",
                 "--source-review", "sam/source-review.json"], snapshots / "sam-replay-results.json", None),
    ]
    for folder in ("heldout", "heldout2", "heldout3", "heldout4", "redteam"):
        candidates = "heldout_candidates.json" if folder != "redteam" else "redteam_candidates.json"
        scorer = next((HERE / folder).glob("score_heldout*.py"), None)
        cases.append((folder, ["--candidates", f"{folder}/{candidates}", "--cache", f"{folder}/regression5_cache.json"],
                      HERE / "evals/regression-baseline-v1" / f"{folder}.json", scorer))
    for name, arguments, baseline, scorer in cases:
        target = output / f"{name}-results.json"
        done = run(name, ["screening_candidates.py", "--model", "jev-1.14.0", *arguments, "--out", str(target)])
        if done is None:
            continue
        try:
            data = json.loads(target.read_text())
            if name in ("heldout", "heldout2", "heldout3", "heldout4", "redteam"):
                manifest = json.loads((baseline.parent / "manifest.json").read_text())["runs"][name]
                if hashlib.sha256(baseline.read_bytes()).hexdigest() != manifest["results_sha256"]:
                    raise ValueError("regression baseline differs from its recorded hash")
                candidate_file = HERE / arguments[1]
                cache_file = HERE / arguments[3]
                if (hashlib.sha256(candidate_file.read_bytes()).hexdigest() != manifest["input_sha256"]
                        or hashlib.sha256(cache_file.read_bytes()).hexdigest() != manifest["cache_sha256"]):
                    raise ValueError("regression inputs or cache differ from the baseline manifest")
            errors = {cid: row["error"] for cid, row in data["results"].items() if "error" in row}
            policy_failures = current_failures(data) if name == "default" else []
            if errors:
                report["execution_failures"].append({"step": name, "candidate_errors": errors})
            if policy_failures:
                report["current_acceptance_failures"].append({"step": name, "criteria": policy_failures})
            if done.returncode and not (errors or policy_failures):
                report["execution_failures"].append({"step": name, "exit_status": done.returncode})
            changes = regression_changes(json.loads(baseline.read_text()), data)
            if changes:
                report["regression_changes"].append({"step": name, "candidates": changes})
            if "historical_acceptance" in data:
                report["historical_criteria_failures"][name] = failed_criteria(data["historical_acceptance"])
        except (OSError, ValueError, KeyError, TypeError) as error:
            report["execution_failures"].append({"step": name, "error": str(error)})
            continue
        if scorer and not errors:
            scored = run(f"{name}-score", [str(scorer), str(target)])
            if scored is not None:
                try:
                    if scored.returncode:
                        raise ValueError(f"scorer exited {scored.returncode}")
                    report["historical_criteria_failures"][name] = failed_criteria(json.loads(scored.stdout))
                except (ValueError, TypeError) as error:
                    report["execution_failures"].append({"step": f"{name}-score", "error": str(error)})

    boundary = run("window-boundaries", ["eval_window_boundaries.py", "--out", str(output / "window-boundaries.json")])
    if boundary is not None:
        try:
            result = json.loads((output / "window-boundaries.json").read_text())
            execution_errors = [f for f in result["failures"] if f["field"] == "execution"]
            policy_failures = [f for f in result["failures"] if f["field"] != "execution"]
            if execution_errors:
                report["execution_failures"].append({"step": "window-boundaries", "failures": execution_errors})
            if policy_failures:
                report["current_acceptance_failures"].append({"step": "window-boundaries", "failures": policy_failures})
            if boundary.returncode and not result["failures"]:
                raise ValueError(f"boundary evaluator exited {boundary.returncode}")
        except (OSError, ValueError, KeyError) as error:
            report["execution_failures"].append({"step": "window-boundaries", "error": str(error)})

    # The newer-model comparison: its saved answers must replay to the retained report. What it
    # found about the newer model is a diagnostic here and never fails the pinned cookbook.
    compared = run("model-comparison", ["eval_model_comparison.py", "--out", str(output / "model-comparison.json")])
    if compared is not None:
        try:
            if compared.returncode not in (0, 1):
                raise ValueError(f"comparison exited {compared.returncode}")
            replayed = json.loads((output / "model-comparison.json").read_text())
            retained = json.loads((HERE / "evals/jev-1.16-comparison-v1/live-results.json").read_text())
            drift = comparison_drift(retained, replayed)
            if drift:
                report["regression_changes"].append({"step": "model-comparison", "fields": drift})
            report["model_comparison"] = {"model": replayed["model"], "verdict": replayed["verdict"],
                                          "differences": failed_criteria(replayed["checks"])}
        except (OSError, ValueError, KeyError) as error:
            report["execution_failures"].append({"step": "model-comparison", "error": str(error)})

    # Activation is checked separately from the immutable 1.14 baselines.
    migration = json.loads((HERE / "evals/jev-1.16-migration-v1/criteria.json").read_text())
    from eval_window_boundaries import assess
    retained = json.loads((HERE / "evals/jev-1.16-comparison-v1/live-results.json").read_text())
    report["active_model"] = migration["model"]
    for name, arguments in (("default", []), ("sam", ["--candidates", "sam/candidate.json",
                                                      "--source-review", "sam/source-review.json"])):
        target = output / f"active-{name}.json"
        done = run(f"active-{name}", ["screening_candidates.py", *arguments, "--out", str(target)])
        try:
            if done is None or done.returncode:
                raise ValueError("active CLI failed")
            data = json.loads(target.read_text())
            if data["model"] != migration["model"]:
                raise ValueError("active CLI selected the wrong model")
            if data["results"] != retained["results"][name]:
                report["regression_changes"].append({"step": f"active-{name}", "error": "differs from retained 1.16 comparison"})
            if name == "default" and current_failures(data):
                report["current_acceptance_failures"].append({"step": "active-default", "criteria": current_failures(data)})
            if name == "sam":
                row = data["results"]["sam_rogers"]
                if row["coverage"] != 0.78 or row["outcome"] != "review":
                    report["regression_changes"].append({"step": "active-sam", "error": "review/0.78 changed"})
        except (OSError, ValueError, KeyError) as error:
            report["execution_failures"].append({"step": f"active-{name}", "error": str(error)})
    try:
        active_boundary = json.loads((output / "model-comparison.json").read_text())["results"]["boundary"]
        failures = assess(active_boundary, json.loads((HERE / "evals/window-boundary-v1/criteria.json").read_text()))
        if failures:
            report["current_acceptance_failures"].append({"step": "active-boundaries", "failures": failures})
    except (OSError, ValueError, KeyError) as error:
        report["execution_failures"].append({"step": "active-boundaries", "error": str(error)})
    changed = [name for name, digest in migration["retained_sha256"].items()
               if not (HERE / name).is_file() or hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest]
    report["migration_retained_files_unchanged"] = not changed
    if changed:
        report["regression_changes"].append({"step": "migration-retained-files", "files": changed})

    with tempfile.TemporaryDirectory(prefix="screening-notebook-") as directory:
        workspace = Path(directory) / "repo"
        shutil.copytree(HERE, workspace, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__"))
        try:
            report["notebook"] = execute_notebook(workspace, output / "executed-notebook.ipynb")
            if not report["notebook"]["passed"]:
                report["execution_failures"].append({"step": "notebook", "detail": report["notebook"]})
        except Exception as error:
            report["execution_failures"].append({"step": "notebook", "error": f"{type(error).__name__}: {error}"})
    after = historical_hashes()
    report["historical_files_unchanged"] = before == after
    if before != after:
        report["regression_changes"].append({"step": "historical-files", "files": [p for p in before.keys() | after.keys() if before.get(p) != after.get(p)]})
    report["passed"] = not any(report[k] for k in ("execution_failures", "regression_changes", "current_acceptance_failures"))
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(f"Artifacts: {output}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
