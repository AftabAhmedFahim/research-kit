# idea: scoring rubric and compute fit

Five dimensions, each scored 1-5 against the anchors below. Scores rank the team's options; they are heuristics (grounding §5 in [../../shared/grounding.md](../../shared/grounding.md)), never a prediction that a paper will be accepted.

## Rules

- Print the scale, the anchors' one-line summaries and the weights at the top of `research/ideas.md` before any score.
- Default weights are equal (1 each, total out of 25). The user may change them **before** scoring; never after seeing the ranking.
- Every score has a one-line reason. A score that can't be judged yet is `n/a` with the reason; it is left out of the total and the total is shown as "out of 20" (or less).
- **Vetoes** sit outside the weighted sum and eliminate the candidate: compute beyond the budget even after the fit options below, data that doesn't exist or whose license forbids the use, an ethics problem the team can't fix. A vetoed idea keeps its card and reason.
- A candidate whose feasibility or data score stays at 2 after one round of rescoping is flagged as a **structural limitation**: the user chooses accept, pivot or reduce scope.
- Ties are left as ties; the user breaks them.

## Novelty

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/novelty-check/SKILL.md and JeanDiable/academic-research-plugin@035709c:skills/idea-to-proposal/references/evaluation-rubric.md (MIT) -->
Evidence required: the 3-5 closest verified works with one-line differences, and the search-log lines (see [novelty.md](novelty.md)).

| Score | Anchor |
|---|---|
| 1 | A named, verified paper already contains the core result (verdict ABANDON). |
| 2 | A named paper covers most of it; what is left is a minor variation (another dataset with no new question, a hyperparameter change). |
| 3 | Clear neighbours exist, but the delta is defensible in one sentence a reviewer could check. |
| 4 | The closest works differ in mechanism or setting in a way that changes the question; the full check did not find the combination. |
| 5 | The closest works answer a different question; the full check, across at least 2 sources including recent arXiv, did not find the combination, and the answer opens follow-up questions. |

Scores 1-2 need a named paper. Scores 4-5 need the full pass in [novelty.md](novelty.md); after the screening pass alone the maximum is 3.

## Feasibility on available compute

<!-- adapted from JeanDiable/academic-research-plugin@035709c:skills/idea-to-proposal/references/evaluation-rubric.md (MIT) -->
Evidence required: the memory and GPU-hour estimate from [Compute fit](#compute-fit-for-one-gpu), against the brief's compute line.

| Score | Anchor |
|---|---|
| 1 | Doesn't fit the stated GPU or GPU-hours even with LoRA/QLoRA, mixed precision and checkpointing (veto). |
| 2 | Fits only with compromises that weaken the evaluation: one seed, tiny batches, truncated sequences, a much smaller model than the baselines. |
| 3 | Fits with standard tricks; main runs, 3 seeds and ablations use 50-100% of the budget. |
| 4 | Fits comfortably; the full plan uses 25-50% of the budget, leaving room for reruns. |
| 5 | A prototype runs in a day; the full plan uses under 25% of the budget. |

## Data availability

| Score | Anchor |
|---|---|
| 1 | The data doesn't exist, or its license or terms forbid this use (veto). |
| 2 | Must be collected or annotated from scratch (hand off to `dataset`), or access needs an approval with no known timeline. |
| 3 | Exists, license allows research use, but needs heavy cleaning, or access by application (a data-use agreement) with a known timeline. |
| 4 | Public, license allows the use, modest preprocessing. |
| 5 | A public benchmark with standard splits and a clear license, already used by the closest works. |

For every dataset record: name, where it is obtained (URL or the paper that releases it), license and terms (name and URL), size, splits, and any personal data. Unknown license → `TODO(research-kit): check license`, and the score is at most 3.

## Evaluation clarity

| Score | Anchor |
|---|---|
| 1 | No way to test the claim: no metric or no benchmark. |
| 2 | A metric, but no benchmark or no baseline that can be run. |
| 3 | Benchmark, metric and at least one runnable baseline; no ablation plan or seed count. |
| 4 | Named benchmarks, at least 2 runnable baselines, an ablation plan and a seed count. |
| 5 | As 4, plus a stated decision criterion where a positive, a negative and a null result each teach something. |

A baseline counts only if it can be run within the compute budget, or its published numbers use exactly the same split and metric (then say so).

## Impact

| Score | Anchor |
|---|---|
| 1 | Neither outcome would change anything for anyone. |
| 2 | Matters only inside the immediate subproblem; an incremental number. |
| 3 | Useful to a subcommunity (one task, one language, one domain), and the answer is worth reporting either way. |
| 4 | Addresses a limitation that several papers name (cite them) or a setting many people use. |
| 5 | If it works, it changes common practice for the venue's audience; if it fails, the negative result is still publishable. |

Impact is the most subjective dimension: give the reason and the papers behind it, and prefer ideas whose answer matters either way.

## Compute fit for one GPU

Written for a single 16 GB GPU; scale the numbers for other cards. All figures are **rough estimates**: say so in `ideas.md`, and confirm the winner with a 50-100 step pilot that prints `torch.cuda.max_memory_allocated()`.

**Memory per parameter** (weights, gradients and optimizer states; activations come on top):

| Setting | ≈ bytes per parameter | What fits in 16 GB (rough) |
|---|---|---|
| Inference, fp16/bf16 | 2 | up to about 5-6B parameters with short contexts |
| Inference, 4-bit quantized | 0.5-0.7 | up to about 13B with short contexts |
| Full fine-tuning, AdamW, mixed precision | about 16 (fp32 master weights, gradients, two Adam moments, fp16 copy) | about 0.5B comfortably; about 1B only with an 8-bit optimizer and gradient checkpointing |
| LoRA on a bf16 base | 2 for the frozen base + small adapter states | up to about 3B; 7B does not fit with activations |
| QLoRA (4-bit base) | 0.5-0.7 for the base + adapters | 7-8B with gradient checkpointing; 13B only with short sequences and batch size 1 |

Activations grow with batch size × sequence length (or image resolution) × depth × width. For vision models and long sequences they often dominate: reduce them with gradient checkpointing, smaller micro-batches plus gradient accumulation, and mixed precision.

**GPU-hours** (dense transformers):
- Training FLOPs ≈ 6 × parameters × training tokens for full fine-tuning; about 4 × parameters × tokens for LoRA/QLoRA (no weight gradients for the frozen base).
- Hours ≈ FLOPs ÷ (the GPU's peak fp16/bf16 FLOP/s from its spec sheet × 0.3) ÷ 3600. A utilization of 0.3 is a typical guess for single-GPU fine-tuning; QLoRA is slower still because of dequantization.
- Multiply by every run in the plan: configurations × seeds (at least 3) × ablations, plus about 30% for debugging and failed runs.
- For non-transformer models, time a few steps of a comparable public model, or ask the user for a measured step time.

Write the estimate in each card as: `Compute (estimate, confirm with a pilot): <model, params>, <method>, peak memory ≈ <GB>, ≈ <GPU-hours> for <N runs>; budget <brief value>`.
