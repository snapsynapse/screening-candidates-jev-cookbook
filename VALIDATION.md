# Validation

The active policy gate is `current-v1`, declared in `acceptance-current-v1.json` after seeing the existing cases. It requires unresolved publication to stay open and unresolved individual authorship to remain `unattributed`. It is a regression contract, not a new blind accuracy result. No model threshold, weight or candidate evidence changed.

The original `acceptance.json`, `acceptance()` implementation, held-out criteria, saved scores and run results remain historical evidence. The default CLI and notebook print those checks as diagnostics alongside the active gate. A historical failure remains visible but does not fail current acceptance. A failed current check returns a nonzero CLI status and raises in the notebook.

Retained evidence: [complete validation report](evals/validation-current-v1/report.json), [initial baseline mismatch](evals/validation-current-v1/initial-baseline-mismatch.json), and [first live window-boundary results](evals/window-boundary-v1/live-results.json). The first live diagnostic passed all nine cases using 22 Jev requests and 49,213 input tokens, with an estimated cost of $0.002067 at the recorded rate.

## Install validation dependencies

Use a virtual environment. The notebook setup and runtime dependencies are pinned.

Literal
```bash
pip install -r requirements-validation.txt
```

## Run the offline suite

Literal
```bash
python validate.py
```

The command writes to a new temporary directory and prints its location. It runs unit tests, self-checks, fairness checks, the 48-case source-review check, worksheet comparisons, default and Sam replays, all four held-out regressions, the first red-team regression, the window-boundary replay and the full notebook. Every notebook cell must succeed under strict execution. The runner uses an isolated repository copy, disables network package installation and removes the Jev credential from child environments. Model requests run in replay-only mode.

`report.json` separates:

- `execution_failures`: commands, candidate screens or notebook cells that could not complete.
- `regression_changes`: candidate results differing from retained baselines, or historical files modified during validation.
- `current_acceptance_failures`: failed active-policy or window-boundary criteria.
- `historical_criteria_failures`: failed original criteria, retained as diagnostics.

The first three categories fail the suite. Historical failures are reported without being converted into passes. Candidate results are compared in full, independently of versioned acceptance metadata.

The default and Sam baselines are the saved code-review refresh results. The held-out and red-team baselines in `evals/regression-baseline-v1/` were generated in replay mode from commit `16ebf5e`, before this validation work. The manifest records that revision, source, input, cache and result hashes. Older `regression5_results.json` files predate existing attribution and tenure changes, so they remain historical snapshots rather than the active regression baseline. The validator does not regenerate or bless baselines.

## Window-boundary evaluation

`evals/window-boundary-v1/criteria.json` was declared before live calls and binds the exact synthetic inputs by SHA-256. Nine cases move credited work and tenure, unsigned work, or a reviewer instruction between the first, middle and last document windows. Only a code-facing tenure requirement is used for routing; this is a focused metamorphic diagnostic, not a complete hiring evaluation.

Replay the saved live answers without a credential:

Literal
```bash
python eval_window_boundaries.py --out "$(mktemp -d)/boundary.json"
```

To fill missing answers, first configure `TYPESAFE_API_KEY` through your secret manager. This command uses the configured credential and the predeclared budget of 100 requests and $0.10. It keeps existing cache entries and refuses to overwrite a result file.

Literal
```bash
python eval_window_boundaries.py --live --out "$(mktemp -d)/boundary.json"
```

The cache, live usage ledger and successful request-body audit stay beside the frozen inputs. `live-results.json` retains the initial live evaluation. Replaying never changes that result file or makes live calls. A failure is reported against the declared criteria; changing those criteria requires a new evaluation version.
