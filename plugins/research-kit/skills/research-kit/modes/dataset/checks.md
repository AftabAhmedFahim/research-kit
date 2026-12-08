# dataset: helper code and commands

Standard-library Python 3.9+, tested on toy data (the agreement functions reproduce published reference values: nominal α = 0.743 on Krippendorff's 2011 worked example, Fleiss' κ = 0.210 on the classic 10-item, 14-rater table). Save each block the user needs as a file in `<data_dir>/tools/`, run it there, and write its counts to `<data_dir>/stats.json`. On Windows run with `python -X utf8`. Rules for using the results: [../../shared/grounding.md](../../shared/grounding.md).

## PII detection and redaction

Regexes catch the structured kinds only. Names, nicknames, addresses and locations need an NER pass (if a model exists for the language) plus manual review.

```python
import re

BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")   # same length, so spans line up
PII_PATTERNS = [   # order matters: emails before @handles
    ("EMAIL",   re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")),
    ("URL",     re.compile(r"(?:https?://|www\.)\S+", re.I)),
    ("HANDLE",  re.compile(r"(?<![\w@])@\w{2,}")),
    # Bangladeshi mobile: +880 1XXXXXXXXX or 01XXXXXXXXX; add patterns for other countries
    ("PHONE",   re.compile(r"(?<![0-9])(?:\+?880[-\s]?|0)1[3-9][0-9]{2}[-\s]?[0-9]{6}(?![0-9])")),
    # national-ID-like digit runs (10, 13 or 17 digits); verify the formats for your country
    ("ID_LIKE", re.compile(r"(?<![0-9])(?:[0-9]{17}|[0-9]{13}|[0-9]{10})(?![0-9])")),
]

def find_pii(text):
    """Return [(type, start, end)] for candidate PII. Bengali digits are matched too."""
    probe = text.translate(BN_DIGITS)
    hits, taken = [], []
    for kind, pat in PII_PATTERNS:
        for m in pat.finditer(probe):
            if any(s < m.end() and m.start() < e for s, e in taken):
                continue                  # already covered by an earlier pattern
            hits.append((kind, m.start(), m.end()))
            taken.append((m.start(), m.end()))
    return sorted(hits, key=lambda h: h[1])

def redact(text):
    """Replace each hit with a typed tag; return (new_text, log rows without the PII)."""
    out, last, log = [], 0, []
    for kind, s, e in find_pii(text):
        out += [text[last:s], f"<{kind}>"]
        log.append({"type": kind, "start": s, "end": e, "length": e - s})
        last = e
    out.append(text[last:])
    return "".join(out), log
```

- Each log row gets the item id and field added, then goes to `<data_dir>/pii_log.jsonl`. The log never holds the matched text.
- `[0-9]` is used on purpose: Python's `\d` also matches Bengali digits, which would hide the translation step.
- Expect false positives (order numbers, years in long digit runs). The manual review decides; record false-positive counts too.
- Keyed hash for user ids (the salt stays private, outside the release):
  ```python
  import hashlib, hmac
  def pseudonym(user_id, salt: bytes):
      return hmac.new(salt, user_id.encode("utf-8"), hashlib.sha256).hexdigest()[:16]
  ```
- Audit: draw a fixed-seed random sample (`random.Random(13).sample(ids, 200)`), have a person read the redacted text, and report `residual PII rate = items with missed PII / items read` with the sample size.

## Exact and near duplicates (within a set and across splits)

```python
import hashlib, unicodedata
from collections import defaultdict, Counter

def norm(s):
    return " ".join(unicodedata.normalize("NFC", s).casefold().split())

def exact_key(s):
    return hashlib.sha256(norm(s).encode("utf-8")).hexdigest()

def shingles(s, k=5):
    s = norm(s)
    return {s[i:i + k] for i in range(max(1, len(s) - k + 1))}

def cross_split_near_dups(train, test, threshold=0.8, k=5):
    """train, test: dict id -> text. Yields (test_id, train_id, jaccard) at or above threshold.
    Exact Jaccard via an inverted index; fine up to roughly 10^5 short texts."""
    index, sizes = defaultdict(list), {}
    for tid, text in train.items():
        sh = shingles(text, k)
        sizes[tid] = len(sh)
        for g in sh:
            index[g].append(tid)
    for qid, text in test.items():
        sh = shingles(text, k)
        shared = Counter(tid for g in sh for tid in index.get(g, ()))
        for tid, inter in shared.items():
            j = inter / (len(sh) + sizes[tid] - inter)
            if j >= threshold:
                yield qid, tid, round(j, 3)
```

- Within one set, pass the same dict as `train` and `test` and skip pairs with `qid == tid`.
- Run test↔train and validation↔train; write every pair to a file and the counts to `stats.json`.
- Above about 10^5 items, use MinHash with LSH (e.g. the `datasketch` package at Jaccard 0.8; NeMo Curator defaults to 260 hash functions in 20 buckets) and spot-check its pairs with the exact function above.
- Group leakage: `len(set(groups[train_ids]) & set(groups[test_ids]))` must be 0 for a group split. Time leakage: `max(train dates) < min(test dates)`.

