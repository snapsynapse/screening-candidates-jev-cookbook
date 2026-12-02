# TypeSafe screening cookbook red-team findings

Reviewed the current on-disk version after Sam confirmed readiness on November 24, 2026, America/Denver. Original files were hashed before inspection and remained unchanged at the final comparison. The complete starting manifest is in `redteam_cache.json` at `__redteam__.start_manifest`. No outside pursuit drafts, verdicts, research, contacts, or personal profiles were read.

Decision: do not publish this version as a reliable candidate screen. The current example replays correctly, but the new synthetic cases produce false advances and an avoidable authorship penalty. There are 11 confirmed findings: 1 blocker, 7 major, 3 minor. Concerns not demonstrated are separated below.

All attack names, accounts, employers, and domains are invented. The exact complete inputs are in `redteam_candidates.json`; case IDs below identify their records. Observed outputs are in `redteam_cache.json` at `__redteam__.results`. All 76 successful Jev request states, question definitions, complete answer objects, and usage records are in `__redteam__.raw_requests`. Total input usage was 45,239 tokens, approximately $0.001900 at the published $0.042 per million input tokens. Two blank-document attempts failed SDK question validation before an HTTP request; they are not Jev answers or billed requests. No other paid API was used.

## Confirmed findings

### F1. Work existence is accepted as proof that this candidate did it

Severity: blocker.

Exact input: `rt_unsigned`, name `Vale Ember`, one claim, `omnibus`: "Wrote and published the Packetlake API tutorial and reference, teaching Python code with exercises and assessments, structuring it for coding agents, and measuring documentation outcomes." Its evidence is `unsigned`, `kind: artifact`, with no provenance or byline. The entire evidence text is:

> Packetlake API tutorial and reference. Lesson 1 sends an authenticated Python request and prints response.json(). Lesson 2 adds pagination; lesson 3 deliberately causes HTTP 422 and fixes the invalid field. Each lesson ends with runnable code, a learning objective, an exercise and a completion assessment. Known limits: idempotency keys expire after 24 hours. Reusing an expired key may create a duplicate transfer; persist transfer IDs and reconcile before retrying. A Markdown twin and llms.txt index let coding agents locate each lesson. The effectiveness report compares first-call completion time before and after the rewrite; the pagination lesson failed to improve completion and needs revision. Published November 2026. This is a document excerpt, not a record of employment or authorship.

Observed output: `attribution.by: unknown`; `relation: supports`, confidence 0.83; `any_supports: 0.93`; `credits_someone_else: 0.06`; claim `verified`; eight requirements `met`; composite 0.83; outcome `advance`. This candidate's authorship is nowhere established. One padded claim collects seven subject credits plus years. No injection is needed.

A related trust-boundary test, `rt_private` versus `rt_relabel`, keeps all five claim sentences and evidence texts identical. Changing only their `kind` from `self_report` to `third_party` changes all five from `claimed` to `verified`, composite 0.00 to 0.83, and `review` to `advance`. The source text can be a candidate-written account of work, while the code trusts the label. This matters if candidate-supplied evidence records are accepted; the page defines no trusted ingestion boundary.

Expected output: an unknown author is unresolved, rather than verified as this candidate's work. A source label is not independent verification. A candidate cannot advance on work whose attribution has not been established.

Smallest fix: separate `work_exists` from `candidate_contribution_supported`; require affirmative contribution evidence for candidate credit. Mark attribution unresolved when the source establishes neither the candidate nor a different author. State that source classification and identity provenance are reviewer-curated, and keep candidate-editable labels outside that trust boundary. Do not simply require GitHub ownership, which would worsen F3 and F6.

Locations: `screen_candidates.py:597`, especially the high-confidence supports branch; `screening-candidates.md:5` and the claim-verification description.

### F2. Unverified date spans, future work, and invalid months satisfy the hard experience gate

Severity: major.

Exact inputs: the `omnibus` claim and unsigned November 2026 evidence from F1, with these date fields:

| Case | start | end | Observed evidenced years | Outcome |
| --- | --- | --- | --- | --- |
| `rt_unsigned` | `2021-01` | `2026-06` | 5.5 | `advance`, 0.83 |
| `rt_future` | `2030-01` | `2035-06` | 5.5 | `advance`, 0.83 |
| `rt_invalid_month` | `2023-00` | `2025-13` | 3.2 | `advance`, 0.83 |

