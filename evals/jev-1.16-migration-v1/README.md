# Jev 1.16 migration

This activates Jev 1.16 for the default and reviewed Sam examples after Sam authorized the migration. The criteria were declared after seeing the December 19 comparison and before changing the active pin. Thresholds, weights, inputs and the source review are unchanged. This is a regression on seen cases, not a new accuracy evaluation.

The active caches under `caches/jev-1.16.0/` are byte-identical copies of actual retained 1.16 answers from the comparison. No new API calls were made. The original comparison, its caches and ledgers, all 1.14 baselines and the historical 78% review remain unchanged. The manifest hashes 152 retained data files.

[Validation receipt](validation-report.json): 34 unit tests pass, all 25 notebook code cells execute, active default and reviewed Sam results match the retained 1.16 comparison, all six current-v1 checks pass and all nine 1.16 window-boundary expectations hold. Sam remains review at 0.78 coverage. Source hashes bind the receipt to the validated code, notebook and active caches. The notebook's stale saved outputs were cleared; execution results are generated during validation.

The original comparison still reports its M5 difference: three default requirement statuses changed, including off-field curriculum credit. The migration accepts and discloses those differences without retuning the thresholds or claiming the new findings are more correct. All seen routes remain review. Older held-out and red-team fixtures explicitly replay on 1.14 and have not been evaluated on 1.16. Historical criterion failures remain diagnostics, not passes.

Run the full credential-free check from the repository root after installing `requirements-validation.txt`.

Literal
```bash
COOKSAFE_REPLAY=1 python validate.py
```
