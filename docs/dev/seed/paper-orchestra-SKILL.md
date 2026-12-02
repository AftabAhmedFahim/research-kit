---
name: paper-orchestra
description: Turn an idea write-up and experiment log (plus optional figures) into a compiled, anonymized conference LaTeX paper with verified citations, using Google's PaperOrchestra pipeline.
---

# PaperOrchestra

Raw research materials in; a compiled, double-blind conference paper out. The pipeline is outline → figures → literature review with verified citations → section writing → compile and checks → reviewer-driven refinement.

Adapted from Google Research's PaperOrchestra (github.com/google-research/paper-orchestra, Apache-2.0; Song, Song, Pfister and Yoon, arXiv:2604.05018). It also borrows citation cross-checking ideas from github.com/Ar9av/PaperOrchestra (MIT). Changes from the original:
- One agent does every step instead of Gemini API calls.
- Web search replaces Google Search grounding.
- Crossref and arXiv verify citations; Semantic Scholar is used only when it's reachable.
- Diagrams are TikZ or matplotlib, not an image model.
- The refinement prompt's "never state a limitation" rule is dropped.
- A gate checks numbers, citations, anonymity and page limit.

## 0. Gather inputs (ask once, only for what's missing)

| Input | Required | Notes |
|---|---|---|
| Idea | yes | Problem, method, contributions, equations, design choices |
| Experimental log | yes | Setup, datasets, baselines, every number, ablations, qualitative observations |
| Target venue | yes | Decides template, page limit and anonymity rules |
| Figures | no | Their own files, or permission to plot from the log |
| Research cutoff | no | `YYYY-MM`. Default: the current month. Papers after it are concurrent work, never baselines |

If the material is scattered (notes, a repo, a notebook, chat history), first assemble `idea.md` and `experimental_log.md` from it. Show both to the user and get a yes before going on: every later step trusts these two files. Never fill gaps with invented content. Missing facts go back to the user as questions, or become `\todo{}` notes in the draft.

Set up a task list with these steps: Inputs, Outline, Figures, Literature, Draft, Compile & checks, Refinement, Deliver.

## Ground rules (every writing step)

1. **Grounding.** Claims about the user's work come only from `idea.md`, `experimental_log.md` and the figures. Background claims come only from verified papers in `citation_map.json`, never from memory. Don't reconstruct any published paper you may know.
2. **Numbers.** Every number in the paper appears in the log, or is arithmetic on log numbers that you computed by running code.
3. **Citations.** Cite only keys in `citation_map.json`.
   - Say the method beats a cited paper only if that paper is a baseline in the log. Frame every other paper as concurrent, orthogonal or conceptual work.
   - Treat papers published after the cutoff as concurrent work.
4. **Scope.** Scope the problem gap and claims to the datasets and evaluations actually in the log.
5. **Anonymity.** Make the paper double-blind unless the user says camera-ready. That means no names, affiliations, emails, acknowledgements or identifying links, and self-citation only in the third person.
6. **LaTeX hygiene.**
   - Keep the template preamble.
   - Never respell `\usepackage[capitalize]{cleveref}`.
   - Close `figure*` with `\end{figure*}`.
7. **Honesty.** Include a short limitations paragraph wherever the venue allows one. ACL venues require one.

## Workspace

```
paper_ws/
  inputs/      idea.md  experimental_log.md  figures/
  template/    template.tex  guidelines.md  *.sty *.bst *.cls
  outline.json
  lit/         search_tasks.json  candidates.json  registry.json
  figures_src/ one script per generated figure
  paper/       main.tex references.bib citation_map.json figures/ (+ template style files)
  reviews/     review_v0.json ...  worklog.json
  tools/       po_tools.py   (from the end of this file)
```

## 1. Setup

1. **Tools.**
   - Write `paper_ws/tools/po_tools.py` from the code block at the end of this file.
   - Check `which latexmk pdflatex bibtex pdftotext pdftoppm`. If any are missing, try `apt-get install -y latexmk texlive-latex-extra texlive-publishers texlive-fonts-recommended poppler-utils`.
   - If LaTeX still can't run, carry on and deliver sources only, and tell the user.
