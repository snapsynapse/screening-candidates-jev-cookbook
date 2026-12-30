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

The command writes to a new temporary directory and prints its location. It runs unit tests, self-checks, fairness checks, the 48-case source-review check, worksheet comparisons, default and Sam replays, all four held-out regressions, the first red-team regression, the window-boundary replay, the Jev 1.16 comparison replay and the full notebook. Every notebook cell must succeed under strict execution. The runner uses an isolated repository copy, disables network package installation and removes the Jev credential from child environments. Model requests run in replay-only mode.

`report.json` separates:

- `execution_failures`: commands, candidate screens or notebook cells that could not complete.
- `regression_changes`: candidate results differing from retained baselines, or historical files modified during validation.
- `current_acceptance_failures`: failed active-policy or window-boundary criteria.
- `historical_criteria_failures`: failed original criteria, retained as diagnostics.
- `model_comparison`: what the Jev 1.16 comparison found, retained as a diagnostic.

The first three categories fail the suite. Historical failures are reported without being converted into passes. A difference between models does not fail the suite, but a comparison replay that no longer matches its retained report is a regression change. Candidate results are compared in full, independently of versioned acceptance metadata.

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

## Writing quality labels

Fresh Claude agents wrote the synthetic profiles and expected answers without seeing the screen. Blindness describes what the writers could see. No human panel rated these passages. Agreement with the writers cannot establish job performance or fairness.

The [set 2 first run](heldout2/score.json) passed [S8](heldout2/acceptance-heldout2.json) with Spearman ρ of 0.83 on nine passages. The range quoted in the README comes from a different calculation on previously seen cases. Apply the [S8 pairing method](heldout2/score_heldout2.py) to each saved Jev 1.14 round-five result. Join technical-writing quality scores to evidence IDs through each candidate's claim IDs, average repeated scores per evidence ID, then correlate those means with `expected_writing_quality` using average ranks for ties.

| Round-five replay | Scored evidence IDs | Spearman ρ | Interpretation |
| --- | ---: | ---: | --- |
| [Set 2](heldout2/regression5_results.json) | 5 | 0.71 | S8 untested, below its minimum of six |
| [Set 3](heldout3/regression5_results.json) | 6 | 0.83 | Descriptive only |
| [Set 4](heldout4/regression5_results.json) | 17 | 0.79 | Descriptive only |

The scores cover only passages that reached the quality step. The 0.71 to 0.83 range is neither a pooled estimate nor three passing tests. The separate [48-profile review](source-reviewed-results.md) used Codex's documentary judgments after the keys were known. The [review of Sam](sam/README.md) used a fresh Claude agent with access to the existing worksheet and review.

## Jev 1.16 comparison

`evals/jev-1.16-comparison-v1/criteria.json` was declared on December 19, 2026, after Jev 1.16 was released on December 16 and before any `jev-1.16.0` request was sent from this repository. It asks one question: with the code, thresholds, weights and inputs unchanged, does `jev-1.16.0` route the cases this cookbook has already seen the way `jev-1.14.0` does?

Three sets are compared: the eight default candidates, Sam's reviewed replay and the nine window-boundary cases. Six declared checks cover execution, `current-v1` acceptance, the window-boundary fields, candidate outcomes, requirement statuses and Sam's coverage. Claim statuses, the passage the find step chose and every model-derived number are reported as diagnostics. Diagnostics never change a check.

The original comparison committed to keeping the cookbook pinned to `jev-1.14.0` whatever its result. A separately authorized migration is described below. This is a migration diagnostic on seen cases. It is not a blind accuracy result and does not say which model is more correct.

Before it reads any `jev-1.16.0` answer, the runner replays all three sets on `jev-1.14.0` and stops unless the current code reproduces the retained baselines exactly. The `jev-1.16.0` answers have their own caches, ledger and answering-model record in the evaluation folder. The `jev-1.14.0` caches are only read.

Replay the saved `jev-1.16.0` answers without a credential:

Literal
```bash
python eval_model_comparison.py --out "$(mktemp -d)/comparison.json"
```

To fill missing answers, first configure `TYPESAFE_API_KEY` through your secret manager. This command uses the configured credential and the predeclared budget of 500 requests and $0.05 at the standard rate. It keeps existing cache entries and refuses to overwrite a result file.

Literal
```bash
python eval_model_comparison.py --live --out "$(mktemp -d)/comparison.json"
```

The command exits 0 when all six checks pass, 1 when any check reports a difference and 2 when the baselines could not be reproduced. A difference is a finding about the newer model, not a failure of the cookbook's own validation.

### First run, December 19, 2026

Retained evidence: [live results](evals/jev-1.16-comparison-v1/live-results.json), [usage ledger](evals/jev-1.16-comparison-v1/ledger.json) and [answering models](evals/jev-1.16-comparison-v1/answering-models.json). The run used 349 requests and 438,983 input tokens, $0.018437 at the standard rate the ledger prices at. Every response named `jev-1.16.0`. A credential-free replay reproduces the retained report exactly.

