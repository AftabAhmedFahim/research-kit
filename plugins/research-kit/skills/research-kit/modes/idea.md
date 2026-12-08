# idea: find a gap, check novelty, write a proposal

Turn a research direction and the team's constraints into 5-10 candidate ideas drawn from real gaps in the literature, check each one for prior work with logged searches, score them on a fixed scale, and write a proposal for the 2-3 the user picks. Nothing is called "novel" without the search log behind it.

## Use when

- "We have one 16 GB GPU and three months. Find us a research idea in low-resource NER."
- "Is this idea novel? Contrastive pretraining for Bengali handwriting recognition."
- "Give me project ideas from the gaps in our literature survey."
- "Rank these four ideas for a course project and write a proposal for the best two."
- "Turn our chosen idea into an `idea.md` so we can start the paper later."
- "Has anyone already done X with Y? We want to submit to an ACL workshop."

## Inputs

Read first, if present:
- [../shared/grounding.md](../shared/grounding.md) (always), [../shared/citations.md](../shared/citations.md) and [../shared/workspace.md](../shared/workspace.md).
- `research/brief.md`: question, scope, venue, deadline, compute, cutoff.
- `research/lit/taxonomy.md`, `survey.md`, `registry.json`, `notes/*.md`: gaps and papers from `survey` and `read`.
- `research/lit/search_log.jsonl`: earlier searches, reused instead of repeated.
- `research/ideas.md`, `research/proposal.md`: an earlier round. Extend it; eliminated ideas stay eliminated unless the user reopens one.

Ask once, only for what's missing from `brief.md` (batch the questions in one message):
1. **Direction**: 1-2 sentences naming the problem, the domain and the main constraint. If the user gives only a field ("NLP"), offer 2-3 concrete frames from `lit/` and ask which one.
2. **Compute**: GPU model and memory, how many, GPU-hours available (e.g. "one 16 GB T4 on Colab, about 40 h").
3. **Data**: datasets the team already has or can get, and anything it must not use (license, privacy).
4. **Deadline and venue**: date (`YYYY-MM-DD`) and target (conference, workshop, course, thesis chapter).
5. **Research cutoff** (`YYYY-MM`; default the current month) and **non-goals** (what the project will not try to do).

Ask only when a missing answer would change which ideas are viable. Unknown non-blocking fields become `TODO(research-kit): ...` in `brief.md`.

## Steps

1. **Brief** → `research/brief.md`, in the format in [../shared/workspace.md](../shared/workspace.md), with three extra lines after `Research cutoff`: `- Data: ...`, `- Non-goals: ...`, `- Success condition: ...` (what the team needs from the project, e.g. "a workshop paper with one clear empirical finding"). If `brief.md` exists, show the changes and get a yes before editing it. The brief is the problem anchor: re-read it before steps 3, 6 and 7, and flag any candidate that quietly changes the problem as **drift**. Example (SYNTHETIC EXAMPLE: not a real project):
   ```markdown
   # Brief: Label-efficient Bengali handwriting recognition
   - Question: Which pretraining choices help line-level Bengali HTR below 5k labelled lines?
   - Scope: offline handwriting, Bengali script only; no printed OCR
   - Venue: ICDAR workshop 2027
   - Deadline: 2027-03-15
   - Compute: one 16 GB T4 (Colab), about 40 GPU-hours per month
   - Research cutoff: 2026-12
   - Data: public line-level datasets only; no new annotation
   - Non-goals: a new architecture; multilingual models
   - Success condition: one clear empirical finding with 3 seeds and an ablation
   ```

2. **Literature base.** Check `research/lit/`:
   - If `taxonomy.md` or `registry.json` holds at least about 15 verified papers on this direction, use it.
   - If `lit/` is empty or off-topic, run a quick survey first: read [survey.md](survey.md) and follow it at size **quick** (15-30 papers), with the brief's question as the topic. Come back here when it has written `taxonomy.md`.
   - Note, from the papers' text or abstracts only: limitations that several papers repeat, "future work" they name, contradictions between them, and assumptions they all share. Cite each by its key or title and year.

