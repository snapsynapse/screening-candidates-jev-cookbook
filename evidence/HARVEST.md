# Evidence harvest, 2026-11-24

How the evidence for `sam_rogers` added on 2026-11-24 was collected. Everything was fetched without authentication, from public URLs, and saved the same day. Nothing in this folder was edited after it was saved.

## 1. Repository provenance (GitHub REST API, no auth)

For each of the 15 repositories under `snapsynapse`, three requests (45 in all, inside the 60 per hour unauthenticated limit):

- `https://api.github.com/repos/snapsynapse/<repo>/contributors?per_page=100` gives `commit_authors` (login and commit count on the default branch).
- `https://api.github.com/repos/snapsynapse/<repo>/commits?per_page=1` gives the newest commit, whose committer date is `last_commit`.
- The `rel="last"` page from that response's `Link` header gives the oldest commit, whose author date is `first_commit`.

Limits of this record:

- The contributors endpoint counts commits on the default branch only, and leaves out commits whose email isn't linked to a GitHub account. Bot accounts (`github-actions[bot]`, `dependabot[bot]`) are counted as listed, because the attribution rule uses the share of listed commits.
- Dates are the commit dates Git recorded, which an author can set. They bound when the repository shows activity, not when the work began.

| Repository | Evidence record | Listed commits | snapsynapse share | First commit | Last commit |
| - | - | - | - | - | - |
| ai-incident-law | ai_incident_law_readme | snapsynapse 168, codex 3 | 98.2% | 2026-04-24 | 2026-11-22 |
| ai-posture | ai_posture_readme | snapsynapse 53 | 100.0% | 2026-04-20 | 2026-10-27 |
| ai-tool-watch | ai_tool_watch_readme | github-actions[bot] 248, snapsynapse 234, claude 29, actions-user 1 | 45.7% | 2026-01-20 | 2026-11-20 |
| aidr | aidr_readme | snapsynapse 40 | 100.0% | 2026-07-02 | 2026-11-09 |
| delegated-watch | delegated_watch_readme | snapsynapse 99 | 100.0% | 2026-09-22 | 2026-11-23 |
| graceful-boundaries | graceful_boundaries_readme (existing record) | snapsynapse 93 | 100.0% | 2026-03-21 | 2026-11-09 |
| guidecheck | guidecheck_readme (existing record) | snapsynapse 123, dependabot[bot] 7 | 94.6% | 2026-05-22 | 2026-11-24 |
| hardguard25 | hardguard25_readme | snapsynapse 73, dependabot[bot] 7 | 91.2% | 2026-03-04 | 2026-11-23 |
| harnessie | harnessie_readme | snapsynapse 290, dependabot[bot] 12 | 96.0% | 2026-07-06 | 2026-11-19 |
| knowledge-as-code-template | knowledge_as_code_template_readme | snapsynapse 61 | 100.0% | 2026-03-25 | 2026-10-10 |
| obligation-first | obligation_first_readme | snapsynapse 152 | 100.0% | 2026-05-04 | 2026-11-23 |
| publedge | publedge_readme | snapsynapse 204, codex 3 | 98.6% | 2026-04-19 | 2026-11-22 |
| skill-a11y-audit | skill_a11y_audit_readme | snapsynapse 148, dependabot[bot] 13 | 91.9% | 2026-03-03 | 2026-11-19 |
| skill-provenance | skill_provenance_readme | snapsynapse 98, dependabot[bot] 1 | 99.0% | 2026-02-11 | 2026-11-23 |
| turnfile | turnfile_readme | snapsynapse 189 | 100.0% | 2026-02-08 | 2026-11-09 |

`ai-tool-watch` is the one repository below 50 percent: 234 of 512 listed commits are from `snapsynapse`, and 248 are from `github-actions[bot]`, a scheduled data job. Under the rule as written it is `shared`, not attributed. We recorded it as returned and did not change the rule for it.

Requests made:

