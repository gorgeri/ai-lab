# Pre-registration: are errors of models from other families less correlated? (2026-12-08)

Written before any answer of these models exists. Source: reviewer suggestion (models of independent families).

## Data
Seed-1 sample (450 tasks, tawos.build_tasks(P, 6, 75, 1)), same prompt as condition B (tawos.task_prompt, no system
prompt), one answer per model, temperature 1.0, via OpenRouter (lore/client.py), max_tokens 1500.
New models (five families not used so far): openai/gpt-6.1-terra, google/gemini-3.8-flash, meta-llama/llama-4-maverick,
mistralai/mistral-large-2512, qwen/qwen3-coder. Existing: DeepSeek v4.1 Flash (eval-20261202-180921.jsonl, B no 1),
Claude Sonnet 5.5 (sonnet-20261203.jsonl, B no 1). Budget cap 8 USD.

## Measures
Signed error s = log2(estimate / label); absolute error |s|, missing answer = 2.0.
rho = Pearson correlation of s over tasks where both models answered.

## Decisions
H-X1 (independence): mean rho over all pairs that contain at least one new model < 0.75 -> GO, else NO-GO.
H-X2 (accuracy): median of the 7 single answers (one per model) vs Sonnet single answer:
D = err(Sonnet) - err(7-family median), paired bootstrap 10,000 rounds, seed 1. GO if D >= 0.03 and CI above zero.

## Reported, no decision
Each model's error; full rho matrix; n_eff = k / (1 + (k-1) mean rho) for k = 7; median of the 5 new models alone;
within-project ordering concordance (pairs 2+ steps apart) of each model.

## Script
analysis/crossfamily_run.py, written after this file. Exploratory only: one sample; a GO needs replication on seed 2.

## Amendment (before any Gemini answer existed)
google/gemini-3.8-flash returned HTTP 400 "Reasoning is mandatory" for all 450 calls, so no answer existed. It is rerun
with reasoning effort "low" and max_tokens 4000. Other models unchanged (reasoning disabled).
