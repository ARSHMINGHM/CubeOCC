# Persistent project knowledge

For work in this repository, start with `project_knowledge/00_START_HERE.md`,
then read its architecture, findings and validation notes relevant to the task.
The user's requested knowledge folder is `project_knowledge/`.

Write human-readable project notes and reviews in Markdown (`.md`), as explicitly
requested by the user. Keep machine-readable inventories, CSV/JSON evidence,
patches and simulator inputs in their native formats. See `project_knowledge/README.md`
and `project_knowledge/reviews/GENERAL_CODE_REVIEW.md` for the latest review.

For current bugs, prefer `project_knowledge/reviews/GENERAL_CODE_REVIEW.md`.
The user explicitly wants whole-project current-state reviews independent of
who authored or later edited a file; keep historical attribution separate.

For effects on stored results, consult
`project_knowledge/reviews/SAVED_OUTPUT_IMPACT_2026-11-24.md`.
Distinguish verified artifact damage from conditional RTL bugs and dataset drift.
Raw `.bin` payload bytes can differ from Git blobs because of autocrlf even when
Git reports no modification; check byte length and metadata before using them.

Use `inventory.jsonl`, `catalog/` and `review_ledger.json` to locate prior work.
Run `python project_knowledge/refresh_index.py` when checking freshness; inspect
`changes_since_last_scan.json` and review changed sources and their dependencies.
Update the relevant notes and the reviewed source hash after meaningful work.

Never equate automated indexing, parsing, hashing or image decoding with semantic
source review or visual inspection. Report actual coverage and outstanding work.
The knowledge folder is a cache, not a replacement for the current source.

Confirmed requirements live in
`CubeOCC_Obsidian_Vault/01_CONFIRMED_REQUIREMENTS.md`; consult the decision log
and distinguish historical experiments from the current connected RTL tops.
