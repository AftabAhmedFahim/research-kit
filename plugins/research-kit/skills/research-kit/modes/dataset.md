# dataset: design, document and publish a dataset

Take a dataset from idea to release: scope and label schema, source and license checks, PII removal, annotation guidelines with a measured agreement, leakage-checked splits, a datasheet, a Hugging Face dataset card, and an upload that happens only after the user says yes.

## Use when

- "We're building a Bengali hate-speech dataset from Facebook comments. Help us design the labels and guidelines."
- "Write a datasheet and a Hugging Face card for our dataset."
- "Check our train/test split for leakage and near-duplicates."
- "Our two annotators disagree a lot. How do we measure agreement and fix the guidelines?"
- "Publish our dataset to the Hub, private first."
- "Is it OK to scrape news sites for a summarization corpus? What licenses do we need?"

## Inputs

Read first, if present:
- [../shared/grounding.md](../shared/grounding.md) (always). Every count in the datasheet and the card comes from a computed file, never typed in.
- `research/brief.md`: task, languages, venue, deadline.
- `research/datasets/<name>/`: earlier drafts. Extend them; never start over silently.
- The data itself, wherever the user keeps it (below: `<data_dir>`, e.g. `data/<name>/`). Read samples; never upload or paste raw data anywhere.

Ask once, only for what's missing:
1. **Name and task**: a short slug for `<name>`, and the task in one sentence (input → output).
2. **Sources**: where the text, images or audio come from (URLs, platforms, existing datasets), and how it was or will be collected (API, scraping, crowd workers, the team).
3. **People**: are there human subjects (authors of posts, speakers, annotators)? Is there consent, an IRB or ethics approval, or a reason none is needed?
4. **Annotation**: who labels (team, students, crowd), how many per item, and the budget.
5. **Release plan**: public, gated or private; intended license; Hugging Face namespace (user or org).

If the user only wants one piece (a card, a split check, κ), do that step and its gates; skip the rest.

## Steps

All helper code (stdlib Python 3.9+, tested; pandas/numpy optional) is in [dataset/checks.md](dataset/checks.md). Save each helper the user runs as a file in `<data_dir>/tools/` so every count can be regenerated, and write every count to `<data_dir>/stats.json` (or another file named in the output) before quoting it.

1. **Scope and label schema** → the top of `research/datasets/<name>/guidelines.md`.
   - Task definition: unit of annotation (post, sentence, span, image, region), input, output.
   - Label set: each label with a one-line definition, 2+ positive examples, 1+ near-miss negative example, and its edge cases. Examples come from the user's data or are marked `SYNTHETIC EXAMPLE: not real results.`
   - An explicit `unsure` / `other` policy, a label hierarchy if any, and multi-label vs single-label.
   - Out of scope: what will not be labelled and why.
   Show the schema to the user and get a yes before anyone annotates.

2. **Sources, licenses and consent** → a source table in `datasheet.md` (Collection process, Distribution). Per source: URL, how it was collected, license (SPDX id, e.g. `CC-BY-4.0`), terms of service or platform terms, whether the content is about or by people, consent or ethics approval, and what may be redistributed (full text, IDs only, or nothing). Stop and ask the user when:
   - a license is NC or ND, or unknown: redistribution may be impossible; offer IDs-plus-download-script instead of the text;
   - the site's terms or `robots.txt` forbid scraping, or the platform's terms forbid redistribution (common for social media);
   - human-subject data has no consent or ethics basis;
   - the licenses of the sources don't combine into the license the user wants.
   The combined dataset's license is the most restrictive one that every source allows. The user decides; record the decision and the date.
   To reuse an existing Hub dataset, inspect it read-only first (see "Inspect a Hub dataset" in [dataset/checks.md](dataset/checks.md)) and read its license from its card.

3. **Normalize and clean** (in `<data_dir>`, keeping the raw copy untouched):
   - Unicode NFC, and for Bengali or other Indic scripts the rules in [dataset/lowresource.md](dataset/lowresource.md) (nukta letters, ZWJ/ZWNJ, khanda-ta, digits, legacy-font mojibake).
   - Exact duplicates: hash of the normalized text (`exact_key` in checks.md). Near duplicates: character 5-gram Jaccard ≥ 0.8 (sensible range 0.7-0.9; `cross_split_near_dups` works within one set too). Optional semantic dedup by embedding cosine about 0.80-0.85, only for high-value data.
   - Optional filters for scraped text: drop documents whose repeated-line fraction is above 0.3 or whose URL-character ratio is above 0.2.
   - Record every filter that ran, its threshold and how many items it removed, in `stats.json` and later in the datasheet.

