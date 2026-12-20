# Novelty check: predicting a coding agent's own execution cost (2026-12-07)

Idea: a "CEO" agent predicts a worker coding agent's cost on a task (tokens, tool steps,
wall time, $, pass/fail) from the task text, before running it. Ground truth comes from the
agent's own run logs.
- A: predict from text
- B: probe run (short cheap partial run used as the estimate)
- C: route tasks to cheaper or stronger models using these predictions

Sources searched: arXiv API (about 30 queries), OpenAlex (5 queries). Semantic Scholar
returned HTTP 429 on every call, so it adds nothing here. General web search was not used.
Every arXiv id below was checked against the arXiv API record (title matches).
"Verified" means the record exists. I read the abstracts only, not the full papers.

## Closest prior work

| # | Paper | Year | Id | What it does | Overlap |
|---|---|---|---|---|---|
| 1 | How Do AI Agents Spend Your Money? Analyzing and Predicting Token Consumption in Agentic Coding Tasks | 2026 | arXiv 2604.22750 | 8 frontier LLMs on SWE-bench Verified. Asks if models can predict their own token cost before execution (best r = 0.39, they underestimate). Same task varies up to 30x in tokens. Human-rated difficulty only weakly matches token cost. | FULL for A, including the human-vs-agent comparison |
| 2 | Can your AI agent be cheaper? Effects of task specifications on token spend in agentic coding tasks | 2026 | arXiv 2608.25399 | 2,700 runs. A bare user story costs 29.7% more tokens than a full spec. Predicts the token-spend distribution of an unseen task from a single cheap probe, within 36%. | FULL for B |
| 3 | TokenCast: Forecasting Token Consumption During LLM Agent Execution | 2026 | arXiv 2609.35760 | Updates a cost forecast as segments of the run finish. SWE-bench Verified, 6 models. Budget-control replay saves 21% of tokens. | FULL for B (as an online forecast) |
| 4 | SWE-Router: Routing in Multi-turn Agentic Software Engineering Tasks | 2026 | arXiv 2607.00053 | Cheap model runs a few turns, then a router reads the partial trajectory and decides whether to escalate. Proves that routing from text alone has an error floor. | FULL for B+C |
| 5 | Reducing Inference Cost of Coding Agents with Timeout Cascades | 2026 | arXiv 2611.24324 | Small model first, escalate on failure or timeout. Cuts GPU cost up to 33% on SWE-bench Verified and nearly matches an oracle router. | FULL for C (a strong simple baseline) |
| 6 | Triage: Routing SE Tasks to Cost-Effective LLM Tiers via Code Quality Signals | 2026 | arXiv 2604.07494 | Routes tasks to Haiku/Sonnet/Opus-like tiers using code-health features, on SWE-bench Lite. | FULL for C |
| 7 | Agent-as-a-Router: Agentic Model Routing for Coding Tasks | 2026 | arXiv 2606.22902 | Routing that learns from execution feedback. CodeRouterBench has about 10K tasks scored for 8 LLMs. | PARTLY (C) |
| 8 | TwinRouterBench | 2026 | arXiv 2605.18859 | Benchmark for step-level routing in agents, with SWE-bench and realized API spend. | PARTLY (C) |
| 9 | Planner-as-Router | 2026 | arXiv 2609.32917 | The planner assigns a model tier to each subtask at plan time. This is close to the "CEO assigns" setup. Not on coding. | PARTLY (C, CEO framing) |
| 10 | ACEM: A Cost Estimation Model for Agentic Software Engineering | 2026 | arXiv 2608.02582 | Maps story points, function points and use-case points to token cost. Constants are symbolic and not calibrated: the authors ask others to fit it with real data. | PARTLY. Closest to the SP-to-agent-cost link, but has no data |
| 11 | What Makes Software Issue Resolution Tasks Difficult for Agents? | 2026 | arXiv 2608.18280 | Predicts agent pass/fail from static task features (AUC 0.863). Uses the CoderForge trajectories. | FULL for A (pass/fail target) |
| 12 | DARE: Difficulty Analysis for Repair Enhancement | 2026 | arXiv 2611.05797 | Predicts the multi-agent failure rate from 151 static features. | FULL for A (pass/fail) |
| 13 | Agent psychometrics: task-level performance prediction in agentic coding benchmarks | 2026 | arXiv 2604.00594 | IRT plus task features. Predicts per-task success for unseen benchmarks and unseen LLM+scaffold combinations. | FULL for A (pass/fail) |
| 14 | Disentangling Task Difficulty from Run-Level Failure in Agent Failure Prediction | 2026 | arXiv 2610.05572 | Shows that most of the AUROC of failure predictors comes from task difficulty, not from the run. Task-level allocation beats early abort under fixed budgets. | PARTLY. Key methodological warning for A and B |
| 15 | Measuring AI Ability to Complete Long Software Tasks (METR) | 2025 | arXiv 2503.14499 | Human task time vs agent success. Defines the 50% time horizon. | PARTLY. Human time as a predictor of agent success, not of agent cost |
| 16 | An Execution Informed Framework for Runtime Estimation and Updating in Coding Agents | 2026 | DOI 10.5281/zenodo.23613203 (OpenAlex record found, not on arXiv) | Predicts and updates the remaining wall time of a coding agent run. 262 trajectories. | FULL for B (wall-time target) |
| 17 | BAGEN: Are LLM Agents Budget-Aware? | 2026 | arXiv 2606.00198 | Agents predict lower and upper bounds on remaining budget at each step. Frontier models are over-optimistic. | PARTLY (A/B self-estimation) |
| 18 | Tokenomics: Quantifying Where Tokens Are Used in Agentic SE | 2026 | arXiv 2601.14470 | Token breakdown by SDLC phase, ChatDev, 30 tasks. Descriptive only. | NO (descriptive) |
| 19 | CodeHealth Predicts the Token Cost of Agentic Code Review | 2026 | arXiv 2610.21914 | Pre-registered study, 465 PRs. Code health predicts the review agent's token cost. | PARTLY (A, review tasks) |
| 20 | Fail-Fast, Restart-Smart / EarlyEval / Early Terminal Reward Prediction | 2026 | arXiv 2608.03222, 2609.02783, 2609.31995 | Predict the outcome of a SWE-agent run from its trajectory prefix and stop or restart early. | PARTLY (B, pass/fail target) |
| 21 | RouteLLM | 2024 | arXiv 2406.18665 | Learned strong/weak router trained on preference data. Single-turn. | PARTLY (C, not agentic) |
| 22 | FrugalGPT | 2023 | arXiv 2305.05176 | LLM cascade to cut cost. Single-turn. | PARTLY (C, not agentic) |
| 23 | Budget-Aware Tool Use (BATS) | 2025 | arXiv 2511.17006 | Tool-call budget tracker for web agents. | NO (not prediction) |
| 24 | Scaling LLM Test-Time Compute Optimally | 2024 | arXiv 2408.03314 | Allocates compute by estimated prompt difficulty. | PARTLY (general principle) |
| 25 | Story Point Estimation Using LLMs / LLM multi-agent agile estimation | 2026 / 2025 | arXiv 2603.06276, 2509.14483 | LLMs predict human story points. This is David's existing area. | NO (human SP target) |