- https://api.github.com/repos/snapsynapse/ai-incident-law/contributors?per_page=100
- https://api.github.com/repos/snapsynapse/ai-incident-law/commits?per_page=1
- https://api.github.com/repositories/1219610993/commits?per_page=1&page=171
- https://api.github.com/repos/snapsynapse/ai-posture/contributors?per_page=100
- https://api.github.com/repos/snapsynapse/ai-posture/commits?per_page=1
- https://api.github.com/repositories/1215617357/commits?per_page=1&page=53
- https://api.github.com/repos/snapsynapse/ai-tool-watch/contributors?per_page=100
- https://api.github.com/repos/snapsynapse/ai-tool-watch/commits?per_page=1
- https://api.github.com/repositories/1138645470/commits?per_page=1&page=512
- https://api.github.com/repos/snapsynapse/aidr/contributors?per_page=100
- https://api.github.com/repos/snapsynapse/aidr/commits?per_page=1
- https://api.github.com/repositories/1286825201/commits?per_page=1&page=40
- https://api.github.com/repos/snapsynapse/delegated-watch/contributors?per_page=100
- https://api.github.com/repos/snapsynapse/delegated-watch/commits?per_page=1
- https://api.github.com/repositories/1382143482/commits?per_page=1&page=99
- https://api.github.com/repos/snapsynapse/graceful-boundaries/contributors?per_page=100
- https://api.github.com/repos/snapsynapse/graceful-boundaries/commits?per_page=1
- https://api.github.com/repositories/1188313567/commits?per_page=1&page=93
- https://api.github.com/repos/snapsynapse/guidecheck/contributors?per_page=100
- https://api.github.com/repos/snapsynapse/guidecheck/commits?per_page=1
- https://api.github.com/repositories/1246202867/commits?per_page=1&page=130
- https://api.github.com/repos/snapsynapse/hardguard25/contributors?per_page=100
- https://api.github.com/repos/snapsynapse/hardguard25/commits?per_page=1
- https://api.github.com/repositories/1172198355/commits?per_page=1&page=80
- https://api.github.com/repos/snapsynapse/harnessie/contributors?per_page=100
- https://api.github.com/repos/snapsynapse/harnessie/commits?per_page=1
- https://api.github.com/repositories/1291242546/commits?per_page=1&page=302
- https://api.github.com/repos/snapsynapse/knowledge-as-code-template/contributors?per_page=100
- https://api.github.com/repos/snapsynapse/knowledge-as-code-template/commits?per_page=1
- https://api.github.com/repositories/1192047558/commits?per_page=1&page=61
- https://api.github.com/repos/snapsynapse/obligation-first/contributors?per_page=100
- https://api.github.com/repos/snapsynapse/obligation-first/commits?per_page=1
- https://api.github.com/repositories/1229267975/commits?per_page=1&page=152
- https://api.github.com/repos/snapsynapse/publedge/contributors?per_page=100
- https://api.github.com/repos/snapsynapse/publedge/commits?per_page=1
- https://api.github.com/repositories/1214782662/commits?per_page=1&page=207
- https://api.github.com/repos/snapsynapse/skill-a11y-audit/contributors?per_page=100
- https://api.github.com/repos/snapsynapse/skill-a11y-audit/commits?per_page=1
- https://api.github.com/repositories/1171346211/commits?per_page=1&page=161
- https://api.github.com/repos/snapsynapse/skill-provenance/contributors?per_page=100
- https://api.github.com/repos/snapsynapse/skill-provenance/commits?per_page=1
- https://api.github.com/repositories/1155078604/commits?per_page=1&page=99
- https://api.github.com/repos/snapsynapse/turnfile/contributors?per_page=100
- https://api.github.com/repos/snapsynapse/turnfile/commits?per_page=1
- https://api.github.com/repositories/1152577998/commits?per_page=1&page=189

## 2. README text

Each README was fetched from `https://raw.githubusercontent.com/snapsynapse/<repo>/HEAD/README.md` (not rate limited) and saved byte for byte as `evidence/<repo with underscores>_readme.md`. The two that already existed, `graceful_boundaries_readme.md` and `guidecheck_readme.md`, were compared with the fresh copies and were identical, so the existing files and records were kept and given `repo` provenance instead of new records.

## 3. Site provenance

Each home page was fetched with `curl -L` and every `https://github.com/<account>` link was listed:

| Host | URL fetched | GitHub accounts linked | Used on |
| - | - | - | - |
| siteline.to | https://siteline.to/ | none (no GitHub link on the home page or in https://siteline.to/llms.txt) | `siteline_llms` |
| guidecheck.org | https://guidecheck.org/ | snapsynapse (22 links to snapsynapse/guidecheck, 1 to the account) | new record `guidecheck_site` |
| gracefulboundaries.dev | https://gracefulboundaries.dev/ | snapsynapse (18 links to snapsynapse/graceful-boundaries, 2 to the account, 1 sponsors link) | new record `graceful_boundaries_site` |
| sam-rogers.com | https://sam-rogers.com/ | snapsynapse (2 links) | `counting_post`, `kac_post`, `facilitator_post` |

Because siteline.to links no GitHub account, `siteline_llms` stays `unknown` for attribution, and its claim takes the unattributed path.

The guidecheck.org and gracefulboundaries.dev home pages were saved as plain text (`evidence/guidecheck_site.txt`, `evidence/graceful_boundaries_site.txt`): scripts, styles and tags removed, paragraphs kept. No claim points at them yet.

## 4. Candidate changes