4. **Remove PII** (procedure and regexes in [dataset/checks.md](dataset/checks.md)):
   - Detect with regexes: emails, URLs, @handles, phone numbers (including Bangladeshi `+880 1XXXXXXXXX` / `01XXXXXXXXX`), national-ID-like digit runs (10, 13 or 17 digits; TODO(research-kit): verify the ID formats for the country), in both ASCII and Bengali digits.
   - Names, nicknames, addresses and locations: regexes can't find them. Use an NER model for the language if one exists as a first pass, then manual review.
   - Choose per type between a typed tag (`<EMAIL>`, `<PHONE>`, `<PERSON>`) and deleting the item, and record the choice. Replace user IDs with a keyed hash (HMAC with a secret salt that is never released).
   - Log what was removed in `<data_dir>/pii_log.jsonl`: item id, field, type, character offsets and length. **Never the PII itself**, and never in the conversation.
   - Manual audit: a random sample (e.g. 200 items, fixed seed) read by a team member after redaction. Report the residual PII rate (items with missed PII / items read) with the sample size. If it is above zero, fix the patterns and re-run.

5. **Annotation guidelines and a pilot** → `research/datasets/<name>/guidelines.md` (skeleton in [dataset/templates.md](dataset/templates.md)).
   - Guidelines: the schema from step 1, a decision procedure for hard cases ("if A and B both apply, label A"), examples per label, what to do with unreadable, off-topic or mixed-language items, and a content warning plus a stop-anytime rule if annotators will see harmful content.
   - Pilot: 50-100 items, at least two annotators working independently, sampled to cover every label and source.
   - Agreement (code in checks.md): Cohen's κ for exactly 2 annotators; Fleiss' κ when every item has the same number of raters (> 2); Krippendorff's α when ratings are missing or the labels are ordinal (use an interval or ordinal α for ordinal labels, e.g. the `krippendorff` package; TODO(research-kit): verify its API). Report the overall value and per-label agreement, with n items and n annotators.
   - Thresholds are conventions, not guarantees: κ of 0.61-0.80 is "substantial" on the Landis-Koch scale, and many teams aim for κ ≥ 0.6 before scaling up. Below the target, read the disagreements, revise the guidelines and re-pilot on fresh items. Say which convention you used.
   - Adjudication rule: majority vote, or a third annotator or expert decides ties; write down which.

6. **Full annotation.** Keep every annotator's raw label (anonymized annotator ids), the adjudicated label, and a per-item agreement column (or annotator count). Spot-check agreement on a 5-10% overlap during the run. Optionally flag likely label errors with a confident-learning tool (e.g. cleanlab) and re-review those items; record how many changed.

7. **Splits with leakage checks** → `research/datasets/<name>/splits.md`.
   - Choose the split unit: by author, user, thread, source document, recording session or patient when items from one unit are correlated; by time when the model will meet future data; otherwise random. State the reason.
   - Stratify by label (and by dialect, source or domain when they matter). Fix the seed; save the split as files of ids; never regenerate test between experiments.
   - Leakage checks, each with its count from a computed file: exact duplicates across splits; near duplicates test↔train and validation↔train at Jaccard ≥ 0.8 (`cross_split_near_dups`); shared group ids across splits (must be 0 for a group split); for time splits, the latest train date before the earliest test date. Move or drop every test item with a train neighbour, and report the number.
   - Report per split: item count, label distribution, and dialect/source distribution.

8. **Low-resource and Bengali checks** ([dataset/lowresource.md](dataset/lowresource.md)): normalization policy, script tag per item (Bengali / Latin "Banglish" / mixed), transliteration policy, tokenizer coverage (fertility and UNK or byte-fallback rate per candidate tokenizer), and dialect balance. Results go in the datasheet (Composition, Preprocessing) and in `splits.md`.