## Verdict per variant

**A. Predict cost from text: DONE.**
Paper #1 asks almost exactly this question: can an agent predict its own token cost
before execution? It also reports that human difficulty ratings only weakly align with agent
cost. Pass/fail from static features is done several times (#11, #12, #13). Paper #4 argues
there is a theoretical floor for predicting from text alone, and #1 finds up to 30x
run-to-run variance. Both suggest that a text-only predictor hits a ceiling, much like
David's story-point plateau.

**B. Probe run: DONE.**
Papers #2 (single cheap probe, within 36%), #3 (online forecast), #4 (partial cheap run,
then a routing decision) and #16 (wall time) cover it. The early-outcome papers (#20) cover
the pass/fail version.

**C. Routing: DONE.**
Papers #4, #5, #6 and #7 route coding-agent tasks by predicted difficulty or cost. #5 finds
that a plain "small first, escalate on timeout" cascade nearly matches an oracle router. Any
new router must beat that baseline, and it is hard to beat.

## What is still open (narrow, honest)

The whole field is about 12 months old and moving fast. Everything below is incremental,
not a new direction.

1. **Real team story points vs measured agent cost.** Paper #1 uses the SWE-bench Verified
   difficulty buckets, which are post-hoc time estimates by OpenAI annotators. Nobody has
   tested real sprint story points, given by the team before the work, against measured
   agent cost. ACEM (#10) proposes the mapping but has no data. Testable question: "Does
   human SP predict agent tokens, $ or pass rate, after controlling for ticket length?"
   This connects directly to David's TAWOS paper.
2. **Noise ceiling, both sides.** David already measures human SP label noise on TAWOS
   near-duplicates. The new measurement is run-to-run agent cost variance on the same ticket
   (rerun k=3 to 5). Then compare: is the agent-cost label noisier or cleaner than the human
   SP label? This tells a CEO agent whether any estimator can beat "just run a cheap probe".
   #1 and #2 report variance, but nobody puts it next to human-label noise.
3. **Text vs probe vs cascade, on non-benchmark tickets.** On his own agent-office logs,
   compare a text predictor (LLM SP, LLM self-estimate), a probe, and the #5 timeout
   cascade. This is a replication of known methods on real-world tasks, not on SWE-bench.
   It is valuable as a short empirical note, not as a method paper.

Risks:
- With 50 to 200 own tasks, the confidence intervals will be wide. This is a short or
  workshop paper.
- TAWOS tickets are not easily executable: you need the repo at the right commit and tests.
  The ground-truth cost must come from tasks the agent actually ran, so those are his own
  logs. Human SP then has to be collected for those tasks: David plus 1 or 2 colleagues
  estimating blind.
- Budget: about $0.5 to $2 per Sonnet-class run. 30 tasks x 3 reruns = about $50 to $150.
  $50 covers roughly 30 tasks x 2 reruns, or reuses existing logs plus a small set of reruns.
- pass/fail on his own tasks needs a verifier (tests or a review gate). Without one, use only
  cost targets.

## Bottom line

Best angle: on real tickets, does pre-work human story-point labeling predict measured
coding-agent cost, and is agent-cost run-to-run noise larger than the human SP noise ceiling?
Closest paper: arXiv 2604.22750 (How Do AI Agents Spend Your Money?), plus 2608.25399 for the
probe and 2608.02582 (ACEM) for the SP-to-token mapping.
Data needed: 30+ own agent-office tasks with full run logs (tokens, steps, time, $), k>=2
reruns each, blind human SP for the same tasks, and the existing TAWOS near-duplicate noise
numbers.
