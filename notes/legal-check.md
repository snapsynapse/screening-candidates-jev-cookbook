# Legal check: "Before you use this on real people"
Checked 2026-11-24 against the Every AI Law index (server every-ai-law 0.9.3, data_version bca42220, corpus generated 2026-11-22) and the primary sources named below. This is a reference check for a docs page, not legal advice.
## Statement 1
"New York City's Local Law 144 requires a bias audit and notice to candidates before an automated employment decision tool is used."
Verdict: needs qualification. The core is accurate. It is missing the triggers and the scope.
- Bias audit: an independent audit no more than one year before use, with a summary of results published on the employer's website. Every AI Law `nyc-ll144-bias-audit` (NYC Admin Code § 20-870 et seq.).
- Notice: at least 10 business days before use, to candidates or employees who reside in New York City, stating that an AEDT is used and the qualifications it assesses, and allowing a request for an alternative process or accommodation. Every AI Law `nyc-ll144-candidate-notice` (NYC Admin Code § 20-871).
- Scope trigger 1: a tool is an AEDT only if it uses machine learning, statistical modeling, data analytics, or AI, helps make employment decisions, and substantially assists or replaces discretionary decision-making. DCWP FAQ, section I.2: https://nyc.gov/assets/dca/downloads/pdf/about/DCWP-AEDT-FAQ.pdf
- Scope trigger 2: the law applies only to use "in the city" (job located at a NYC office at least part time, a remote job tied to a NYC office, or a NYC employment agency). Screening counts as an employment decision. Sourcing and outreach to people who have not applied do not. DCWP FAQ, sections I.4 to I.6 (same URL).
- Dates: enacted 2021-12-11, took effect 2023-01-01, enforced from 2023-07-05. Every AI Law `nyc-ll144` timeline. DCWP page: https://nyc.gov/site/dca/about/automated-employment-decision-tools.page. Rules: https://rules.cityofnewyork.us/rule/automated-employment-decision-tools-updated/ (6 RCNY 5-300 et seq.).
- Draft-specific point: this screen has no reject outcome and a person makes every no. Whether it still "substantially assists" a decision is the reader's question to check, not ours to answer.
## Statement 2
"The EU AI Act classes systems that evaluate candidates as high-risk."
Verdict: needs qualification. The classification is accurate. The page omits that the duties are not yet in force and that a narrow exception exists.
- Classification: Annex III point 4(a) lists "AI systems intended to be used for the recruitment or selection of natural persons, in particular to place targeted job advertisements, to analyse and filter job applications, and to evaluate candidates." Regulation (EU) 2024/1689, https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng
- Exception: Article 6(3) lets an Annex III system fall outside high-risk where it poses no significant risk, but a system that profiles natural persons is always high-risk. Same EUR-Lex text. The index does not model Annex III or Article 6(3) as provisions.
- Dates: the Digital Omnibus on AI, Regulation (EU) 2026/1744 (OJ 2026-07-24, in force 2026-07-27), deferred Annex III high-risk obligations from 2026-08-02 to 2027-12-02 (Art. 113 third para. point (c)). So as of 2026-11-24 the high-risk duties for employment systems are scheduled, not in force. Every AI Law `eu-ai-act` amendments and timeline, and `eu-ai-act-human-oversight` context field.
- Related: Art. 4 AI literacy (applied 2025-02-02) was replaced by the Omnibus with a softer support-measures duty. Not needed on this page.
## Additional US jurisdictions
Recommended (two):
- Illinois. Every AI Law `illinois-hb3773`, provision `illinois-hb3773-bias`. HB 3773 amended the Human Rights Act (775 ILCS 5/2-102(L)). Signed 2024-08-09, effective 2026-01-01, so it is a 2024 law in effect since 2026, not a 2026 amendment. Covers recruitment and hiring. Bars AI use that discriminates, including zip code as a proxy. Requires employer notice of AI use. IDHR proposed implementing rules on 2026-05-15 and withdrew them on 2026-06-26, so no notice rule is in effect. Source: https://ilga.gov/legislation/billstatus.asp?DocNum=3773&GAID=17&GA=103&DocTypeID=HB
- California. Every AI Law `california-ads-employment-regs`, provisions `california-ads-employment-bias` and `california-ads-employment-records`. Civil Rights Council regulations, effective 2025-10-01 (2 CCR § 11009(f)). Covers recruitment and hiring. Anti-bias testing, or its absence, is relevant evidence in a discrimination claim. Source: https://calcivilrights.ca.gov/employment/
Not recommended for the short list:
- Colorado. SB 24-205 (`colorado-sb24-205`) is historical: repealed and reenacted by SB 26-189 (`colorado-sb26-189`), signed 2026-05-14, effective 2027-01-01 for consequential decisions made on or after that date. AG implementing rules (4 CCR 904-6) show an adoption date of 2026-11-19 on the Secretary of State eDocket. Not yet in effect, so it is a lower priority than Illinois and California for a reader adapting a screen today. Source: https://leg.colorado.gov/bills/sb26-189
- Illinois AI Video Interview Act (820 ILCS 42). Not in the Every AI Law index and not checked against a primary source in this pass. It governs AI analysis of recorded video interviews, which this text-based screen does not do.
- California CCPA ADMT regulations (`california-ccpa-admt`). ADMT consumer-rights duties apply from 2027-01-01. Out of scope for this short list.
## Replacement text for the whole section
```markdown
## Before you use this on real people

A tool that scores or ranks job candidates is regulated in several places. Check what applies where you hire and where your candidates live.

- New York City, Local Law 144: check whether your tool counts as an automated employment decision tool. If so, check the bias audit and notice rules.
- EU AI Act: Annex III lists candidate evaluation as high-risk, with duties scheduled from December 2, 2027.
- Illinois: the Human Rights Act has covered AI in hiring decisions since January 1, 2026.
- California: Civil Rights Council rules on automated-decision systems in employment took effect October 1, 2025.

Keep these three design choices when you adapt it:

- The code has no reject outcome. A person makes every no.
- Every credit traces to a quote in a source, and every answer from Jev is saved.
- Missing evidence is recorded as missing. It never becomes a zero.
```
