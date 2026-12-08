# experiment: the plan (`research/experiments/plan.md`)

Write the plan before any run. Every run in it names the claim it tests; a run whose result wouldn't change a reviewer's mind is cut. Back to the mode: [../experiment.md](../experiment.md).

## 1. Claims

- **Primary claim** (one) and **supporting claim** (at most one), each a falsifiable sentence scoped to a dataset and metric: "On ToyBN-Sent test, the normalisation front-end raises LoRA macro-F1."
- **Anti-claim** to rule out: the most likely boring explanation. "The gain comes only from extra parameters / extra compute / a tuned learning rate / test-set leakage." At least one planned run must be able to show the anti-claim is false.
- Take the wording from `research/idea.md` (contributions) or `research/proposal.md`; ask if neither states one.

## 2. Hypothesis → metric → baselines

- **Hypothesis**: what changes, compared with what, on which data, in which direction.
- **Decisive metric** first, with its direction (↑/↓) and how it is computed: the official evaluation script when the benchmark has one; otherwise name the library and function (e.g. `sklearn.metrics.f1_score(average="macro")`). Secondary metrics after it. Ground truth comes from the dataset split and is the same for every system.
- **Baselines**: at most 3 families. Prefer the strongest recent baseline that fits the compute over a long, weak list. Each baseline is re-run in the user's own pipeline (same data, splits, metric, budget) before the main method; numbers copied from other papers are labelled "reported in <key>" and never mixed into the same comparison as re-run ones.
- **Splits**: train / dev / test, with versions. Hyperparameters are chosen on dev only; test is run once per final configuration.

## 3. Experiment blocks

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/experiment-plan/SKILL.md (MIT) -->
One block per experiment:

```markdown
### E<n>: <short name>
- Claim tested: <claim id and sentence>
- Data: <dataset, version, split>
- Systems compared: <baselines and ours>
- Decisive metric: <metric ↑/↓>; secondary: <...>
- Setup: <backbone; frozen vs trainable parts; key hyperparameters; budget per run; seeds>
- Success criterion: <what result supports the claim, decided now, before running>
- If negative: <what it would mean; it is logged either way>
- Goes into: <table or figure id>
- Priority: MUST-RUN | NICE-TO-HAVE
- Cost: <GPU-hours per seed> x <seeds> = <total>
```

## 4. Ablation matrix

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/ablation-planner/SKILL.md (MIT) -->
| id | change from the full method | what it tests | expected if the component matters | config-only? | priority | GPU-h | status |
|---|---|---|---|---|---|---|---|
| A1 | remove normalisation | does the front-end matter? | macro-F1 drops, most on romanised inputs | yes | MUST | 1.2 | planned |

- Order: remove or replace a component first, then hyperparameter sensitivity, then design-choice comparisons.
- Config-only ablations before ones that need code changes. No no-op rows (a change that can't affect the result).
- Over budget: propose explicit cuts to the user (lowest priority, highest cost first); never drop rows silently.
- A negative ablation ("removing X changed nothing") is a finding: it is logged and reported.

## 5. Compute budget

Compare the total of all MUST-RUN blocks with `Compute:` in `research/brief.md`. Keep 20-30% in reserve for reruns and crashes. If it doesn't fit, shrink (smaller model, shorter `max_length`, fewer ablation rows, 3 seeds instead of 5) and say what was cut.

**A single 16 GB GPU** (typical student setup):

| Model size | Method | Notes |
|---|---|---|
| encoders ≤ ~400M (BERT, XLM-R, DeBERTa) | full fine-tuning or LoRA | bf16; batch 16-32 at length 128-256 |
| decoders up to ~3B | LoRA in bf16 | gradient checkpointing; per-device batch 1-4, accumulate to an effective 16-32 |
| decoders 7-8B | QLoRA (4-bit NF4) | LoRA in bf16 on an 8B model needs about 18 GB and doesn't fit; QLoRA r=16 about 6 GB (rough upstream figures: measure) |
| preference tuning (DPO) of 7B | QLoRA only, short sequences | DPO keeps a reference model: about 24 GB without quantization |

- **Memory levers**, in order: smaller micro-batch with more gradient accumulation (divide the loss by the accumulation steps, or let the trainer do it) → `PYTORCH_ALLOC_CONF=expandable_segments:True` (older PyTorch: `PYTORCH_CUDA_ALLOC_CONF`), set before importing torch → `optimizer.zero_grad(set_to_none=True)` → gradient checkpointing → 8-bit / paged 8-bit AdamW (`optim="paged_adamw_8bit"` in HF trainers) → QLoRA. `max_length` 512-1024 unless the task needs more.
- **Precision**: bf16 on compute capability ≥ 8.0 (Ampere and newer: A100, RTX 30xx/40xx/50xx, L4); check with `torch.cuda.is_bf16_supported()`. T4, V100 and RTX 20xx lack native bf16: use fp16 with loss scaling there. NaN under fp16 means switch to bf16 or lower the learning rate.
- **LoRA defaults**: r = 8-16, alpha = 2r, dropout 0.05, all linear layers (attention and MLP). Save adapters only; evaluate on held-out data before merging.
- **Estimate VRAM before launching**: run a few steps with the largest batch and the longest sequence and read `torch.cuda.max_memory_allocated()`. Record the estimate in the plan.

## 6. Run order and stop/go gates

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/experiment-plan/SKILL.md (MIT) -->
1. **Sanity**: overfit one batch or 50 examples (loss → ~0; if not, it's a bug); the metric is computed and saved to `metrics.json`; memory is within budget; outputs parse. Gate: all four pass.
2. **Baselines** re-run in the pipeline. Gate: within the expected range of the published number for the same setting, or the gap is explained (few-shot count, task variant, tokenizer) before going on.
3. **Main method**, all seeds. Gate: the success criterion from its block, judged honestly.
4. **Decisive ablations** (MUST rows).
5. **Polish**: NICE-TO-HAVE rows, extra seeds for headline numbers, error analysis.

Each stage has a cost estimate and a go/no-go note the user sees before the next stage starts.

## 7. Seeds

- Fix the seed list **before the first run** and write it in the plan: 3 seeds (default: 13, 42, 1234) for exploration and ablations; 5 for headline numbers if the budget allows; more for high-variance tasks.
- Report every seed that was run. Never rerun with new seeds until a result looks good.

## 8. Tracker

| run id | block | config | seeds | status | log section |
|---|---|---|---|---|---|
| r01-r03 | E1 | `research/experiments/configs/full_raw.json` | 13, 42, 1234 | planned / running / done / failed / cut | `## Run r01-r03` |

Status changes are edits to the plan (the plan is a working document); results live only in the log.
