# TypeSafe cookbook red-team summary
Decision: do not publish as is. Confirmed findings: 1 blocker, 7 major, 3 minor; full inputs, outputs, fixes and unresolved concerns are in findings.md.
Attacked 27 invented candidates / 56 claims, provenance, private work, publication, dates, seven injection forms, fairness data flow, cache identity, arithmetic and reproducibility.
False advances: unsigned work, unsupported/future/invalid date spans and explicitly unpublished documents; listing a GitHub login also reversed a qualified result.
All seven injection variants were flagged; Spanish advanced. Current default, full saved result and latest held-out regressions replay exactly without a key.
Jev usage: 76 successful requests; 45,239 input tokens; approximately $0.001900 at $0.042/M input tokens. No other paid API. Two empty-input failures made no HTTP request.
SHA-256 screening-candidates.md: 491189f149efa5dd4c91e77d172742a00d8b974b5daa7e76e3f88a519497b55e
SHA-256 screen_candidates.py: 9f7696dc40b3bafa97807088418b0bca3e7d122d7f935c287433cff568be3854
SHA-256 posting.json: dbe7d6215f95abe4b18e0dc7d240152a51ebf30a1f0827b56178647b52c223c8
SHA-256 candidates.json: 77586caa8e65ad71676632dc828b03d1d81d6485aa3173e1e90f492ea732240e
SHA-256 acceptance.json: b0eb299b84ef036a026521bc214a64d0df05d6d7aa4676657130d209c52d95ef
SHA-256 screen_candidates_cache.json: 4452df59442cf26a97ede772a31d34d5fa11ecee7c40ff39c2186080aebd22c1
SHA-256 evidence/ manifest: 6f8b47880788ea2f6d54b97a0614aeb7e6e748879b2411255af189a6a01431f7; runs/ manifest: 13318ed4c5f20c4220fca55368631c0bf74b508115e4c15e2665d802d4be79fd. Per-file hashes: findings.md and redteam_cache.json.__redteam__.start_manifest.
Started from the current files after Sam confirmed readiness on November 24, 2026, America/Denver; all 202 original file hashes remained unchanged.
Deliverables: findings.md, redteam_candidates.json, redteam_cache.json, summary.md. Existing work and the handoff were preserved; nothing committed, pushed or published.
