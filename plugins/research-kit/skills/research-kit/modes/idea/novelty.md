# idea: the novelty check

How `idea` checks each candidate for prior work, logs the searches, and words the result. Shared rules: [../../shared/grounding.md](../../shared/grounding.md) §4 and [../../shared/citations.md](../../shared/citations.md).

## 1. Core claims

For each candidate, write 3-5 core claims that carry its delta, one line each, split by type:
- **method**: the mechanism ("contrastive pretraining on synthetic handwriting");
- **setting**: where it is applied ("Bengali script, < 10k labelled lines");
- **finding**: what the experiment would show ("helps most below 2k labels").

If the method is known but the setting or the finding would be new, say so: that is still a contribution, of a different type.

## 2. State the search boundary first

<!-- adapted from K-Dense-AI/scientific-agent-skills@4c84072:skills/hypothesis-generation/assets/search_boundary_template.json and references/literature_search_strategies.md (MIT) -->
Before searching, write in the candidate's card:
- the indexes to use (OpenAlex and arXiv always; DBLP and Semantic Scholar if reachable; web search as fallback);
- year filters (the brief's window, plus arXiv from last year for recent work);
- the depth screened per query (default: the top 25 results by title and abstract);
- the **stop rule**: stop a claim after two consecutive formulations add no new relevant paper, or after 5 formulations;
- `novelty_status`: `not_assessed` until the searches run, then `screened` (screening pass) or `checked` (full pass).

Stop by the rule, never because the hoped-for result turned up.

## 3. Two passes

**Screening pass (every candidate).** At least 3 query formulations (method + setting, synonyms, the finding phrased as a question) across at least 2 sources. About 6 searches per candidate.

**Full pass (the shortlist from step 7, and any candidate scored 4 or 5 on novelty).** For each core claim, at least 3 formulations across at least 2 sources, including arXiv from last year onward. Also check the method and the experimental setting separately. Then look at the references and citing papers of the 1-2 closest works (their reference lists from the paper's text, or citing papers through the Semantic Scholar or Google Scholar page via the web search tool; log those searches by hand).

Commands, one query and one source per call, sequentially, about 3 s between arXiv calls:
```
python3 SKILL_DIR/scripts/search.py openalex "<query>" --max 25 --from <Y1> --json --log research/lit/search_log.jsonl
python3 SKILL_DIR/scripts/search.py arxiv    "<query>" --max 25 --from <last year> --json --log research/lit/search_log.jsonl
python3 SKILL_DIR/scripts/search.py dblp     "<query>" --max 25 --from <Y1> --json --log research/lit/search_log.jsonl
python3 SKILL_DIR/scripts/search.py s2       "<query>" --max 25 --from <Y1> --json --log research/lit/search_log.jsonl
```
Exit 0: results; 1: none (log it, it still counts as a search); 2: the source is blocked or rate-limited (record `failed:<reason>`, never "no results", and use another source).

## 4. Logging a web search

When a web search tool is used, append one line by hand to `research/lit/search_log.jsonl`, in the same shape as `search.py --log` (UTC timestamp, absolute date):
```
{"ts": "2026-12-03T10:20:00Z", "source": "web", "query": "<exact query>", "from": null, "to": null, "max": null, "n_results": 2, "results": [{"title": "<title>", "year": 2024, "ids": {"url": "https://..."}}]}
```
Never log a search that wasn't run, and never drop a search that found nothing.

## 5. Find the log lines to cite

List the log with line numbers (Bash; on Windows, Git Bash):
```
python3 -c "import json,sys
for i,l in enumerate(open(sys.argv[1],encoding='utf-8'),1):
    d=json.loads(l); print(f'L{i}', d.get('ts'), d.get('source'), repr(d.get('query')), d.get('n_results', d.get('error')))" research/lit/search_log.jsonl
```
Each candidate card gets a search table copied from that output:

| log | ts | source | query | results |
|---|---|---|---|---|
| L12 | 2026-12-03T10:15:02Z | openalex | "contrastive pretraining Bengali handwriting" | 7 |
| L13 | 2026-12-03T10:15:09Z | arxiv | "contrastive pretraining Bengali handwriting" | failed: HTTP 403 |

(SYNTHETIC EXAMPLE: not real results.) The log is append-only: line numbers never change, so `[log L12]` stays valid.

## 6. Closest works

Screen the hits by title and abstract. Name the 3-5 closest works, each verified with `po_tools.py lookup` (see [../../shared/citations.md](../../shared/citations.md)) and tagged:
- **overlap**: contains the candidate's core result;
- **neighbour**: same method or same setting, different question;
- **concurrent**: dated on or after the research cutoff;
- **contextual**: background or a likely baseline.

For each, one line on how it differs from the candidate, written only from its abstract or text. A paper that couldn't be verified is listed under "unverified leads" and never named as prior work.

## 7. Verdicts

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/novelty-check/SKILL.md (MIT) -->
- **ABANDON** only when a named, verified paper already contains the candidate's core result. Name it and the section that shows it.
- **PROCEED WITH CAUTION** when the delta is thin: name what makes it thin (e.g. "a 2025 neighbour covers Hindi and Tamil; ours adds only Bengali").
- **PROCEED** when the delta can be stated in one sentence a reviewer could check against the closest works. A crowded area with a real delta is PROCEED.
- **Concurrent work** (on or after the cutoff) is reported in the card, never a reason to abandon by itself.
- Without any logged search (all sources failed, no web search), the verdict is `not assessed`, never PROCEED.

## 8. Wording

<!-- adapted from K-Dense-AI/scientific-agent-skills@4c84072:skills/hypothesis-generation/references/literature_search_strategies.md (MIT) -->
- Write: "We did not find work combining contrastive pretraining with Bengali handwriting recognition in these searches [log L12, L14, L15] (OpenAlex and arXiv, 2019-2026, top 25 per query; DBLP unreachable)."
- Never write: "No prior work exists", "This is the first ...", "No one has tried ...", "Unexplored".
- Name the boundary's known limits in the same sentence or the next: unreachable sources, languages not searched, workshop and non-indexed venues.
- A small number of hits is not novelty. Neither "0 results" nor "only 2 papers found" raises the novelty score by itself; only the closest-works comparison does.
