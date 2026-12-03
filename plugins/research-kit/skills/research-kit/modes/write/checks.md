# write: pre-submission checks and end matter

Run these after `po_tools.py gates` passes. Every item comes from the guidelines you wrote in Setup; anything the CFP doesn't settle is marked `TODO(research-kit): verify` for the user.

## End matter by venue (verify against the current CFP)

| Venue family | What to add | Counts toward the page limit? |
|---|---|---|
| ACL / ARR / EMNLP / NAACL | `\section*{Limitations}` after the Conclusion, before the references; the Responsible NLP checklist is filled in the submission form | No (verify) |
| ICLR | Optional ethics statement and reproducibility statement before the references, at most 1 page each; an LLM-use disclosure if the venue requires it | No (verify) |
| NeurIPS | The paper checklist after the references and appendix: fetch the official current checklist; answer each item Yes / No / NA with a 1-2 sentence justification that points to a section, using only facts from the log | No (verify) |
| ICML, CVPR, AAAI, IEEE, others | Whatever the CFP lists (impact statement, ethics, reproducibility) | Read the CFP |

Never answer a checklist item "Yes" without a pointer to where the paper shows it. "No" or "NA" with an honest justification is better than an unsupported "Yes".

## Contribution bullets

- The Introduction ends with 2-4 numbered contributions.
- Each one is specific and falsifiable ("reduces trainable parameters by 99.7% at a 0.5-point macro-F1 cost", not "an efficient method").
- Each one has a `\cref{}` to the section, table or figure that supports it. Check with: `grep -n "\\\\item" research/paper/main.tex` and read the bullets.

## Reporting completeness (from the log only)

The paper states, or the user is asked about:
- number of runs or seeds per number, and what error bars mean (SD, SE or CI)
- hyperparameter ranges searched and how final values were chosen (on which split)
- data splits, sizes and versions; preprocessing
- compute: GPU type and count, hours
- code, data and model availability: only what the user confirms

## Blind-review sweep (submission only)

- `po_tools.py gates` shows no `anonymity_flags` and no `review_mode_flags`.
- `pdfinfo research/paper/main.pdf`: Author, Title, Creator and Producer fields carry no names or usernames. If they do, add `\hypersetup{pdfauthor={},pdfcreator={}}` or clear them as the template allows.
- Figure files: no names, usernames or institution names in file names or embedded metadata; no screenshots that show a username, path or logo.
- No leftover LaTeX comments that identify the authors (they ship with the source on arXiv and in some submission systems).
- Links: only anonymous ones (e.g. an anonymized repository), if the venue allows links at all.
- No acknowledgements, grant numbers or "our previous work"; self-citations in the third person.
- On a resubmission, no mention of the earlier submission or its reviews.

## Fonts and format

- `pdffonts research/paper/main.pdf`: every font shows `yes` under `emb` (ACL requires all fonts embedded; most venues do). Matplotlib figures need `pdf.fonttype: 42`.
- Paper size and margins match the template (A4 for ACL, US Letter for most others); never shrink margins or fonts to fit.
- The abstract meets the word limit; the title has no unexplained acronyms.

## Before handing over

- Every `\todo{}` is listed for the user.
- The claim ledger (`claims.md`) has no claim without evidence that still appears in the paper as a plain sentence.
- `research/refs.bib` and `research/paper/references.bib` are identical (`cp` again if `cite` changed `refs.bib`).