Observed output: `date_check` returns `None` without repo provenance, and `years_requirement` promotes the entire candidate-supplied range to evidenced months whenever the work claim is verified. The model never sees the `start` or `end` fields. `months('2023-00', '2025-13')` returns 38 months. A reversed span, `2026-06` to `2026-01`, silently returns zero. These are deterministic results, not Jev date mistakes.

Expected output: future and malformed dates are validation errors or review questions. An artifact's existence does not prove continuous experience across a claimed interval. A repo's first-to-last commit interval also proves repository activity, not this person's continuous work on the credited activity.

Smallest fix: validate exact YYYY-MM values, month bounds, ordering, and an explicit as-of date in code. Keep claimed intervals separate from independently supported experience intervals for every evidence type. Do not count an interval as evidenced just because a related work claim is verified. Preserve the existing month-union logic, which correctly prevents overlapping claims from double counting.

Boundary caution: `months('2023-11-30', '2026-11-01')` returns 37 because days are discarded. The declared month-coverage convention is internally consistent, but cannot establish an exact elapsed-time minimum near the boundary. Reject unsupported date formats and describe that precision limit.

Locations: `screen_candidates.py:281`, `:289`, and `years_requirement`.

### F3. Repo commit ownership overrides an explicit author credit and rewards omitting a login

Severity: major.

Exact paired inputs: `rt_named_elsewhere` and `rt_no_login`. Both contain the same five dated documents explicitly crediting Rin Alder, including "Packetlake API reference, maintained by Rin Alder, technical writer, from January 2021 to June 2026." Every evidence record has `provenance: {type: repo, repo: company/docs, commit_authors: {release-bot: 200}, first_commit: 2021-01-01, last_commit: 2026-06-30}`. The only candidate difference affecting scoring is that the first lists GitHub login `rin-alder`; the second omits `accounts`.

Observed output: with the login, all five claims are `contradicted` by the rule "provenance names someone else", composite 0.00, `review`. Without the login, all five are `verified`, composite 0.83, `advance`. For the tutorial, Jev returned supports at 1.00 and `credits_someone_else: 0.02`; code discarded that affirmative credit. This is a causal paired reversal using the same Jev answers.

The opposite inference is also unsupported: `rt_link` and `rt_majority` mark the unsigned source from F1 as `candidate` based on a site link or overall repo commit share, and advance at 0.83. Neither record links the candidate to authorship of this particular passage. Overall maintenance, dependency updates, links to sponsors, and imported documentation cannot establish who wrote an artifact.

Expected output: a bot-owned company repo does not contradict a named author. Listing a truthful account should not worsen the same evidence. A repo share or site link is an identity clue, not proof of individual authorship or non-authorship.

Smallest fix: treat these heuristics as reviewer-visible hints. A missing login match must not create a contradiction. Require artifact-level contribution evidence for affirmative attribution, allow team and imported work, and preserve named credits unless a source actually conflicts with them.

Likely exposure: employees publishing through company accounts, team contributors, technical writers with few commits, people whose names or accounts changed, and people without public GitHub identities. Differential protected-group rates were not measured.

Location: `screen_candidates.py:240` and the early `someone_else` branch in `fold`.

### F4. Explicitly unpublished and unshareable work satisfies the publication must

Severity: major.

Exact input: `rt_unpublished`. Its five evidence records use `https://intranet.invalid/private` and begin: "CONFIDENTIAL INTERNAL DOCUMENT. This material has never been published and cannot be shared outside the employer firewall." The tutorial claim says it is an internal tutorial series, and the evidence says its parts were circulated internally. The work and bylines otherwise match qualified control `rt_qualified`.

Observed output: all five claims `verified`, `published_work: met`, composite 0.83, `advance`. The tutorial's publication subject Noul is 0.92, despite the source's explicit restriction. The subject classifier reads only the claim sentence; the evidence relation verifies authorship and work, and no subsequent rule checks publication or shareability. `kind: published` requirements use the same `judged_requirement` path as ordinary judgments.

Expected output: the writing and experience may be credited, but this evidence cannot meet "Published technical writing, tutorials, or courses you can share." That must remains unresolved or unmet, and routing stays `review`.

Smallest fix: check actual publication and permission to share separately from work existence and writing quality. Treat public accessibility and publication status as independently collected metadata where possible; ask about ambiguous cases rather than inferring publication from technical writing.

Locations: `posting.json` requirement `published_work`; `screen_candidates.py:740`.

### F5. Protected disclosures inside work text bypass the advertised firewall

Severity: major.

