# Pre-registration: is the model scored against text the team never saw? (2026-12-07)

Written before any model answer on these tasks exists and before any error was computed. Counts of usable tasks were
looked at (below); nothing else.

## Why
All our errors compare the model, reading the FINAL ticket text, with story points the team set EARLIER, on the text
as it was then. Pasuksmit et al. 2022 (DOI 10.1007/s10664-022-10192-9) show tickets are often edited after planning.
If the final text differs, part of the model's error may come from the mismatch, not from the model.

## Data
- TAWOS MySQL dump (figshare DOI 10.5522/04/21308124, md5 e9c5ecc7649d55f0cf2fb4efb5664494), Change_Log extracted by
  analysis/tawos_dump_extract.py -> lore-generator/data/tawos-history.jsonl.
- The dump's Estimation_Date is not usable (it equals Creation_Date; every first "empty -> value" Story Points change is
  later) and Description_Changed_After_Estimation is 0 for every issue. Own definition:
  estimation time = date of the first Story Points change from empty to a value; if the first Story Points change starts
  from a value (points set at creation) or there is none, estimation time = Creation_Date.
- Usable task: eligible in our loader (tawos.eligible), at least one description change after estimation time.
  Old description = "from" of the first such change; final description = "to" of the last description change.
  Title the same way from "summary" changes (if none after estimation, the current title for both).
  Both texts pass through the same cleaner (drop {code}/{noformat}/{panel} blocks, Jira markup marks, collapse spaces).
- Counts seen: usable 2599 study / 1501 other; with description length changed by at least 20%: 1296 / 670.

## Sample
Tasks with relative length change >= 20% (otherwise the two texts are near the same and the test has no power).
Amendment before any call: the prompt keeps only the first 300 words of the description, so tasks whose two prompts
come out identical are removed before sampling (count reported).
Study projects (DM, DNN, EVG, MULE, TIMOB, TISTUD): 400 tasks, replication (other 17): 300 tasks, random.Random(7)
sample. Each task asked twice, once per text version, everything else identical: same 8 most recent labelled tasks of
the project as examples, same scale, same prompt (tawos.task_prompt), Sonnet, NEUTRAL system prompt, same call as
pairs_run.py. 1400 calls.

## Measures
- Error = |log2(estimate / label)|; a missing answer counts 2.0.
- Primary label: final story points (the label used everywhere in the paper).
- G = mean over tasks of error(final text) - error(old text). Positive = the old text fits the team's number better.
- 95% interval: paired bootstrap over tasks, 10,000 rounds, seed 1.

## Decision
GO ("part of the plateau is text drift") only if on the study sample G >= 0.03 and the interval excludes zero, AND on
the replication sample G > 0. Otherwise NO-GO. If G <= -0.03 with the interval below zero, report that the final text
helps the model (the paper's errors are then optimistic), also NO-GO for the hypothesis.

## Secondary (reported, no decision)
- Same G with label = story points at estimation time (the value set first; for points set at creation, the "from" of
  the first change, or the final value if never changed).
- Share of eligible tasks whose points changed after estimation, and by how much (|log2(final / first)|).
- G split by the size of the text change (20-50%, over 50%).

## Script
analysis/esttext_run.py, written after this file.
