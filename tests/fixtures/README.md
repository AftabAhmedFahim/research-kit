# Test fixtures

No test touches the network. Parsers run against these files.

| File | Origin |
|---|---|
| `search/openalex_bengali_sentiment.json` | Recorded live from `api.openalex.org/works` on 2026-12-02 (query "bengali sentiment analysis", 2018-2024, 3 results). |
| `lookup/crossref_attention.json` | Recorded live from `api.crossref.org/works` on 2026-12-02 (query.bibliographic "Attention Is All You Need", 5 rows). The top hits are near-miss titles, which is the trap the >= 92 rule guards against. |
| `search/arxiv_lora_live.xml` | Recorded live from `export.arxiv.org/api/query` on 2026-12-03 (query `all:low-rank AND all:adaptation AND all:LoRA`, 2 results). |
| `search/arxiv_constructed.xml`, `lookup/arxiv_attention_constructed.xml` | Constructed from the documented arXiv Atom schema while `export.arxiv.org` returned 403 to the build machine (2026-12-02); kept because they exercise edge cases (old-style ids, `journal_ref`, `arxiv:doi`, a later near-miss title). Abstracts are placeholder text. |
| `search/s2_constructed.json` | Constructed from the documented Semantic Scholar Graph API `paper/search` schema. The API returned 429 without a key on 2026-12-02. Abstracts are placeholder text. |
| `search/dblp_constructed.json` | Constructed from the documented DBLP `search/publ/api` JSON schema. dblp.org answered with a bot-check page on 2026-12-02. |
| `tex/*.tex`, `tex/*.md`, `tex/*.bib` | Hand-written LaTeX/log fixtures for the `po_tools.py gates` tests. |

To re-record a fixture, run the query in a browser or with `curl` from a network where the API answers, trim it to a few results, and update this table.
