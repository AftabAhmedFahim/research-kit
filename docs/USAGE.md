# Using research-kit

Ask in plain language ("find related work on …"), name the mode ("research-kit survey: …"), or in Claude Code use a shortcut (`/research-kit:survey …`). If your request could mean two modes, the kit asks which one, with at most four options.

Everything lands in a `research/` folder in your project; see the [workspace contract](../plugins/research-kit/skills/research-kit/shared/workspace.md). Modes never delete anything and ask before overwriting a file you wrote.

## The modes

### idea: find a gap, check novelty, write a proposal
- **Use when:** you need a project, thesis topic or paper idea that fits your compute, data and deadline.
- **Try:** "We have one 16 GB GPU and three months. Find a research idea in low-resource NER." · "Score these three ideas and write a proposal for the best two."
- **Reads:** `research/brief.md`, `research/lit/` (runs a quick `survey` first if empty).
- **Writes:** `research/brief.md`, `research/ideas.md` (5-10 scored candidates), `research/proposal.md` (2-3 proposals), optionally `research/idea.md`, and novelty searches in `research/lit/search_log.jsonl`.
- **Tips:** state the compute precisely ("one T4 on Colab, ~40 GPU-hours"). Every "nobody has done this" is written as "we did not find … in these searches" and cites the search log; you pick the ideas, the kit only ranks them.

### survey: verified literature survey
- **Use when:** you need related work, a literature review chapter or a bibliography of real papers.
- **Try:** "Survey parameter-efficient fine-tuning for multilingual encoders, 2021-2025." · "Draft the Related Work section for my idea."
- **Reads:** `brief.md`, `idea.md`, any earlier `research/lit/`.
- **Writes:** `research/lit/query_plan.md`, `search_log.jsonl`, `candidates.json` (every candidate with a keep/drop reason), `registry.json`, `taxonomy.md`, `survey.md`, `related_work.md`; `research/refs.bib` and `citation_map.json`.
- **Tips:** choose a size (quick 15-30, standard 40-80, full 80-200 papers). Every kept paper is verified with Crossref/arXiv; the survey header reports found → unique → kept → verified counts. Set `S2_API_KEY` / `OPENALEX_API_KEY` for heavy use.

### read: deep-read one paper
- **Use when:** you need to understand or reimplement a specific paper.
- **Try:** "Deep-read arXiv 2106.09685 and give me a reproduction checklist." · "Read this PDF and plan how to implement it."
- **Reads:** an arXiv id, URL, DOI or uploaded PDF; `brief.md`/`idea.md` for relevance.
- **Writes:** `research/lit/notes/<id>.md` (problem, method with equations copied from the source, training details, data, results, limitations, reproduction checklist, open questions), optionally `<id>_impl.md`; downloads in `research/lit/src/<id>/`.
- **Tips:** it prefers the arXiv LaTeX source, so equations are exact; anything the paper doesn't state is written "not stated in the paper", never guessed.

### dataset: design, document and publish a dataset
- **Use when:** you are building, annotating, splitting, documenting or releasing a dataset.
- **Try:** "Write annotation guidelines and an agreement plan for our Bangla review corpus." · "Make leakage-free splits and a Hugging Face dataset card."
- **Reads:** your data folder, sources and licenses, `brief.md`.
- **Writes:** `research/datasets/<name>/datasheet.md`, `guidelines.md`, `splits.md`, `card.md` (the Hub README).
- **Tips:** includes license and consent checks, PII removal (logged by type, never the PII itself), Cohen's/Fleiss' κ or Krippendorff's α, near-duplicate leakage checks, and a Bengali/low-resource section (Unicode NFC, nukta letters, romanised "Banglish", tokenizer coverage, dialect balance). Publishing with `hf` happens only after you confirm the exact commands; private by default.

### experiment: plan, run, log, analyse
- **Use when:** planning ablations, generating run scripts, logging results or testing whether a difference is real.
- **Try:** "Plan the ablations for my LoRA rank study and write the training scripts." · "I ran three seeds per config; compute mean ± std and a significance test."
- **Reads:** `idea.md`, `brief.md` (compute budget), your metrics files.
- **Writes:** `research/experiments/plan.md`, `configs/`, `scripts/`, `analysis/`; appends every run to `research/experimental_log.md` with its artifact paths.
- **Tips:** numbers are copied into the log by script from metrics files, never typed. Training runs only in Claude Code on your hardware, after you approve the command; in the Claude app you get plans and code.

### kaggle: competition workflow
- **Use when:** working a Kaggle competition end to end.
- **Try:** "Set up a CV scheme and a baseline for <competition>." · "My CV and public LB disagree; what's wrong?" · "Write up our solution."
- **Reads:** the competition's overview, rules and data; your code folder.
- **Writes:** `research/kaggle/<competition>/context.md` (rules, metric, timeline), `cv.md`, `log.md` (every experiment and submission with its artifact), `writeup.md`.
- **Tips:** the rules (external data, sharing, team size, daily limit) are recorded before anything else. Each submission is shown with its command, CV and remaining quota, and needs its own yes.

### write: idea + experiment log → LaTeX paper
- **Use when:** your experiments are done and you want a compiled, anonymised conference paper.
- **Try:** "Turn research/idea.md and the experiment log into an ACL short paper." · "Write the CVPR submission, double-blind."
- **Reads:** `idea.md`, `experimental_log.md`, `refs.bib`/`related_work.md` (from survey), `research/figures/`.
- **Writes:** `research/paper/` (main.tex, references.bib, figures, guidelines.md, outline.json, claims.md, main.pdf), plus literature and review-round files; a `paper_<venue>.zip` bundle.
- **Tips:** it fetches the venue's official kit at run time and switches it to review (anonymous) mode. `po_tools.py gates` must pass: every decimal traced to the log, every citation in the bib, no identifying text, page limit met. Without LaTeX you get the sources.

