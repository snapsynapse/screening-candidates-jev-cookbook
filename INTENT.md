# INTENT

Status: Authoritative for this cookbook's purpose, boundaries and exceptions. It consolidates decisions already recorded in `README.md`, `VALIDATION.md`, `screening_candidates.md` and the evaluation folders. It makes no new strategic choice.
Project status: Concept (repostatus.org), as of 2026-12-10.
Scope: One repository. It is a worked example, not a product and not a standard.

## What this product is

A Jev cookbook that screens candidates against a job posting. Each claim a candidate makes is checked against evidence, mapped to the posting's requirements, and turned into a worksheet for a reviewer. Jev answers narrow questions about one claim and one passage. Code does attribution, dates, weights and routing. The recipe is `screening_candidates.md`, with the same code in `screening_candidates.py` and `screening_candidates.ipynb`.

## Why it exists

Sam Rogers built it as his application to TypeSafe's Developer Educator role, and he is one of the candidates it screens. It also records what building on Jev showed: which questions held up, which failed, and what two red-team passes changed. `README.md` tells that story.

## Design invariants

1. Nothing here rejects anyone. The lowest outcome the code can produce is `review`, and a person decides.
2. The reported number is evidence coverage, the share of requirement weight the evidence meets. It is not an ability score.
3. Models inform the if-statements and code decides. Jev is never asked to count, compare dates or weigh a candidate.
4. The structured `self_id` field is deleted before any request is built. Free text is not covered, and the recipe says so.
5. Every run replays from saved answers without a credential. A changed request is a cache miss, never an old answer.
6. Criteria are declared before the run they judge. A change made after seeing results is labeled as one.
7. Original criteria, fixtures, scores and run evidence are never rewritten. Later policy is versioned beside them, and historical failures stay visible.
8. The model is pinned by versioned ID. Live requests pass through a ledger and a declared budget.
9. A result on cases already seen is a regression or a diagnostic. It is never reported as blind accuracy.

## Scope boundaries

In scope: the recipe, its script and notebook, the invented test candidates, Sam's own evidence under `sam/`, the red-team records, and the validation and evaluation suites.

Out of scope: use as a production hiring tool, any claim of hiring accuracy, legal advice (`notes/legal-check.md` is a reference check for a docs page), and maintenance as a library. Saved pages under `evidence/` belong to their authors.

Model version: the December 19 decision retained `jev-1.14.0` after the seen-case diagnostic in `evals/jev-1.16-comparison-v1/`. The subsequent migration authorized by Sam activates `jev-1.16.0` for the default and reviewed Sam examples, using the already saved, model-keyed comparison answers as the refreshed active caches. `evals/jev-1.16-migration-v1/criteria.json` declares this change after seeing the comparison. Thresholds and weights remain unchanged; the three known requirement-status differences remain disclosed. Original 1.14 caches and baselines are preserved, and older held-out and red-team fixtures explicitly replay on 1.14. No claim is made that those fixtures have been evaluated on 1.16. See `VALIDATION.md` for the migration checks and limits.

## Conformance philosophy

N/A because this is a cookbook example, not an open specification.

## Admission criteria for changes

N/A because this is not an open specification. Changes to screening rules follow invariants 6 and 7.

## Relationships to other PAICE standards

None binding. The legal reference check cites the Every AI Law index (https://everyailaw.com/). Sam's evidence record links to his public resume repository. The published page is https://sam-rogers.com/screening-candidates-jev-cookbook.

## Exceptions to Repo Standards

Rows not yet assessed for this repository are unassessed, not excepted. One exception is recorded.

- Local paths in retained evidence, decided 2026-12-19. `evidence/ai_incident_law_readme.md` is a copy of a public README as retrieved on 2026-11-24, and that page linked ten files by an absolute local path (`/Users/snap/Git/ai-incident-law/...`). Sixteen retained result files quote the passage. They are kept as retrieved. The text is part of the requests the saved answers belong to, so changing it would break the credential-free replay, the source-review fingerprint and the declared baselines, and would mean rewriting historical run evidence (invariants 5 and 7). The path discloses a local account name and a public repository's folder, and it would remain in this repository's public history either way. A full scan of tracked files on 2026-12-19 found no credential, private address or private system name. Reopen if that text ever needs to be removed: it takes a history rewrite and fresh answers from both models, not an edit.

## Changelog

- 2026-12-23: Activated Jev 1.16 for default and reviewed Sam examples using retained comparison answers, with declared migration criteria and separate active-model checks. Preserved historical data and explicit 1.14 regressions; thresholds unchanged.

- 2026-12-19: Created from existing documented decisions. Recorded the model-version decision, added the offline validation workflow in `.github/workflows/validate.yml`, and declared the Jev 1.16 comparison. Its first run passed five of six checks and found three changed requirement statuses; the pin did not move. Recorded the retained-evidence path exception after a full leak scan, and shortened five absolute paths in `evals/regression-baseline-v1/manifest.json`.
