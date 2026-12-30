# Screening candidates against a job posting

[![Project Status: Concept – Minimal or no implementation has been done yet, or the repository is only intended to be a limited example, demo, or proof-of-concept.](https://repostatus.org/badges/latest/concept.svg)](https://repostatus.org/#concept)

A Jev cookbook. It checks each claim a candidate makes against evidence, maps it to a posting's requirements, and hands a reviewer a worksheet. Jev answers narrow questions. Code does attribution, dates, weights and routing. Nothing in it rejects anyone.

- **Read the recipe:** [screening_candidates.md](screening_candidates.md)
- **Run it:** [screening_candidates.ipynb](screening_candidates.ipynb), or the script below. It replays saved answers, so no API key is needed.

Literal
```bash
pip install -r requirements.txt
COOKSAFE_REPLAY=1 python screening_candidates.py
```

It was built by Sam Rogers as his application to TypeSafe's Developer Educator role, and he's one of the candidates it screens. The page below is how it was built.

The default and reviewed Sam examples replay saved `jev-1.16.0` answers. The four held-out sets and red-team fixtures still replay on `jev-1.14.0`. The original caches, baselines and failed checks remain available. The active `current-v1` gate keeps unresolved publication and individual authorship open.

The [December 19 comparison](VALIDATION.md#jev-116-comparison) passed five of six checks on previously seen cases. **M5 failed.** Three of 80 requirement statuses changed across eight default profiles. A croissant tutorial gained curriculum credit when its score rose from 0.54 to 0.77. All eight profiles still went to review. The [December 23 migration](VALIDATION.md#jev-116-migration) adopted those saved answers without changing thresholds or weights. Sam's reviewed result stayed at 78% evidence coverage. These checks measure changes in the screen. They can't tell us who would succeed in the job.

Run the complete offline suite, including strict notebook execution, after installing `requirements-validation.txt`:

Literal
```bash
python validate.py
```

---

## How this application was built

## Threads from Diogo's HiringCafe interview, and where the cookbook picks them up

**Models inform the if-statements, code decides.** Diogo's advice for judging fit was to break "how good a fit is this?" into atomic questions and let code combine them. That's the cookbook's design. Jev answers one narrow question about one claim and one passage. Code does attribution, dates, weights and routing. Nothing rejects anyone. Each candidate gets a worksheet that opens with one question per open requirement, and a person decides. The recipe: [screening_candidates.md](screening_candidates.md).

**The reliability failures, since Diogo asked Hamed for his.** These examples come from the original Jev 1.14 runs. Some early runs lack the matching code or inputs for an exact replay.

- Quality words get read literally. A requirement built from "excellent technical writing" never fired on a one-line claim. Fix: ask about the subject, judge quality on the artifact.
- An honest reference letter ("I'd hire her again") read as an instruction to the screener. Fix: ask whether text is addressed to the screener.
- Jev judges what text says, _not who says it_. Unsigned work read as the candidate's, and quoted instructions read literally.
- Batching several job titles into one request changed some answers.
- One Spanish passage fell below the threshold. A Portuguese sample in the next set cleared it. We didn't run a matched language comparison in those two cases.

**Who rises to the top.** Diogo called it tragic that screening on what a resume shows lifts fancier backgrounds. Both red-team passes found versions of that in our own screen, and the clearest is collective credit. When a source credited a team, the first version read the team byline as evidence against the individual and dropped them from the teaching question. Now the reviewer sees the candidate's contribution claim next to a question about their role. Work behind a firewall still can't be verified automatically. It shows as evidence coverage, not ability, with the open question beside it.

**Taste.** A one-line claim couldn't show excellent writing. When Jev scored the work itself, how closely did it agree with the writers of our test cases? Fresh Claude agents wrote the fictional cases and their expected answers without seeing the screen. On the round-five Jev 1.14 replay, Spearman correlations with those agents' writing-quality labels ranged from 0.71 to 0.83 across sets 2 to 4. That's a [descriptive comparison](VALIDATION.md#writing-quality-labels). We didn't collect human ratings.

## What two red-team passes changed

The first pass found that a tutorial with no byline could earn credit, along with dates nobody checked and confidential work counted as published. The second pass, on 26 new synthetic profiles, found subtler versions: team credit, dates elsewhere on the page, year-only endpoints, unknown publication status. Every finding has a recorded fix or answer, and each rerun on cases already seen is labeled a regression.

On the [Jev 1.14 replay of 48 fictional candidates](source-reviewed-results.md), the machine alone advanced no one. After Codex checked the sources, nine advanced. All nine were among the 23 the writers expected to advance. Everyone else stayed in review. Codex had already seen the answer keys, so this shows how the worksheet works on familiar cases.

**My own result.** A fresh Claude agent checked my sources without seeing my framing. It had access to the existing review. With those checks, I met 8 of 10 requirements for **78% weighted evidence coverage** on both versions. My result is still `review`. The posting requires more than three years of code-facing work. The saved review supports 9 of the 37 months needed. The other open question is how I measured the effect of my work.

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

I set the brief, approved each design change and supplied my own evidence. Fable 5.2 and Opus 5.5 helped draft the cookbook. Fresh Claude agents wrote each blind set and its labels. GPT 6.1 Sol Codex ran the first red-team pass, and 6.2 Astra Codex ran the second after helping redesign the reviewer worksheet. The original screening runs used Jev 1.14. The [December 19 comparison](VALIDATION.md#first-run-december-19-2026) used 349 Jev 1.16 requests at an estimated $0.018437. The migration reused those answers.

## License

The [MIT license](LICENSE) covers the cookbook software and its associated documentation. This repository also contains saved source material, including third-party writing. We don't grant permission to reuse someone else's work by including it here. See [evidence sources and reuse](sam/README.md#evidence-sources-and-reuse) before reusing the fixtures or their excerpts.