Five of the six checks passed. One reported a difference.

| Check | Result |
| --- | --- |
| M1 executes | Pass. All 18 screens completed inside the budget. |
| M2 `current-v1` acceptance | Pass. All six checks; option order unchanged for 31 of 31 claims. |
| M3 window boundaries | Pass. Nine of nine cases. |
| M4 outcomes unchanged | Pass. Every candidate still routes to review. |
| M5 requirement statuses unchanged | **Failed.** 3 of 80 changed in the default set. 0 of 10 changed in Sam's reviewed replay. |
| M6 Sam's coverage | Pass. 0.78, outcome review. |

The three requirement statuses that changed, all toward more credit:

- `syn_off_field`, `curriculum`: ask to met. The subject Noul for the croissant tutorial claim rose from 0.54 to 0.77 and crossed `YES`. The off-field candidate's coverage went from 0.00 to 0.09. The `current-v1` check C4 still passes because it names teaching, writing and tenure, not curriculum.
- `syn_off_field`, `measures_outcomes`: not shown to ask. The award claim moved from unattributed to verified when the document-level names-candidate Noul rose from 0.41 to 0.71, and a verified claim with an undecided subject becomes an open question.
- `sam_rogers` in the default set, `agent_ia`: ask to met. The find step chose a different unit for one claim, and that claim moved from unclear to verified. Coverage went from 0.09 to 0.17. This is the unreviewed screen; the reviewed replay did not change.

Diagnostics, which change no check:

| | Default set | Sam's reviewed replay | Window boundary |
| --- | --- | --- | --- |
| Claim statuses changed | 9 of 39 | 14 of 32 | 0 of 9 |
| Find step chose a different unit | 8 of 31 | 5 of 25 | 0 of 9 |
| `relation_confidence` crossed `AUTO_ACCEPT` | 7 (6 up, 1 down) | 13 (11 up, 2 down) | 0 |
| Subject Nouls that changed band | 34 of 380 | 34 of 320 | 0 of 9 |
| Subject Noul mean absolute change | 0.064 | 0.074 | 0.010 |
| Both find orders agreed, 1.14 then 1.16 | 28 of 30, 30 of 31 | 23 of 25, 24 of 25 | 9 of 9, 9 of 9 |

On these cases `jev-1.16.0` is more often confident enough to clear a bar that was set against `jev-1.14.0`. Routing held, and Sam's reviewed result held, but 23 of the 71 claim statuses across the two candidate sets moved and an off-field candidate gained credit on one requirement. The original A1 to A6 checks give the same passes and failures on both models. The initial decision kept the cookbook on `jev-1.14.0`. The separately declared migration below evaluates keeping the existing thresholds against these saved answers, with the differences preserved rather than tuned away.

## Jev 1.16 migration

Sam subsequently authorized activation of `jev-1.16.0`. [Migration criteria](evals/jev-1.16-migration-v1/criteria.json) were declared after inspecting the comparison and before changing the pin. This is a seen-case activation and regression check, not a blind accuracy result.

The default and reviewed Sam CLI and notebook examples now use byte-identical copies of the saved 1.16 comparison caches under `caches/jev-1.16.0/`. The archived comparison caches remain separate so future live fills do not alter them. No new model requests are needed. The thresholds, weights, posting, source review and candidate evidence are unchanged. The migration accepts the three disclosed requirement-status differences, including an off-field candidate gaining curriculum credit, without claiming the new findings are more correct. All seen routes remain review; unseen-case behavior remains unassessed.

The complete offline suite now checks the active default and reviewed Sam CLI results against the retained 1.16 comparison, all six current-v1 criteria, all nine 1.16 window-boundary expectations through the comparison replay, and Sam's review outcome at 0.78 coverage. Separately, it runs the historical default, Sam, held-out, source-review and worksheet regressions on explicit 1.14 and checks that the original comparison still reports its M5 difference. The historical window-boundary evaluator uses its declared 1.14 model. Strict notebook execution runs active example cells on 1.16 and historical fixture subprocesses on 1.14. Older held-out and red-team fixtures have not been evaluated on 1.16.

The migration manifest hashes 152 retained data files, including the original caches, source reviews, worksheets, criteria and results. Validation fails if any changes. New CLI outputs name their selected model. An explicit historical cache requires `--model jev-1.14.0`; cache keys include the model and are never relabeled. See [Sam's replay instructions](sam/README.md#replay-it) for both versions.

[Migration validation receipt](evals/jev-1.16-migration-v1/validation-report.json): 34 unit tests passed, all 25 notebook code cells executed, active checks passed, and all 152 retained data files remained unchanged. No new API calls were made.
