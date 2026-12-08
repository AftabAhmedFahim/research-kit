# polish: invariants, hunks and the apply step

Used by steps 4-8 of [../polish.md](../polish.md). Polish changes prose only; everything listed here must come out of the edit identical, and a helper proves it hunk by hunk.

## What polish may touch

Edit only running prose: sentences in paragraphs, captions, footnotes and list items. Leave these exactly as they are, character for character:

- math: `$...$`, `$$...$$`, `\(...\)`, `\[...\]`, and `equation`, `align`, `gather`, `multline` environments (starred or not);
- every LaTeX command and environment name, and the arguments of `\cite*`, `\ref`, `\cref`, `\eqref`, `\label`, `\includegraphics`, `\url`, `\href`'s target, `\input`/`\include`, and any macro the paper defines (`\method{}`);
- `verbatim`, `lstlisting`, `minted`, `tabular` cells with numbers, `\begin{figure}` options, the preamble and everything after `\bibliography`;
- comments (`%` lines), including `\todo{}` text: a TODO is the authors' note, not prose to polish;
- titles of cited works, quotations, proper names, dataset, model and metric names, and the paper's glossary terms (step 2 of polish.md);
- in Markdown: code spans and blocks, link targets, `[@key]` citations, front matter.

LaTeX dashes are typography, not a tell: keep `--` in ranges (`pp.~3--7`, `2019--2024`) and `---` where the venue style uses it.

## Invariants

For each hunk (a run of changed lines), the helper compares the original and the proposed text:

| Invariant | Compared as | On a difference |
|---|---|---|
| numbers (digits, decimals, `87.4\%`) | multiset | **hard**: hunk refused |
| number words (one ... twelve, twenty, hundred, half, twice, double, single, ...) | multiset, case-folded | **hard** |
| `\cite` keys and Markdown `[@key]` keys | multiset | **hard** |
| `\ref` / `\cref` / `\eqref` / `\label` keys | multiset | **hard** |
| math segments | multiset of exact strings | **hard** |
| LaTeX command names (`\emph`, `\method`, `\textbf`, ...) | multiset | **hard** |
| URLs | multiset | **hard** |
| `%` comments (LaTeX files only) | multiset of exact strings | **hard** |
| glossary terms passed with `--terms` | count per term | **hard** |
| negations (not, no, never, without, cannot, n't, ...) | multiset | **soft**: re-read the hunk |
| hedges (may, might, could, suggest(s), appear(s), likely, approximately, ...) | multiset | **soft** |

A hard difference means the hunk changed something polish must never change: the hunk is reverted to the original (or rewritten so it passes), and listed in `<stem>.changes.md` under "Reverted". A soft difference is allowed only after re-reading the hunk: removing a negation is fine when "not X but Y" became "Y" and the meaning is the same; it is never fine when a claim flipped. Every soft-flagged hunk kept gets one line in `changes.md` saying why the meaning is unchanged; otherwise revert it. If every hunk passes, the whole file passes too.

Idioms count: cutting "one of the most important" fails the number-word check. Rewrite the sentence so "one" survives, or leave it.

## Making the proposed file

- Start from a byte copy of the original (`cp` / `Copy-Item`), then edit the copy in place. Rewriting it from scratch changes line endings and wrapping, and turns the whole file into one hunk.
- Keep the original's line structure: don't re-wrap lines you didn't change. One paragraph per hunk is the goal, so the user can accept or reject edits one at a time.
- Keep one edit category per paragraph where you can; when a paragraph mixes categories, `changes.md` lists the hunk under its main category and names the others.

## The helper

The kit's scripts don't include this check yet. Save the code below as `polish_check.py` in a temporary folder **outside the project** (the session's scratch or temp directory; `/tmp` in the Claude app sandbox), never inside `research/`. Standard library only, Python 3.9+. Pass the same `--terms` to every call.

```
python3 <tmp>/polish_check.py check ORIGINAL PROPOSED --terms "<term1>,<term2>"
python3 <tmp>/polish_check.py apply ORIGINAL PROPOSED PROPOSED --accept passing --terms "..."
python3 <tmp>/polish_check.py diff  ORIGINAL PROPOSED research/polish/<stem>.diff
python3 <tmp>/polish_check.py apply ORIGINAL PROPOSED ORIGINAL --accept H1,H4,H7 --terms "..."
```

- `check` prints one record per hunk (`id`, line ranges, `ok`, `hard`, `soft`) and exits 1 if any hunk has a hard difference.
- `apply ... --accept passing` with the proposed file as output rewrites the proposal keeping only passing hunks (reverting the rest). Hunk IDs are renumbered afterwards, so run `check` again before `diff`.
- `diff` writes a unified diff with zero context lines and one `@@ ... @@ H<n>` hunk per ID, so the IDs in the diff, in `changes.md` and in `apply` always agree. It applies with `patch -p1` or `git apply --unidiff-zero`, but use the helper's `apply`.
- `apply ... --accept <ids>` writes the original with only the listed hunks taken from the proposal. It refuses unknown IDs and any hunk that fails an invariant. `--accept all` applies every hunk (and is refused if any fails).

```python
"""research-kit polish helper (stdlib): hunk IDs, invariant check, diff, apply accepted hunks.

  python3 polish_check.py check ORIGINAL PROPOSED [--terms "A,B"]       exit 1 if a hunk breaks an invariant
  python3 polish_check.py diff  ORIGINAL PROPOSED OUT.diff               unified diff, one @@ hunk per ID
  python3 polish_check.py apply ORIGINAL PROPOSED OUT --accept all|passing|H1,H3 [--terms "A,B"]
"""
import argparse, difflib, json, re, sys
from collections import Counter

NUMWORDS = (r"\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|"
            r"hundred|thousand|million|billion|half|twice|double|triple|single)\b")
HARD = {
    "numbers": r"(?<![A-Za-z\\\d])\d+(?:[.,]\d+)*",
    "number_words": NUMWORDS,
    "cite_keys": r"\\[A-Za-z]*[cC]ite[A-Za-z]*\*?(?:\[[^\]]*\]){0,2}\{([^}]*)\}|\[@([^\]]+)\]",
    "ref_label_keys": r"\\(?:label|[A-Za-z]*ref)\*?\{([^}]*)\}",
    "math": r"\$\$.*?\$\$|\$[^$]+\$|\\\[.*?\\\]|\\\(.*?\\\)|\\begin\{(?:equation|align|gather|multline|math)\*?\}.*?\\end\{[a-z]+\*?\}",
    "macros": r"\\[A-Za-z@]+",
    "urls": r"https?://[^\s}]+",
    "comments": r"(?<!\\)%[^\n]*",
}
SOFT = {"negations": r"\b(?:not|no|never|none|without|cannot|neither|nor)\b|n't\b",
        "hedges": r"\b(?:may|might|could|suggests?|appears?|likely|possibly|approximately|roughly)\b"}


def lines(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.readlines()


def bag(text, pat, latex, flags=re.S):
    if not latex and pat == HARD["comments"]:
        return Counter()
    found = []
    for m in re.finditer(pat, text, flags | re.I if pat in (NUMWORDS, *SOFT.values()) else flags):
        groups = [g for g in m.groups() if g] if m.groups() else []
        items = [k.strip() for g in groups for k in re.split(r"[,;]\s*@?", g)] if groups else [m.group(0)]
        found += [re.sub(r"\s+", " ", i.lower() if pat == NUMWORDS else i) for i in items if i]
    return Counter(found)


def hunks(a, b):
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return [op for op in sm.get_opcodes() if op[0] != "equal"]


def check_hunk(old, new, terms, latex):
    hard, soft = {}, {}
    for name, pat in HARD.items():
        x, y = bag(old, pat, latex), bag(new, pat, latex)
        if x != y:
            hard[name] = {"removed": sorted((x - y).elements()), "added": sorted((y - x).elements())}
    for t in terms:
        if old.count(t) != new.count(t):
            hard.setdefault("terms", {})[t] = [old.count(t), new.count(t)]
    for name, pat in SOFT.items():
        x, y = bag(old, pat, latex), bag(new, pat, latex)
        if x != y:
            soft[name] = {"removed": sorted((x - y).elements()), "added": sorted((y - x).elements())}
    return hard, soft


def report(a, b, terms, latex):
    out = []
    for k, (tag, i1, i2, j1, j2) in enumerate(hunks(a, b), 1):
        hard, soft = check_hunk("".join(a[i1:i2]), "".join(b[j1:j2]), terms, latex)
        out.append({"id": f"H{k}", "original_lines": f"{i1 + 1}-{i2}", "proposed_lines": f"{j1 + 1}-{j2}",
                    "ok": not hard, "hard": hard, "soft": soft})
    return out


def write_diff(a, b, name, out):
    rng = lambda s, e: f"{s + 1},{e - s}" if e > s else f"{s},0"
    text = [f"--- a/{name}\n", f"+++ b/{name}\n"]
    for k, (tag, i1, i2, j1, j2) in enumerate(hunks(a, b), 1):
        text.append(f"@@ -{rng(i1, i2)} +{rng(j1, j2)} @@ H{k}\n")
        text += ["-" + (l if l.endswith("\n") else l + "\n\\ No newline at end of file\n") for l in a[i1:i2]]
        text += ["+" + (l if l.endswith("\n") else l + "\n\\ No newline at end of file\n") for l in b[j1:j2]]
    with open(out, "w", encoding="utf-8", newline="") as f:
        f.writelines(text)


def apply(a, b, accept):
    result, pos = [], 0
    for k, (tag, i1, i2, j1, j2) in enumerate(hunks(a, b), 1):
        result += a[pos:i1] + (b[j1:j2] if f"H{k}" in accept else a[i1:i2])
        pos = i2
    return result + a[pos:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "diff", "apply"])
    ap.add_argument("original")
    ap.add_argument("proposed")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--accept", default="")
    ap.add_argument("--terms", default="", help="comma-separated glossary terms that must not change")
    args = ap.parse_args()
    a, b = lines(args.original), lines(args.proposed)
    latex = args.original.lower().endswith((".tex", ".bib", ".sty"))
    terms = [t.strip() for t in args.terms.split(",") if t.strip()]
    rep = report(a, b, terms, latex)
    if args.cmd == "check":
        print(json.dumps({"hunks": rep, "failing": [h["id"] for h in rep if not h["ok"]]}, indent=1))
        return 1 if any(not h["ok"] for h in rep) else 0
    if not args.out:
        sys.exit("give an output path")
    if args.cmd == "diff":
        write_diff(a, b, args.original.replace("\\", "/"), args.out)
        print(f"{len(rep)} hunks -> {args.out}")
        return 0
    ids = {h["id"] for h in rep} if args.accept == "all" else (
        {h["id"] for h in rep if h["ok"]} if args.accept == "passing" else set(args.accept.replace(" ", "").split(",")))
    unknown = sorted(ids - {h["id"] for h in rep})
    if unknown:
        sys.exit(f"unknown hunk ids: {unknown}")
    unsafe = sorted(i for i in ids if any(h["id"] == i and not h["ok"] for h in rep))
    if unsafe:
        sys.exit(f"refusing: {unsafe} break an invariant; fix or drop them first")
    with open(args.out, "w", encoding="utf-8", newline="") as f:
        f.writelines(apply(a, b, ids))
    print(f"applied {sorted(ids, key=lambda s: int(s[1:]))} -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```