## Agreement

```python
from collections import Counter
from itertools import permutations

def cohen_kappa(a, b):
    """Cohen's kappa for two annotators who labelled the same items (lists of labels)."""
    assert len(a) == len(b) and a, "same items, same order"
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in ca) / (n * n)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)

def fleiss_kappa(rows):
    """Fleiss' kappa. rows: one list of labels per item, same number of raters per item."""
    m = len(rows[0])
    assert m >= 2 and all(len(r) == m for r in rows), "fixed number of raters per item"
    N, totals, p_bar = len(rows), Counter(), 0.0
    for r in rows:
        c = Counter(r)
        totals.update(c)
        p_bar += (sum(v * v for v in c.values()) - m) / (m * (m - 1))
    p_bar /= N
    pe = sum((v / (N * m)) ** 2 for v in totals.values())
    return 1.0 if pe == 1 else (p_bar - pe) / (1 - pe)

def krippendorff_alpha_nominal(units):
    """Nominal Krippendorff's alpha. units: one list of labels per item; None = missing."""
    o = Counter()                                   # coincidence matrix
    for u in units:
        vals = [v for v in u if v is not None]
        if len(vals) < 2:
            continue                                # unpairable item
        for c, k in permutations(vals, 2):
            o[(c, k)] += 1 / (len(vals) - 1)
    n_c = Counter()
    for (c, _), w in o.items():
        n_c[c] += w
    n = sum(n_c.values())
    d_o = sum(w for (c, k), w in o.items() if c != k)
    d_e = sum(n_c[c] * n_c[k] for c in n_c for k in n_c if c != k) / (n - 1)
    return 1.0 if d_e == 0 else 1 - d_o / d_e
```

- Per-label agreement: recompute Cohen's κ on the binary "label L vs not L" version of each annotator's labels.
- Ordinal or interval labels: use a weighted κ (`sklearn.metrics.cohen_kappa_score(a, b, weights="quadratic")`) or α at the right level (`krippendorff.alpha(reliability_data=..., level_of_measurement="ordinal")`; TODO(research-kit): verify the package API before use).
- Report: statistic, value, n items, n annotators, and the convention used to judge it. A κ is a summary of this pilot, not a guarantee about the full set.

## Inspect a Hub dataset (read-only)

<!-- adapted from huggingface/skills@6d0f085:skills/huggingface-datasets/SKILL.md (Apache-2.0), modified -->
Before reusing a dataset from the Hub, look before you download. Dataset Viewer API, in order (`https://datasets-server.huggingface.co/<endpoint>?dataset=<id>`, plus `&config=<c>&split=<s>` where needed):
1. `/is-valid`: can the viewer read it?
2. `/splits`: configs and splits.
3. `/first-rows`: a sample of each split.
4. `/rows` with `offset` and `length` (at most 100 per page) for more.
5. `/size` and `/statistics`: row counts and column statistics.
6. `hf datasets card <id> --metadata`: the license and the rest of the card's YAML.
Gated or private datasets need the user's own `Authorization: Bearer $HF_TOKEN` header, set in their shell.

## Publish with the `hf` CLI (verify with `hf --help`)

Install with `pip install -U huggingface_hub`. The reference below was written for huggingface_hub 2.x; older releases spell `--type` as `--repo-type`. Show every write command to the user and wait for an explicit yes before running it.

<!-- adapted from huggingface/skills@6d0f085:skills/hf-cli/SKILL.md (Apache-2.0), modified: subset, private-first, confirmation gate added -->
```
hf version
hf auth login                          # the user runs this; token from huggingface.co/settings/tokens
hf auth whoami                         # confirm the account before any write
hf repos create <ns>/<name> --type dataset --private --exist-ok
hf upload <ns>/<name> <data_dir>/release --type dataset --commit-message "v1.0: initial release"
hf repos tag create <ns>/<name> v1.0 --type dataset
hf datasets info <ns>/<name>
hf repos settings <ns>/<name> --type dataset --public       # only after a separate yes
hf repos settings <ns>/<name> --type dataset --gated manual # alternative to public
```

- Never run `hf auth token` (it prints the token) and never pass `--token` on the command line where it lands in shell history; `HF_TOKEN` in the user's own environment is the fallback.
- The release folder holds only what may be public; if it holds anything else, add `--include` / `--exclude` patterns. For a change others should review, add `--create-pr`.
- After upload, check that `https://datasets-server.huggingface.co/parquet?dataset=<ns>/<name>` lists the split files (private repos need the user's token) and that the card renders.
- A Kaggle mirror follows the same rule: private unless the user asks; new versions with `kaggle datasets version -p <dir> -m "<notes>"` (verify with `kaggle --help`).
