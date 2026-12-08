# idea: file layouts

Layouts for the three files `idea` writes. Shared rules: [../../shared/workspace.md](../../shared/workspace.md) (never overwrite without saying so, absolute dates) and [../../shared/grounding.md](../../shared/grounding.md).

## `research/ideas.md`

```markdown
# Ideas: <direction>  (YYYY-MM-DD)
- Brief: research/brief.md (compute: ..., deadline: ..., cutoff: YYYY-MM)
- Literature base: research/lit/taxonomy.md (<n> verified papers); quick survey run: yes/no
- Sources: openalex ok, arxiv ok, dblp failed:<reason>, s2 not used, web <n> searches
- Counts: <raw> raw ideas → <n> after budget filter → <n> candidates → <n> shortlisted
- Scale: 1-5 per dimension, anchors in the kit's idea/scoring.md; weights N=1 F=1 D=1 E=1 I=1 (set YYYY-MM-DD, before scoring)
- Scores are heuristics for choosing what to work on, not predictions of acceptance.

## Ranking
| # | idea | N | F | D | E | I | total | verdict |
|---|---|---|---|---|---|---|---|---|

## C1: <short name>
<card, below>

## Eliminated
- E1 <short name>: exceeds compute (QLoRA 13B, est. 900 GPU-h vs 40 GPU-h budget).
- E2 <short name>: already done by <verified paper, year>, Sec. 4.
```

### Candidate card

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/idea-creator/SKILL.md (MIT) -->
- **Summary** (one sentence).
- **Pitch** (two sentences: the problem and why it matters; the approach, its mechanism and why it should work). An idea that can't pass this test isn't ready.
- **Gap lens and source**: which lens, and the papers or notes it came from (keys or title + year).
- **Hypothesis**: falsifiable; what result would refute it.
- **Minimum viable experiment**: the smallest run that tests the hypothesis.
- **Contribution type**: empirical / method / theory / diagnostic.
- **Risk**: LOW / MEDIUM / HIGH, with the main reason. **Effort**: days / weeks / months.
- **Compute** (estimate, confirm with a pilot): the line from [scoring.md](scoring.md#compute-fit-for-one-gpu).
- **Data**: datasets, license, access.
- **Labels**: mark statements *[idea]*, *[assumption]* or *[evidence: key]*.
- **Novelty**: core claims, search boundary, search table, closest works, verdict, bounded statement (all from [novelty.md](novelty.md)).
- **Scores**: N/F/D/E/I with one-line reasons; vetoes; drift flag if it changes the brief's problem.
- **Adversarial notes** (shortlist only): what would make it wrong or uninformative; the rival explanation; confounders; the strongest objection; the likely failure mode.

## `research/proposal.md`

One section per pick (2-3). A pick that fails the readiness gate gets a gap note instead.

### Readiness gate

<!-- adapted from Galaxy-Dawn/claude-scholar@a37613c:skills/research-ideation/references/research-contract.md (MIT) -->
Write a full section for a pick only when all hold:
- the user selected it;
- verified evidence justifies both the question (why it matters) and the method (why it could work);
- missing evidence is listed explicitly;
- the next action is more specific than "read more" (e.g. "run the 2-hour pilot in block 1");
- every motivation claim cites a verified paper and carries a claim strength: *speculative* (no direct evidence), *observed* (one paper reports it), *supported* (several papers or one strong study), *strong* (replicated across settings). A strength is raised only when the new evidence is named.

Otherwise write a **gap note**: the question, what is missing, and the next concrete step.

### Section layout

```markdown
# Proposal: <title>  (YYYY-MM-DD; from research/ideas.md C<n>)

## Problem
<from the brief, word for word where possible; non-goals>

## Research questions
RQ1 ... RQ3 (each answerable by an experiment below)

## Method sketch
<mechanism, inputs/outputs, what is new vs the closest works [verified keys]>

## Datasets
| dataset | source | license / terms | size, splits | personal data | access |

## Baselines
| baseline | why | runnable on our compute? | published numbers on the same split? |

## Metrics
<primary metric and why it decides RQ1; secondary metrics>

## Validation
<validation blocks, below>

## Ablations
| component removed | hypothesis | metric | expected direction |
Seeds: at least 3; report mean ± SD (or a bootstrap CI), never the best seed alone.

## Risks
| risk | how we'd detect it | fallback |

## Non-contributions
<what this project will not claim>

## Compute
<estimate per block, total GPU-hours vs budget; "estimate, confirm with a pilot">

## Timeline
<backward from the deadline, below>

## Prior work and novelty
<closest works with differences; the bounded "we did not find ... [log L..]" statement>
```

### Validation blocks

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/research-refine/SKILL.md (MIT) -->
1-3 blocks, one per core claim. Each names: the claim; the smallest strong experiment; the baseline or ablation it needs; the decisive metric; the expected direction; and what a positive, a negative and a null result would each mean. Block 1 is the **pilot**: its decision criterion is written before it runs, and a null pilot is classified as *refuted*, *informative negative* or *underpowered*, never just dropped.

### Timeline, backward from the deadline

Start at the deadline (from the brief) and work back, with absolute dates:
1. Submission buffer: the last 3-5 days (compile, checks, disclosure, upload).
2. Writing: 2-3 weeks for a conference paper (`write`, `review`, `polish`).
3. Main experiments, seeds and ablations: from the compute estimate, at the GPU-hours per week the team really has.
4. Pilot: 1 week, with the go / pivot decision date.
5. Data and setup: dataset access, licenses, baseline reproduction.
If the plan doesn't fit, say which step would have to shrink; never compress the seeds or the evaluation silently.

## `research/idea.md`

Written only after the user picks one proposal and says yes. It is the input to `write`, so it holds the plan, never results.

```markdown
# Idea: <title>
## Problem
## Method          (mechanism, notation, key equations if any; define every symbol)
## Contributions   (2-4 planned contributions, worded as what will be tested, not as results)
## Design choices  (each with the reason and the alternative rejected)
## Planned experiments  (from the proposal's validation blocks; no numbers yet)
## Related work anchors (verified keys of the closest works, with one-line differences)
## Open questions
```

Every expected outcome is phrased as a hypothesis ("we expect ... because ..."). Numbers appear in `idea.md` only when they are settings (learning rate, label budget), never outcomes.
