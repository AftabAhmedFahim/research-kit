# dataset: Bengali and low-resource checklist

For datasets in Bengali (and, with the script details swapped, other Indic or low-resource languages). Every count goes to `<data_dir>/stats.json` before it is quoted (see [../../shared/grounding.md](../../shared/grounding.md)). The code is standard-library Python, tested; run it with `python -X utf8` on Windows.

## 1. Unicode normalization: pick one form and apply it everywhere

- Apply `unicodedata.normalize("NFC", s)` to the data **and** to every lexicon, label list, stop-word list and query you compare against it. Mismatched forms make identical-looking words unequal.
- What NFC does to Bengali (checked against Python's Unicode 15 tables):
  - It **composes** the two-part vowel signs: ে + া (U+09C7 U+09BE) → ো U+09CB, and ে + ৗ (U+09C7 U+09D7) → ৌ U+09CC.
  - It **decomposes** the nukta letters, because they are composition exclusions: ড় U+09DC → ড U+09A1 + ় U+09BC, ঢ় U+09DD → ঢ U+09A2 + U+09BC, য় U+09DF → য U+09AF + U+09BC. No standard normalization form (NFC, NFD, NFKC, NFKD) ever outputs the single code points U+09DC, U+09DD or U+09DF.
- So the canonical NFC form of these letters is base + nukta. Keep it that way. If a downstream tool insists on the precomposed letters, map them back with your own table as the very last step, never re-normalize afterwards, and document it.
- Normalization changes string lengths (ড় is 2 code points after NFC). Normalize **before** annotating spans, or recompute span offsets after normalizing; never mix the two.
- NFC leaves these alone, so decide and document a policy:
  - ZWJ / ZWNJ (U+200D / U+200C): they change how conjuncts render (e.g. র‍্য). Don't strip them blindly; count them and decide.
  - Legacy khanda-ta: ত + hasanta + ZWJ (U+09A4 U+09CD U+200D) → ৎ U+09CE.
  - Danda: a typed `|` after Bengali text → । U+0964 (and ॥ U+0965 for the double danda).
  - Digits: keep Bengali digits ০-৯ or map them to ASCII; say which, and keep the PII regexes working on both.

```python
import re, unicodedata

def normalize_bn(s, danda=True):
    """NFC plus documented Bengali fixes. Apply the same function to data, lexicons and queries."""
    s = unicodedata.normalize("NFC", s)       # ড় ঢ় য় (U+09DC/09DD/09DF) become base + nukta U+09BC
    s = s.replace("ত্‍", "ৎ")   # legacy khanda-ta (ত + hasanta + ZWJ) -> ৎ
    if danda:                                  # a typed "|" after Bengali text -> danda U+0964
        s = re.sub(r"(?<=[ঀ-৿])\s*\|", "।", s)
    return s
```

## 2. Script variants and encoding problems

- **Legacy-font mojibake:** text typed with Bijoy or another ASCII-based Bengali font shows up as Latin gibberish (e.g. "Avwg" for আমি). Flag "Bengali" items with a high Latin share for manual review; convert them with a Bijoy-to-Unicode converter only if one is validated on a sample, else drop them and count them.
- **Assamese** shares the Unicode block. ৰ U+09F0 and ৱ U+09F1 are Assamese letters; flag items that contain them.
- **Register:** tag sadhu bhasha (formal, older) vs cholito bhasha (standard colloquial) when both occur; they differ in verb and pronoun forms.
- **Spelling variants:** Bangladesh and West Bengal spellings differ for some words, and older spellings persist online. Don't "correct" them in `text_original`; decide whether a spelling map belongs in `text_normalized`.

## 3. Banglish (romanized Bengali) and transliteration

- Tag every item's script by the share of Bengali-block characters among letters:

```python
def script_tag(s, mixed=0.2):
    """Beng / Latn / mixed / none, by the share of Bengali-block characters among letters."""
    bn = sum("ঀ" <= c <= "৿" for c in s)
    la = sum(c.isascii() and c.isalpha() for c in s)
    if bn + la == 0:
        return "none"
    r = bn / (bn + la)
    return "Beng" if r >= 1 - mixed else "Latn" if r <= mixed else "mixed"
```

- A `Latn` item may be Banglish or English: check a sample by hand, or use a language-ID model and record which one.
- Keep `text_original` next to `text_normalized` in the release. If you transliterate Banglish into Bengali script, record the tool and version, and measure its character error rate on a hand-transliterated sample (e.g. 100 items) before trusting it.
- Report the count per script tag per split; models often fail on the minority script.

## 4. Tokenizer coverage

For each candidate model's tokenizer, on a held-out sample (e.g. 1,000 items, fixed seed), report:
- **fertility**: tokens per whitespace word (lower is better; compare with an English sample of similar size if useful);
- **UNK rate**: share of tokens that are the unknown token (WordPiece and some SentencePiece models);
- **byte-fallback rate**: share of `<0xNN>` byte tokens (SentencePiece with byte fallback). Byte-level BPE models never produce UNK, so fertility is the number that matters for them.

```python
import re
from transformers import AutoTokenizer    # optional dependency: pip install transformers

def coverage(name, texts):
    tok = AutoTokenizer.from_pretrained(name)
    words = n_tok = unk = byte = 0
    for t in texts:
        ids = tok(t, add_special_tokens=False)["input_ids"]
        pieces = tok.convert_ids_to_tokens(ids)
        words += len(t.split())
        n_tok += len(ids)
        if tok.unk_token_id is not None:
            unk += sum(i == tok.unk_token_id for i in ids)
        byte += sum(bool(re.fullmatch(r"<0x[0-9A-Fa-f]{2}>", p)) for p in pieces)
    return {"tokenizer": name, "items": len(texts), "fertility": n_tok / max(words, 1),
            "unk_rate": unk / max(n_tok, 1), "byte_fallback_rate": byte / max(n_tok, 1)}
```

Run it on normalized text (the form the model will see), and once on `text_original` if the two differ: a tokenizer trained on precomposed nukta letters may split NFC text differently.

## 5. Dialect and source balance

- Record a region or dialect field when the data has one: standard colloquial, Chittagonian, Sylheti, Noakhali, Barishal, Rangpur, and others the data contains; Bangladesh vs West Bengal. Chittagonian and Sylheti are often treated as separate languages with their own ISO 639-3 codes (`ctg`, `syl`; verify before putting them in the card's `language` list).
- Report counts per dialect, per source and per split. Stratify the splits by dialect when it matters, and report metrics per dialect later (`experiment` mode).
- Flag any cell with fewer than about 30 test items as too small for a per-dialect claim.
- Say in the datasheet which dialects and sources are missing or thin; the card's Limitations section repeats it.

## 6. Low-resource reminders

- Small data: a larger test set, or repeated splits with the spread reported, beats one tiny test set.
- Machine-translated items (from English datasets) are labelled as such in a column; never mix them silently with native text.
- Annotators should be fluent in the dialects they label; record their dialect coverage (without names).
