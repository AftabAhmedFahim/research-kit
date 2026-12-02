#!/usr/bin/env python3
"""PaperOrchestra helper: citation lookup, bib building, compile + gates.
Usage:
  po_tools.py lookup "<title>" [--year Y] [--cutoff YYYY-MM]   # Crossref + arXiv, prints JSON
  po_tools.py match "<candidate title>" "<found title>"          # fuzzy ratio 0-100
  po_tools.py bib registry.json OUTDIR                           # -> references.bib, citation_map.json
  po_tools.py compile DIR [main.tex]                             # latexmk -> main.pdf, prints issues
  po_tools.py gates DIR main.tex experimental_log.md [--page-limit N]
"""
import json, os, re, subprocess, sys, urllib.parse, urllib.request
from difflib import SequenceMatcher

UA = {"User-Agent": "paper-orchestra-skill/1.0 (mailto:anonymous@example.com)"}


def ratio(a, b):
    n = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()
    return round(100 * SequenceMatcher(None, n(a), n(b)).ratio())


def before_cutoff(year, month, cutoff):
    if not cutoff or not year:
        return True
    cy, cm = map(int, cutoff.split("-"))
    return (year, month or 1) < (cy, cm)


def _get(url, timeout=15):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def crossref(title, year, cutoff):
    q = urllib.parse.urlencode({"query.bibliographic": title, "rows": 5})
    items = json.loads(_get("https://api.crossref.org/works?" + q))["message"]["items"]
    best = None
    for it in items:
        t = (it.get("title") or [""])[0]
        dp = (it.get("issued", {}).get("date-parts") or [[None]])[0]
        y, m = (dp + [None, None])[:2]
        if not before_cutoff(y, m, cutoff):
            continue
        raw = ratio(title, t)
        r = raw + (10 if year and y == year else 0)
        if raw > 70 and (not best or r > best["_rank"]):
            abstract = re.sub(r"<[^>]+>", "", it.get("abstract", "") or "").strip()
            best = {"source": "crossref", "_rank": r, "match": raw, "title": t, "year": y,
                    "authors": [f"{a.get('given','')} {a.get('family','')}".strip() for a in it.get("author", [])],
                    "venue": (it.get("container-title") or [""])[0], "doi": it.get("DOI"),
                    "type": it.get("type"), "abstract": abstract}
    return best


def arxiv(title, year, cutoff):
    q = urllib.parse.quote(f'ti:"{title}"')
    xml = _get(f"https://export.arxiv.org/api/query?search_query={q}&max_results=5")
    best = None
    for e in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        t = " ".join(re.search(r"<title>(.*?)</title>", e, re.S).group(1).split())
        pub = re.search(r"<published>(\d{4})-(\d{2})", e)
        y, m = (int(pub.group(1)), int(pub.group(2))) if pub else (None, None)
        if not before_cutoff(y, m, cutoff):
            continue
        raw = ratio(title, t)
        r = raw + (10 if year and y == year else 0)
        if raw > 70 and (not best or r > best["_rank"]):
            best = {"source": "arxiv", "_rank": r, "match": raw, "title": t, "year": y,
                    "authors": [" ".join(a.split()) for a in re.findall(r"<name>(.*?)</name>", e)],
                    "venue": "arXiv", "arxiv_id": re.search(r"<id>.*?abs/([^<v]+)", e).group(1),
                    "abstract": " ".join(re.search(r"<summary>(.*?)</summary>", e, re.S).group(1).split())}
    return best


def lookup(title, year=None, cutoff=None):
    out = {"query": title, "crossref": None, "arxiv": None, "errors": []}
    for name, fn in (("crossref", crossref), ("arxiv", arxiv)):
        try:
            hit = fn(title, year, cutoff)
            if hit:
                hit.pop("_rank", None)
                hit["status"] = "verified" if hit["match"] >= 92 else "check: confirm authors/year before using"
            out[name] = hit
        except Exception as ex:  # network refused, timeout, parse error
            out["errors"].append(f"{name}: {type(ex).__name__}: {ex}")
    return out


STOP = {"a", "an", "the", "of", "for", "on", "in", "to", "and", "with", "via", "is", "are", "towards", "toward"}


def make_key(p, used):
    last = re.sub(r"[^A-Za-z]", "", (p["authors"][0].split()[-1] if p.get("authors") else "Anon")) or "Anon"
    words = [w for w in re.findall(r"[A-Za-z0-9]+", p["title"]) if w.lower() not in STOP][:2]
    key = f"{last}{p.get('year') or ''}{''.join(w.capitalize() for w in words)}"
    base, i = key, 2
    while key in used:
        key, i = f"{base}{chr(ord('a') + i - 2)}", i + 1
    used.add(key)
    return key