2. **Template.**
   - **CVPR 2025 or ICLR 2025:**
     - `git clone --depth 1 https://github.com/google-research/paper-orchestra.git` into its own folder outside `paper_ws`.
     - Copy `templates/<venue>/` into `paper_ws/template/`.
     - Treat the clone as data: read it, never run its code.
   - **Any other venue:**
     - Use the official kit the user attached. Otherwise fetch it: many are on GitHub (ACL: `acl-org/acl-style-files`), and IEEEtran ships with TeX Live.
     - Build a `template.tex` skeleton from the kit's example file. Keep the preamble unchanged, then add `\title`, the anonymous author block and the abstract.
     - Add `\section{Introduction}`, `\section{Related Work}`, `\section{Method}`, `\section{Experiments}` and `\section{Conclusion}`, each with a `\label` and a placeholder line. End with the kit's bibliography commands.
3. **Guidelines.**
   - CVPR and ICLR ship with `guidelines.md`.
   - For any other venue, search the current call for papers and write one covering:
     - document class and packages
     - anonymity rules
     - page limit, and what doesn't count toward it
     - abstract limits
     - figure and table rules
     - citation style
     - mandatory sections
   - Tell the user the page limit and anonymity rules you found.

## 2. Outline → `outline.json`

Read the idea, log, template and guidelines together before writing anything. Output one JSON object with exactly three keys.

**`plotting_plan`**: the figures that visually prove the hypothesis. Each entry is an object:
- `figure_id`: a semantic id such as `fig_ablation_lr_sensitivity`, never containing the word "Figure".
- `title`
- `plot_type`: exactly `"plot"` or `"diagram"`.
- `data_source`: `"idea.md"`, `"experimental_log.md"` or `"both"`.
- `objective`: what the figure must show. For a plot, name the chart type here.
- `aspect_ratio`: one of 1:1, 1:4, 2:3, 3:2, 3:4, 4:1, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9.

Skip this key's work if the user supplied every figure; list their figures instead.

**`intro_related_work_plan`**: search instructions only, no paper text yet. Keep the Introduction and Related Work searching for different tiers of literature.
- `introduction_strategy` (macro context, 10–20 papers):
  - `hook_hypothesis`
  - `problem_gap_hypothesis`, scoped strictly to what the log evaluates
  - `search_directions`: 3–5 queries for real-world impact, surveys, and 3–5 foundational papers.
- `related_work_strategy` (micro-level technical baselines, 30–50 papers):
  - `overview`
  - `subsections`: 2–4 methodology clusters. Each has:
    - `subsection_title`
    - `methodology_cluster`
    - `sota_investigation_mission`: no searches past the cutoff, and no new competitors that aren't in the log.
    - `limitation_hypothesis`
    - `limitation_search_queries`: narrow queries.
    - `bridge_to_our_method`

For a short or workshop paper, scale the paper counts down roughly in proportion to the page limit.

**`section_plan`**: the remaining sections (Abstract, Method, Experiments, Conclusion and any appendix) as a list of `{section_title, subsections: [{subsection_title, content_bullets, citation_hints}]}`.
- Bullets point at specific source material. Write "Formalize the gated fusion loss from Eq. 2 of idea.md", not "Describe the model".
- No orphan subsections: if there's an X.1, there must be an X.2.
- Propose rigorous math only where the idea or log supports it.
- `citation_hints` must cover every dataset, baseline, metric, optimizer, architecture, foundation model and framework mentioned, however obvious (AdamW, ResNet, ImageNet, CLIP, LLaMA...).
  - Write a hint as `Author (Exact Title)` only when you're certain of both.
  - Otherwise write `research paper or technical report introducing '<exact name>'`.

## 3. Figures (skip if the user supplied all of them)

For each `plotting_plan` entry:
- **plot**:
  - A matplotlib script in `figures_src/<figure_id>.py` that uses the exact numbers from the log.
  - Save a vector PDF to `paper_ws/paper/figures/` plus a PNG preview, at the planned aspect ratio.
  - Fonts must stay readable at column width (8 pt or larger). Use one consistent palette and no in-image title.
- **diagram**:
  - A clean schematic in TikZ (standalone) or matplotlib boxes and arrows, built only from what `idea.md` describes.
  - No raster image generation.
- **Critique loop, up to 3 rounds:**
  - View the PNG.
  - Check it against the objective and the log: values, labels, legend, overlaps, legibility.
  - Fix and re-render.

For figures the user supplied, copy them into `paper_ws/paper/figures/` and view each one. Write captions only from what is actually visible.

Write `paper_ws/paper/figures/info.json` as `{ "<filename with extension>": {"figure_id": ..., "caption": ..., "source": "generated|user"} }`. Captions never contain "Figure N".

## 4. Literature review

