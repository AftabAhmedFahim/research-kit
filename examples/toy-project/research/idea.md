SYNTHETIC EXAMPLE: not real results.

# Idea: NormLoRA, normalisation-aware adapters for Bengali sentiment

## Problem
Sentiment classifiers for Bengali are usually built by fully fine-tuning a multilingual encoder, which needs a GPU budget student teams rarely have and overfits with a few thousand labels. Bengali text online also mixes Unicode forms (pre-composed vs decomposed characters such as য় vs য + ়) and romanised "Banglish", which fragments the tokenizer's vocabulary.

## Method
1. **Normalisation front-end.** Apply Unicode NFC, map visually identical code-point sequences to one canonical form, and transliterate romanised Bengali to Bangla script with a rule-based transliterator before tokenisation.
2. **LoRA adapters.** Freeze an XLM-R base encoder and train rank-r LoRA adapters on the query and value projections of every attention layer, plus a linear classification head on the [CLS] representation.
   - The adapted weight is W' = W + (alpha / r) * B A, with A in R^{r x d}, B in R^{d x r}, r = 8, alpha = 16.
3. **Loss.** Cross-entropy with label smoothing epsilon = 0.1.

## Contributions (to be supported by the log)
- C1: LoRA (r = 8) reaches macro-F1 within 1 point of full fine-tuning while training about 0.3% of the parameters.
- C2: The normalisation front-end improves macro-F1 for both LoRA and full fine-tuning, most on romanised inputs.
- C3: An ablation over LoRA rank (2, 4, 8, 16).

## Design choices
- Macro-F1 is the primary metric because the classes are imbalanced (positive 48%, neutral 21%, negative 31%).
- Three seeds per configuration; we report mean ± standard deviation.
