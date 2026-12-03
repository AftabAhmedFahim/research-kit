SYNTHETIC EXAMPLE: not real results. (The toy project is synthetic; the papers in this folder are real.)

# Survey dry run output

Produced on 2026-12-03 by following `modes/survey.md` on the toy project's topic (see `docs/TESTING.md`). The JSON files can't carry a header line, so this README marks them.

- `query_plan.md`: scope, criteria, queries.
- `search_log.jsonl`: every search, including the failed ones (DBLP bot check, Semantic Scholar 429).
- `candidates.json`: all 101 unique candidates with keep/drop decisions and reasons, and the lookup status of each kept paper.
- `registry.json`: the verified papers that went into `../refs.bib`.
- `taxonomy.md`, `survey.md`, `related_work.md`: written only from the papers' retrieved abstracts.
