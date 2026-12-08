# FAQ

**Claude app or Claude Code: which should I use?**
Both run the same skill. Use **Claude Code** when you want the kit to work on your own machine: it can search without sandbox restrictions, compile LaTeX, run training on your GPU, and (after asking you) publish a dataset or submit to Kaggle with your own logins. Use the **Claude app** for reading, surveying, writing, reviewing and polishing when you don't need your local tools; it runs in a sandbox with no GPU, often no LaTeX, and some scholarly sites blocked. Each mode's "Environment notes" says what it can't do in the app. See [INSTALL.md](INSTALL.md) to avoid installing it twice.

**Why one skill with modes instead of many skills?**
Every installed skill adds its description to every session, and similar skills compete to trigger. One router skill costs one description and loads exactly the mode you need. See [ARCHITECTURE.md](ARCHITECTURE.md).

**Why not include all the upstream skills? AI-Research-SKILLs alone has dozens.**
Most of them are library manuals (one skill per framework) that a research team rarely needs, and copying whole packs would mean importing their assumptions, dependencies and licensing questions. research-kit writes lean modes and adapts the best rules from permissively licensed projects, recorded per mode in `docs/dev/sources.md` and in [NOTICE.md](../NOTICE.md).

**Can it write my paper for me?**
It drafts a paper from *your* `idea.md` and *your* experiment log, with verified citations, and refuses to invent anything that isn't in them. You still have to check every claim, own the authorship decisions, and disclose AI assistance where required. See [RESPONSIBLE-USE.md](RESPONSIBLE-USE.md).

**How do I add my own venue?**
Tell `write` the venue: it looks up the current call for papers, fetches the official LaTeX kit from the venue (or uses the one you attach), and writes `research/paper/guidelines.md` with the page limit, anonymity rules and mandatory sections it found. To make a venue permanent for everyone, add a row to `shared/venues.md` (where to fetch the kit, how to turn on review mode) and, if its style needs a review-mode check, a rule in `po_tools.py` (`REVIEW_MODE_RULES`) with a test. Never commit the venue's `.sty`/`.cls`/`.bst` files.

**A search source says "cannot reach". Is something broken?**
Probably not. On some networks arXiv's API answers 403, DBLP shows a bot-check page to scripts, and Semantic Scholar rate-limits keyless use. The modes carry on with the sources that work (OpenAlex and Crossref are the most reliable), fall back to the web search tool, and log every failed source. Setting `S2_API_KEY` or `OPENALEX_API_KEY` helps for heavy use. The kit never tries to get around a bot check.

**LaTeX isn't installed. Can I still use `write`?**
Yes. It writes the full LaTeX project and runs the checks that don't need a PDF (numbers, citations, anonymity); compile it in Overleaf or after installing TeX Live/MacTeX/MiKTeX, then run `po_tools.py compile` and `gates` for the page check. In the Claude app the sandbox may let it install LaTeX with `apt-get`; if not, you get the sources.

**Does it send my unpublished work anywhere?**
Only paper titles and short search queries go to scholarly APIs and web search. Drafts, results and ideas stay in your `research/` folder. Uploads and submissions happen only when you confirm the exact command.

**The skill shows up twice in Claude Code.**
You installed it both as a plugin (or with an installer) and in the Claude app, which syncs app skills into Claude Code. Keep one; [INSTALL.md](INSTALL.md#avoiding-a-duplicate-skill) explains how.

**Can I use it with Codex, Cursor or another agent?**
Yes: `npx skills add AftabAhmedFahim/research-kit`, or copy the `research-kit/` folder from the release ZIP into your agent's skills directory. Call modes in plain language ("research-kit survey: …"); the `/research-kit:` shortcuts are Claude Code only.

**Are the review scores meaningful?**
They rank what to fix. They are not a prediction that your paper will be accepted, and the kit says so every time.
