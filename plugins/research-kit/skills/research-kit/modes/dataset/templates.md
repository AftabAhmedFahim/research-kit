# dataset: templates for guidelines, datasheet and card

Fill these from the steps in `modes/dataset.md`. Every count names the file it came from (e.g. `(stats.json: n_test)`); every unknown answer stays `TODO(research-kit): ...`. Rules: [../../shared/grounding.md](../../shared/grounding.md). Dates are absolute.

## `guidelines.md` skeleton

```markdown
# Annotation guidelines: <pretty name> (v<N>, YYYY-MM-DD)

## Task
Unit: <post | sentence | span | image | region>. Input: ... Output: ...

## Labels
| label | definition (one line) | examples | near-miss (not this label) |
|---|---|---|---|

## Decision procedure
1. Is the item readable and in scope? If not: <label or skip rule>.
2. ... (ordered questions; "if A and B both apply, choose A")

## Hard cases
- Sarcasm / quotes / reported speech: ...
- Mixed language or Banglish: ...
- Unsure: use `unsure`; never guess.

## Annotator welfare
Content warning. You may stop at any time. Contact: <person>.

## Pilot and agreement (filled after each pilot round)
| round | date | items | annotators | statistic | value | per-label | source file |
|---|---|---|---|---|---|---|---|
Convention used: <e.g. Landis-Koch; target ≥ 0.6 before scaling>.
Changes made after this round: ...

## Adjudication
<majority vote | third annotator | expert> decides; ties: ...
```

## `datasheet.md` questions

Answer each question in 1-3 sentences. Structure after Gebru et al., "Datasheets for Datasets" (verify the reference with `po_tools.py lookup` before citing it); the questions are written fresh.

**Motivation**
- Why was the dataset made, and which task or gap does it address?
- Who made it, and who funded it? (author-owned facts: ask; never fill in)

**Composition**
- What is one instance? How many are there in total and per split? (from `stats.json`)
- Is it a sample of a larger set? How was the sample drawn, and is it representative of what?
- What does each instance contain (raw text, normalized text, labels, metadata fields)?
- Is any information missing from instances, and why?
- Which relationships between instances exist (same author, thread, source), and how do the splits respect them?
- Errors, noise, redundancies: label noise estimates, duplicates removed (counts).
- Does it rely on external resources (URLs, tweets by id)? Are they archived? Can they disappear?
- Does it contain confidential data, or content that is offensive, insulting or threatening? Give a content warning if so.
- Does it identify people, directly or indirectly? Which PII was removed, how, and what residual rate did the audit find (sample size)?
- Does it contain sensitive attributes (religion, ethnicity, caste, political views, health, sexual orientation, precise location)? Are they labelled, inferable, or absent?
- Languages, scripts, dialects and registers, with counts per value.

**Collection process**
- How was the data acquired (API, scraping, crowd work, recording)? Over what time frame?
- Source table: source, URL, license (SPDX), terms of service, what is redistributed, consent basis.
- Who collected it, and how were they paid or credited?
- Was there an ethics review or IRB? Were the people involved told, and did they consent? Can they withdraw?

**Preprocessing, cleaning and labeling**
- Normalization (form and policy, e.g. NFC plus the nukta, ZWJ/ZWNJ and digit rules), filters with thresholds and counts, deduplication method and counts.
- Who labelled, with what guidelines (link), what training, what pay; agreement (statistic, value, n); adjudication.
- Is the raw data kept? Is the preprocessing code released?

**Uses**
- Tasks it has been used for (only real, logged uses).
- Uses it is suited to, and uses to avoid (e.g. profiling individuals, deciding about people, any surveillance use).
- Anything about its composition or collection that could cause unfair treatment of a group if used naively.

**Distribution**
- Where and how is it distributed (Hub repo, Kaggle, on request)? Since when?
- License, and any third-party restrictions inherited from sources.
- Export controls or other regulatory limits, if any.

**Maintenance**
- Who maintains it and how to contact them.
- Versioning: how errors are reported and fixed (erratum policy), how versions are tagged, whether old versions stay available.
- Can others contribute? How are contributions checked?

## `card.md` (Hugging Face dataset card)

Check the field names against the current Hub dataset-card spec and against a known card (`hf datasets card <known-id> --metadata`) before uploading. Remove the comments.

```markdown
---
pretty_name: <Pretty Name>
license: cc-by-4.0                 # Hub license id; "other" plus license_name/license_link if none fits
language:
- bn                               # ISO 639-1 codes
task_categories:
- text-classification
task_ids:
- sentiment-classification         # optional; must be a valid id for the category
size_categories:
- 1K<n<10K                         # n<1K, 1K<n<10K, 10K<n<100K, 100K<n<1M, ...
annotations_creators:
- expert-generated                 # crowdsourced | expert-generated | found | machine-generated | no-annotation
language_creators:
- found
multilinguality:
- monolingual
source_datasets:
- original
tags:
- bengali
configs:
- config_name: default
  data_files:
  - split: train
    path: data/train.parquet
  - split: validation
    path: data/validation.parquet
  - split: test
    path: data/test.parquet
---

# Dataset Card for <Pretty Name>

## Dataset Summary
One paragraph: what, in which language(s), how many items (from stats.json), for which task.

## Dataset Details
- Curated by / contact: (author-owned; ask)
- Language(s): Bengali (`bn`), scripts and dialects with counts
- License: <id>, plus inherited source restrictions
- Paper: <arXiv URL, verified> (the Hub links them)

## Uses
### Direct use
### Out-of-scope use

## Dataset Structure
Fields (name, type, meaning), splits with sizes, split unit and seed (see splits.md), leakage-check counts.

## Dataset Creation
### Curation rationale
### Source data (collection and processing; who produced the source data)
### Annotations (process, guidelines link, annotators, agreement with n)
### Personal and sensitive information (PII removed, method, residual rate with sample size)

## Bias, Risks, and Limitations
Dialect and source skew, label noise, known failure cases, content warning.

## Recommendations

## Citation
BibTeX for the dataset paper, only if verified; otherwise TODO(research-kit).

## Dataset Card Contact
```

A card is incomplete until it states the license, the splits and the provenance.
