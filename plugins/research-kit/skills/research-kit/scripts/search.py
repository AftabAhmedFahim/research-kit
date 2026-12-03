#!/usr/bin/env python3
"""research-kit literature search over arXiv, OpenAlex, Semantic Scholar and DBLP.

Usage:
  search.py <arxiv|openalex|s2|dblp> "<query>" [--max N] [--from YEAR] [--to YEAR] [--json] [--log FILE]

Output: one line per paper. With --json, one JSON object per line (JSON Lines):
  {"title", "year", "authors", "venue", "ids": {"doi", "arxiv", "s2", "openalex"},
   "abstract" (when the source has one), "url", "source"}
--log FILE appends one JSON line describing the search (time, source, query, years,
result count and ids, or the error) so modes can cite their search log.

Environment (all optional):
  S2_API_KEY          Semantic Scholar key, sent as the x-api-key header
  OPENALEX_API_KEY    OpenAlex key (requests without one share a small free budget)
  RESEARCH_KIT_MAILTO contact email added to the User-Agent / OpenAlex mailto

Exit codes: 0 results found, 1 no results, 2 error (bad arguments, source blocked or
unreachable, rate limit not cleared after retries). On a refused or blocked
connection it prints one line starting "search.py: cannot reach" so the caller can
fall back to a web search tool.

Standard library only (Python >= 3.9). One HTTP request per run (plus retries),
which keeps it inside each API's politeness rules when called sequentially.
"""
import argparse
import datetime as _dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

VERSION = "0.1.0"
SOURCES = ("arxiv", "openalex", "s2", "dblp")
MAX_RESULTS = 100
RETRY_STATUS = (429, 500, 502, 503, 504)
ARXIV_STOPWORDS = frozenset("a an and are as at be by for from in into is it of on or the to via with".split())
ATOM = "{http://www.w3.org/2005/Atom}"
ARXIV_NS = "{http://arxiv.org/schemas/atom}"
S2_FIELDS = "title,year,authors,venue,externalIds,abstract,url,publicationDate"
OA_SELECT = ("id,doi,display_name,publication_year,authorships,primary_location,locations,"
             "abstract_inverted_index,ids,type")


class SearchError(Exception):
    """A source could not be queried; .reason is a one-line explanation."""

    def __init__(self, reason, blocked=False):
        super().__init__(reason)
        self.reason = reason
        self.blocked = blocked


# ------------------------------------------------------------------ helpers
def user_agent(mailto=""):
    ua = f"research-kit/{VERSION} (+https://github.com/AftabAhmedFahim/research-kit)"
    return ua + (f" mailto:{mailto}" if mailto else "")


def record(title, year, authors, venue, doi=None, arxiv=None, s2=None, openalex=None, abstract=None,
           url=None, source=None):
    rec = {"title": " ".join((title or "").split()), "year": year, "authors": authors or [],
           "venue": venue or "", "ids": {"doi": doi, "arxiv": arxiv, "s2": s2, "openalex": openalex}}
    if abstract:
        rec["abstract"] = " ".join(abstract.split())
    rec["url"] = url
    rec["source"] = source
    return rec


def arxiv_id_from(text):
    """Extract a bare arXiv id (no version) from a URL or a 10.48550 DOI."""
    if not text:
        return None
    m = re.search(r"arxiv\.org/(?:abs|pdf)/([^\s?#]+?)(?:v\d+)?(?:\.pdf)?$", text, re.I) \
        or re.search(r"10\.48550/arxiv\.([^\s?#]+?)(?:v\d+)?$", text, re.I)
    return m.group(1) if m else None


def clean_doi(doi):
    if not doi:
        return None
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", doi.strip(), flags=re.I).lower() or None


def in_years(rec, yfrom, yto):
    y = rec.get("year")
    if y is None:
        return yfrom is None and yto is None
    return (yfrom is None or y >= yfrom) and (yto is None or y <= yto)