- `sam_rogers` gained `"accounts": {"github": ["snapsynapse"]}`.
- Nine claims were added, one per README that states something specific about documentation, teaching, or agent-facing docs: `ai_incident_law_assistant_guide`, `hardguard25_agent_docs`, `harnessie_docs_set`, `aidr_worked_record`, `delegated_watch_worked_receipt`, `kac_template_agent_files`, `ai_tool_watch_reference`, `skill_provenance_walkthrough`, `turnfile_agent_skills`. Each is a plain sentence of what the README says, carries a quote copied from it as an optional check, and uses the repository's first and last commit months as `start` and `end`.
- No claim was added for `ai-posture`, `obligation-first`, `publedge` or `skill-a11y-audit`. Their agent-facing material repeats the assistant-guide pattern already claimed once, and repeating it would add claims, not evidence.
- The existing claims were left as they were, with one exception made at Sam's request (next section).

## 5. `claimed_months` on `client_technical_docs`

On 2026-11-24 Sam stated, through the coordinating agent, that his client technical documentation totals "3+ years" across Snap Synapse engagements. It is self-reported, has no public artifact, and has no per-engagement months. To record that without inventing dates:

- The claim sentence now ends "totaling more than three years."
- A new optional claim field, `claimed_months`, holds an undated, self-reported duration: 37, meaning more than three years.
- `start` and `end` stay null. The years tally adds `claimed_months` to claimed months only, never to evidenced months, and the claim still counts as undated. An undated duration can't be de-duplicated against other claims' months, so it can overstate claimed time; it can only move a requirement to `ask`, never to `met`.

This is a data change made at Sam's request, not a change to any threshold or rule.

## 6. Resume image for `--box`

- `<Chrome binary> --headless --disable-gpu --hide-scrollbars --user-data-dir=<scratch profile> --virtual-time-budget=15000 --screenshot=resume_full.png --window-size=1200,3000 https://resume.sam-rogers.com/`. A first try without `--virtual-time-budget` caught the page mid fade-in, with the hero text washed out, so it wasn't used.
- The clean capture is `dev/resume_full.png` (1200 x 3000). It shows the page's landing view: the sidebar brief and the hero. The experience section sits below the 3000-pixel window and isn't in the image.
- The Images page allows at most 1568 pixels a side, so `sips` cut two 1200 x 1500 tiles: `dev/resume_tile1.png` (rows 0 to 1500) and `dev/resume_tile2.png` (rows 1250 to 2750). Rows 2750 to 3000 are blank page.

## 7. Developer Advocate posting

`posting_developer_advocate.json` came from `POST https://jobs.ashbyhq.com/api/non-user-graphql?op=ApiJobPosting` with `organizationHostedJobsPageName: "typesafe-ai"`, `jobPostingId: "4537eb37-94a3-43d6-9760-6f41c125aba4"`, fields `title` and `descriptionHtml`. Each requirement's text was checked by code to appear word for word in the returned description.

## 8. Per-file commit authors for README evidence (declared change 4, C1b), 2026-11-25

Declared change 4 counts code-side contribution only from the commits to the file the evidence came from, not the whole repository. For each of the 15 evidence records with `repo` provenance, the evidence file is the repository's `README.md` (section 2), so one request per repository, without authentication:

- `https://api.github.com/repos/snapsynapse/<repo>/commits?path=README.md&per_page=100`

Every response fit on one page (no `rel="next"` link), so 15 requests were made in all, inside the 60 per hour unauthenticated limit (45 remaining afterward). Raw responses were kept in the session scratchpad and not saved here. No local clone was read and no repository was changed.

How names map to logins: each commit's `author.login` is GitHub's own resolution of the commit email to an account. Every commit returned had one, so no name was mapped by hand. The git author name is `snapsynapse` on most commits and `Sam Rogers` on some (graceful-boundaries 4, guidecheck 1, hardguard25 5, obligation-first 2, skill-a11y-audit 4, skill-provenance 1). All of these share the email `57973674+snapsynapse@users.noreply.github.com`, which GitHub resolves to `snapsynapse`, so the mapping is unambiguous. The `claude` login (ai-tool-watch, 4 commits, email `noreply@anthropic.com`) was kept as its own author and not merged into anyone.

What was recorded on each record's `provenance`: `file_path` (`README.md`), `file_commit_authors` (login and commit count for that file), `file_commit_windows` (each login's first and last author date on that file), `file_commits_source` (the URL above) and `file_commits_retrieved`. The repository-wide fields from section 1 were left as they were; under change 4 they're reviewer hints only.

