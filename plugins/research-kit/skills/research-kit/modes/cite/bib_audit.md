# cite: bibliography audit rules

Used by steps 1-5 of [../cite.md](../cite.md). The verification procedure itself is in [../../shared/citations.md](../../shared/citations.md); this file says how to judge what a lookup returns against what the `.bib` claims.

## What counts as cited

- A key is cited if it appears in any citation command in a `.tex` file the paper builds from: `\cite`, `\citep`, `\citet`, `\citealp`, `\citeauthor`, `\citeyear`, `\Citet`, `\parencite`, `\textcite`, `\autocite`, `\footcite` (with or without `*` and up to two optional `[...]` arguments), plus `\nocite{...}`. `po_tools.py keys` covers all of these except `\nocite`; check that one by hand.
- `\nocite{*}` renders every `.bib` entry: then every entry is audited as cited.
- Comments don't count: a `%` that is not `\%` starts a comment. A `%` inside a `\url{...}` or `\href{...}` is part of the URL, not a comment.
- Skip `verbatim`, `lstlisting` and `minted` blocks: a key-like string there is code.
- Optional-argument text (`\citep[see][p.~4]{Key}`) is not a key.
- With a `main.bbl`, compare the set of keys in it with the cited set; equal counts don't prove equal sets.
- Markdown drafts use `[@Key]` and `[@A; @B]`; `po_tools.py keys` reads those too.

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/citation-audit/SKILL.md (MIT) -->
## Verdict per entry

| Verdict | Meaning | Applied |
|---|---|---|
| `KEEP` | The paper exists, the metadata matches, and it supports every use checked | nothing to do |
| `FIX` | Real paper, wrong or incomplete metadata (authors, year, venue, DOI, pages), or an arXiv entry with a confirmed published version | automatically, in the registry (step 4) |
| `REPLACE` | Real paper, but cited for something it doesn't say; another verified paper does | only after the user's yes |
| `REMOVE` | Cannot be found anywhere, or cannot support any of its uses | only after the user's yes |
| `UNCERTAIN` | Could not be checked (sources unreachable, page inconclusive) | listed for the user; never guessed |

A real paper cited for the wrong claim is a worse error than a typo in an author's name: the reader is misled about the evidence. Uncited entries get no verdict; they are listed as `prune` (or `check` when a `\todo{}` names them).

## Comparing fields

Compare the `.bib` entry (through its registry record) with the record from a lookup that is the same paper (verified title, matching first author and year; see the merging rule in [../../shared/citations.md](../../shared/citations.md)).

| Field | Equal when | Otherwise |
|---|---|---|
| Title | equal after folding case, braces `{}`, LaTeX accents (`\'e` = `é`), punctuation and whitespace; `po_tools.py match` ≥ 92 | `FIX` if the lookup is clearly the same paper; a title that only extends the other (a tutorial, a workshop version) is a different paper |
| Authors | the ordered list of surnames matches; `and others` after 6+ authors is accepted | a missing, extra or reordered author is `FIX` |
| Year | exact; ±1 is accepted only between a preprint and its published version | `FIX` |
| DOI | exact, case-insensitive; starts with `10.`, no `doi:` or `https://doi.org/` prefix, no trailing period | `FIX` |
| arXiv id | exact, without the version suffix | `FIX` |
| Venue | equal through the alias table below, never by substring (`acl` is inside `naacl`) | `FIX` |

Every `FIX` and `REMOVE` quotes the primary source it rests on (DOI record, arXiv abstract page, proceedings or Anthology page), not another tool's claim.

<!-- adapted from Galaxy-Dawn/claude-scholar@a37613c:skills/citation-verification/references/verification-rules.md (MIT) -->
## Required fields and format

| Entry type | Required |
|---|---|
| `@inproceedings` | author, title, booktitle, year |
| `@article` | author, title, journal, year |
| `@book` | author or editor, title, publisher, year |
| `@misc` | title (plus url and an access date for web sources) |

Also check: a 4-digit year no later than next year; one author-name format throughout; one name per venue throughout; no two keys for the same paper (same DOI, or `po_tools.py match` ≥ 92 on titles). Duplicates are merged in the registry under the key the paper already uses most; the other key's `\cite`s are a paper edit (step 11).

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/citation-crosscheck/scripts/cx_verify.py (MIT); NLP/CV rows added by research-kit -->
## Venue aliases

Two venue strings match only if they fall in the same row. A workshop, Findings, demo, student, companion, symposium or tutorial track is **not** the main venue: "Findings of ACL" ≠ ACL, "ICLR Workshop on X" ≠ ICLR.

