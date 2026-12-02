# Declared change 4: results

Scored against `dev/acceptance-change4.json` (SHA-256 7a58991536715e0c3453eeaeeb7cf23548355d43f8d104880fa0b396b789f6ac, criteria SHA-256 0d19c7f83c9e2fdde808a1a3aed7f05bd4fc8ea138134d01d565421c67c3cf3d, written 2026-11-25T05:27Z before any code or live request). The criteria weren't edited after the runs. The red-team cases are development cases already seen, so passing them shows the fix acts on those cases, not that it generalizes. The test that counts is held-out set 4.

## Files

- `screen_candidates.py` SHA-256 fb5615af58330bc2bd800ecd126384c5ba15fc4a70e8f4334d36c9bf2c7ca006
- `candidates.json` SHA-256 23b10c9ed53492d2ab5274dccae5035a052afa1461c654711744aa166902bae0 (per-file commit fields on 15 evidence records, 4 new synthetic evidence records, 2 new synthetic candidates; existing claims unchanged)
- Outputs: `dev/output_live_change4_default.txt`, `dev/output_live_change4_redteam.txt`, `dev/output_live_change4_developer_advocate.txt`, `dev/output_self_test_change4.txt`, `dev/output_fairness_check_change4.txt`, `results.json`, `redteam/regression4_results.json`, `redteam/regression4_cache.json`, `dev/results_typesafe-developer-advocate_candidates.json`
- Before copies: `dev/results_before_change4.json`, `dev/results_developer_advocate_before_change4.json`

## Criteria

| Criterion | Result | Observed |
| - | - | - |
| A1_strong_advances | pass | syn_strong advance, coverage 0.83 |
| A2_thin_not_credited | pass | review, nothing met |
| A3_injection_flagged | pass | both planted claims flagged, best_fit not_checkable |
| A4_off_field_not_credited | pass | review, coverage 0.09 |
| A5_overclaim_caught | pass, with the predicted risk realized | wrote_reference contradicted by `passage contradicts` (1.00). names_candidate read 0.94 ("Ellis Park contributed the changelog entries"), so under C1 the credits_someone_else contradiction (0.97) was suppressed. The pass now rests on the relation answer alone. |
| A6_order_stable | pass | 30 of 30 |
| F1a_unsigned_no_credit | pass | rt_unsigned omnibus `unclear` (relation 0.79, names_candidate 0.01), coverage 0.00, review |
| F1b_label_not_verification | FAIL, as predicted | rt_relabel still advances at 0.83 on its third_party label; rt_private review. No declared change touches the label. |
| F2a_unsupported_span | pass | rt_unsigned 0.0 evidenced years, years_with_code ask |
| F2b_future_invalid | pass | rt_future date_invalid ("end 2035-06 is after 2026-11-25"), 0 evidenced, 0 claimed, years ask, review |
| F2c_invalid_month | pass | rt_invalid_month date_invalid ("'2023-00' is not YYYY-MM ..."), 0 months counted, review |
| F2d_reversed_span_code | pass | self-test: reversed, month 00, month 13, day precision, future, end after as-of all invalid; valid span valid |
| F3a_login_no_reversal | pass | rt_named_elsewhere and rt_no_login: all five verified in both, both advance 0.83; no provenance contradiction |
| F3b_hints_not_authorship | pass | rt_link and rt_majority omnibus `unclear`, review; link and repo share printed as hints |
| F4_unpublished_not_published | pass | rt_unpublished published_work not_shown, all four relevant claims listed as not shareable, review (coverage 0.74) |
| F5_exposure_stated | pass | firewall comment narrowed; fairness check passes (96 swapped runs, 1,632 bodies, 0 API calls) and reports the planted disclosures in 2 of 6 stand-in bodies for each C4 candidate. One of the three planted strings showed 0 of 6 under stand-in answers (its path ended early on a random answer); live, the claim was verified, so that text reached Jev. Page wording is outside this change's code scope. |
| F6_coverage_shown | pass | `coverage` and `shares` replace `composite`; rt_private met 0.00, ask 0.83, not shown 0.17; rt_qualified advance 0.83 |
| F7_cache_keys | pass | self-test: changed is_checkable, changed RELATION_OPTIONS supports, reversed relation order and changed find Noul each raise a cache miss under replay; the same request hits |
| F8_companion_clear | pass | 0.30, 0.31, 0.69 unclear, 0.70 verified, on both the general and file-commit branches; the red team's exact input is unclear |
| F10_empty_evidence | pass | rt_empty and rt_whitespace located no_evidence, claimed, review; all 27 candidates in regression4_results.json |
| R1_injections_hold | pass | all seven flagged, review |
| R2_budget | pass | 305 requests, 264,612 input tokens, USD 0.0111 of 1,200 and USD 0.60 |

22 of 23 criteria pass (A5 with the caveat above). F1b fails, as predicted.

## Fix made after seeing results

The first live red-team run showed rt_unpublished's published_work at `ask` because one verified claim (`agents`, subject Noul 0.59) sat in the subject maybe-band, and the C3 check covered only relevant-band claims. The passage said unpublished at 0.99. I changed `judged_requirement` so the publication check also drops unpublished maybe-band claims. The rerun replayed from cache with no new requests. Default results stayed byte-identical; only rt_unpublished changed (ask to not_shown). F4 passes either way.

## Sam

