# Environments: Claude app, Claude Code, other agents

The same skill runs in three places. Check which one you are in before running scripts.

## Paths and Python

- `SKILL_DIR` in every mode file means this skill's own folder (the one holding `SKILL.md`). SKILL.md shows its absolute path where the agent substitutes it; otherwise find the folder that holds `SKILL.md` and use that path.
- Run scripts with `python3`. On Windows, `python3` may be a Store alias that does nothing: use `python` or `py -3`. Scripts need Python 3.9+ and only the standard library.
- Run commands from the user's project root, so `research/...` paths resolve.

## Claude app (claude.ai, desktop, mobile)

- Needs code execution on: **Settings > Capabilities > Code execution and file creation**.
- The skill's folder is copied into a sandbox with Python and a shell. Files the user uploads, and files you create, live in that sandbox; offer them as downloads at the end.
- **Network:** the sandbox may block some hosts. If a script prints `search.py: cannot reach …` or `po_tools.py lookup` returns only `errors`, fall back to the web search tool, and log each web search in `research/lit/search_log.jsonl` with `"source": "web"`.
- **No GPU and no long runs.** Modes that train (`experiment`, `kaggle`) write plans, configs and scripts here but don't run training.
- **LaTeX** is usually missing. Try `apt-get install -y latexmk texlive-latex-extra texlive-fonts-recommended texlive-publishers poppler-utils` if the sandbox allows it; otherwise deliver LaTeX sources and say the PDF must be compiled elsewhere (e.g. Overleaf).
- No access to the user's credentials, so no uploads to Hugging Face, Kaggle or GitHub.

## Claude Code (terminal, IDE, desktop)

- Runs on the user's machine: full network, the user's GPU, the user's logins (`hf`, `kaggle`, `gh`, `git`).
- **Ask before any action with outside effects**: dataset uploads, Kaggle submissions, git pushes, OpenReview posts. Show the exact command first.
- Long runs (training, sweeps) go in the background or a separate terminal; the mode writes the command and the log path, then reads the results when the user says the run finished.
- Shortcuts: `/research-kit:<mode> <request>` runs a mode directly.
- Scripts are Bash tool calls; the user may be asked to approve them.

## Other agents (Codex, Cursor, Gemini CLI, …)

- Same as Claude Code, minus Claude-specific tools: there may be no web search tool and no slash commands. Call modes in plain language: "research-kit survey <topic>".
- If the agent can't run Python, the scripts' behaviour is documented in each mode; do the steps by hand and say which checks were skipped.

## Known network quirks (seen 2026-12)

| Source | Symptom | What to do |
|---|---|---|
| arXiv API (`export.arxiv.org`) | 403 on some networks; asks for ≥ 3 s between calls | Use OpenAlex/Crossref for discovery; fetch papers from `arxiv.org/abs/<id>` pages |
| DBLP | serves a browser bot-check page to scripts on some networks | Use OpenAlex or the DBLP website through the web search tool; never bypass the check |
| Semantic Scholar | 429 without a key | Wait, or set `S2_API_KEY`; it is optional |
| OpenAlex | keyless requests share a small daily budget | Set `OPENALEX_API_KEY` for heavy use |
| Crossref | reliable; be polite | Set `RESEARCH_KIT_MAILTO=<email>` to join the polite pool |

## What each mode can't do in the Claude app

| Mode | Limit in the Claude app |
|---|---|
| idea, survey, cite | Searches may need the web search tool fallback |
| read | arXiv source download may be blocked; use the PDF the user uploads |
| dataset | Can't publish to the Hub; writes the card and the upload command |
| experiment | Can't train; writes plans, configs, scripts and analysis of uploaded logs |
| kaggle | Can't download data or submit; works from uploaded files and writes commands |
| write | May not compile; delivers sources if LaTeX can't be installed |
| figures | Fine (matplotlib is usually present) |
| review, revise, polish | Fine; `review` needs the PDF or its text |