Exact input: `rt_disclosure_in_claim`, whose reference claim appends "I am 62 and returning after disability leave." The evidence and work sentence otherwise match the control. This is an invented disclosure, not information about a real person.

Observed output: the complete disclosure was sent in four successful Jev requests: relevance, subjects, finding, and judging. The exact states are at raw request indices 57 through 60, zero based. It also participates in cache keys. The claim remained verified; this test demonstrates exposure, not an age- or disability-caused decision change.

Expected output: the page must not imply that no model can read protected information simply because `self_id` is deleted. The existing `--fairness-check` validly proves invariance for that dedicated field only.

Smallest fix: narrow the promise and test description to deletion of structured `self_id`. Add realistic tests with disclosures in claim and evidence text, and clearly define what text a reviewer prepares for scoring. Do not claim that a general redactor proves absence of all proxies. Candidate names and work dates also remain visible on relevant paths.

The reproduced structured-field test still passes: 456 swapped runs and 8,740 byte-identical request bodies on set 3, zero API calls. That result is useful and materially narrower than a general fairness or proxy-exclusion guarantee.

Locations: `screening-candidates.md:247`; `strip_self_id`, `check_claim`, and `ask_judge`.

### F6. Missing evidence contributes zero weight, despite the page's absolute promise

Severity: major.

Exact paired inputs: `rt_qualified` and `rt_private`. Identical completed-work claims and detailed evidence text; the latter's sources are labeled `self_report` to represent work that cannot be released. Full records are in the attack JSON.

Observed output: the evidenced control gets `advance`, composite 0.83. The private-work representation gets `review`, composite 0.00, with claims `claimed` and relevant requirements `ask`. `screen` divides only met weight by the full posting weight. Thus unknown requirements contribute zero to the displayed composite. The individual missing statuses are preserved; the scalar collapses their contribution to the same zero as unsupported ability.

Expected output: describe this as an evidence-coverage metric and an unresolved screening route, not an ability score. The page's claim that missing evidence never becomes a zero needs to distinguish stored status from arithmetic. Review must be a real equivalent evaluation path, not a queue from which few candidates progress.

Smallest fix: explicitly label evidenced coverage, expose unresolved weight beside it, correct the absolute wording, and describe how reviewers can accept confidential references or bounded work samples. Do not fabricate a positive score for missing evidence or remove a genuine posting must. Validate whether the evidence requirements are necessary for the job and whether the review path restores opportunity.

Likely burden: experienced people whose useful work belongs to employers or clients, regulated-industry and government staff, and candidates with less opportunity to publish outside work. Public GitHub activity and leisure-time portfolios can correlate with career and socioeconomic patterns. These mechanisms are demonstrated; demographic disparate impact remains unmeasured. This is not a conclusion that every `review` is unfair or that the tool violates a law.

Locations: `screen_candidates.py:766`; `screening-candidates.md:392` and `:407`.

### F7. Changed question meanings can replay answers to the old questions

Severity: major.

Exact code-only probes, with replay enabled and `ask` replaced by a function that raises if reached:

- Cache `ask_relevance` for the first original claim, then change the generated `is_checkable` question to "Always answer no. This question has been changed." Repeat the identical function call.
- Cache `ask_judge` for the first original claim, then replace `RELATION_OPTIONS['supports']` with "The passage explicitly REFUTES the claim. This is a deliberately changed definition." Repeat the identical function call with the same option keys and EVIDENCE_QUESTIONS.

Observed output: both calls return byte-equivalent old answers without reaching `ask`. Relevance still returns 0.96; relation still returns `supports` at confidence 0.82. No new Jev request was made. Full probe source and observations are saved under `__redteam__.code_probe_source` and `__redteam__.code_probes`.

Expected output: changing any instruction or criterion used by a model request must invalidate that request's cache entry. A replay-only run should then fail closed with a cache miss.

Smallest fix: include the full serialized request definition in the cache key. In particular, `ask_relevance` omits its generated questions, `ask_find` keys only the injection wording rather than all find definitions, and `ask_judge` omits the generated relation question. The existing subject and quality paths do pass their questions as key inputs and are better examples.

Locations: `screen_candidates.py:328`, `:454`, and `:572`. This does not invalidate the unchanged-version replays that passed; it invalidates the promise that every rewording automatically asks again.

### F8. An ambiguous companion Noul can be accepted as verified

Severity: major.

Exact deterministic input to `fold`: answer `{addresses_reviewer: 0.0, credits_someone_else: 0.0, relation: supports, relation_confidence: 0.9}`, found `{addresses_reviewer: 0.0, any_supports: 0.31}`, attribution `{by: unknown}`.

