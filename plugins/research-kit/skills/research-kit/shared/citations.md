# Citations: verification procedure and BibTeX conventions

`research/refs.bib` is the single source of truth for citations, generated from `research/lit/registry.json`. Every mode that cites reads it; only `survey`, `cite` and `write` change it.

## Verify a paper

Run, for every candidate (one call per paper, sequentially):

```
python3 SKILL_DIR/scripts/po_tools.py lookup "<exact title>" --year <Y> --cutoff <YYYY-MM>
```

If the candidate already has a DOI (from OpenAlex, S2, DBLP or the user), add `--doi <DOI>`: the DOI's own Crossref record is checked against the title first, which catches papers that Crossref's title search ranks below near-miss titles.

It queries Crossref and arXiv (and the DOI record) and prints JSON with one hit per source. Read the `status` of each:

| Status | Meaning | Action |
|---|---|---|
| `verified` | title match ≥ 92 from that source | Accept. |
| `check: confirm authors/year before using` | title match 71–91 | Accept only after confirming the authors and year are the paper you meant. Near-miss titles ("Is Attention All You Need?" vs "Attention Is All You Need") are the classic trap. Otherwise drop. |
| no hit in either source | | Drop. Never add a paper you couldn't verify. |

Exit codes: `0` a verified hit, `1` only `check` hits or none, `2` both sources unreachable. On `2`, try Semantic Scholar or OpenAlex through `search.py`, or the web search tool, and confirm the paper on its publisher or arXiv page. Record which source confirmed it in `registry.json` (`"verified_by": "openalex"`). Never accept a paper on memory alone.

**Merging sources:** take venue, journal, volume, pages and DOI from Crossref (or OpenAlex/DBLP); take the abstract from arXiv, Semantic Scholar or OpenAlex. But take metadata **only from a hit that is the same paper**: its title is `verified` *and* its first author and year match the candidate. If the output has a `conflict` note, Crossref and arXiv found different papers: use only the matching one, and re-check the other with `--doi` if the candidate has a DOI. A status of `check: one title extends the other` means the hit is probably a tutorial, workshop version or follow-up with a longer or shorter title, never the paper itself. An abstract is required, with one exception: a paper found by a targeted search for a named dataset, model or metric may be kept without one and cited only as the source of that artifact.

**Cleanup:** dedupe by normalized title (`po_tools.py match` ≥ 92 means the same paper), and drop anything dated on or after the cutoff month (concurrent work may be *mentioned* as concurrent, never compared as a baseline).

**Published version over preprint:** when a paper has both an arXiv preprint and a published version (conference or journal), cite the published version. Look for it by searching the title on Crossref/OpenAlex/DBLP; arXiv records often carry a `journal_ref` or DOI. Keep the arXiv id in `eprint` as a convenience.

## Build the bibliography

```
python3 SKILL_DIR/scripts/po_tools.py bib research/lit/registry.json research --bib refs.bib
```

This writes `research/refs.bib` and `research/citation_map.json` and writes each paper's `citation_key` back into the registry. Running it again keeps the same keys. Before compiling a paper, `write` copies `refs.bib` to `research/paper/references.bib`.

## BibTeX conventions

- **Keys:** `<FirstAuthorLastName><Year><FirstTwoContentWords>`, e.g. `Vaswani2017AttentionAll`; collisions get `a`, `b`, …; a key, once used in a paper, never changes.
- **Entry types:** `@inproceedings` with `booktitle` for conference and workshop papers; `@article` with `journal` for journals; arXiv-only papers are `@article` with `journal = {arXiv preprint arXiv:<id>}` plus `eprint` and `archivePrefix`.
- **Titles** are wrapped in an extra pair of braces (`{{...}}`) so the style can't lowercase acronyms.
- **Special characters** `& % _ #` are escaped. Non-ASCII author names stay as UTF-8 (all supported venue templates use `inputenc`/`fontenc` or LuaLaTeX); fall back to LaTeX accents only if the template fails to compile.
- **Never hand-write an entry** for a paper that isn't in `registry.json`. To fix metadata, fix the registry and rebuild.
- **`citation_map.json`** is what writing modes read to describe a paper: they write only what its abstract or the user's notes support.

## Optional third sources

Semantic Scholar (`search.py s2`) works without a key but is often rate-limited; set `S2_API_KEY` if the user has one. OpenAlex (`search.py openalex`) works without a key on a shared daily budget; `OPENALEX_API_KEY` raises it. Both are optional: Crossref + arXiv is the required pair, and a reachable OpenAlex or publisher page may stand in for an unreachable arXiv.

If a citation-checking skill is installed (see [interop.md](interop.md)), run it on `refs.bib` as an extra pass. It never replaces the lookup above.
