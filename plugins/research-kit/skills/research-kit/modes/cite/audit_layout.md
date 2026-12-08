# cite: layout of `research/reviews/cite_audit.md`

Step 13 of [../cite.md](../cite.md) writes this file, always, even when the audit is `BLOCKED` or `NOT_APPLICABLE`. Keep the section order so later runs can be compared. Tables may be long; keep each note to one line.

```markdown
# Citation and claim audit: <paper title>

- Date: YYYY-MM-DD
- Draft: research/paper/main.tex (+ input files audited)
- Scope: full | bib | claims; citation-support depth: key | all
- Research cutoff: YYYY-MM; coverage threshold: 80 %
- Sources reached: crossref ok, arxiv failed:403, openalex ok, dblp ok, s2 skipped
- Overall verdict: PASS | WARN | FAIL | NOT_APPLICABLE | BLOCKED

## Summary
- References: <cited> cited, <never cited> never cited; KEEP <a>, FIX <b> (published-version upgrades <c>), REPLACE <d>, REMOVE <e>, UNCERTAIN <f>
- Claims: <total>; supported <s>, partial <p>, unmapped <u>; coverage <s/total> % (threshold 80 %)
- Numbers: gates flagged <n> decimals; exact <..>, rounding_ok <..>, mismatch <..>, missing evidence <..>
- Cited facts audited: <n>; supported <..>, partially <..>, not supported <..>, cannot verify <..>
- Paper edits: proposed <n>, applied <m> (worklog round <r>), rejected <k>

## Needs your decision
(REPLACE / REMOVE proposals, `check` entries, UNCERTAIN entries, web sources the bib builder can't write, claims left below the gate. One line each, with the reason.)

## References
| Key | Verdict | What changed or why | Primary source |
|---|---|---|---|

## Published-version search
| Key | arXiv id | Published version found | Venue / DOI | Action |
|---|---|---|---|---|

## Never cited
(Keys in refs.bib that the draft doesn't cite: `prune`, or `check` when a \todo names them. Nothing was deleted.)

## Claims
| Id | Where | Claim (short) | Type | Evidence (locator) | Status |
|---|---|---|---|---|---|

## Numbers
| Where | Paper value | Log value (locator) | Status | Note |
|---|---|---|---|---|

Failure modes checked: inflated / best seed / config / run count / relative % / caption / scope, with findings.

## Cited facts
| Claim | Key | Verdict | Locator | Note |
|---|---|---|---|---|

## Gates
(The `po_tools.py gates` JSON summary: cite_keys_missing_from_bib, decimals_not_found_in_log, anonymity_flags, review_mode_flags, page_limit_status.)

## Edits
(For each proposed paper edit: id, claim or key, the diff hunk, accepted or rejected.)

## Hand-offs
(e.g. "citation-check run on 2026-12-03: 2 findings, merged above", or "not installed".)

Check before you use this: verify every claim, number and reference yourself, and disclose AI assistance as your venue, course or competition requires.
```

Rules for filling it:
- Every count in the summary adds up with the tables below it.
- "Primary source" is a DOI, a URL or `lookup: crossref verified (96)`; never "known" or "from memory".
- A source that couldn't be reached is named in the header as `failed:<reason>`, and the entries it left unchecked are `UNCERTAIN`.
- Quotes from sources stay at 25 words or fewer.
