# Screening candidates against a job posting

[![Project Status: Concept – Minimal or no implementation has been done yet, or the repository is only intended to be a limited example, demo, or proof-of-concept.](https://www.repostatus.org/badges/latest/concept.svg)](https://www.repostatus.org/#concept)

A Jev cookbook. It checks each claim a candidate makes against evidence, maps it to a posting's requirements, and hands a reviewer a worksheet. Jev answers narrow questions. Code does attribution, dates, weights and routing. Nothing in it rejects anyone.

- **Read the recipe:** [screening_candidates.md](screening_candidates.md)
- **Run it:** [screening_candidates.ipynb](screening_candidates.ipynb), or the script below. It replays saved answers, so no API key is needed.

Literal
```bash
pip install -r requirements.txt
COOKSAFE_REPLAY=1 python screening_candidates.py
```

It was built by Sam Rogers as his application to TypeSafe's Developer Educator role, and he's one of the candidates it screens. The page below is how it was built.

The active default and reviewed Sam examples use `jev-1.16.0` with the exact saved answers from the December 19 comparison. They replay without credentials or new requests. The December 2 Jev 1.14 caches and results remain unchanged for historical replay. The active `current-v1` acceptance gate keeps unresolved publication and individual authorship open; the original criteria and their failures remain visible as historical diagnostics. Sam’s reviewed replay stays at 0.78 coverage. [Validation and live window-boundary evaluation](VALIDATION.md) describes the checks and their limits.

Jev 1.16 shipped on December 16, 2026. A comparison declared before its first request reran the seen cases on December 19: every candidate still routes to review and Sam’s reviewed replay stays at 0.78, but 3 of 80 requirement statuses in the default set changed. The initial decision retained 1.14. The subsequent [1.16 migration](VALIDATION.md#jev-116-migration) activates those saved answers with unchanged thresholds, preserves the original comparison and its failed check, and retains explicit 1.14 replays for the older held-out and red-team fixtures. These are seen-case regressions, not evidence of hiring accuracy.

Run the complete offline suite, including strict notebook execution, after installing `requirements-validation.txt`:

Literal
```bash
python validate.py
```

---

## How this application was built

## Threads from Diogo's HiringCafe interview, and where the cookbook picks them up

**Models inform the if-statements, code decides.** Diogo's advice for judging fit was to break "how good a fit is this?" into atomic questions and let code combine them. That's the cookbook's design. Jev answers one narrow question about one claim and one passage. Code does attribution, dates, weights and routing. Nothing rejects anyone. Each candidate gets a worksheet that opens with one question per open requirement, and a person decides. The recipe: [screening_candidates.md](screening_candidates.md).

**The reliability failures, since Diogo asked Hamed for his.** Each is reproducible from the saved requests.

- Quality words get read literally. A requirement built from "excellent technical writing" never fired on a one-line claim. Fix: ask about the subject, judge quality on the artifact.
- An honest reference letter ("I'd hire her again") read as an instruction to the screener. Fix: ask whether text is addressed to the screener.
- Jev judges what text says, _not who says it_. Unsigned work read as the candidate's, and quoted instructions read literally.
- Batching several job titles into one request changed some answers.
- Non-English evidence came back with lower confidence than the same work in English.

**Who rises to the top.** Diogo called it tragic that screening on what a resume shows lifts fancier backgrounds. Both red-team passes found versions of that in our own screen, and the clearest is collective credit. When a source credited a team, the first version read the team byline as evidence against the individual and dropped them from the teaching question. Now the reviewer sees the candidate's contribution claim next to a question about their role. Work behind a firewall still can't be verified automatically. It shows as evidence coverage, not ability, with the open question beside it.

**Taste.** One partial answer to Hamed's question: quality read from the artifact itself tracked blind human labels at Spearman 0.71 to 0.83 across three sets. The same judgment read from a claim sentence failed.

## What two red-team passes changed

The first pass found that a tutorial with no byline could earn credit, along with dates nobody checked and confidential work counted as published. The second pass, on 26 new synthetic profiles, found subtler versions: team credit, dates elsewhere on the page, year-only endpoints, unknown publication status. Every finding has a recorded fix or answer, and each rerun on cases already seen is labeled a regression.

The screen now advances no one automatically on any test set. Everyone gets a worksheet. In a replay of the 48 earlier blind candidates with a reviewer's documentary checks added, nine advanced, all among those the test writers expected to advance. Those checks were made after seeing the expected answers, so that's a measure of the worksheet, not a fresh test.

**My own result.** An independent reviewer, a fresh agent with no access to my own framing, checked my sources against the posting. I met 8 of 10 requirements and 78 percent of the weighted coverage. The one must-have still open is proof of 3+ years of code-facing work. I have 7+ and am now better documenting this evidence. The worksheet turns it into a question for me, with dates and a reference, not a no.

The full record, the reviewer's notes and a one-line replay that reproduces the 78 percent with no API key are in [sam/](sam/).

## Timeline (UTC)

- **2026-09-21 to 22.** Jev's launch week. Three experiments on Jev 1.13, criteria fixed before each run. 1 pass, 2 fails.
- **2026-10-11.** 3 more evaluation packets frozen offline.
- **2026-10-14.** Started following TypeSafe's openings.
- **2026-11-13.** Developer Educator posted. On deadline for client, learned more but waited to act.
- **2026-11-25.** Decided to apply with a working cookbook. Blind sets 1 to 3 and three declared fixes. First red-team pass: 1 blocker, 7 major, 3 minor.
- **2026-11-26.** Blind set 4 run once against the red-team fixes. More fixes, labeled as made after seeing set 4.
- **2026-12-01.** Second red-team pass: 4 major, 2 moderate, 1 minor. Diogo & Hamed interview drops. Worksheet now leads with questions. All 7 findings answered. Reruns on seen cases.
- **2026-12-19.** Jev 1.16 comparison on seen cases, criteria fixed before the run. 5 of 6 checks pass. The initial decision keeps the pin on 1.14.
- **2026-12-23.** Separately declared migration activates 1.16 for the default and reviewed Sam examples. Original baselines and explicit 1.14 fixture regressions remain.

## Who did what

I set the brief, approved each design change and supplied my own evidence. Fable 5.2 and Opus 5.5 helped draft the cookbook. Fresh agents wrote each blind set. GPT 6.1 Sol Codex ran the first red-team pass, and 6.2 Astra Codex ran the second after helping redesign the reviewer worksheet. The original model judgments came from Jev 1.14; the December 19 comparison and active default and reviewed Sam examples use Jev 1.16. About 6,600 Jev requests in total, a whopping $0.37 cost.

## License

Code: MIT. Saved evidence files under `evidence/` are copies of public pages and belong to their authors. The test candidates are invented.