9. **Datasheet** → `research/datasets/<name>/datasheet.md`, answering every question in [dataset/templates.md](dataset/templates.md) under the seven Datasheets for Datasets sections: Motivation; Composition; Collection process; Preprocessing, cleaning and labeling; Uses; Distribution; Maintenance. Answers come from steps 1-8 and the user; an unknown answer stays `TODO(research-kit): ...`. Include the ethics part of Composition: sensitive attributes (religion, ethnicity, caste, political views, health, sexual orientation, location), offensive content, and anything that identifies people.

10. **Hugging Face card** → `research/datasets/<name>/card.md` (template in [dataset/templates.md](dataset/templates.md)).
    - YAML metadata: `license`, `language` (ISO 639-1, e.g. `bn`), `task_categories`, `size_categories` (from the real count), `pretty_name`, and `configs` pointing at the split files.
    - Card sections: summary, details, uses and out-of-scope uses, structure, creation (sources, annotation, personal information), bias, risks and limitations, citation, contact. It must state at least the license, the splits and the provenance.
    - If there is a paper, put its arXiv URL in the card so the Hub links paper and dataset; verify the paper first with `python3 SKILL_DIR/scripts/po_tools.py lookup "<title>" --year <Y>` (see [../shared/citations.md](../shared/citations.md)). Cite prior datasets the same way.
    - The card is uploaded as `README.md`.