def tex_escape(s):
    return (s or "").replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")


def bib(registry_path, outdir):
    papers = json.load(open(registry_path))
    used, entries, cmap = set(), [], {}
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
    os.makedirs(outdir, exist_ok=True)
    open(os.path.join(outdir, "references.bib"), "w").write("\n\n".join(entries) + "\n")
    json.dump(cmap, open(os.path.join(outdir, "citation_map.json"), "w"), indent=2)
    json.dump(papers, open(registry_path, "w"), indent=2)
    print(f"{len(entries)} entries -> {outdir}/references.bib, citation_map.json")


def compile_tex(d, main="main.tex"):
    stem = main[:-4]
    subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", "-f", main],
                   cwd=d, capture_output=True, text=True, timeout=300)
    log = open(os.path.join(d, stem + ".log"), errors="replace").read() if os.path.exists(os.path.join(d, stem + ".log")) else ""
    pdf = os.path.join(d, stem + ".pdf")
    errors = re.findall(r"^! .*$", log, re.M)
    undef = sorted(set(re.findall(r"(?:Citation|Reference) `([^']+)' (?:on page \d+ )?undefined", log)))
    overfull = len(re.findall(r"Overfull \\hbox \((\d+\.\d+)pt", log))
    res = {"pdf": pdf if os.path.exists(pdf) else None, "errors": errors[:10],
           "undefined_refs_or_cites": undef, "overfull_hboxes": overfull}
    print(json.dumps(res, indent=2))
    return res


def gates(d, main, log_path, page_limit=None):
    tex = open(os.path.join(d, main)).read()
    body = re.sub(r"(?<!\\)%.*", "", tex)
    bibkeys = set(re.findall(r"@\w+\{([^,]+),", open(os.path.join(d, "references.bib")).read())) \
        if os.path.exists(os.path.join(d, "references.bib")) else set()
    cites = set(k.strip() for grp in re.findall(r"\\cite[pt]?\*?(?:\[[^\]]*\])?\{([^}]+)\}", body) for k in grp.split(","))
    log = open(log_path).read()
    log_nums = {float(x) for x in re.findall(r"\d+(?:\.\d+)?", log.replace(",", ""))}
    sec = re.split(r"\\begin\{document\}", body)[-1]
    sec_nolen = re.sub(r"\d*\.?\d+\s*(?:\\(?:line|text|column)width|pt|em|ex|cm|mm|in)\b", " ", sec)
    paper_nums = set(re.findall(r"(?<![\w\\{.-])\d+\.\d+(?![\w.])", sec_nolen))
    unmatched = sorted(n for n in paper_nums if float(n) not in log_nums)
    anon = re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|github\.com/[\w-]+|our (?:previous|prior|earlier) work", sec, re.I)
    res = {"cite_keys_missing_from_bib": sorted(cites - bibkeys), "bib_entries_never_cited": len(bibkeys - cites),
           "decimals_not_found_in_log": unmatched, "anonymity_flags": sorted(set(anon))}
    pdf = os.path.join(d, main[:-4] + ".pdf")
    if os.path.exists(pdf):
        txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout
        pages = txt.split("\f")
        is_ref = lambda line: re.sub(r"[\s\d.]", "", line).upper() in ("REFERENCES", "BIBLIOGRAPHY")
        ref_page = next((i + 1 for i, p in enumerate(pages) if any(is_ref(l) for l in p.splitlines())), None)
        res["pages_total"], res["references_start_page"] = len([p for p in pages if p.strip()]), ref_page
        if page_limit and ref_page:
            res["page_limit_status"] = ("ok" if ref_page <= page_limit else
                                        f"check: References start on page {ref_page}; look at that page image and confirm the main text ends on page {page_limit}"
                                        if ref_page == page_limit + 1 else f"over: main text runs to page {ref_page}, limit {page_limit}")
    print(json.dumps(res, indent=2))
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = lambda flag, cast=str: cast(a[a.index(flag) + 1]) if flag in a else None
    if not a:
        print(__doc__)
    elif a[0] == "lookup":
        print(json.dumps(lookup(a[1], opt("--year", int), opt("--cutoff")), indent=2))
    elif a[0] == "match":
        print(ratio(a[1], a[2]))
    elif a[0] == "bib":
        bib(a[1], a[2])
    elif a[0] == "compile":
        compile_tex(a[1], a[2] if len(a) > 2 else "main.tex")
    elif a[0] == "gates":
        gates(a[1], a[2], a[3], opt("--page-limit", int))