| Evidence record | README commits | snapsynapse share | snapsynapse first to last |
| - | - | - | - |
| ai_incident_law_readme | snapsynapse 33 | 100% | 2026-04-24 to 2026-11-25 |
| ai_posture_readme | snapsynapse 16 | 100% | 2026-04-20 to 2026-10-27 |
| ai_tool_watch_readme | snapsynapse 35, claude 4 | 89.7% | 2026-01-20 to 2026-10-12 |
| aidr_readme | snapsynapse 13 | 100% | 2026-07-02 to 2026-11-09 |
| delegated_watch_readme | snapsynapse 38 | 100% | 2026-09-22 to 2026-11-25 |
| graceful_boundaries_readme | snapsynapse 39 | 100% | 2026-03-21 to 2026-11-25 |
| guidecheck_readme | snapsynapse 47 | 100% | 2026-05-22 to 2026-11-25 |
| hardguard25_readme | snapsynapse 33 | 100% | 2026-03-04 to 2026-11-23 |
| harnessie_readme | snapsynapse 52 | 100% | 2026-07-06 to 2026-11-19 |
| knowledge_as_code_template_readme | snapsynapse 21 | 100% | 2026-03-25 to 2026-09-05 |
| obligation_first_readme | snapsynapse 40 | 100% | 2026-05-04 to 2026-11-23 |
| publedge_readme | snapsynapse 35 | 100% | 2026-04-19 to 2026-11-19 |
| skill_a11y_audit_readme | snapsynapse 36 | 100% | 2026-03-03 to 2026-11-19 |
| skill_provenance_readme | snapsynapse 49 | 100% | 2026-02-11 to 2026-11-23 |
| turnfile_readme | snapsynapse 31 | 100% | 2026-02-08 to 2026-10-11 |

Limits of this record:

- The commits endpoint follows the default branch and, with `path`, doesn't follow renames, so a README that was moved or rewritten under another name would show fewer commits.
- A few commits are dated 2026-11-25, after the README copies in this folder were saved on 2026-11-24. They were counted as returned. They don't change any share, and they fall in the same month as earlier commits, so no window month moves.
- Commit counts say who changed the file, not who wrote each sentence of it. Dates are what Git recorded and an author can set them.
- `ai-tool-watch` was `shared` (45.7%) on the repository-wide count because of a scheduled bot. On its README it's 89.7% `snapsynapse`.
- Blog posts (`counting_post`, `kac_post`, `facilitator_post`), site captures and `siteline_llms` have no file commit history. Under change 4 their site links are hints only, so contribution has to come from the passage naming the candidate.

## 9. sam-rogers.com posts re-captured as rendered (declared change 4, amendment A), 2026-11-26

The three post files saved on 2026-11-24 held the Markdown source with the front matter stripped, so they lacked the title, date and site name a reader sees. Amendment A re-captures them from the live pages.

- Fetched with `curl -sSL` (no auth, no cookies), one request each: `https://sam-rogers.com/counting-what-i-delegated-to-ai`, `https://sam-rogers.com/knowledge-as-code`, `https://sam-rogers.com/facilitator-in-the-machine`. All returned 200. The raw HTML stayed in the session scratchpad.
- Visible text was extracted with Python's standard `html.parser`, skipping script, style, svg, template and noscript. Kept: the site title in the top bar (`Sam Rogers`), everything in `<main>` from the article `<h1>` on (the page header with title, date, read time and the `AI-assisted` label, then the article body, with image alt text as `[image: ...]`), and the footer line `© 2026 Sam Rogers`. Left out: navigation, search, the table of contents, the graph and the backlinks. The header's spans were joined as `10 min read, AI-assisted`.
- There's no per-post byline on these pages. The visible author attribution is the site title and the footer. The author's name also appears in page metadata (`og:site_name`, JSON-LD), which a reader doesn't see, so it was not captured.
- Dates shown: Jul 31, 2026 (counting), Mar 22, 2026 (knowledge as code), Aug 27, 2026 (facilitator). `date_in_text()` doesn't match a day between month and year, so these dates don't support claim months.
- The superseded files are kept in `dev/superseded_evidence/` with their original SHA-256: counting bd988aa3..., knowledge as code dd39f674..., facilitator 7cfbc219.... New SHA-256: counting 14728e7b..., knowledge as code dacbeef0..., facilitator 6fde716e.... The three evidence records' `retrieved` field is now 2026-11-26.
- One quote stopped matching: `acceptance_before_work` quoted the Markdown `The acceptance check gets stated **before** the work starts.` The rendered page shows no asterisks, so the quote is now `The acceptance check gets stated before the work starts.` No claim sentence changed.

## 10. Year-precision dates

Claim dates are stored as exact YYYY-MM. A claim known only to the year carries `date_precision: "year"`; then only the start and end years must appear in the passage for its months to count as evidenced. No claim in `candidates.json` uses it yet.