# ------------------------------------------------------------------ request builders
def build_request(source, query, max_n, yfrom=None, yto=None, env=None):
    """Return (url, headers) for one search request."""
    env = env or {}
    mailto = env.get("RESEARCH_KIT_MAILTO", "").strip()
    headers = {"User-Agent": user_agent(mailto)}
    if source == "arxiv":
        # arXiv ANDs every term, and a stopword term ("all:of") matches nothing, so drop them.
        words = [w for w in re.findall(r"[\w-]+", query) if w.lower() not in ARXIV_STOPWORDS] \
            or re.findall(r"[\w-]+", query)
        q = " AND ".join(f"all:{w}" for w in words) or "all:*"
        if yfrom or yto:
            q += f" AND submittedDate:[{yfrom or 1991}01010000 TO {yto or 2100}12312359]"
        params = {"search_query": q, "start": 0, "max_results": max_n, "sortBy": "relevance"}
        return "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params), headers
    if source == "openalex":
        params = {"search": query, "per-page": max_n, "select": OA_SELECT}
        filt = []
        if yfrom:
            filt.append(f"from_publication_date:{yfrom}-01-01")
        if yto:
            filt.append(f"to_publication_date:{yto}-12-31")
        if filt:
            params["filter"] = ",".join(filt)
        if mailto:
            params["mailto"] = mailto
        if env.get("OPENALEX_API_KEY"):
            params["api_key"] = env["OPENALEX_API_KEY"]
        return "https://api.openalex.org/works?" + urllib.parse.urlencode(params), headers
    if source == "s2":
        params = {"query": query, "limit": max_n, "fields": S2_FIELDS}
        if yfrom or yto:
            params["year"] = f"{yfrom or ''}-{yto or ''}"
        key = env.get("S2_API_KEY") or env.get("SEMANTIC_SCHOLAR_API_KEY")
        if key:
            headers["x-api-key"] = key
        return "https://api.semanticscholar.org/graph/v1/paper/search?" + urllib.parse.urlencode(params), headers
    if source == "dblp":
        # DBLP has no server-side year filter in this API; over-fetch and filter locally.
        h = min(3 * max_n, 1000) if (yfrom or yto) else max_n
        params = {"q": query, "format": "json", "h": h}
        return "https://dblp.org/search/publ/api?" + urllib.parse.urlencode(params), headers
    raise ValueError(f"unknown source {source!r}")


# ------------------------------------------------------------------ parsers
def parse_arxiv(xml_text):
    root = ET.fromstring(xml_text)
    out = []
    for e in root.findall(f"{ATOM}entry"):
        title = e.findtext(f"{ATOM}title") or ""
        if not title.strip() or title.strip() == "Error" or "/api/errors" in (e.findtext(f"{ATOM}id") or ""):
            continue  # arXiv reports query errors as pseudo-entries
        pub = e.findtext(f"{ATOM}published") or ""
        year = int(pub[:4]) if pub[:4].isdigit() else None
        aid = arxiv_id_from(e.findtext(f"{ATOM}id") or "")
        authors = [" ".join((a.findtext(f"{ATOM}name") or "").split()) for a in e.findall(f"{ATOM}author")]
        jref = e.findtext(f"{ARXIV_NS}journal_ref")
        out.append(record(title, year, authors, jref or "arXiv", doi=clean_doi(e.findtext(f"{ARXIV_NS}doi")),
                          arxiv=aid, abstract=e.findtext(f"{ATOM}summary"),
                          url=f"https://arxiv.org/abs/{aid}" if aid else None, source="arxiv"))
    return out


def openalex_abstract(inv):
    if not inv:
        return None
    pos = []
    for word, idxs in inv.items():
        for i in idxs:
            pos.append((i, word))
    return " ".join(w for _, w in sorted(pos))


