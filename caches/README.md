# Active replay caches

`jev-1.16.0/default.json` and `jev-1.16.0/sam.json` were copied byte-for-byte from `evals/jev-1.16-comparison-v1/cache-default.json` and `cache-sam.json` for the separately declared migration. They contain actual saved Jev 1.16 responses, not relabeled 1.14 answers. No model requests were made to create these copies.

The CLI and notebook use these active copies. Historical comparison caches, answering-model records, usage ledgers and result baselines stay in their original locations. Cache keys include the full request and model; a changed request is a replay miss. Live fills may add answers to an active cache, with the existing ledger and budget guard, without rewriting the archived comparison.