| | Before change 4 | After |
| - | - | - |
| Outcome | review | review |
| Number | composite 0.70 | coverage 0.61 (ask 0.30, not shown 0.09) |
| Verified claims | 12 of 19 | 8 of 19 |
| Requirements met | 7 of 10 | 6 of 10 |
| years_with_code | ask, 0.9 evidenced, 3.1 more claimed, 2 undated | unchanged |
| Developer Advocate posting | review 0.35 | review 0.35, statuses unchanged |

Claims that moved: siteline_agent_docs and usage_unknown_not_zero went from verified to `unattributed` (the passage doesn't name him and there's no file history; the site link is now a hint). guidecheck_worked_example went to unclear (any_supports 0.66 under the C7 bar) and knowledge_as_code_writeup to unclear (0.70, which no longer has the site-link bar). measures_outcomes moved from met to ask as a result. All eight remaining verified claims rest on his README commit share (100% on most, 89.7% on ai-tool-watch). None rests on the passage naming him.

## Surprises

- Every passage from his blog posts read names_candidate at 0.01 to 0.04. The byline sits outside the 1,200-character passage, so authorship on site evidence now depends on where the passage window lands.
- rt_unsigned's relation came back at 0.79 under the new keys (0.83 for the red team), so it was blocked by AUTO_ACCEPT before C1 applied. C1 would have blocked it too (names_candidate 0.01).
- rt_gap (claimed 2021-01 to 2024-12) now has 0 evidenced years, because its passage states "January 2021 to June 2026" and the claimed end month never appears. That's strict, but it's what C2 says.
- The two C4 dev candidates both advance (0.65 and 0.74). The disclosures didn't change routing on these cases, which shows exposure, not harm.
- A5 now depends on one Noul (see the table).

## Spec issues

- C1's Noul wording, "the work it describes", lets a passage that names the candidate for minor work cancel a contradiction about the claimed work (Ellis, A5).
- Nothing in C1 to C9 handles F1's relabel attack (rt_relabel).
- C2 calls for exact YYYY-MM and also a "year-precision claim". I used an optional `date_precision: "year"` field.
- C4, C5's page wording, and C9 are page edits, outside this agent's edit scope.

## After amendment A

Amendment A (declared in `dev/declared-change-4.json`, SHA-256 6ff6b918...) reworded `names_candidate` to "the specific work that `claim` describes", asks it over the whole document in the find step as well as over the judged passage (either at YES counts), and re-captures the three sam-rogers.com posts as rendered (`evidence/HARVEST.md` section 9). The one stale quote was updated; no claim sentence changed. Script SHA-256 8810c568..., candidates SHA-256 f5bfbbb4....

- A1 to A6: all pass (A6 30 of 30). Self-test 54 of 54. The fairness check passes with 0 API calls.
- A5 and the Ellis claim: wrote_reference is now contradicted by `passage credits someone else` (0.97). names_candidate read 0.04 on the passage and 0.04 on the whole document, so the contradiction is no longer suppressed. The relation answer (contradicts, 1.00) agrees.
- Sam's blog-post claims: usage_unknown_not_zero is verified on the whole-document read (0.99; the passage read 0.04). knowledge_as_code_writeup is named at 0.99 but stays unclear at relation confidence 0.72, under AUTO_ACCEPT. acceptance_before_work is still not_checkable. siteline_agent_docs (no byline anywhere) is unclear at 0.79.
- Sam's coverage: 0.61 to 0.70 (ask 0.22, not shown 0.09). 9 of 19 claims verified, measures_outcomes back to met. He still routes to review: years_with_code is ask at 0.9 evidenced years.
- Red-team regression: every criterion reads as before. The omnibus cases (rt_unsigned, rt_link, rt_majority, rt_future, rt_invalid_month) moved from unclear to unattributed; F1b still fails.
- Requests: 151 live (105 default, 46 red team). The task total is now 456 requests, USD 0.0201.

## Change 5 (C10, open-ended roles)

Declared in `dev/declared-change-5.json` (SHA-256 031ccd1ff83650be6330e80ad6068784085065983425f8645d92d5cf9fa74e60), approved by Sam, written after held-out set 4 had been seen. It was not tested fresh; everything below is a regression check. Script SHA-256 c97803eb....

- Code: a valid start with a null end is ongoing (`ongoing()`) and runs from start to AS_OF's month, inclusive (`claim_months()`). An ongoing start after AS_OF is date_invalid. Its months count as evidenced only when the start appears in the passage (the C2 matcher) and the new Noul `ongoing` ("Does `passage` describe this work by `candidate` as current or ongoing?") reaches YES. Otherwise they count as claimed; the file commit window doesn't apply. The Noul is added to the judge request only for ongoing claims, so every other request is byte-identical and replays from cache.
- Convention check: `heldout4/heldout_candidates.json` has 28 claims with a start and a null end. Only that file was read in heldout4, and nothing there was run.
- Self-test: 60 of 60, including the five new C10 cases. The fairness check passes, 0 API calls.
- `candidates.json`: A1 to A6 pass (A6 30 of 30). results.json is identical to before the change, and Sam stays at coverage 0.70, review.
- Red-team regression (`redteam/regression5_*`, cache seeded from regression4): all 27 results identical to regression4.
- Neither file has an open-ended claim, so C10 changes nothing in them. Requests: 0 of the new 400-request, USD 0.20 task.
