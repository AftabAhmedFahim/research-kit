# experiment: configs, seeds, run scripts and launching

Everything a run needs to be repeatable: a config file, fixed seeds, a script that writes its numbers to files, and a launch the user approved. Back to the mode: [../experiment.md](../experiment.md).

## Where the code goes

- **The user has a code repo** (most projects): propose paths inside it (e.g. `<repo>/configs/`, `<repo>/scripts/`) and show them before writing; keep copies or links of the configs in `research/experiments/configs/` so the log can name them. Never restructure the user's code without asking.
- **No repo yet**: write everything under `research/experiments/` (`configs/`, `scripts/`), with run outputs in `runs/<run_id>/` at the project root (or wherever the user keeps large files; never inside `research/`).

## Config files → `research/experiments/configs/<exp_id>.json`

One file per configuration; JSON so a stdlib script can read it (YAML is fine if the user's code already uses it). Every hyperparameter the plan varies is a config field or a CLI flag, never a constant buried in code.

```json
{
  "exp_id": "lora8_norm",
  "block": "E2",
  "claim": "C2",
  "model": {"name": "xlm-roberta-base", "revision": "<commit or tag>"},
  "data": {"name": "<dataset>", "revision": "<version>", "train": "<path>", "dev": "<path>", "test": "<path>"},
  "method": {"lora_r": 8, "lora_alpha": 16, "lora_dropout": 0.05, "normalisation": true},
  "train": {"lr": 2e-4, "epochs": 5, "batch_size": 32, "grad_accum": 1, "warmup_ratio": 0.06,
            "weight_decay": 0.01, "max_length": 128, "precision": "bf16", "grad_clip": 1.0},
  "seeds": [13, 42, 1234],
  "deterministic": true
}
```

**Hyperparameter order**: tune the learning rate first (on dev); batch size is a speed knob, not a quality knob; then weight decay (0.01-0.1), then warmup (1-5% of steps). Change one thing per run, and keep a row for every run, including crashes and timeouts.

## Seeds and determinism

Put this in the training code and call it first thing with the run's seed:

```python
import random

import numpy as np
import torch


def set_seed(seed: int, deterministic: bool = True) -> torch.Generator:
    """Seed every RNG; return a generator for the DataLoader. Log `deterministic` with the run."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)              # also seeds every CUDA device
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark = not deterministic
    torch.backends.cudnn.deterministic = deterministic
    if deterministic:
        # needs CUBLAS_WORKSPACE_CONFIG=:4096:8 in the environment before CUDA starts (the run script sets it)
        torch.use_deterministic_algorithms(True, warn_only=True)
    g = torch.Generator()
    g.manual_seed(seed)
    return g


def seed_worker(worker_id: int) -> None:
    """DataLoader worker_init_fn: derive each worker's numpy/random seed from torch's."""
    worker_seed = torch.initial_seed() % 2**32
    np.random.seed(worker_seed)
    random.seed(worker_seed)


# g = set_seed(cfg_seed, cfg["deterministic"])
# DataLoader(train_ds, batch_size=..., shuffle=True, num_workers=2, worker_init_fn=seed_worker, generator=g)
```

- With Hugging Face, also call `transformers.set_seed(seed)` and pass `seed=` (and `data_seed=`) to the trainer's arguments.
- `PYTHONHASHSEED` and `CUBLAS_WORKSPACE_CONFIG` only work when set **before** Python and CUDA start: the run script sets them.
- `warn_only=True` lets runs continue past an op without a deterministic kernel; such warnings go into the log's "Failures / anomalies". Some kernels (atomics, flash attention, some scatter ops) stay nondeterministic: seeds make runs repeatable in distribution, not always bit-identical.
- `cudnn.benchmark=True` is allowed for quick exploration only; log which mode each run used.

## What every training script must write

- `runs/<run_id>/metrics.json`: `{"seed": 13, "<metric>": <value>, ...}` with every number the log will report (test and dev metrics, `train_hours`, `peak_mem_gb`, trainable parameter count), written by code, never by hand.
- `runs/<run_id>/predictions.jsonl`: one line per test example, `{"id", "gold", "pred"}` (plus a score if there is one). The significance tests and error analysis need these.
- `runs/<run_id>/train.log`: stdout and stderr (the run script tees them).
- `runs/<run_id>/env.json`: software and hardware, from the script below.

## Environment record → `research/experiments/scripts/env_info.py`

```python
"""Record the software and hardware of a run: python research/experiments/scripts/env_info.py <run_dir>/env.json"""
import json
import platform
import subprocess
import sys

info = {"python": platform.python_version(), "platform": platform.platform()}
try:
    import torch
    info.update(torch=torch.__version__, cuda=torch.version.cuda, gpu=None)
    if torch.cuda.is_available():
        props = torch.cuda.get_device_properties(0)
        info.update(gpu=props.name, vram_gb=round(props.total_memory / 2**30, 1),
                    compute_capability=".".join(map(str, torch.cuda.get_device_capability(0))),
                    bf16_supported=torch.cuda.is_bf16_supported())
except ImportError:
    pass
for mod in ("transformers", "peft", "trl", "datasets", "accelerate", "bitsandbytes", "numpy"):
    try:
        info[mod] = __import__(mod).__version__
    except Exception:  # not installed, or fails to import
        pass
for key, cmd in (("git_commit", ["git", "rev-parse", "--short", "HEAD"]), ("git_dirty", ["git", "status", "--porcelain"])):
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.strip()
        info[key] = bool(res) if key == "git_dirty" else res
    except (OSError, subprocess.CalledProcessError):
        pass
with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump(info, f, indent=2)
print(json.dumps(info, indent=2))
```

## Run script → `research/experiments/scripts/run_<exp_id>.sh`

One script per configuration, looping over the plan's seeds. Every seed's outcome is kept, failures included.

```bash
#!/usr/bin/env bash
# <exp_id>: <claim id>. Approved by the user on YYYY-MM-DD. Run from the project root.
set -uo pipefail
CONFIG=research/experiments/configs/<exp_id>.json
EXP=<exp_id>
export CUBLAS_WORKSPACE_CONFIG=:4096:8          # deterministic cuBLAS; must be set before CUDA starts
for SEED in 13 42 1234; do
  RUN="runs/${EXP}_s${SEED}"
  mkdir -p "$RUN"
  python research/experiments/scripts/env_info.py "$RUN/env.json" > /dev/null
  if PYTHONHASHSEED=$SEED python train.py --config "$CONFIG" --seed "$SEED" --out "$RUN" 2>&1 | tee "$RUN/train.log"; then
    echo "seed $SEED: ok"
  else
    echo "seed $SEED: FAILED (exit ${PIPESTATUS[0]}), see $RUN/train.log" | tee -a "$RUN/train.log"
  fi
done
```

On Windows, run it in Git Bash, or write the PowerShell equivalent (`$env:CUBLAS_WORKSPACE_CONFIG=":4096:8"`, `$env:PYTHONHASHSEED=$SEED`, `python ... 2>&1 | Tee-Object -FilePath "$RUN/train.log"`). Replace `train.py` with the user's entry point.

## Pre-launch checklist

- [ ] Every hyperparameter in the plan is a config field or a CLI flag; the seed is settable.
- [ ] Results go to `metrics.json` and `predictions.jsonl`, not only to stdout.
- [ ] Ground truth comes from the dataset split, is the same for every system, and the official evaluation script is used where one exists.
- [ ] The sanity stage passed (overfit a batch, metric saved, memory in budget).
- [ ] The GPU is free: `nvidia-smi --query-gpu=index,name,memory.used,memory.total --format=csv,noheader` (under about 500 MiB used means nothing else is running).

## Launch (Claude Code only, after the user approves)

1. Show the user the exact command, the GPU, the log paths and the time estimate (from the sanity stage), and wait for a yes.
2. Long runs go in the background (Claude Code's background Bash) or in the user's own terminal (`nohup bash research/experiments/scripts/run_<exp_id>.sh > runs/<exp_id>.out 2>&1 &`, or `tmux`). Report the GPU, command, log paths and ETA.
3. Flag any run that takes more than 2× its estimate.
4. Read results only from the files when the user says the run finished, then log them ([logging.md](logging.md)).

Never start a run in the Claude app: there is no GPU and runs would be cut off. Write the plan, configs and scripts there, and the user runs them.

## Training health

| Signal | Action |
|---|---|
| Loss is NaN or Inf | Stop. Under fp16, switch to bf16 or lower the LR; check for empty batches or log(0). |
| Loss rises steadily over several evaluations | Stop; lower the LR or check the data pipeline. |
| One spike (> 10× the usual step-to-step variation), then recovery | Note it; keep going. Judge trends over several checkpoints, not one. |
| Loss flat from the start | Check that gradients reach the trainable parameters (LoRA targets, frozen layers) and that the LR is not zero. |
| Dev metric well below the baseline after a fair share of the budget | Pause and show the user; don't burn the remaining budget silently. |

When stopping, record the reason, the last metrics and the log path; the stopped run is logged as a failure.

## Bounded debugging

At most 2 targeted patches for the same failure, then at most 2 clean reimplementations of the failing part, then stop and report the exact command and error. A missing login, driver, CUDA or network is an environment problem to report, not a reason to rewrite training code. Never delete the plan, the log, the user's code, data or results.

## PEFT and TRL (Hugging Face)

For LoRA/QLoRA on a single GPU, `peft` and `trl` cover most needs. A QLoRA setup (check argument names against the installed versions):

```python
import torch
from peft import LoraConfig
from transformers import BitsAndBytesConfig

bnb_config = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16)
lora_config = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, target_modules="all-linear",
                         task_type="CAUSAL_LM")   # "SEQ_CLS" for classification heads
```

For supervised fine-tuning with `trl`'s `SFTTrainer` / `SFTConfig`:
- pass the model id and set the dtype and quantization through `model_init_kwargs`; pass `peft_config=lora_config`;
- don't apply the chat template yourself (the trainer does); use `assistant_only_loss=True` for conversational data;
- always set `max_length` explicitly; `packing=True` cuts padding for short examples;
- `gradient_checkpointing=True`, `bf16=True` (if supported), `optim="paged_adamw_8bit"`, `seed=<seed>`.

For LLM benchmark evaluation (e.g. `lm-evaluation-harness`), log the exact task name, few-shot count, model and tokenizer revision, batch size and decoding parameters; save per-example outputs (`--log_samples`) for paired tests; copy the harness's `*_stderr` values into the log. If a number disagrees with a paper, check the few-shot count and task variant first; implausibly high scores mean checking for contamination.