def parse_openalex(json_text):
    data = json.loads(json_text)
    out = []
    for w in data.get("results", []):
        locs = [w.get("primary_location") or {}] + list(w.get("locations") or [])
        aid = None
        for loc in locs:
            aid = aid or arxiv_id_from(loc.get("landing_page_url") or "") or arxiv_id_from(loc.get("pdf_url") or "")
        doi = clean_doi(w.get("doi") or (w.get("ids") or {}).get("doi"))
        if not aid and doi and doi.startswith("10.48550/arxiv."):
            aid = arxiv_id_from(doi)
        src = (w.get("primary_location") or {}).get("source") or {}
        venue = src.get("display_name") or ("arXiv" if aid else "")
        oid = (w.get("id") or "").rsplit("/", 1)[-1] or None
        authors = [((a.get("author") or {}).get("display_name") or "") for a in w.get("authorships") or []]
        out.append(record(w.get("display_name") or w.get("title"), w.get("publication_year"), authors, venue,
                          doi=doi, arxiv=aid, openalex=oid,
                          abstract=openalex_abstract(w.get("abstract_inverted_index")),
                          url=(f"https://doi.org/{doi}" if doi else w.get("id")), source="openalex"))
    return out


def parse_s2(json_text):
    data = json.loads(json_text)
    out = []
    for p in data.get("data") or []:
        ext = p.get("externalIds") or {}
        out.append(record(p.get("title"), p.get("year"), [a.get("name", "") for a in p.get("authors") or []],
                          p.get("venue"), doi=clean_doi(ext.get("DOI")), arxiv=ext.get("ArXiv"),
                          s2=p.get("paperId"), abstract=p.get("abstract"), url=p.get("url"), source="s2"))
    return out


def _dblp_name(a):
    name = a.get("text", "") if isinstance(a, dict) else str(a)
    return re.sub(r"\s+\d{4}$", "", name).strip()  # drop DBLP homonym numbers like "Wei Li 0001"


def parse_dblp(json_text):
    data = json.loads(json_text)
    hits = (((data.get("result") or {}).get("hits") or {}).get("hit")) or []
    out = []
    for h in hits:
        info = h.get("info") or {}
        auth = (info.get("authors") or {}).get("author") or []
        if isinstance(auth, dict):
            auth = [auth]
        ee = info.get("ee") or ""
        if isinstance(ee, list):
            ee = next((x for x in ee if "arxiv.org" in x), ee[0] if ee else "")
        year = int(info["year"]) if str(info.get("year", "")).isdigit() else None
        out.append(record(re.sub(r"\.$", "", info.get("title", "")), year, [_dblp_name(a) for a in auth],
                          info.get("venue") if isinstance(info.get("venue"), str) else ", ".join(info.get("venue") or []),
                          doi=clean_doi(info.get("doi")), arxiv=arxiv_id_from(ee),
                          url=info.get("url") or ee or None, source="dblp"))
    return out


PARSERS = {"arxiv": parse_arxiv, "openalex": parse_openalex, "s2": parse_s2, "dblp": parse_dblp}


# ------------------------------------------------------------------ fetching
def http_get(url, headers, timeout=20):
    """Return (status, headers_dict, body_text). Raises urllib.error.URLError on network failure."""
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as ex:
        body = ex.read().decode("utf-8", "replace") if ex.fp else ""
        return ex.code, dict(ex.headers or {}), body


def fetch(source, url, headers, get=http_get, sleep=time.sleep, retries=4):
    """GET with exponential backoff on 429/5xx. Raises SearchError with a one-line reason."""
    host = urllib.parse.urlparse(url).netloc
    for attempt in range(retries + 1):
        try:
            status, hdrs, body = get(url, headers)
        except (urllib.error.URLError, OSError) as ex:
            reason = getattr(ex, "reason", ex)
            raise SearchError(f"{host} refused or unreachable ({reason})", blocked=True)
        if status == 200 and body.lstrip()[:40].lower().startswith("rate exceeded"):
            status = 429  # arXiv sometimes signals throttling with HTTP 200 and a plain-text body
        if status in RETRY_STATUS and attempt < retries:
            ra = str({k.lower(): v for k, v in hdrs.items()}.get("retry-after", ""))
            wait = min(float(ra), 60.0) if ra.replace(".", "", 1).isdigit() else float(2 ** (attempt + 1))
            sleep(wait)
            continue
        if status == 429:
            hint = " (set S2_API_KEY for a higher limit)" if source == "s2" else ""
            raise SearchError(f"{host} rate limit not cleared after {retries} retries{hint}")
        if status == 403:
            raise SearchError(f"{host} returned 403 Forbidden (network or region block)", blocked=True)
        if "anubis" in body[:4000].lower() or (status == 202 and body.lstrip().startswith("<")):
            raise SearchError(f"{host} answered with a browser bot-check page", blocked=True)
        if status >= 400:
            raise SearchError(f"{host} returned HTTP {status}")
        return body
    raise SearchError(f"{host} failed after {retries} retries")