### figures: publication figures from the log
- **Use when:** you need plots or diagrams for a paper.
- **Try:** "Plot the rank ablation with error bars from my experiment log." · "Our figures are unreadable at column width; redo them."
- **Reads:** `experimental_log.md`, `idea.md`, `research/paper/outline.json` (the plotting plan) if present.
- **Writes:** `research/figures/plan.md`, one script per figure in `research/figures_src/`, vector PDF + PNG previews and `info.json` in `research/figures/`.
- **Tips:** colorblind-safe palette, fonts ≥ 8 pt at column width, no titles inside images, embedded fonts. The script records where every plotted value came from, and the kit cross-checks them against the log; it views each figure and fixes it for up to 3 rounds.

### review: simulated peer review
- **Use when:** you want an outsider's critique before submitting.
- **Try:** "Review my paper as a harsh NeurIPS reviewer." · "Simulate the ARR reviews and a meta-review."
- **Reads:** the compiled PDF only (never your LaTeX or notes).
- **Writes:** `research/reviews/review_vN.json`, `research/reviews/fixes_vN.md` (must/should/could fix, each tied to the evidence that would resolve it), a worklog entry.
- **Tips:** it fetches the venue's current review form; three personas (domain expert, methods skeptic, area chair). Scores rank fixes; they never predict acceptance.

### revise: reviews → revisions + rebuttal
- **Use when:** real reviews have arrived.
- **Try:** "We got our ACL reviews; plan the revisions and write the rebuttal." · "Draft a response within the 5000-character limit."
- **Reads:** the reviews you paste (saved verbatim to `research/reviews/comments_vN.md`), the paper, the log.
- **Writes:** `research/reviews/points.json` (atomic points: clarification, missing experiment, disagreement, typo), `revision_plan.md`, edits to `research/paper/main.tex` after your yes (with a snapshot), `rebuttal.md`.
- **Tips:** it never promises an experiment you haven't committed to: a missing experiment gets your result, an honest scoping, or a question back to you. The response is checked against the venue's length limit.

### cite: citation and claim audit
- **Use when:** before submission, or when you suspect a hallucinated or outdated reference.
- **Try:** "Check every reference in refs.bib is real and cites the published version." · "Is every claim in my paper backed by a result, figure or citation?"
- **Reads:** `refs.bib`, `registry.json`, the paper, `experimental_log.md`, figures.
- **Writes:** `research/reviews/cite_audit.md` (verdict, per-entry status, claim-evidence table), a rebuilt `refs.bib` from the fixed registry; paper edits only after you accept a diff.
- **Tips:** an entry is called fabricated only when its DOI/URL is dead *and* two title searches find nothing; otherwise it is `UNCERTAIN` for you to check.

### polish: academic-tone editing
- **Use when:** the writing is padded, overclaiming or full of stock phrases.
- **Try:** "Polish the introduction without changing any numbers or citations." · "Remove filler from my abstract and show me a diff."
- **Reads:** the file or section you name.
- **Writes:** `research/polish/<stem>.proposed.<ext>`, `<stem>.diff` (hunks H1, H2, …), `<stem>.changes.md`; your file changes only for the hunks or categories you accept.
- **Tips:** an invariant check reverts any edit that changes a number, a citation key, a reference, math or a LaTeX command. Polish is not a tool for evading AI detectors or disclosure rules.

## End-to-end walkthrough: the toy project

`examples/toy-project/` is a **synthetic** project (made-up numbers, a fictional dataset) about LoRA adapters for Bengali sentiment classification. Its literature is real: it comes from a recorded `survey` dry run ([TESTING.md](TESTING.md) §2).

1. **Copy it and open it in Claude Code** with research-kit installed:
   ```bash
   cp -r examples/toy-project ~/toy && cd ~/toy && claude
   ```
2. **Look at what's there.** `research/brief.md` (question, venue, compute, cutoff), `research/idea.md` (method and planned contributions), `research/experimental_log.md` (every run with seeds and artifact paths), and the survey output in `research/lit/` and `research/refs.bib` (28 verified papers).
3. **Extend the survey** (optional): `/research-kit:survey add work on Unicode normalisation for Bengali text, quick`. The taxonomy listed this as "not searched yet"; the mode adds queries, logs them, verifies new papers and rebuilds `refs.bib` without changing existing keys.
4. **Make the figures:** `/research-kit:figures plot the LoRA rank ablation and the normalisation effect`. Expect `research/figures/plan.md`, scripts in `research/figures_src/`, and PDFs whose values match the log's rank table.
5. **Write the paper:** `/research-kit:write 4-page workshop paper, ACL style`. The mode confirms the one-sentence contribution with you, writes `claims.md`, fetches `acl-org/acl-style-files`, drafts the paper citing only `refs.bib` keys, and runs the gates. The numbers 73.43, 71.30, 72.17 and 73.97 all come from the log, so `decimals_not_found_in_log` should be empty; a typo would be flagged.
6. **Audit and review:** `/research-kit:cite` (expect the LoRA venue-year to show up as a check item, as the survey noted), then `/research-kit:review` for a simulated ARR review and a fix list.
7. **Polish last:** `/research-kit:polish the introduction`, accept the hunks you like, and rerun the gates.

Because the project is synthetic, never submit or cite anything from it; it exists to show how the files chain together.
