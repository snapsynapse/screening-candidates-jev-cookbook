# Sam's own record and its review

The cookbook screens its author too. This folder holds that screen's full record, so the result quoted on the companion page can be checked rather than trusted.

- `candidate.json`: Sam's 32 claims, each pointing at a saved source in `../evidence/`.
- `cache.json`: the saved Jev answers for every request this record makes.
- `source-review.json`: the reviewer's documentary checks: authorship, publication, tenure dates and one finding per requirement, bound to this exact record by fingerprint.
- `review-notes.md`: the reviewer's notes, requirement by requirement.
- `worksheet.txt`: the worksheet the command below prints.

## Replay it

From the repository root, with no API key:

```bash
COOKSAFE_REPLAY=1 python screening_candidates.py --candidates sam/candidate.json --cache sam/cache.json --source-review sam/source-review.json
```

Expected: `Reviewed outcome: review` and `weight met 0.78, ask 0.22, not shown 0.00`. That is 8 of 10 requirements met. The open must-have is more than three years of code-facing work, with 9 months evidenced from dated public sources.

## What the replay proves, and what it does not

- It proves the arithmetic, the routing and the binding. If a claim, a source or the posting changes, the fingerprint no longer matches and the run refuses to screen the record.
- It does not prove the reviewer's judgment. The reviewer was a fresh Claude agent started for this review, with no access to Sam's framing. It was not a person, and it was not independent of the tools Sam used to build the cookbook. Read `review-notes.md` and the cited sources, and judge each finding yourself.
- Every requirement marked met rests on public sources. The two LinkedIn recommendations and the testimonial in `../evidence/` were added later and changed no requirement's status.

Sam's public evidence ledger, which these claims will cite, is https://github.com/snapsynapse/resume/blob/main/EVIDENCE.md.

## Clarification for a future tenure review

The saved follow-up in `source-review.json` lists employment records as possible ways to settle the tenure gap. Employment dates and code-facing duties need separate support. A W-2, employment verification or offer or separation letter can establish employment or dates to the extent its contents support them; it does not by itself establish coding responsibilities throughout that period. A title alone is not enough. Dated project records, role descriptions or a reference describing the work and when it happened can connect those duties to a supported interval. Multiple records can be used together.

For a future review, count only supported code-facing intervals, union overlapping months, and apply the posting's requirement of more than three years strictly: at least 37 months. The saved review credits 9 months, so at least 28 additional nonoverlapping months are needed. Private or confidential work can be assessed through an authorized private review without publishing the underlying records here; record the review basis and its limits.

This clarification changes no finding. The saved review, worksheet, evidence, caches and 0.78 baseline remain unchanged. Any new evidence needs a fresh source review bound to the updated packet, with its result recorded separately from the historical baseline.
