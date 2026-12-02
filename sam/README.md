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