3. **Generate candidates** → working list (not yet a file). Produce 8-12 raw ideas by running the gap lenses over the taxonomy and notes:
   - **Transfer**: a method that works in setting A and that we did not find tried in setting B (language, modality, domain, scale).
   - **Contradiction**: two papers report opposite results; design the experiment that settles it.
   - **Untested assumption**: something every paper assumes but none measures.
   - **Regime**: an unexplored data size, label budget, model size or compute budget (small budgets suit a 16 GB GPU).
   - **Diagnostic**: a question about *why* a method works, answered by analysis rather than a new method.
   - **What changed**: an approach dropped 3-10 years ago whose reasons for dropping no longer hold.
   - **Simplicity test**: strip a strong method to its core and compare at equal budget.
   Generate first, filter later. Merge only exact duplicates (same hypothesis); never drop an idea as "weak" at this stage. Each surviving idea gets a card in the format in [idea/templates.md](idea/templates.md): one-sentence summary, hypothesis, minimum viable experiment, contribution type, risk, effort, GPU-hour estimate, and a two-sentence pitch. Label every statement in a card as *idea*, *assumption* or *evidence* (evidence cites a paper).

4. **Budget filter.** Estimate memory and GPU-hours for each card with the compute-fit rules in [idea/scoring.md](idea/scoring.md#compute-fit-for-one-gpu). Eliminate only on objective facts: the estimate exceeds the stated compute even with LoRA/QLoRA, mixed precision and gradient checkpointing; the data provably doesn't exist or its license forbids the use; or an ethics problem the user can't fix. Every eliminated idea keeps its card and a one-line reason in `ideas.md`. Keep 5-10 candidates; if fewer than 5 survive, generate more from the lenses not yet used.

5. **Novelty check, every candidate**, following [idea/novelty.md](idea/novelty.md):
   - Screening pass for all candidates: at least 3 query formulations across at least 2 sources each:
     ```
     python3 SKILL_DIR/scripts/search.py openalex "<method> <setting>" --max 25 --from <Y1> --json --log research/lit/search_log.jsonl
     python3 SKILL_DIR/scripts/search.py arxiv    "<method> <setting>" --max 25 --from <last year> --json --log research/lit/search_log.jsonl
     ```
     One query and one source per call, sequentially; about 3 s between arXiv calls. Exit code 2 (`search.py: cannot reach ...`) means the source is blocked: use another source, or the web search tool, and log each web search by hand as a line in `search_log.jsonl` with `"source": "web"` (shape in [idea/novelty.md](idea/novelty.md#4-logging-a-web-search)).
   - Verify each closest work you will name with `python3 SKILL_DIR/scripts/po_tools.py lookup "<title>" --year <Y> --cutoff <YYYY-MM> [--doi <DOI>]` and the status rules in [../shared/citations.md](../shared/citations.md). Unverified papers may route reading but are never named as prior work.
   - Give each candidate a verdict (PROCEED / PROCEED WITH CAUTION / ABANDON) by the rules in [idea/novelty.md](idea/novelty.md#7-verdicts). ABANDON needs a named, verified paper that already contains the result.

6. **Score** every remaining candidate with the five-dimension rubric in [idea/scoring.md](idea/scoring.md): novelty, feasibility on available compute, data availability, evaluation clarity, impact, each 1-5 with anchors. Show the weights to the user **before** scoring (default: equal) and never change them after seeing the ranking. Vetoes stay outside the weighted sum. Every score has a one-line reason; a novelty score cites the closest works and the search-log lines.

7. **Write `research/ideas.md`** (layout in [idea/templates.md](idea/templates.md#researchideasmd)): header (date, brief, sources and their outcomes, the scale and weights), one card per candidate with its searches, closest works, verdict and scores, a ranking table, and the eliminated ideas with reasons. Then run the adversarial pass on the top 3-4: what observation would make the idea wrong or uninformative; which rival explanation predicts the same result; what confounder or measurement failure could dominate; the strongest objection; the most likely failure mode. Add it to each card.

8. **The user picks.** Show the ranking table and the adversarial notes, recommend 2-3 with reasons, and ask the user to choose. Never pick automatically: scores are heuristics (grounding §5), and the team knows things the rubric doesn't.

9. **Write `research/proposal.md`** for the 2-3 picks (layout in [idea/templates.md](idea/templates.md#researchproposalmd)). For each pick:
   - Readiness gate first ([idea/templates.md](idea/templates.md#readiness-gate)). A pick that fails it gets a short **gap note** (what evidence is missing, the next concrete action) instead of a full section.
   - Problem (from the brief, word for word where possible); 1-3 research questions; method sketch; datasets with license and access; baselines that can actually be run on the stated compute; metrics; a validation block per core claim (smallest strong experiment, needed baseline or ablation, decisive metric, expected direction, what a null result would mean); an ablation table; seeds; risks with detection and fallback; explicit non-contributions; a compute estimate; a timeline planned backward from the deadline.
   - Motivation claims cite verified papers only; each has a claim strength (*speculative*, *observed*, *supported*, *strong*) that is never raised without naming new evidence.
   - Papers cited in the proposal are appended to `research/lit/registry.json` with `found_in_section: "idea"` (verified ones only). Don't edit `refs.bib` by hand; `survey`, `cite` and `write` rebuild it.

10. **Optional `research/idea.md`.** Only if the user picks one proposal and says yes: draft `idea.md`, the input to `write`, in the layout in [idea/templates.md](idea/templates.md#researchideamd): problem, method, planned contributions, equations, design choices, planned experiments. It holds no results: results come later from `experimental_log.md`. If `idea.md` exists, show the diff and get a yes before changing it.

11. **Check and report.** Run the claim check (Quality gates), fix every line it prints, then reply with: the counts (`raw ideas → after budget filter → candidates → shortlisted → in proposal`), the ranking table, sources that failed, and the reminder line from grounding §7.

## Outputs

- `research/brief.md` (created, or edited with the user's yes)
- `research/ideas.md`: 5-10 scored candidates, the eliminated ideas, the ranking and the adversarial notes
- `research/proposal.md`: 2-3 proposals or gap notes (a new round goes to `proposal_v2.md`, never over the old one)
- `research/idea.md`: only with the user's yes
- `research/lit/search_log.jsonl` (appended), `research/lit/registry.json` (appended, verified papers only)
- Via the quick `survey` pass, if it ran: the files listed in [survey.md](survey.md#outputs)

Nothing outside `research/` is written.

## Quality gates

Before handing back, check each and fix what fails:

- [ ] **Search-backed absence claims.** Every "no prior work", "novel", "unexplored" or "first" statement in `ideas.md`, `proposal.md` and `idea.md` is worded "we did not find ... in these searches" and cites search-log lines: `[log L12, L13, L19]` (line numbers in `research/lit/search_log.jsonl`; the card's search table gives each line's timestamp, source and query). "There is no work on X", "no one has done X" and "the first to" are never written. Run this check (Bash; on Windows, Git Bash) and fix every line it prints:
  ```
  python3 -c "import re,sys
  claim=re.compile(r'\bnovel\b|\bfirst (?:to|work|method|study)\b|\bno (?:prior|previous|existing) work\b|\bdid not find\b|\bunexplored\b|\bno one has\b|\bhas not been (?:studied|explored|done|tried)\b',re.I)
  for f in sys.argv[1:]:
      for i,l in enumerate(open(f,encoding='utf-8'),1):
          if claim.search(l) and not re.search(r'\[log L\d+',l): print(f'{f}:{i}: {l.strip()}')" research/ideas.md research/proposal.md
  ```
  (Add `research/idea.md` to the file list if it was written.)
- [ ] **No count-based novelty.** A small number of hits is never read as novelty ("0-2 papers found → highly novel" is wrong): a quick search that finds nothing is not evidence. A novelty score of 4 or 5 needs the full check in [idea/novelty.md](idea/novelty.md).
- [ ] **Verified papers only.** Every paper named as prior work, closest work or motivation was confirmed by `po_tools.py lookup` (or a recorded `verified_by` source) and described only from its abstract or text.
- [ ] **Scores are heuristics.** The scale, anchors and weights are printed in `ideas.md`; every score has a reason; no score is presented as a chance of acceptance (grounding §5).
- [ ] **Budget honest.** Every surviving candidate has a GPU-hour and memory estimate labelled "estimate, confirm with a pilot"; every elimination has an objective reason.
- [ ] **Data licensed.** Every dataset in the proposal names its license and how it is obtained, or carries `TODO(research-kit): check license`.
- [ ] **Cutoff respected.** Papers on or after the cutoff are concurrent work: reported, never a veto and never a baseline.
- [ ] **User decided.** The shortlist and `idea.md` reflect the user's choice, not an automatic winner.
- [ ] **Grounding** §1 (no invented datasets, numbers or papers), §4, §5 and §7 (one reminder line).

## Hand-offs

- Before: `survey` at size quick when `lit/` is empty (step 2); a full `survey` before writing the paper.
- `read`: deep-read the 2-3 closest works of each pick, into `research/lit/notes/<id>.md`, to firm up baselines and the reproduction cost.
- `dataset` (when built; `modes/dataset.md`): when the pick needs new data or annotation.
- `experiment` (when built; `modes/experiment.md`): turn a proposal's validation blocks and pilot into `research/experiments/plan.md`.
- `write`: takes `research/idea.md` and, later, the experiment log.
- Interop ([../shared/interop.md](../shared/interop.md)): offer `deep-research`, if installed, for broad web context on the direction before step 2. Its findings route reading only; papers still go through `po_tools.py lookup`.

## Environment notes

- **Claude Code / other agents:** full network; scholarly APIs usually work. The user's GPU is not used here: this mode estimates compute and writes pilot plans; `experiment` runs them.
- **Claude app:** scholarly APIs may be blocked. When `search.py` exits 2, use the web search tool and log every web search by hand with `"source": "web"`; when `po_tools.py lookup` can't reach a source, confirm the paper on its arXiv, ACL Anthology, OpenReview or publisher page and record `verified_by`. Offer the `research/` files as downloads at the end.
- **No web search and no API access at all:** stop before step 5 and say so. Without logged searches, no candidate gets a novelty verdict, and `ideas.md` marks every candidate `novelty_status: not_assessed`.
- Novelty checks are many sequential calls (about 3 s apart for arXiv). Tell the user it will take a while; report progress per candidate.

## Sources

Rules adapted (restated in our own words unless marked in the sub-files) from:
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/idea-discovery/SKILL.md` (MIT): survey → ideas → novelty → refine pipeline with a brief up front.
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/idea-creator/SKILL.md` (MIT): gap lenses, candidate card (marked in [idea/templates.md](idea/templates.md)), generate-then-filter, budget-only elimination, kept eliminated ideas, adversarial pass, pilot decision criterion.
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/novelty-check/SKILL.md` (MIT): claim extraction, multi-query multi-source search, verdict limits and novelty anchors (marked in [idea/novelty.md](idea/novelty.md) and [idea/scoring.md](idea/scoring.md)).
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/research-refine/SKILL.md` (MIT): problem anchor and drift flag, claim-driven validation blocks (marked in [idea/templates.md](idea/templates.md)).
- `JeanDiable/academic-research-plugin@035709c:skills/idea-to-proposal/SKILL.md` and `references/evaluation-rubric.md` (MIT): anchored scales, closest-works evidence for novelty, ablation table and seeds (anchors marked in [idea/scoring.md](idea/scoring.md)). Its "0-2 papers found → highly novel" rule is rejected.
- `JeanDiable/academic-research-plugin@035709c:skills/paper-triggered-survey/SKILL.md` (MIT): recurring limitations and named future work as gap sources.
- `K-Dense-AI/scientific-agent-skills@4c84072:skills/scientific-brainstorming/SKILL.md` and `references/idea_evaluation.md` (MIT): idea / assumption / evidence labels, criteria and weights before scores, vetoes outside the sum, no automatic winner.
- `K-Dense-AI/scientific-agent-skills@4c84072:skills/hypothesis-generation/SKILL.md`, `references/literature_search_strategies.md`, `assets/search_boundary_template.json` (MIT): never claim novelty from a quick search, search-boundary fields, stop rules, bounded wording (marked in [idea/novelty.md](idea/novelty.md)).
- `Orchestra-Research/AI-Research-SKILLs@773a529:21-research-ideation/brainstorming-research-ideas/SKILL.md` (MIT): "what changed" and simplicity lenses, two-sentence pitch.
- `Galaxy-Dawn/claude-scholar@a37613c:skills/research-ideation/SKILL.md`, `references/research-contract.md` (MIT): readiness gate and claim-strength levels (marked in [idea/templates.md](idea/templates.md)).
- Written fresh: the five scoring dimensions and their 1-5 anchors (data availability on its own), compute-fit rules for one 16 GB GPU, the `research/` file split, the quick-survey trigger, the `[log L<n>]` citation format and its check, the backward timeline, and dataset license checks.

Full notes: `docs/dev/sources.md` in the repository.
