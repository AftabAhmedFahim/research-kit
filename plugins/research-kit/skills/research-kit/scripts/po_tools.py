#!/usr/bin/env python3
"""research-kit paper tools: citation lookup, BibTeX building, LaTeX compile, pre-submission gates.

Usage:
  po_tools.py lookup "<title>" [--year Y] [--cutoff YYYY-MM] [--doi DOI]   Crossref + arXiv, prints JSON
  po_tools.py match "<candidate title>" "<found title>"        fuzzy title ratio 0-100
  po_tools.py bib registry.json OUTDIR [--bib refs.bib]       -> OUTDIR/references.bib, citation_map.json
  po_tools.py compile DIR [main.tex]                           latexmk -> main.pdf, prints issues
  po_tools.py gates DIR main.tex experimental_log.md [--page-limit N] [--camera-ready]
  po_tools.py keys FILE... --bib refs.bib                      cited keys missing from the .bib
  po_tools.py version

Status rule for lookup: title match >= 92 is "verified"; a weaker match (> 70) is
"check: confirm authors/year before using"; no hit means the paper is dropped.

Exit codes: 0 ok, 1 issues found (no verified hit, compile errors, gate flags),
2 error (bad arguments, missing files or tools, every source unreachable).

Standard library only (Python >= 3.9). `compile` needs latexmk; the page check in
`gates` needs pdftotext (poppler-utils or xpdf). Set RESEARCH_KIT_MAILTO to add a
contact address to the User-Agent (Crossref's polite pool).

Adapted from the PaperOrchestra skill seed (google-research/paper-orchestra, Apache-2.0;
citation cross-checking ideas from Ar9av/PaperOrchestra, MIT). See NOTICE.md.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import urllib.parse
import urllib.request
from difflib import SequenceMatcher

VERSION = "0.1.0"
VERIFIED_AT = 92
CANDIDATE_AT = 70
STOP = frozenset({"a", "an", "the", "of", "for", "on", "in", "to", "and", "with", "via", "is", "are",
                  "towards", "toward"})


def _headers():
    ua = f"research-kit/{VERSION} (+https://github.com/AftabAhmedFahim/research-kit)"
    mailto = os.environ.get("RESEARCH_KIT_MAILTO", "").strip()
    if mailto:
        ua += f" mailto:{mailto}"
    return {"User-Agent": ua}


def _read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def _write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


# ------------------------------------------------------------------ matching
def ratio(a, b):
    """Fuzzy title similarity 0-100 on lowercased alphanumerics."""
    def n(s):
        return re.sub(r"[^a-z0-9 ]", "", (s or "").lower()).strip()
    return round(100 * SequenceMatcher(None, n(a), n(b)).ratio())


def before_cutoff(year, month, cutoff):
    """True if (year, month) is strictly before the YYYY-MM cutoff (or either is unknown)."""
    if not cutoff or not year:
        return True
    cy, cm = map(int, cutoff.split("-"))
    return (year, month or 1) < (cy, cm)


# ------------------------------------------------------------------ lookup
def _get(url, timeout=15):
    req = urllib.request.Request(url, headers=_headers())
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def parse_crossref(payload, title, year, cutoff):
    items = json.loads(payload)["message"]["items"]
    best = None
    for it in items:
        t = (it.get("title") or [""])[0]
        dp = (it.get("issued", {}).get("date-parts") or [[None]])[0]
        y, m = (list(dp) + [None, None])[:2]
        if not before_cutoff(y, m, cutoff):
            continue
        raw = ratio(title, t)
        r = raw + (10 if year and y == year else 0)
        if raw > CANDIDATE_AT and (not best or r > best["_rank"]):
            abstract = re.sub(r"<[^>]+>", "", it.get("abstract", "") or "").strip()
            best = {"source": "crossref", "_rank": r, "match": raw, "title": t, "year": y,
                    "authors": [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in it.get("author", [])],
                    "venue": (it.get("container-title") or [""])[0], "doi": it.get("DOI"),
                    "type": it.get("type"), "abstract": abstract}
    return best


def crossref(title, year, cutoff):
    q = urllib.parse.urlencode({"query.bibliographic": title, "rows": 5})
    return parse_crossref(_get("https://api.crossref.org/works?" + q), title, year, cutoff)


def parse_arxiv(xml, title, year, cutoff):
    best = None
    for e in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        tm = re.search(r"<title>(.*?)</title>", e, re.S)
        if not tm:
            continue
        t = " ".join(tm.group(1).split())
        pub = re.search(r"<published>(\d{4})-(\d{2})", e)
        y, m = (int(pub.group(1)), int(pub.group(2))) if pub else (None, None)
        if not before_cutoff(y, m, cutoff):
            continue
        raw = ratio(title, t)
        r = raw + (10 if year and y == year else 0)
        if raw > CANDIDATE_AT and (not best or r > best["_rank"]):
            idm = re.search(r"<id>.*?abs/([^<v]+)", e)
            sm = re.search(r"<summary>(.*?)</summary>", e, re.S)
            best = {"source": "arxiv", "_rank": r, "match": raw, "title": t, "year": y,
                    "authors": [" ".join(a.split()) for a in re.findall(r"<name>(.*?)</name>", e)],
                    "venue": "arXiv", "arxiv_id": idm.group(1) if idm else None,
                    "abstract": " ".join(sm.group(1).split()) if sm else ""}
    return best


def arxiv(title, year, cutoff):
    q = urllib.parse.quote(f'ti:"{title}"')
    return parse_arxiv(_get(f"https://export.arxiv.org/api/query?search_query={q}&max_results=5"),
                       title, year, cutoff)


def parse_crossref_doi(payload, title, year, cutoff):
    """A single /works/{doi} record, scored against the expected title like a search hit."""
    item = json.loads(payload)["message"]
    return parse_crossref(json.dumps({"message": {"items": [item]}}), title, year, cutoff)


def crossref_doi(doi, title, year, cutoff):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi.strip(), safe="/")
    return parse_crossref_doi(_get(url), title, year, cutoff)


def lookup(title, year=None, cutoff=None, sources=None, doi=None):
    """Check a title against Crossref and arXiv (and a known DOI). Never raises on network errors."""
    sources = list(sources or (("crossref", crossref), ("arxiv", arxiv)))
    if doi:
        sources.insert(0, ("crossref_doi", lambda t, y, c: crossref_doi(doi, t, y, c)))
    out = {"query": title, "crossref": None, "arxiv": None, "errors": []}
    if doi:
        out["crossref_doi"] = None
    for name, fn in sources:
        try:
            hit = fn(title, year, cutoff)
            if hit:
                hit.pop("_rank", None)
                hit["status"] = title_status(title, hit["title"], hit["match"])
            out[name] = hit
        except Exception as ex:  # network refused, timeout, parse error
            out["errors"].append(f"{name}: {type(ex).__name__}: {ex}")
    cr, ax = out.get("crossref"), out.get("arxiv")
    if cr and ax and _title_words(cr["title"]) != _title_words(ax["title"]):
        out["conflict"] = ("crossref and arxiv returned different papers; use only the hit whose title, "
                           "first author and year match the candidate")
    return out


def _title_words(s):
    return re.sub(r"[^a-z0-9 ]", " ", (s or "").lower()).split()


def title_status(query, found, match):
    """>= 92 is verified, except when one title is a strict word-prefix of the other
    ("... Representation Learning" vs "... Representation Learning at Scale"), which is
    usually a different paper (a tutorial, a workshop version, a follow-up)."""
    if match < VERIFIED_AT:
        return "check: confirm authors/year before using"
    q, f = _title_words(query), _title_words(found)
    if q != f and (f[:len(q)] == q or q[:len(f)] == f):
        return "check: one title extends the other; likely a different paper"
    return "verified"


def lookup_exit_code(res):
    hits = [h for h in (res.get("crossref_doi"), res.get("crossref"), res.get("arxiv")) if h]
    if any(h.get("status") == "verified" for h in hits):
        return 0
    if not hits and len(res.get("errors", [])) >= 2:
        return 2
    return 1


# ------------------------------------------------------------------ bibliography
def _ascii(s):
    """Fold accents for keys: 'Jukić' -> 'Jukic'."""
    return "".join(c for c in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(c))


def make_key(p, used):
    authors = [a for a in (p.get("authors") or []) if a and a.strip()]
    last = re.sub(r"[^A-Za-z]", "", _ascii(authors[0].split()[-1]) if authors else "Anon") or "Anon"
    words = [w for w in re.findall(r"[A-Za-z0-9]+", _ascii(p.get("title", ""))) if w.lower() not in STOP][:2]
    key = f"{last}{p.get('year') or ''}{''.join(w.capitalize() for w in words)}"
    base, i = key, 2
    while key in used:
        key, i = f"{base}{chr(ord('a') + i - 2)}", i + 1
    used.add(key)
    return key


def tex_escape(s):
    return (s or "").replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")


def bib_entries(papers):
    """Return (bibtex_entries, citation_map); fills citation_key on each paper in place."""
    used, entries, cmap = set(), [], {}
    for p in papers:
        if p.get("citation_key"):
            used.add(p["citation_key"])
    for p in papers:
        k = p.get("citation_key") or make_key(p, used)
        used.add(k)
        p["citation_key"] = k
        preprint = (p.get("venue") or "").lower() in ("", "arxiv", "corr") and p.get("arxiv_id")
        kind = "article" if (p.get("journal") or preprint) else "inproceedings"
        fields = {"title": "{" + tex_escape(p["title"]) + "}",
                  "author": " and ".join(tex_escape(a) for a in p.get("authors", [])) or "Anonymous",
                  "year": str(p.get("year", ""))}
        if preprint:
            fields["journal"] = f"arXiv preprint arXiv:{p['arxiv_id']}"
        elif p.get("journal"):
            fields["journal"] = tex_escape(p["journal"])
        elif p.get("venue"):
            fields["booktitle"] = tex_escape(p["venue"])
        for f in ("volume", "pages", "doi"):
            if p.get(f):
                fields[f] = str(p[f])
        if p.get("arxiv_id"):
            fields["eprint"], fields["archivePrefix"] = p["arxiv_id"], "arXiv"
        body = ",\n".join(f"  {f} = {{{v}}}" for f, v in fields.items())
        entries.append(f"@{kind}{{{k},\n{body}\n}}")
        cmap[k] = {"title": p["title"], "year": p.get("year"), "authors": p.get("authors", [])[:5],
                   "venue": p.get("venue"), "abstract": p.get("abstract", ""),
                   "found_in_section": p.get("found_in_section"), "reason": p.get("reason")}
    return entries, cmap


def bib(registry_path, outdir, bib_name="references.bib"):
    papers = json.loads(_read(registry_path))
    entries, cmap = bib_entries(papers)
    os.makedirs(outdir, exist_ok=True)
    _write(os.path.join(outdir, bib_name), "\n\n".join(entries) + "\n")
    _write(os.path.join(outdir, "citation_map.json"), json.dumps(cmap, indent=2, ensure_ascii=False) + "\n")
    _write(registry_path, json.dumps(papers, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(entries)} entries -> {outdir}/{bib_name}, citation_map.json")
    return len(entries)


# ------------------------------------------------------------------ compile
def compile_tex(d, main="main.tex"):
    if not shutil.which("latexmk"):
        raise FileNotFoundError("latexmk not found; install TeX Live (latexmk) or deliver LaTeX sources only")
    stem = main[:-4]
    subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", "-f", main],
                   cwd=d, capture_output=True, text=True, timeout=300)
    logp = os.path.join(d, stem + ".log")
    log = _read(logp) if os.path.exists(logp) else ""
    pdf = os.path.join(d, stem + ".pdf")
    errors = re.findall(r"^! .*$", log, re.M)
    undef = sorted(set(re.findall(r"(?:Citation|Reference) `([^']+)' (?:on page \d+ )?undefined", log)))
    overfull = len(re.findall(r"Overfull \\hbox \((\d+\.\d+)pt", log))
    res = {"pdf": pdf if os.path.exists(pdf) else None, "errors": errors[:10],
           "undefined_refs_or_cites": undef, "overfull_hboxes": overfull}
    print(json.dumps(res, indent=2))
    return res


# ------------------------------------------------------------------ gates
def references_start_page(pages):
    """1-based page where a REFERENCES/BIBLIOGRAPHY heading first appears, else None."""
    def is_ref(line):
        return re.sub(r"[\s\d.]", "", line).upper() in ("REFERENCES", "BIBLIOGRAPHY")
    return next((i + 1 for i, p in enumerate(pages) if any(is_ref(ln) for ln in p.splitlines())), None)


def page_limit_status(ref_page, page_limit):
    if ref_page <= page_limit:
        return "ok"
    if ref_page == page_limit + 1:
        return (f"check: References start on page {ref_page}; look at that page image and confirm "
                f"the main text ends on page {page_limit}")
    return f"over: main text runs to page {ref_page}, limit {page_limit}"


REVIEW_MODE_RULES = (
    (r"\\iclrfinalcopy\b", "\\iclrfinalcopy builds the de-anonymised camera-ready version"),
    (r"\\usepackage\[[^\]]*\b(?:final|preprint)\b[^\]]*\]\{(?:neurips|nips)_?\d*\}",
     "NeurIPS style loaded with [final] or [preprint]: not the anonymous submission build"),
    (r"\\usepackage\[[^\]]*\baccepted\b[^\]]*\]\{icml\d*\}", "ICML style loaded with [accepted]"),
    (r"\\usepackage(?:\[(?![^\]]*\breview\b)[^\]]*\])?\{(?:cvpr|iccv|wacv)\}",
     "CVPR/ICCV style loaded without [review]"),
    (r"\\usepackage(?:\[(?![^\]]*\breview\b)[^\]]*\])?\{acl\}", "ACL style loaded without [review]"),
    (r"\\usepackage(?:\[(?![^\]]*\bsubmission\b)[^\]]*\])?\{aaai\d*\}",
     "AAAI style loaded without [submission]"),
    (r"\\documentclass(?:\[(?![^\]]*\banonymous\b)[^\]]*\])?\{acmart\}", "acmart without the anonymous option"),
)


def review_mode_flags(tex):
    """Preamble settings that compile a non-anonymous (camera-ready) build."""
    pre = re.split(r"\\begin\{document\}", re.sub(r"(?<!\\)%.*", "", tex))[0]
    return [msg for pat, msg in REVIEW_MODE_RULES if re.search(pat, pre)]


def gate_text(tex, bibtext, log, page_texts=None, page_limit=None, camera_ready=False):
    """Pure gate logic on strings; returns the gate result dict."""
    body = re.sub(r"(?<!\\)%.*", "", tex)
    bibkeys = set(k.strip() for k in re.findall(r"@\w+\{([^,]+),", bibtext or ""))
    cites = set(k.strip() for grp in re.findall(LATEX_CITE_RE, body) for k in grp.split(",") if k.strip())
    log_nums = {float(x) for x in re.findall(r"\d+(?:\.\d+)?", log.replace(",", ""))}
    sec = re.split(r"\\begin\{document\}", body)[-1]
    sec_nolen = re.sub(r"\d*\.?\d+\s*(?:\\(?:line|text|column)width|pt|em|ex|cm|mm|in)\b", " ", sec)
    paper_nums = set(re.findall(r"(?<![\w\\{.-])\d+\.\d+(?![\w.])", sec_nolen))
    unmatched = sorted(n for n in paper_nums if float(n) not in log_nums)
    anon = re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|github\.com/[\w-]+|our (?:previous|prior|earlier) work", sec, re.I)
    res = {"cite_keys_missing_from_bib": sorted(cites - bibkeys), "bib_entries_never_cited": len(bibkeys - cites),
           "decimals_not_found_in_log": unmatched,
           "anonymity_flags": [] if camera_ready else sorted(set(anon)),
           "review_mode_flags": [] if camera_ready else review_mode_flags(tex)}
    if page_texts is not None:
        ref_page = references_start_page(page_texts)
        res["pages_total"], res["references_start_page"] = len([p for p in page_texts if p.strip()]), ref_page
        if page_limit and ref_page:
            res["page_limit_status"] = page_limit_status(ref_page, page_limit)
    return res


def gates(d, main, log_path, page_limit=None, camera_ready=False):
    tex = _read(os.path.join(d, main))
    bibp = os.path.join(d, "references.bib")
    bibtext = _read(bibp) if os.path.exists(bibp) else ""
    log = _read(log_path)
    pdf = os.path.join(d, main[:-4] + ".pdf")
    page_texts, notes = None, []
    if os.path.exists(pdf):
        if shutil.which("pdftotext"):
            txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True,
                                 encoding="utf-8", errors="replace").stdout
            page_texts = txt.split("\f")
        else:
            notes.append("pdftotext not found: page-limit check skipped")
    elif page_limit:
        notes.append("no compiled PDF: page-limit check skipped")
    res = gate_text(tex, bibtext, log, page_texts, page_limit, camera_ready)
    if notes:
        res["notes"] = notes
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return res


def gates_exit_code(res):
    flagged = (res["cite_keys_missing_from_bib"] or res["decimals_not_found_in_log"] or res["anonymity_flags"]
               or res.get("review_mode_flags") or res.get("page_limit_status", "ok") != "ok")
    return 1 if flagged else 0


# ------------------------------------------------------------------ keys
LATEX_CITE_RE = r"\\(?:[cC]ite[a-z]*|[pP]arencite|[tT]extcite|[aA]utocite|[fF]ootcite)\*?(?:\[[^\]]*\]){0,2}\{([^}]+)\}"
PANDOC_CITE_RE = r"(?<![\w.@])@([A-Za-z][\w:.-]*[A-Za-z0-9])"


def cited_keys(text):
    """Citation keys used in LaTeX (\\cite..{a,b}) or Markdown/pandoc ([@a; @b]) text."""
    body = re.sub(r"(?<!\\)%.*", "", text)
    keys = {k.strip() for grp in re.findall(LATEX_CITE_RE, body) for k in grp.split(",") if k.strip()}
    for grp in re.findall(r"\[([^\]]*@[^\]]*)\]", text):
        keys.update(re.findall(PANDOC_CITE_RE, grp))
    return keys


def keys_check(paths, bib_path):
    bibkeys = set(k.strip() for k in re.findall(r"@\w+\{([^,]+),", _read(bib_path)))
    used = {}
    for p in paths:
        for k in cited_keys(_read(p)):
            used.setdefault(k, []).append(p)
    missing = {k: v for k, v in sorted(used.items()) if k not in bibkeys}
    res = {"bib": bib_path, "keys_cited": len(used), "missing_from_bib": missing,
           "bib_entries_never_cited": sorted(bibkeys - set(used))}
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return res


# ------------------------------------------------------------------ CLI
def build_parser():
    ap = argparse.ArgumentParser(prog="po_tools.py", description=__doc__.split("\n\n")[0],
                                 epilog="Exit codes: 0 ok, 1 issues found, 2 error.")
    sub = ap.add_subparsers(dest="cmd", metavar="COMMAND")
    p = sub.add_parser("lookup", help="verify a title against Crossref and arXiv (prints JSON)")
    p.add_argument("title")
    p.add_argument("--year", type=int)
    p.add_argument("--cutoff", metavar="YYYY-MM", help="ignore papers published in or after this month")
    p.add_argument("--doi", help="also check this DOI's Crossref record against the title")
    p = sub.add_parser("match", help="fuzzy title ratio 0-100")
    p.add_argument("candidate")
    p.add_argument("found")
    p = sub.add_parser("bib", help="registry.json -> references.bib + citation_map.json")
    p.add_argument("registry")
    p.add_argument("outdir")
    p.add_argument("--bib", default="references.bib", metavar="NAME",
                   help="BibTeX file name inside OUTDIR (default references.bib)")
    p = sub.add_parser("compile", help="run latexmk and summarise errors")
    p.add_argument("dir")
    p.add_argument("main", nargs="?", default="main.tex")
    p = sub.add_parser("gates", help="numbers / citations / anonymity / page-limit checks")
    p.add_argument("dir")
    p.add_argument("main")
    p.add_argument("log", metavar="experimental_log.md")
    p.add_argument("--page-limit", type=int)
    p.add_argument("--camera-ready", action="store_true",
                   help="final version: skip the anonymity and review-mode checks")
    p = sub.add_parser("keys", help="check that every citation key used in FILES exists in a .bib")
    p.add_argument("files", nargs="+")
    p.add_argument("--bib", required=True)
    sub.add_parser("version", help="print the version")
    return ap


def main(argv=None):
    ap = build_parser()
    args = ap.parse_args(argv)
    if args.cmd is None:
        ap.print_help()
        return 0
    if args.cmd == "version":
        print(f"po_tools {VERSION} (research-kit)")
        return 0
    if args.cmd == "match":
        print(ratio(args.candidate, args.found))
        return 0
    if args.cmd == "lookup":
        if args.cutoff and not re.match(r"^\d{4}-\d{2}$", args.cutoff):
            print("po_tools: --cutoff must be YYYY-MM", file=sys.stderr)
            return 2
        res = lookup(args.title, args.year, args.cutoff, doi=args.doi)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return lookup_exit_code(res)
    try:
        if args.cmd == "bib":
            bib(args.registry, args.outdir, args.bib)
            return 0
        if args.cmd == "compile":
            res = compile_tex(args.dir, args.main)
            return 1 if (res["errors"] or res["undefined_refs_or_cites"] or not res["pdf"]) else 0
        if args.cmd == "gates":
            return gates_exit_code(gates(args.dir, args.main, args.log, args.page_limit, args.camera_ready))
        if args.cmd == "keys":
            return 1 if keys_check(args.files, args.bib)["missing_from_bib"] else 0
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as ex:
        print(f"po_tools {args.cmd}: {type(ex).__name__}: {ex}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, "reconfigure"):
            _stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
