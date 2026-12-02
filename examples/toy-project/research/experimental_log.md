SYNTHETIC EXAMPLE: not real results.

# Experimental log: NormLoRA (synthetic)

## Setup (applies to every run unless noted)
- Data: ToyBN-Sent v1 (synthetic dataset: 2,000 train / 500 dev / 1,000 test; 30% of each split romanised). Labels: positive / neutral / negative.
- Model: XLM-R base (270M parameters), max sequence length 128.
- Optimiser: AdamW, learning rate 2e-4 for LoRA and 2e-5 for full fine-tuning, linear warm-up over 6% of steps, batch size 32, 5 epochs, label smoothing 0.1.
- Hardware: 1x 16 GB GPU, bf16 mixed precision.
- Seeds: 13, 42, 1234.
- Metric: macro-F1 on the test split, computed by `eval.py` with scikit-learn.

## Run r01-r03: full fine-tuning, no normalisation (2026-10-03)
- Code: toy-repo@a1b2c3d, config: configs/full_raw.yaml
- Trainable parameters: 270M (100%)
- Macro-F1 per seed: 71.8, 72.6, 72.1 (runs/r01/metrics.json, runs/r02/metrics.json, runs/r03/metrics.json)
- Mean ± std: 72.17 ± 0.40
- Wall-clock: 0.9 h per seed

## Run r04-r06: full fine-tuning + normalisation (2026-10-04)
- Code: toy-repo@a1b2c3d, config: configs/full_norm.yaml
- Macro-F1 per seed: 73.9, 74.4, 73.6 (runs/r04/metrics.json, runs/r05/metrics.json, runs/r06/metrics.json)
- Mean ± std: 73.97 ± 0.40

## Run r07-r09: LoRA r=8, no normalisation (2026-10-05)
- Code: toy-repo@d4e5f6a, config: configs/lora8_raw.yaml
- Trainable parameters: 0.89M (0.33%)
- Macro-F1 per seed: 71.2, 71.9, 70.8 (runs/r07/metrics.json, runs/r08/metrics.json, runs/r09/metrics.json)
- Mean ± std: 71.30 ± 0.56
- Wall-clock: 0.4 h per seed; peak GPU memory 6.1 GB (vs 13.8 GB for full fine-tuning)

## Run r10-r12: LoRA r=8 + normalisation (NormLoRA) (2026-10-06)
- Code: toy-repo@d4e5f6a, config: configs/lora8_norm.yaml
- Macro-F1 per seed: 73.4, 73.1, 73.8 (runs/r10/metrics.json, runs/r11/metrics.json, runs/r12/metrics.json)
- Mean ± std: 73.43 ± 0.35
- Romanised-subset macro-F1 (mean of 3 seeds): 69.5 with normalisation vs 63.2 without (runs/r10-r12/subset.json, runs/r07-r09/subset.json)

## Run r13-r21: LoRA rank ablation with normalisation (2026-10-08)
| rank | macro-F1 mean ± std (3 seeds) | trainable params | artifacts |
|---|---|---|---|
| 2 | 71.9 ± 0.5 | 0.22M | runs/r13-r15/ |
| 4 | 72.8 ± 0.4 | 0.44M | runs/r16-r18/ |
| 8 | 73.43 ± 0.35 | 0.89M | runs/r10-r12/ |
| 16 | 73.5 ± 0.6 | 1.77M | runs/r19-r21/ |

## Significance (2026-10-09)
- Paired bootstrap over test examples (10,000 resamples), NormLoRA vs LoRA without normalisation, seed 42 predictions: p = 0.003 (analysis/bootstrap_norm.json).
- NormLoRA vs full fine-tuning + normalisation: difference -0.54 macro-F1, p = 0.21, not significant (analysis/bootstrap_full.json).

## Failures and anomalies
- 2026-10-07: LoRA r=32 diverged with learning rate 2e-4 on 2 of 3 seeds (loss NaN at epoch 2); not pursued (runs/r22-r24/train.log).
- Neutral class has the lowest per-class F1 in every configuration (about 58).