def search(source, query, max_n=20, yfrom=None, yto=None, env=None, get=http_get, sleep=time.sleep):
    url, headers = build_request(source, query, max_n, yfrom, yto, env)
    body = fetch(source, url, headers, get=get, sleep=sleep)
    try:
        recs = PARSERS[source](body)
    except (ValueError, ET.ParseError) as ex:
        raise SearchError(f"could not parse {source} response ({type(ex).__name__})")
    return [r for r in recs if in_years(r, yfrom, yto)][:max_n]


def log_search(path, source, query, yfrom, yto, max_n, recs=None, error=None):
    entry = {"ts": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "source": source,
             "query": query, "from": yfrom, "to": yto, "max": max_n}
    if error:
        entry["error"] = error
    else:
        entry["n_results"] = len(recs)
        entry["results"] = [{"title": r["title"], "year": r["year"],
                             "ids": {k: v for k, v in r["ids"].items() if v}} for r in recs]
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def format_line(r):
    ids = r["ids"]
    tags = [f"doi:{ids['doi']}" if ids.get("doi") else None, f"arXiv:{ids['arxiv']}" if ids.get("arxiv") else None]
    first = (r["authors"][0] + (" et al." if len(r["authors"]) > 1 else "")) if r["authors"] else "?"
    extra = ", ".join(t for t in tags if t)
    return f"[{r['year'] or '????'}] {r['title']} | {first} | {r['venue'] or '-'}" + (f" | {extra}" if extra else "")


def main(argv=None, get=http_get, sleep=time.sleep, env=None):
    ap = argparse.ArgumentParser(prog="search.py", description=__doc__.split("\n\n")[0],
                                 epilog="Exit codes: 0 results, 1 no results, 2 error.")
    ap.add_argument("source", choices=SOURCES)
    ap.add_argument("query")
    ap.add_argument("--max", type=int, default=20, help=f"results to return (1-{MAX_RESULTS}, default 20)")
    ap.add_argument("--from", dest="yfrom", type=int, metavar="YEAR")
    ap.add_argument("--to", dest="yto", type=int, metavar="YEAR")
    ap.add_argument("--json", action="store_true", help="print JSON Lines instead of text")
    ap.add_argument("--log", metavar="FILE", help="append a record of this search to FILE (JSON Lines)")
    ap.add_argument("--version", action="version", version=f"search.py {VERSION} (research-kit)")
    args = ap.parse_args(argv)
    if not 1 <= args.max <= MAX_RESULTS:
        ap.error(f"--max must be between 1 and {MAX_RESULTS}")
    if args.yfrom and args.yto and args.yfrom > args.yto:
        ap.error("--from is after --to")
    env = dict(os.environ) if env is None else env
    try:
        recs = search(args.source, args.query, args.max, args.yfrom, args.yto, env, get=get, sleep=sleep)
    except SearchError as ex:
        if args.log:
            log_search(args.log, args.source, args.query, args.yfrom, args.yto, args.max, error=ex.reason)
        prefix = "cannot reach" if ex.blocked else "error from"
        print(f"search.py: {prefix} {args.source}: {ex.reason}; fall back to the web search tool.", file=sys.stderr)
        return 2
    if args.log:
        log_search(args.log, args.source, args.query, args.yfrom, args.yto, args.max, recs)
    for r in recs:
        print(json.dumps(r, ensure_ascii=False) if args.json else format_line(r))
    if not recs and not args.json:
        print(f"no results from {args.source}", file=sys.stderr)
    return 0 if recs else 1


if __name__ == "__main__":
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, "reconfigure"):
            _stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