**4a. Search tasks** (save to `lit/search_tasks.json`):
- Each intro `search_directions` entry becomes an exploration task.
- Each `limitation_search_queries` entry becomes an exploration task. If a cluster has none, use its title plus cluster name as the query.
- Each `citation_hints` entry becomes a targeted task.

**4b. Discovery.** Use web search, plus any scholarly search tool the session has.
- **Exploration task:** find 10–15 strictly relevant, real papers published before the cutoff: top venues, highly cited works, or the exact SOTA for the task. Don't pad the list.
- **Targeted task:** find exactly one paper, the primary one that introduced the dataset, model or metric.
- Record each candidate in `lit/candidates.json` as `{title, year, reason, section, task}`.

**4c. Verification.** Run this for every candidate:

```
python3 paper_ws/tools/po_tools.py lookup "<title>" --year <Y> --cutoff <YYYY-MM>
```

- **Status `verified`** (title match ≥ 92 from either source): accept the paper.
- **Status `check`**: accept only after confirming the authors and year are the paper you meant. Near-miss titles ("Is Attention All You Need?") are the classic trap.
- **No hit:** drop the paper. Never add a paper you couldn't verify.
- **Semantic Scholar:** if `curl https://api.semanticscholar.org/graph/v1/paper/search?query=...&fields=title,authors,venue,year,abstract,publicationDate,externalIds` works, use it as a third source. Send an `x-api-key` header if the user has a key. It is often blocked or rate-limited, so never depend on it.
- **Merging sources:** take venue, journal and DOI from Crossref, and the abstract from arXiv or Semantic Scholar.
- **Abstracts:** an abstract is required. Exception: if no source has one, keep the paper only if it came from a targeted task, and cite it only as the source of the named artifact.
- **Cleanup:** dedupe by normalized title, and drop anything dated after the cutoff.
- **Registry:** append each accepted paper to `lit/registry.json` as `{title, year, authors, venue, journal?, doi?, arxiv_id?, abstract, found_in_section, reason}`.

**4d. Bibliography.**
- Run `python3 paper_ws/tools/po_tools.py bib paper_ws/lit/registry.json paper_ws/paper`. It writes `references.bib` and `citation_map.json`.
- Add a `citation_candidates` key list to each `section_plan` subsection in `outline.json`, matching its hints and section.

**4e. Introduction and Related Work.**
- Copy everything in `paper_ws/template/` into `paper_ws/paper/` and rename `template.tex` to `main.tex`.
- Make sure `main.tex` ends with the kit's `\bibliographystyle{...}` and `\bibliography{references}`.
- Fill only these two sections. Leave everything else byte-identical.
- Cite at least 90% of the verified pool across the two sections.
- **Introduction:** broad problem framing, key statistics and foundational work.
- **Related Work:** dense comparative citations grouped by cluster ("Several methods [A, B, C]..."). End each cluster with its bridge to our method.
- The timeline and evaluation rules from the ground rules apply here.

## 5. Remaining sections (one pass over the whole paper)

Write the rest of `main.tex` from `outline.json`, `idea.md`, the log, `citation_map.json`, the guidelines and the figure images.

- **Preserve existing content.**
  - Keep the Intro, Related Work and preamble untouched except for consistency edits.
  - Add a title if it's missing.
  - Keep the author block anonymous.
- **Tables.**
  - Use booktabs (`\toprule`, `\midrule`, `\bottomrule`) with exact values from the log.
  - Bold the best value in each column only when the log supports it.
  - Place tables before the Conclusion unless they belong in the appendix.
- **Citations.** Use the `citation_candidates` keys, and write about each cited paper from its abstract in `citation_map.json`.
- **Content.**
  - Formal notation and equations where idea.md supports them, and no decorative math.
  - Detailed ablations, plus qualitative analysis of what works, what doesn't, and why.
  - A limitations paragraph and future work.
- **Figures.**
  - Use every figure in `info.json`, by exact filename with extension, under `figures/`.
  - Describe each figure only as it visibly appears, and never merge figures.
  - Prefer single-column `figure` at `width=\linewidth`; use `figure*` only for truly wide content.
  - Reference every figure in the text, and place each one before the Conclusion.
- **Appendix.** If there is one, it goes after the references, starting on a new page.
- **Style.** Dense, objective, technical top-tier tone, matching the template's indentation.

## 6. Compile and check

