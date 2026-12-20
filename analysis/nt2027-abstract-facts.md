# NT-2027 abstract: fact sheet (author writes the text)

Venue rules (analysis/nt2027-call.pdf, analysis/nt2027-ai-policy.pdf):
- Abstract: title, up to 250 words, keywords. Site deadline 28.12.2026; the call PDF says "Send papers by 25 December 2026" (ask organizers which date applies).
- Full paper: 6-8 pages, Springer LNNS template, deadline 25.01.2027. Track 2: Computer Science, ICT.
- AI policy: AI allowed only for language, style, formatting. Not allowed for ideas, hypotheses, methodology, producing or interpreting results, conclusions. The abstract text must be written by the author; this file only lists verified facts.

Current abstract in paper/draft.md is ~400 words: too long, and it lists every result. For 250 words keep one story.

## Facts to use (all verified in analysis/*-result.md)

1. Question: does adding LLM agents to a group improve story-point estimates, given that group gains need different errors?
2. Data: 450 tasks, 6 open-source projects (TAWOS), error = |log2(estimate/label)|, decision rules recorded before each run.
3. Personas did not improve group accuracy (two models: DeepSeek v4.1 Flash, Claude Sonnet 5.5).
4. Error correlation of repeated answers: 0.87 (DeepSeek), 0.96 (Sonnet); five answers carry about the information of one.
5. Seven models from seven developers: mean pairwise error correlation 0.82 (0.78-0.89), effective number of independent answers 1.18 of 7; 7-model median not better than one model (0.622 vs 0.635, CI includes 0).
6. Leader agent not better than the median; separate example sets per agent: correlation only down to 0.85.
7. Positive, replicated: within a project the model orders about 80% of task pairs with clearly different estimates correctly vs about 60% for model-free rules (two samples).
8. Label noise: near-identical tasks differ by ~0.30 log2; at most 28% of model squared error.
9. Conclusion to state in own words: measure error dependence before adding agents.

## Keywords (pick 4-6)
large language models; multi-agent systems; error correlation; wisdom of crowds; story points; software effort estimation