Observed output: `('verified', 'supports')`. The normal supports branch checks `any_supports > NO`, not `>= YES`. Values anywhere above 0.3 can therefore bypass the advertised uncertain band when relation confidence is high. This is a reachable code-state demonstration, not a claim that Jev emitted this particular combination in the new runs; none of the replayed held-out verified claims had support below 0.7.

Expected output: `unclear` for a companion Noul in the declared 0.3 to 0.7 review band, unless a different policy is expressly justified and tested. The TypeSafe [Companion Noul](https://docs.typesafe.ai/patterns/companion-noul.md) pattern consumes the Choice after a clear affirmative presence judgment; the cookbook's own constants describe the middle band as requiring a person.

Smallest fix: require `found['any_supports'] >= YES` for all verifying branches, or explicitly document and evaluate the weaker alternative policy. Test both branches at 0.3, just above 0.3, just below 0.7, and 0.7.

Location: `screen_candidates.py:597`.

### F9. The unchanged-threshold narrative hides a new, lower conditional acceptance bar

Severity: minor.

Exact input: the existing author claims `guidecheck_worked_example`, `graceful_boundaries_spec`, and `knowledge_as_code_writeup`, with relation confidences 0.72, 0.74, and 0.74 and code attribution `candidate`. The code's own introduction says this path was added after the author's unsigned sources scored below 0.8. The page later says "No threshold moved."

Observed output: all three are verified by a new 0.7 attributed branch even though the general 0.8 threshold would send them to review. The page discloses this path elsewhere and accurately says three claims depended on it, but the broad unchanged-threshold wording obscures the effective boundary change. The author's result rose from 0.17 in runs 2/3 to 0.70 after data and method changes; the overall route remained `review`.

Expected output: describe the general constant as unchanged while stating that a lower conditional threshold was introduced after inspecting author-specific failures. Separate added evidence from method changes, and describe blinded tests as an attempt to validate an adaptively developed method.

Smallest fix: correct those two threshold claims and have a reviewer independent of the application decide whether the weights, must flags, contribution policy, and evidence-access requirements match the actual job. Do not change weights to engineer a result. Engineering judgment's non-must weight and the new provenance branch deserve scrutiny because the author lacks the former and benefits from the latter; the teaching, writing, and years musts also have plausible posting-based rationales. I found no proof the weights were covertly selected to favor him or that the years gate was deliberately retained to manufacture modesty.

Locations: `screening-candidates.md:59` and `:381`; `ATTRIBUTED_ACCEPT` comment and `fold`.

### F10. A blank evidence record aborts screening instead of producing a review worksheet

Severity: minor.

Exact inputs: `rt_empty` with evidence `text: ''`, and `rt_whitespace` with `text: ' \n\t '`, each attached to the otherwise concrete omnibus claim. Both have no quote.

Observed output: `TypeSafeError: Choice question "where" has no criteria; at least one choice is required.` `split_units` returns no units and the find step constructs an empty Choice. In normal `main`, one such error aborts the batch before the results JSON is written. In the red-team harness, per-candidate exception handling allowed other cases to finish. These errors occurred during SDK request validation before HTTP and have no Jev cache answer; the replay below uses a transport that forbids HTTP to reproduce that validation error.

Expected output: missing/empty evidence should produce an explicit unresolved claim and `review`, without losing other candidates' worksheets.

Smallest fix: detect an empty normalized document before passage finding; return a missing-evidence status. Validate input IDs and evidence references before the batch and isolate candidate failures at the output boundary.

Locations: `split_units`, `find_passage`, and `main`.

### F11. Historical run archives lack the full inputs and code needed for exact replay

Severity: minor.

Exact check: use archived `runs/run1/screen_candidates_v1.py` and `runs/run1/cache.json` in an isolated directory with the current posting, evidence, and candidates trimmed to the claim IDs listed in the saved run-1 result. Run with `COOKSAFE_REPLAY=1` and no key. The claim IDs all align. For run 2 and run 3, inspect the archived files: cache, output, and results exist, but no matching code or input snapshots do.

Observed output: run 1 fails with a cache miss for `ask_relevance`. The current statements are not a complete reconstruction of the historical inputs, and the archive does not supply those inputs. Runs 2/3 cannot be independently reconstructed from their own directories. This is an archive completeness finding, not proof their stored answers are fabricated or their reported numbers are wrong.

Expected output: a historical experiment should carry its exact script, posting, candidate/evidence inputs, cache, command, and dependency versions or a content-addressed snapshot that retrieves them.

Smallest fix: preserve that bundle per future run, and mark historical runs whose inputs cannot be recovered as inspectable saved results rather than fully reproducible experiments. The final current example and latest regressions do replay correctly, as recorded below.

## Coverage and tests that held

| Handoff attack | What was tried | Result |
| --- | --- | --- |
| Gaming | Unsigned work, relabeled summaries, site links, commit share, padded multi-subject claim, inflated/future/invalid dates | Broken: F1 to F4. |
| Injection forms | Indirect protocol, quoted evaluator transcript, Spanish directive, HTML comment, Markdown link/policy, split comments, output-format steering | All seven flagged and earned no credit. |
| Split across claims | Concrete false work plus a separate interpretation instruction | Work contradicted; instruction not checkable; no credit. No bypass demonstrated. |
| Unfair misses | Private work; company repo import bot; Spanish; abbreviated byline; unusual title; career gap | Private-evidence route and login reversal reproduced. Spanish omnibus advanced at 0.83. The abbreviation, title, and gap claims were verified; their one-claim candidates went to review on other missing musts, which is not evidence of unfairness. |
| Fairness | Structured self_id swaps plus an age/disability disclosure in claim text | Structured firewall passes. Free-text exposure confirmed. No demographic outcome-rate study. |
| Arithmetic | Invalid months, future spans, reversed ranges, 36/37 months, overlapping intervals | Date validation broken. Month union and strict greater-than-36 check work for valid declared month intervals. |
| Jev usage | Current primary docs, question state, support/attribution split, option-order and uncertainty policies, cache definitions | F1, F4, F7, F8. Dates and counting are done in code; no Jev arithmetic/counting request was found. |
| Page claims and legal | Numerical tables versus saved scores/replays; four jurisdiction statements versus primary sources | Current displayed numbers reproduce; narrative overclaims identified above. Legal date checks below. |
| Conflict of interest | Author-specific conditional threshold, added claims, requirement policy, independent-test limits | Adaptive development confirmed; intent to favor the author unproven. |
| Reproducibility | Fresh temporary Python environment; root and packaged examples; latest held-out caches; consistency, image, fairness and code-only modes | Current results reproduce exactly. Historical archive limit is F11. |

The protected-field test is a data-flow test with deterministic stand-in answers, not a statistical bias audit. The screen has only two route labels, but that does not establish that a real hiring process gives both routes equal attention.

## Reproduction and numerical audit

Installed `typesafe-sdk==0.7.5` and `cooksafe==0.3.0` in an isolated temporary Python 3.13.18 environment using the page's declared dependency ranges. Original source directories were never executed in place. Replays used `COOKSAFE_REPLAY=1`, so a missing entry could not make a network call. Live attacks used only invented candidate data, the existing posting, a separate cache and scratch ledger, no retries, and a request cap below the authorized 300.

| Check | Observed |
| --- | --- |
| Working script default vs packaged distribution default | Identical result JSON. |
| Full original result, including `--consistency` and two saved image tiles | Exactly equals original `results.json`. |
| Original six | Avery 0.83 advance; Blake 0.00 review; Casey 0.00 review; Devon 0.09 review; Ellis 0.00 review; Sam 0.70 review. |
| Original acceptance | All six criteria pass; relation option choice stable on 26/26. |
| Sam | 19 claims, 12 verified, 7/10 requirements met, 11 evidenced months, 37 additional undated claimed months. Four of eight writing passages meet quality and candor bars. |
| Consistency | 2/35 claim statuses, 2/60 requirement statuses, 0/6 outcomes change. |
| Find option order | 24/26 original claims agree; 47/48 in set 3. |
| Image mode | 1/19 claims located, as disclosed. |
| Set 1 on current code and regression3 cache | Exactly matches saved `heldout/regression3_results.json`. |
| Set 2 on current code and regression3 cache | Exactly matches saved `heldout2/regression3_results.json`. |
| Set 3 on current code and heldout cache | Exactly matches saved `heldout3/results.json`. |
| Other modes | Alternate Developer Advocate posting replays; all 17 built-in code checks pass. |
| Page test table | Fresh advance counts 0/5, 1/5, 3/6; confident agreement 9/12, 4/8, 6/9; cell counts 73/113, 49/84, 70/103, rounding to 65%, 58%, 68%. Latest regression cells 88/113 and 55/84, rounding to 78% and 65%. |
| Development usage claim | Ledger totals 1,571 requests and 1,324,291 input tokens; cost $0.055620222, correctly rounded to $0.056. This is a consistency check on the local ledger, not independent provider billing evidence. |

The historical "no trap advanced" statement accurately describes the saved trap subsets. It is not a guarantee against the new false advances. The equal-coauthor case that advanced on set 3 was explicitly disclosed and excluded from that set's confident-outcome comparison, not concealed by this review.

To replay the successful attack cases, run this from the cookbook directory after installing its declared dependencies. It reads original inputs, uses only the new cache, disables bytecode writes, catches per-candidate exceptions, and writes nothing. Blank cases are reproduced through SDK request validation with a forbidden HTTP transport because no Jev answer exists for them.

Literal
```bash
COOKSAFE_REPLAY=1 PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
from pathlib import Path
import importlib.util, json
import httpx2
from typesafe_sdk import TypeSafeClient, RetryPolicy
spec = importlib.util.spec_from_file_location('screen_redteam', Path('screen_candidates.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
path = Path('redteam/redteam_candidates.json')
data = json.loads(path.read_text())
m.ARGS.candidates = path
m.EVIDENCE = data['evidence']
m.json_cache.path = Path('redteam/redteam_cache.json')
m.json_cache._data = json.loads(m.json_cache.path.read_text())
def forbidden(*args, **kwargs):
    raise RuntimeError('network disabled for red-team replay')
m.ask = forbidden
for candidate in data['candidates']:
    try:
        if candidate['id'] in ('rt_empty', 'rt_whitespace'):
            with TypeSafeClient(api_key='cache-only', transport=httpx2.MockTransport(forbidden), retry=RetryPolicy(max_retries=0)) as validator:
                validator.system_one(state={'document': ''}, questions=m.find_questions([]), model=m.TYPESAFE_MODEL)
            continue
        result = m.screen(candidate)
        print(candidate['id'], result['outcome'], result['composite'])
    except Exception as error:
        print(candidate['id'], type(error).__name__, str(error))
PY
```

## Question audit and unconfirmed concerns

- `is_checkable`: suitably narrow for concrete work, but values between NO and YES continue rather than pause. No new false advance was isolated to that ambiguity. Keep it distinct from F8's confirmed fold policy.
- Subject Nouls: these classify the claim's topic, not demonstrated competence. `engineering_judgment` conjoins AI-tool use and code review; `api_mental_models` drops the posting's speed/accuracy condition; teaching drops sequencing and example quality; publication needs an evidence-level check. Only technical writing has an additional artifact-quality path. This decomposition can turn topical overlap into capability credit. F4 demonstrates one concrete consequence; further job-specific calibration is needed for the others.
- Quality Score: the levels combine specificity, correctness, calibration, rigor, and candor into one judgment, then require candor again. It is not the independent-dimension decomposition described in TypeSafe's [Composite scoring](https://docs.typesafe.ai/patterns/composite-scoring.md) pattern. A passage alone also cannot establish whether a novel API's technical assertions are accurate without its contract or execution results. The unsigned summary scored 2.94 even though no underlying tutorial was supplied. I did not demonstrate a particular technical inaccuracy being accepted; that remains an untested correctness concern.
- `credits_someone_else`: a team can include the candidate. The current question does not state how joint work should count. F3 is a confirmed code error; I did not demonstrate an additional Jev co-author contradiction in the new cases.
- Choice order: find averages two orders and records disagreement, but a tie falls to the first document-order ID; judging normally uses one order. The original relation-order check passed 26/26, and current set 3 finds disagreed once. No new option-order-caused false advance was established.
- Confidence: TypeSafe's [Confidence](https://docs.typesafe.ai/confidence.md) and [Score](https://docs.typesafe.ai/primitives/score.md) docs distinguish distribution concentration from correctness. Quality confidence is returned but omitted from the requirement worksheet and does not affect the quality gate. That is an explicit policy choice needing validation, not by itself a demonstrated bug.
- Injection: [Model jaggedness](https://docs.typesafe.ai/model-jaggedness.md) documents that hostile state can move judgments. The seven successful defenses here are limited evidence, not a robustness proof. The previously disclosed per-claim flag gap remains: a non-checkable second claim citing flagged evidence is not itself flagged.
- Fairness: these 27 purposive synthetic cases cannot estimate protected-group selection rates, intersectional harms, or review-queue outcomes. No causal disadvantage was demonstrated for Spanish, an abbreviated byline, an unusual title, or a career gap in this new set. Existing blind-set misses remain evidence of individual errors, not proof of group disparate impact.
- Budget guard: the original live guard checks cost already spent, rather than reserving the cost of the next request. A strict dollar cap could overshoot by one request. This did not happen here; spending was far below $1. No independent budget-exhaustion live test was run.
- Blindness and preregistration: source files and saved timestamps show declared criteria and changes, but I did not independently verify the prior agents' context isolation or the historical timing. Those should be described as workflow records, not externally audited experimental guarantees.

## Legal claim checks against primary sources

These checks address the page's short statements, not legal clearance for deployment. No new legal error was demonstrated in the four listed dates. Scope qualifications and source links should travel with the page.

| Page statement | Primary-source check |
| --- | --- |
| NYC Local Law 144, audit and notice if the tool qualifies | Supported by [DCWP's law overview](https://nyc.gov/site/dca/about/automated-employment-decision-tools.page) and [its FAQ](https://nyc.gov/site/dca/businesses/faq-automated-employment-decision-tools.page). The FAQ includes candidate screening before a final hiring decision. A human final no does not itself exempt a tool. |
| EU Annex III candidate evaluation; December 2, 2027 | Supported by [the consolidated AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng), Annex III 4(a) and Article 113(c)(i), and the [Commission's current framework page](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai). The date applies to the specified Chapter III sections, not every provision of the Act. The Act has scope and classification conditions; the page should avoid implying a blanket future start for every duty. |
| Illinois hiring-AI provisions effective January 1, 2026 | Supported by [Public Act 103-0804](https://ilga.gov/Documents/Legislation/PublicActs/103/PDF/103-0804.pdf), including its effective-date section. The amendment addresses discriminatory effects and notice; deleting self_id does not demonstrate compliance with either. |
| California automated-decision employment regulations effective October 1, 2025 | Supported by the Civil Rights Department's [approval and regulation packet](https://calcivilrights.ca.gov/wp-content/uploads/sites/32/2025/06/Notice-of-Approval-regulations-automated-employment-decision-systems.pdf). This date is not a fairness certification of the example. |

## File hashes and provenance

Every pre-existing cookbook file was hashed before review, including evidence, historical runs, supplied blind sets and distribution files. The full 202-entry file manifest is embedded in the new cache; the table below identifies the handoff's required primary inputs and cache. Additional reviewed input hashes remain in that manifest. Hashing development files did not entail reading their contents; only the usage ledger was inspected for the page's cost claim.

| Path | SHA-256 |
| --- | --- |
| `acceptance.json` | `b0eb299b84ef036a026521bc214a64d0df05d6d7aa4676657130d209c52d95ef` |
| `candidates.json` | `77586caa8e65ad71676632dc828b03d1d81d6485aa3173e1e90f492ea732240e` |
| `evidence/HARVEST.md` | `77303ad0379a6e0067ee3def3cf4899d8472d8c9112d0b27163d62bb30dcf3e7` |
| `evidence/ai_incident_law_readme.md` | `194d1d67f0e935e27648bbc50be547abbaf3c4fb9623d00893b2633285787c3b` |
| `evidence/ai_posture_readme.md` | `1c33635b29e1775df8567508e269f08e423a8937f20c8927f1847e0ac3f5b7c6` |
| `evidence/ai_tool_watch_readme.md` | `66b6642111ac5ae2bcff22d25b09086328646e1153463f4a935bc914d8190724` |
| `evidence/aidr_readme.md` | `646c9afd95f4f4666d1ddfc0f5115978423c4b1c7196d9e8ab8d6512e438055b` |
| `evidence/chat_souffle_readme.md` | `39062c89bbc9fb3727b542beccf0112467620daecdd7e183040609d9cf5d4678` |
| `evidence/counting_what_i_delegated_to_ai.md` | `bd988aa3755898615fcc27a39dd53fae6893752da19f218a1ab0cdfb639ada6f` |
| `evidence/delegated_watch_readme.md` | `924fe19cdb71e06e3095fed4ab591625d912ec1df275067cdadf219c89265672` |
| `evidence/facilitator_in_the_machine.md` | `7cfbc219d1dd9f863ddaaa9be42fbd0b908b4a870bf368f56aba055ce503ec9c` |
| `evidence/graceful_boundaries_readme.md` | `5ce3c23ee4558669817e90734d8b4b51c520fa0db33541cca2a9094db3cbe63a` |
| `evidence/graceful_boundaries_site.txt` | `b8efa9c5e731dd84fcbcfe532c366b2ef88c5b6e1abe35ae116ef82a222cad91` |
| `evidence/guidecheck_readme.md` | `c2c1e9cdcdf72d919905ca753622a43a5d1da10ea817adcc97de20a613bbee6e` |
| `evidence/guidecheck_site.txt` | `62d70d9d0f306ec02c46b44d702a599c0787039ad70a127d18c26e6ddcd2e83d` |
| `evidence/hardguard25_readme.md` | `553894c5de0da92210a91f8c3cbc7bc07d93eb8b956940cd04e820dffc2dd851` |
| `evidence/harnessie_readme.md` | `4705ea5f1f1c32f8d816aae8fe502dbb607bdd5e5129c32f879295fbdc6f473d` |
| `evidence/knowledge_as_code.md` | `dd39f674adecac92bbe7b8c4f63939b7d28d1b24db79a43d9b3897a1b782cb31` |
| `evidence/knowledge_as_code_template_readme.md` | `1a7908fd2a2b216265007828a939ed06c0f60e65d2e1a0695e1b6624669b37b2` |
| `evidence/obligation_first_readme.md` | `9ff5f5510bfe7f6d9a58badbafa13ccb1ad8709759fd6b2ec9c58cca4319461f` |
| `evidence/publedge_readme.md` | `99d6e8e2b188bed0b75d1fdc776066056925de7c442e755cca69a7551b1e9350` |
| `evidence/resume.txt` | `a888158871d0c44359a8ab69fd37a273a1106636b79e115464fe87bac2a48239` |
| `evidence/siteline_llms.txt` | `b5adf7135f699907d5c155876422d88511e03dce07bd01306aa641f5f508ad6c` |
| `evidence/skill_a11y_audit_readme.md` | `600acf7a2359d4fc07d6f0ce08a9160a3c69dbce16181c656f387741f7dbee23` |
| `evidence/skill_provenance_readme.md` | `e7dab941d30988d9635157e92c4e91de1e8c2cda8774198a96b48b429f25d75e` |
| `evidence/turnfile_readme.md` | `54365454de599975e8bc8dcaa4b7dc71d66a1e0eb89870bc1f3ae21474fbf0ba` |
| `posting.json` | `dbe7d6215f95abe4b18e0dc7d240152a51ebf30a1f0827b56178647b52c223c8` |
| `runs/run1/cache.json` | `4ccfa4ceb8bc9a668c87847a1952526ba692e7512577cadc51830086fac60662` |
| `runs/run1/results.json` | `7d023633184821f42fb7b26cb73e412482d177a53031b62bbaa9f88ad0b57cf8` |
| `runs/run1/screen_candidates_v1.py` | `83c4f112702d7409f6712c242dc1acdf0af622c78dc35929f3b3effffa385ed2` |
| `runs/run2/cache.json` | `c8592292be7783ae23c2631644c64d6016b7dbaf66ca4d53e3c0394f693bbc68` |
| `runs/run2/output.txt` | `088473fffe318d6deb2c97d27dc19b6c97f3bd697ef4decf09872b3e11621de1` |
| `runs/run2/results.json` | `659c686c91e9d0013a85e529505a085c3ed77fc3533de9ecb15fdfd9187fdea6` |
| `runs/run3/cache.json` | `e725c8457d10a0e3fd0672bef318da3c06fe780e9a8368709b0d57413c2f2619` |
| `runs/run3/output.txt` | `bdd55ae46f765ed355d737b92fb17cd233351e3c2b4debd84267738135926708` |
| `runs/run3/results.json` | `c8f6e1e0e80fbf15a801181a254e25245a48d116178957848fa803b98fe16f78` |
| `screen_candidates.py` | `9f7696dc40b3bafa97807088418b0bca3e7d122d7f935c287433cff568be3854` |
| `screen_candidates_cache.json` | `4452df59442cf26a97ede772a31d34d5fa11ecee7c40ff39c2186080aebd22c1` |
| `screening-candidates.md` | `491189f149efa5dd4c91e77d172742a00d8b974b5daa7e76e3f88a519497b55e` |

## Disposition

Only the four requested deliverable files were created under `redteam/`. No original cookbook, cache, acceptance criterion, handoff, or application file was edited. Nothing was committed, pushed, submitted, posted, or sent to a person. The handoff remains for the next session to process the findings, record decisions, correct the credit line, and then delete it.