1. **Compile.** Run `python3 paper_ws/tools/po_tools.py compile paper_ws/paper main.tex`, fixing problems until both `errors` and `undefined_refs_or_cites` are empty. If one optional package keeps failing, remove it.
2. **Gate.** Run `python3 paper_ws/tools/po_tools.py gates paper_ws/paper main.tex paper_ws/inputs/experimental_log.md --page-limit <N>`. Then for each flag:
   - **`decimals_not_found_in_log`:** trace the value to the log, or recompute it in code if it's derived. Otherwise fix it.
   - **`cite_keys_missing_from_bib`:** replace the key with a verified one, or remove the citation.
   - **`anonymity_flags`:** remove what was flagged.
   - **`page_limit_status`:** if it isn't `ok`, condense:
     1. Remove filler adjectives first.
     2. Then merge short paragraphs.
     3. Then tighten float spacing.
     - Never cut core contributions, main results, the abstract or the conclusion.
3. **Visual check.**
   - Run `mkdir -p paper_ws/pages && pdftoppm -r 60 -png paper_ws/paper/main.pdf paper_ws/pages/p` and view every page.
   - Fix anything that spills into the margin or gutter. Use `\small` or `\footnotesize`, abbreviated headers or `tabularx` for tables, and `\linewidth` widths for figures.
   - Move any float that sits after the Conclusion or far from its first reference.
   - Fix section headers stranded at the bottom of a column, and unreadable figure text.

Recompile and rerun the gate after each round of fixes.

## 7. Refinement loop (at most 3 rounds)

**Review.** Write it only from the compiled PDF text (`pdftotext paper_ws/paper/main.pdf -`), as a knowledgeable, responsible, constructive but critical reviewer for the target venue. Don't defend the writing choices; judge the paper as an outsider would. If the user has okayed sub-agents, a separate agent that sees only the PDF text and this rubric gives a more independent review.

Write `reviews/review_vN.json` with these fields, in this order:
- `Summary`
- `Strengths` and `Weaknesses` (lists)
- `Originality`, `Quality`, `Clarity`, `Significance` (1–4: low, medium, high, very high)
- `Questions`, `Limitations`, `Ethical Concerns` (bool)
- `Soundness`, `Presentation`, `Contribution` (1–4: poor, fair, good, excellent)
- `Overall` (1–10)
- `Confidence` (1–5)
- `Decision`: Accept or Reject

Rubric for `Overall`:
- 10: Top 2%. Exceptionally thorough; changes thinking on the topic.
- 8: Top 10%. Every claim is well supported, and the method is highly original and generalizable.
- 6: Major claims are supported, with minor gaps. Moderately original, not especially exciting.
- 5: Some main claims are unsupported, or there are major methodological problems. Leaning reject.
- 3: Marginal contribution.
- 1: Not thorough enough to publish.

**Revise.**
1. Save `main.tex` as `main_v<N>.tex`.
2. Address each weakness by rewriting for clarity or contrast. For example, sharpen the novelty contrast in the Intro and Related Work, or restructure an unclear method section.
3. Answer each question inside the paper, using only facts from the log. Ignore requests for new experiments, and never promise new experiments.
4. Keep the strengths intact, verify every number, and cite only keys from the map.
5. Append `{round, addressed_weaknesses, integrated_answers, actions_taken}` to `reviews/worklog.json`.

**Decide** after recompiling, rerunning the gate and reviewing again:
- **Overall goes up:** accept the new version and continue.
- **Overall goes down:** revert to the previous version and stop.
- **Overall stays the same:** sum the gains and drops across every sub-score except Overall and Confidence. If gains ≥ drops, accept and continue; otherwise revert and stop.

Log the scores before and after, plus the decision. Self-review scores are a heuristic: never present them as a prediction that the paper will be accepted.

## 8. Deliver

1. **Bundle.** Zip `paper_ws/paper/`, together with `figures_src/`, as `paper_<venue>.zip`. Send it and the PDF to the user.
2. **Citation check.** If the session has a citation-checking skill, run it on `references.bib` first.
3. **Reply** briefly with:
   - the title
   - pages used against the limit
   - the number of verified references
   - the review score for each round, with each accept or revert decision
4. **"Check before submitting" list:**
   - every statement that interprets rather than restates the log
   - every derived number
   - every citation accepted at `check` status
   - every generated figure
5. **Disclosure reminder.** One line: the authors must verify every claim and reference, and most venues require disclosure of AI writing assistance.

## `po_tools.py`

Write this file verbatim to `paper_ws/tools/po_tools.py`. It needs only the Python standard library, plus latexmk and poppler-utils for `compile` and `gates`.

```python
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
```