| Venue | Also written as |
|---|---|
| NeurIPS | NIPS; Advances in Neural Information Processing Systems |
| ICML | International Conference on Machine Learning; Proceedings of Machine Learning Research (check the volume) |
| ICLR | International Conference on Learning Representations |
| CVPR | IEEE/CVF Conference on Computer Vision and Pattern Recognition |
| ICCV | IEEE/CVF International Conference on Computer Vision |
| ECCV | European Conference on Computer Vision |
| WACV | IEEE/CVF Winter Conference on Applications of Computer Vision |
| BMVC | British Machine Vision Conference |
| ACL | Annual Meeting of the Association for Computational Linguistics |
| NAACL | North American Chapter of the ACL; NAACL-HLT |
| EACL | European Chapter of the ACL |
| EMNLP | Conference on Empirical Methods in Natural Language Processing |
| COLING | International Conference on Computational Linguistics |
| CoNLL | Conference on Computational Natural Language Learning |
| TACL | Transactions of the Association for Computational Linguistics |
| AAAI | AAAI Conference on Artificial Intelligence |
| IJCAI | International Joint Conference on Artificial Intelligence |
| KDD | ACM SIGKDD Conference on Knowledge Discovery and Data Mining |
| WWW | The Web Conference; International World Wide Web Conference |
| SIGIR | International ACM SIGIR Conference on Research and Development in Information Retrieval |
| JMLR | Journal of Machine Learning Research |
| TMLR | Transactions on Machine Learning Research |
| TPAMI | IEEE Transactions on Pattern Analysis and Machine Intelligence |
| IJCV | International Journal of Computer Vision |
| arXiv | CoRR; arXiv preprint; DOI prefix `10.48550/arXiv.` |

Venues not in the table are compared by their full official name; when unsure, `UNCERTAIN` and ask.

## Published version over preprint

For every entry that is arXiv-only, look for a peer-reviewed version (a conference or journal paper with the same title, or a near-identical one with the same authors):

1. `python3 SKILL_DIR/scripts/search.py arxiv "<title>" --max 3 --json`: a `venue` other than `arXiv` is the arXiv `journal_ref`, the authors' own statement of where it was published; `ids.doi` may be the published DOI.
2. `python3 SKILL_DIR/scripts/search.py openalex "<title>" --max 5 --json`: a record whose `venue` is a conference or journal and whose DOI doesn't start with `10.48550`.
3. `python3 SKILL_DIR/scripts/search.py dblp "<title>" --max 5 --json`: a record whose `venue` isn't `CoRR`.
4. Optionally `search.py s2` if reachable.

A candidate is the published version only if `po_tools.py match` gives ≥ 92 against the arXiv title, the first author's surname matches, and its year is the same as or later than the preprint's. Confirm it with `python3 SKILL_DIR/scripts/po_tools.py lookup "<title>" --doi <published DOI>` (`crossref_doi` must be `verified`). Venues without DOIs (NeurIPS, ICLR, ICML/PMLR) are confirmed on the proceedings, PMLR or OpenReview page instead; record that URL in `verified_by`. Wait about 3 s between arXiv calls.

Then update the registry entry: `venue` (the proceedings name, for `booktitle`) or `journal`, `volume`, `pages`, `doi`, the published `year`, `label: "peer-reviewed"`; keep `arxiv_id` (it becomes `eprint`). Keep the arXiv entry instead when nothing is confirmed, when only a workshop version exists and the paper cites the full version, or when the paper cites content that only the preprint has (a later arXiv version, an appendix).

## Known false alarms

- DBLP lags new papers by about two weeks: a recent paper missing from DBLP is not suspicious; use arXiv or OpenAlex.
- NeurIPS and ICLR papers are on OpenReview before the proceedings appear; an OpenReview page is a valid source.
- `and others` after 6 or more authors is normal BibTeX practice.
- A preprint and its published version may differ in year by one and in title by a word or two; this is a `FIX`, not a fabrication.
- Rate limits and 403s are "unreachable", never "not found". An entry is fabricated only when its own DOI or URL is dead and title searches on two sources find nothing.
- `@misc` entries (blog posts, documentation, model cards) are checked against their own URL; record `url` and `accessed: YYYY-MM-DD` in the registry entry. `po_tools.py bib` writes only `@article` and `@inproceedings` entries without a `url` field, so a web source can't be rebuilt from the registry yet: list it in the report under "Needs your decision" (cite the paper behind it instead, or keep it as a `\footnote{\url{...}}`).

## The `check` list

Registry entries count as `check` when their recorded `status` starts with `check`, or when they have no `verified_by`. For each: run `po_tools.py lookup` again (with `--doi` if there is one), and record the result in the entry's `audit` object. Set `status: "verified"` only on a fresh `verified` hit whose first author and year match. Everything else goes in the report's "Needs your decision" list with the title found, its authors and year, the match score and the reason.