11. **Publish** (only with the user's explicit yes; full command list in [dataset/checks.md](dataset/checks.md)):
    1. Release folder: build `<data_dir>/release/` with the split files (Parquet, CSV or JSONL), `README.md` (a copy of `card.md`) and the license text. Raw data, `pii_log.jsonl`, the salt and annotator identities stay out.
    2. Account: the user runs `hf auth login` themselves (or sets `HF_TOKEN` in their own shell); confirm with `hf auth whoami`. Never ask for, print or store the token, and never run `hf auth token`.
    3. Show the user, before any write: repo id, visibility (private by default), the file list with sizes and the total size, and the exact commands. Ask "Upload these files to `<ns>/<name>` as a private dataset?" and wait for yes. Each later write (visibility change, new version, tag) needs its own yes.
    4. Run `hf repos create`, then `hf upload` (syntax in checks.md; verify with `hf --help`). Then check the Hub page: the card renders, the YAML parses, the Dataset Viewer shows the splits.
    5. Going public or gated is a separate decision, after the user has looked at the private repo.

12. **Report** to the user, briefly:
    - the four file paths;
    - the counts that matter (items per split, PII removed and the residual rate, duplicates removed, agreement), each with its source file;
    - the decisions still open (licenses, consent, visibility) and every `TODO(research-kit)`;
    - the reminder line from grounding.md §7.

## Outputs

- `research/datasets/<name>/guidelines.md`: schema, guidelines, pilot results, agreement, adjudication rule.
- `research/datasets/<name>/splits.md`: split unit and reason, seed, sizes, label and dialect distributions, leakage-check counts.
- `research/datasets/<name>/datasheet.md`: the seven datasheet sections, the source and license table, the PII summary, the low-resource findings.
- `research/datasets/<name>/card.md`: the Hugging Face card (uploaded as `README.md`).
- In the user's `<data_dir>` (outside `research/`), only with the user's go-ahead: `tools/` helpers, `stats.json`, `pii_log.jsonl`, split id files, `release/`.

Raw data is never edited in place, never uploaded without a yes, and never copied into `research/`.

## Quality gates

Before handing back, check each and fix what fails:

- [ ] **Counts trace to files**: every number in `datasheet.md`, `splits.md` and `card.md` (sizes, label counts, κ, duplicates, PII) names the file or command output it came from (grounding §3). None is typed from memory.
- [ ] **Licenses**: every source has a license and terms entry; NC/ND, unknown and no-scraping sources are flagged and the user's decision is recorded; the card's `license` matches the combined license.
- [ ] **PII**: regex pass and manual audit done; residual rate reported with its sample size; `pii_log.jsonl` holds no PII values; the release folder holds no raw data, log or salt.
- [ ] **Agreement**: the statistic fits the design (2 raters / fixed > 2 / missing or ordinal); reported with n items, n annotators and per-label values; the threshold is called a convention.
- [ ] **Splits**: zero shared group ids across group splits; cross-split exact and near-duplicate counts reported; test fixed by saved id files.
- [ ] **Bengali/low-resource**: one normalization form applied to data and lookups alike; script tags and dialect counts reported when relevant.
- [ ] **Datasheet and card**: every section filled or marked `TODO(research-kit)`; uses-to-avoid stated; sensitive attributes addressed; the card's YAML parses (`python -c "import yaml,sys; yaml.safe_load(open(sys.argv[1], encoding='utf-8').read().split('---')[1])" research/datasets/<name>/card.md`, PyYAML optional).
- [ ] **Publish gate**: nothing was uploaded without an explicit yes to the exact repo, visibility and file list; private by default; the token was never seen (grounding §6).
- [ ] **Grounding** §7: one reminder line at the end.

## Hand-offs

- `survey`: find prior datasets for the same task and language before building a new one (and cite them in the card).
- `experiment`: baselines on the new splits; it reads `splits.md` and logs every number with its artifact.
- `kaggle`: hosting the dataset on Kaggle follows the same publish gate (`kaggle datasets create`, private unless the user asks).
- `write`: a dataset paper uses `datasheet.md` and `splits.md`; every count in the paper must still trace to `stats.json` or the experiment log.
- `cite`: audit the card's and the paper's references.
- Interop ([../shared/interop.md](../shared/interop.md)): no specialised dataset skill is listed there; carry on with these steps.

## Environment notes

- **Claude Code:** runs the helpers on the user's machine and can run `hf` with the user's own login after the publish gate. Large data: process in streaming fashion, write counts to `stats.json`, and read only samples into the conversation.
- **Claude app:** works on files the user uploads (keep them small; a sample is enough for guidelines and cards). It can't reach the user's Hugging Face account: it writes the card and prints the upload commands for the user to run. Offer `research/datasets/<name>/` as a download.
- **Other agents:** same as Claude Code; if Python can't run, give the helpers as files for the user to run and say which checks were skipped.
- `hf` comes from `pip install -U huggingface_hub`. Never install it with a pipe-to-shell script. Its subcommands change between releases: every command here is marked "verify with `hf --help`".
- On Windows, run the helpers with `python -X utf8` so Bengali text prints correctly.

## Sources

- `huggingface/skills@6d0f085:skills/hf-cli/SKILL.md` (Apache-2.0): the `hf` auth, repo, upload, tag and card-metadata commands; prefer `HF_TOKEN` and never print the token; private-first repos. The command block in checks.md is marked and modified.
- `huggingface/skills@6d0f085:skills/huggingface-datasets/SKILL.md` (Apache-2.0): the read-only Dataset Viewer sequence (marked, modified) and private-by-default for sensitive uploads.
- `huggingface/skills@6d0f085:skills/huggingface-papers/SKILL.md` (Apache-2.0): a paper URL in the card links paper and dataset.
- `huggingface/skills@6d0f085:apps/quests/03_publish-hub-dataset.md` (Apache-2.0): the card states at least license, splits and provenance.
- `Orchestra-Research/AI-Research-SKILLs@773a529:05-data-processing/nemo-curator/SKILL.md` and `references/deduplication.md` (MIT): exact → fuzzy → semantic dedup and thresholds, PII entity list and tag-vs-delete choice, repeated-line and URL-ratio filters.
- `Orchestra-Research/AI-Research-SKILLs@773a529:10-optimization/ml-training-recipes/SKILL.md`, `references/experiment-loop.md` (MIT): group splits, fixed test files, pre-release checks for leakage, label errors and tokenizer mismatch.
- `NVIDIA/nvidia-kaggle@2b78cf2:skills/nvidia-kaggle-skill/SKILL.md` (MIT): private unless asked, versioned uploads with notes.
- `Galaxy-Dawn/claude-scholar@a37613c:skills/kaggle-learner/references/knowledge/time-series/hms-2024.md` (MIT): release per-item agreement (the idea only; none of its numbers).
- Written fresh: the scope and label schema, the source/license/consent table and stop rules, the PII regexes (Bangladeshi phones, ID-like runs, Bengali digits), keyed hashing, the PII log and audit rate, the agreement plan and the tested κ/α code, the split and leakage procedure and its stdlib near-duplicate code, the datasheet questions, the card YAML template, the publish gate, and the whole Bengali/low-resource section.

Full notes: `docs/dev/sources.md` in the repository.
