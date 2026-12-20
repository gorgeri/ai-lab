# Skills and workflows for rewriting the paper within the NT-2027 AI policy (2026-12-08)

Scope: which Claude Code skills can help the author rewrite `paper/draft.md` himself into an academic paper for NT-2027 (Springer LNNS, 6-8 pages). Read-only research. Nothing was installed or executed. Local skills were judged from their frontmatter (plus a short body read for five of them); web skills from their GitHub API record and README on 2026-12-08.

## 0. What the policy allows, and what that means for tooling

`analysis/nt2027-ai-policy.pdf` permits AI only for (a) language and grammar proofreading, (b) stylistic improvement and clarity, (c) technical formatting, and adds that such use "must not affect the scientific content, meaning, or conclusions". It prohibits AI for generating ideas, hypotheses, objectives, methodology, conclusions and contributions, for producing or interpreting results, and for creating references, data, tables or figures. Detector output is "supportive indicators" only; decisions rest on quality, validity and author transparency.

Working rule derived from that, used to judge every skill below:

| Use | Status |
|---|---|
| AI asks questions; the author answers and writes | allowed (coaching) |
| AI flags unclear, unsupported, promotional or ungrammatical sentences in text the author wrote | allowed (style, clarity) |
| AI corrects grammar and register of an author-written sentence without changing the claim | allowed |
| AI formats to the template, checks reference syntax, checks that a cited paper exists | allowed (formatting, verification) |
| AI simulates a reviewer and lists weaknesses | grey: fine as a list of questions; the author must decide the response and write it. Do not adopt an AI-proposed reinterpretation of a result |
| AI drafts a section, proposes a contribution statement, interprets a table, writes the conclusion | prohibited |
| AI rewrites text so that a detector scores it lower | not appropriate: the goal is honest authorship, and the policy asks for transparency |

Two things outside the scope of "which skill" that the author should know:

1. The policy covers the research, not only the prose. `analysis/fable-hypotheses-2026-12-05.md` and `analysis/fable-hypotheses-round2-2026-12-05.md` are, by their titles and the header of the first file, AI-written hypothesis proposals for this paper (I read only the first 12 lines of one file). Any result section that descends from an AI-proposed hypothesis falls under "generating research ideas, hypotheses". The author and supervisor should decide which of the 13 result subsections are the author's own questions and keep those. This also helps with length (see section 3).
2. Dates disagree between sources. The call PDF (`analysis/nt2027-call.pdf`) says "Send papers by 25 December 2026". The conference site (https://www.icnt.ba/en/call-for-papers, read today) lists abstracts 28 December 2026, full manuscripts 25 January 2027, notification 15 February 2027, camera-ready 15 May 2027. Confirm by e-mail ([email removed]).

## 1. Top 3 recommended workflows (ranked)

### Rank 1. Author-writes loop with installed skills plus one Markdown-only language skill

Lowest risk, no code execution, closest to the policy. One external install (sciwrite), which is plain Markdown.

| Step | Who writes | Skill | How |
|---|---|---|---|
| 1. Learn the genre | author | `socratic-tutor` (installed) | "Teach me how a 6-8 page empirical conference paper is built: research question, CARS introduction, threats to validity, hedging." Two or three sessions. The skill quizzes; it does not write the paper |
| 2. Outline coach | author | `mattpocock-skills:grilling` or `agent-skills:interview-me` (installed) | The author states the one claim the paper makes. The skill asks one question at a time ("which table supports this?", "what did you not test?"). The author writes the outline (one sentence per paragraph) by hand from his answers |
| 3. Draft | author | none | Written by the author, preferably in the language he thinks in (Ukrainian or Russian), then translated by himself. A fresh file, not an edit of `draft.md` |
| 4. Section critique | author revises | `ecc:scientific-thinking-scholar-evaluation` (installed), targeted mode | One section at a time against its rubric (problem and question, literature, methodology, data, analysis, results, limitations, writing). Ask for findings and questions only, no rewritten text |
| 5. Language edit | AI edits language only | `labarba/sciwrite` (external, Markdown only) | Passes: clutter, verbs, sentence structure, terminology consistency, numbers vs tables, abstract. Its README states it does not change scientific content or strengthen or weaken claims. Accept or reject each edit |
| 6. Tone check | author revises | `no-ai-slop` in Detect mode (installed) | Lists named patterns with the quoted line; "Do not rewrite" is part of that mode. Use it to find promotional wording. Ignore its advice to be "more opinionated" |
| 7. Reference check | AI verifies | `ecc:scientific-db-openalex-database` (installed) | Resolve each of the 26 references by DOI or title; fix metadata. Verification only, no new references proposed |
| 8. Reviewer simulation | author responds | `ecc:scientific-thinking-scholar-evaluation`, comprehensive mode, optionally wrapped in `ecc:santa-method` (two independent reviewers) | Output: a list of weaknesses. The author writes the responses and the changes |
| 9. Formatting | AI formats | `anthropic-skills:docx` (installed) | Move the final text into `TemplateNT2027.doc` (10 pt Times New Roman, numbered uppercase headings, "Fig.1." and "Table 1." captions, bracketed numeric citations) |

### Rank 2. Same loop, with Imbad0202/academic-research-skills (ARS) for steps 2 and 8

Stronger coaching and reviewer simulation, at the cost of an install with more moving parts.

- Step 2: `academic-paper` in `plan` mode (the README describes it as walking the author through structure by Socratic dialogue) or `outline-only`.
- Step 8: `academic-paper-reviewer` in `guided` or `methodology-focus` mode (panel of editor, three reviewers and a devil's advocate in `full`). The README states live reviews are marked `NOT_CALIBRATED` and no score maps to accept or reject.
- Step 7: `citation-check` mode (Semantic Scholar lookups).
- Extra: `disclosure` mode drafts an AI-use statement, which matches the policy's "formal statement regarding AI tool usage" clause. The author must make it truthful.
- Do NOT use: `full` mode, the 10-stage `academic-pipeline`, `abstract-only`, `revision` (these generate text or content).
- Risks: licence CC BY-NC 4.0; needs `ANTHROPIC_API_KEY`; resolvers and optional cross-model calls send data off the machine (README points to DATA_FLOWS.md); Python optional. It is an install of third-party code, so it needs the author's explicit decision.

### Rank 3. K-Dense skills as read-only checklists

`K-Dense-AI/scientific-agent-skills` contains `scientific-writing` and `peer-review` skills. Their value here is the checklist content (evidence outline before prose, unsupported claims go to an "unresolved issues" list, review criteria). Read the SKILL.md files on GitHub and use the checklists by hand or paste them into a session. Do not install the companion `claude-scientific-writer`: its README says it produces "publication-ready" papers from a single prompt, which is exactly what the policy prohibits; it also needs Python 3.10+, LaTeX, and API keys.

## 2. Full list

### 2.1 Installed locally

Scanned: 84 skills in `~/.claude/skills/` and all `SKILL.md` under `~/.claude/plugins/cache/` (26 plugin directories), grepped for academic, scientific, scholar, peer review, manuscript, citation, latex, socratic, tutor, IMRaD, literature review.

| Skill | What it does (from frontmatter) | Use in this rewrite | Risk |
|---|---|---|---|
| `ecc:scientific-thinking-scholar-evaluation` | Rubric evaluation of papers, methods sections, evidence quality, citation support; modes comprehensive, targeted, comparative; 1-5 scale | Section critique and reviewer simulation. Best local fit | Scores are uncalibrated. Keep it to findings; do not let it rewrite |
| `socratic-tutor` | Structured tutoring on explicit "teach me": placement, skill map levels 0-5, spaced review, final assessment | Teach the author academic-writing conventions and the statistics vocabulary he needs to defend his own methods | Built for learning a topic, not for editing a document. It will not critique the draft |
| `mattpocock-skills:grilling` | "Grill the user relentlessly about a plan, decision, or idea" | Outline coach: forces the author to state claim, evidence and limits in his own words | Not academic-specific; give it the framing |
| `agent-skills:interview-me` | One question at a time until about 95% confidence about intent | Alternative outline coach, gentler | Same |
| `agent-skills:doubt-driven-development` | Fresh-context adversarial review of each decision | Second opinion on a claim-evidence chain | Software-oriented wording |
| `ecc:santa-method` | Two independent reviewers with one rubric must both pass; fix and re-review loop | Wrapper for reviewer simulation with the scholar-evaluation rubric | The "fix" half of the loop must be done by the author, not the agent |
| `llm-council`, `ecc:council` | Five (or four) advisors analyse a decision and rank each other | Only for decisions such as "which 3 of 13 result subsections stay" | That decision is scientific scope. Use as questions; the author and supervisor decide |
| `ecc:scientific-thinking-literature-review` | Search planning, screening, synthesis, citation checks, evidence log | Search plan and citation checks for Related Work | Its "synthesis" step writes content. Use search and citation-check parts only |
| `ecc:scientific-db-openalex-database` | OpenAlex REST lookups: DOI resolution, metadata, citation counts | Verify that each reference exists and its metadata is right | Makes network calls to OpenAlex; send titles and DOIs only |
| `no-ai-slop` | Edits drafts to be sharper and less AI-sounding, or detects patterns without rewriting | Detect mode only, as a tone lint on author-written text | Edit mode pushes toward "more opinionated", active, blog voice; that conflicts with academic register. It is not a detector-evasion tool (its text says "AI detectors guess") |
| `humanizer:humanizer` (plugin 4.0.0) | Rewrites AI-sounding text; marks tells such as contrasts, triads, inflated claims, sales language | Step 1 of its method ("mark the tells") is useful to locate advertising tone | NOT appropriate as a rewrite pass over AI-generated text: that would be cosmetic treatment of text the author did not write. Its own README says it "does not try to get past AI detectors", so it is not an evasion tool, but running it on a machine-written draft does not make the draft the author's. The fix for "AI ears" is authorship |
| `ecc:article-writing` | Writes long-form articles in a voice derived from examples | None | Prohibited use: it drafts content. Also tuned for blog and brand voice |
| `research-sources` | Reads X, LinkedIn, Reddit, Hacker News, YouTube, App Store | None | Wrong source types for a scholarly paper |
| `ecc:deep-research`, `anthropic-skills:deep-research`, `ecc:research-ops` | Cited web research reports | Background reading for the author only | Output must not be pasted into the paper |
| `anthropic-skills:docx`, `anthropic-skills:pdf` | Create and edit Word and PDF files | Formatting into the NT-2027 Word template; reading the template and policy PDFs | None beyond normal review of the output |
| `superpowers:brainstorming`, `agent-skills:idea-refine` | Idea generation | None | Prohibited use (ideas, hypotheses) |
| `arena` | 16-100 agents compete on one task | None | Generates content; high cost |
| `david-voice` | Slack and Linear replies in the author's voice | None | Explicitly not for documents |

Not found locally: any LaTeX or Springer template skill, any IMRaD-specific writing coach.

### 2.2 Public skills (all URLs fetched 2026-12-08 unless marked)

Stars and last push are from the GitHub API on that date.

| # | Repository | Maintainer | Stars / last push | What it does | Fit | Code execution |
|---|---|---|---|---|---|---|
| 1 | https://github.com/labarba/sciwrite | Lorena Barba (labarba) | 1,211 / 2026-11-07; licence listed in awesome index as CC-BY-4.0 | Writing-quality review based on Sainani's "Writing in the Sciences": clutter, voice and verbs, sentence and paragraph structure, terminology, numbers and citations, abstract. Findings tagged CRITICAL, MAJOR, MINOR with a proposed revision. States it does not change content, data or claims | Best language-edit fit; matches the permitted list exactly | None (plain Markdown; repo scripts are tests only). Install: `/plugin install sciwrite --marketplace labarba/sciwrite` or copy the folder |
| 2 | https://github.com/Imbad0202/academic-research-skills | Imbad0202 | 60,033 / 2026-12-08; CC BY-NC 4.0 | Five skills: deep-research (incl. socratic mode), academic-paper (11 modes incl. plan, outline-only, citation-check, disclosure, revision-coach), academic-paper-reviewer (6 modes), academic-pipeline, sr-screener. README: user "remain[s] the author"; contrasts itself with a "humanizer" | Good for outline coaching and reviewer simulation in guided modes. Full and pipeline modes are out of policy | Needs `ANTHROPIC_API_KEY`; Python optional; pandoc and tectonic optional; external resolvers |
| 3 | https://github.com/K-Dense-AI/scientific-agent-skills (old name `claude-scientific-skills` redirects here) | K-Dense AI | 59,938 / 2026-12-07; MIT | 177 skills. Relevant: `scientific-writing` (evidence outline, then prose; integrity rules; asks to be cited if it materially helped), `peer-review`, `scholar-evaluation`, `literature-review` (the installed ECC `scientific-thinking-*` skills appear to be ports of these) | Checklist reference. `scientific-writing` drafts prose, so not as a writer | `scientific-writing` calls local Python CLIs (offline, per its SKILL.md) |
| 4 | https://github.com/K-Dense-AI/claude-scientific-writer | K-Dense AI | 2,631 / 2026-11-11; MIT | Research-then-draft pipeline that outputs a full paper PDF from one prompt | NOT appropriate under this policy | Python 3.10+, LaTeX, `ANTHROPIC_API_KEY`, Parallel API key |
| 5 | https://github.com/WenyuChiou/academic-writing-skills | WenyuChiou | 567 / 2026-12-06; MIT | Two skills: `academic-writing-skills` (plans, drafts, revises) and `paper-review` (four-pass, review-only by default, located findings). README says it is not a way to avoid AI detection | `paper-review` fits section critique. The writing skill drafts text: do not use for drafting | Python helper scripts (`manuscript_check.py`, `audit_citations.py`); can write Track Changes into .docx |
| 6 | https://github.com/lcrawfurd/claude-skills (site https://lcrawfurd.github.io/claude-skills/) | Lee Crawfurd | 18 / 2026-09-02; no licence | `paper-review` built on five published referee guides (Edmans, Nyhan, Humphreys, Blattman, Evans and Bellemare); `pre-submission-review` (six agents: spelling, internal consistency, unsupported claims, notation, tables and figures, contribution) | Good reviewer simulation and consistency check. Written for economics; the consistency and unsupported-claim agents transfer | Review skills are prompt-only. "Coarse Review" runs a pipeline and an external OCR service: skip |
| 7 | https://github.com/lingzhi227/agent-research-skills | lingzhi227 | 493 / 2026-02-27; no licence | Research skills incl. `self-review` (structured review form, several reviewer personas) | Optional reviewer simulation | Not checked |
| 8 | https://github.com/neuromechanist/research-skills | neuromechanist | 62 / 2026-12-05; BSD-3-Clause | Marketplace: project management, literature review, figures, reports, grants; has a `paper-review` skill per a third-party listing | Minor | Not checked |
| 9 | https://github.com/xz-liu/mean-reviewer-skill | xz-liu | 60 / 2026-04-12; no clear licence | Role-plays a hostile reviewer | Optional stress test after the paper is otherwise finished | Not checked |
| 10 | https://github.com/jingkarqi/writing-in-the-sciences-skill | jingkarqi | 8 / 2026-04-04; MIT | Draft-and-revise skill on the same Sainani method, written for Codex | Superseded by sciwrite | Not checked |
| 11 | https://github.com/O0000-code/awesome-academic-skills | O0000-code | 121 / 2026-12-07; CC0 | Index of academic skills by research stage, with licence and runtime tags per entry | Use to find more; source of rows 12-14 | n/a |
| 12 | https://github.com/anthropics/skills | Anthropic | 205,721 / 2026-12-04 | 19 skills. No academic-writing skill. Relevant: `docx`, `pdf`, `doc-coauthoring` | `docx` and `pdf` already installed. `doc-coauthoring` not read; it co-writes, so check before use | docx and pdf run scripts |
| 13 | LaTeX helpers listed in the index, not individually verified: `ndpvt-web/latex-document-skill`, `calix-l/awesome-latex-skills`, `openraiser/paperfit` | various | not fetched | LaTeX templates, compile fixes, layout fitting | Not needed: the NT-2027 template is Word (`TemplateNT2027.doc`). The index lists no Springer, LNCS or LNNS skill | Need a LaTeX toolchain |
| 14 | Detector-evasion rewriters listed in the index, not individually verified: `yezery/aigc-down-skill`, `beizi6/anti-aigc-zh`, `cangtianhuang/humanizer-academic-zh`, `momo2young/humanize-academic-writing`; and https://github.com/blader/humanizer (78,225 stars, 2026-11-19, MIT; "removes signs of AI-generated writing") | various | see left | Rewrite text to lower AI-detector scores or remove AI tells | NOT appropriate. They treat the symptom, and using them to pass off machine text conflicts with the policy's transparency requirement | n/a |

Could not verify: `SNL-UCSB/paper-writing-skill` (rhetorical-move templates for CS and systems papers, MIT per the index). It appears in web search and in the awesome index, but https://github.com/SNL-UCSB/paper-writing-skill and its API record returned HTTP 404 three times today. Treat as unavailable.

Also not found: a public skill specifically for Springer LNNS or for the NT conference template.

## 3. What makes a 6-8 page LNNS empirical SE paper read as academic

### 3.1 Hard constraints (from the conference's own files)

Source: `TemplateNT2027.pdf` from https://www.icnt.ba/en/call-for-papers (text extracted today) and the call.

- 6-8 pages. 10 pt Times New Roman throughout; page about 176 x 250 mm.
- Fixed elements: title (12 pt bold, uppercase), authors, affiliations, ABSTRACT (italic), Keywords, `1. INTRODUCTION`, free middle sections (the template calls them "OTHER TOPICS", with `2.1.` subsections), `CONCLUSION`, `REFERENCES`, then a CORRESPONDANCE block with a photo and address for every author.
- Captions "Fig.1. ..." and "Table 1. ..."; numbered equations; citations as `[1]`; Springer-style reference entries.
- "The author can cite a maximum of three of his the paper" (self-citation cap of three).
- Site: abstract of 250 words at the abstract-submission stage.
- The middle sections are free. The current draft's choice to put Results (3.5) and Limitations (3.6) inside "3. RESEARCH METHODOLOGY" is not required by the template.

### 3.2 Where the current draft stands

Measured on `paper/draft.md` today:

| Item | Draft | Target for 8 pages (estimate) |
|---|---|---|
| Total words | 8,578 | about 3,000-3,500 including abstract and references. Estimate: a 10 pt page of this size holds roughly 500 words of plain text; tables, figures, references and the author block take 2-3 pages |
| Section 3 (methods + results) | 5,636 words, 13 result subsections (3.5.1-3.5.13) | 3-4 results that answer 2-3 research questions |
| Results placement | inside Methodology | own section, followed by a Discussion with threats to validity |
| Figures / tables | 4 / 5 | 3-5 floats in total |
| References | 26 | 15-25 is typical for this length (my estimate from the format, not a rule); 26 is fine if the text shrinks |
| First person | 0 occurrences of "we" or "our" | either is acceptable; consistency matters |

The largest single cause of a "rewrite almost everything" verdict is likely scope, not sentences: thirteen findings in a paper that has room for three reads as a lab log. A reviewer cannot tell which result is the contribution. Selecting the claim is a scientific decision and belongs to the author and supervisor.

### 3.3 Structure that reviewers expect

Mapped to the ACM SIGSOFT Empirical Standards, General Standard, essential attributes (https://www2.sigsoft.org/EmpiricalStandards/docs/standards; fetched today, first half of the page read). The closest method-specific standards for this study are Benchmarking and Data Science.

1. Introduction (about 0.75 page). Swales' CARS moves: establish the territory, establish the niche (the gap), occupy the niche (Swales 1990). End with 2-3 numbered research questions or hypotheses and at most three contributions. The General Standard requires a stated question and why it matters.
2. Related work (0.5-0.75 page). Grouped by idea, each group ending with what it leaves open for this study. Synthesis, not a list of who did what. About 12-18 citations here.
3. Method (1.5 pages). Data (source, selection, counts), conditions, models and versions, metric, statistical procedure, what was fixed before the runs. Enough to reproduce: the General Standard asks for what, where, when and how data were collected and analysed. For LLM studies also state model version and date, temperature, number of repetitions and how nondeterminism was handled (the Benchmarking standard requires enough repetitions to assess stability).
4. Results (2 pages). One subsection per research question, in the same order. Each: one sentence of what was measured, the table or figure, the number with its interval, no interpretation.
5. Discussion (0.75-1 page). What the results mean, alternative explanations, relation to prior work, then threats to validity under the four usual headings (construct, internal, external, conclusion). The Experiments standard flags threats that are listed but not tied to the results.
6. Conclusion (0.25 page). Answers to the research questions, one limitation, one piece of future work. No new numbers. The General Standard flags conclusions written as if the stated limitations did not exist.
7. A data and code availability sentence (desirable, not essential, in the General Standard).

### 3.4 Tense

Consistent across the university guides found (e.g. UAH "Verb Tense in Scientific Manuscripts", Geneseo medical-writing guide, MDPI author blog, 2026):

- Past for what was done and found: "450 tasks were sampled", "the correlation was 0.87".
- Present for established knowledge, for what a table shows, and for interpretation: "Table 2 shows", "this suggests".
- Present perfect for a body of prior work ("several studies have reported"); past for a single prior study treated as an event ("Lorenz et al. found").

### 3.5 Hedging and claims

- Match the verb to the evidence. One dataset and two models support "on this dataset", "for the two models tested", "the results suggest"; they do not support "LLM agents do not", "proves", "always".
- Hedge the interpretation, not the measurement. "The correlation was 0.87" needs no hedge. "This indicates that five answers carry little more information than one" does. Hyland's account of hedging in research articles is the standard reference: readers may not share the writer's interpretation, so interpretation is stated with caution.
- No evaluative adjectives about the paper's own work (novel, comprehensive, robust, striking, surprisingly). The General Standard lists "language that is not misleading" and warns against overstated novelty.
- State null results as plainly as positive ones, with the interval.
- No causal wording without a design that supports it (the Data Science standard flags this).

### 3.6 What reads as advertising or machine-written (and how to avoid it honestly)

- Contribution lists longer than three items, each beginning with a strong noun phrase.
- Sentences that announce importance instead of stating a fact; summary sentences that close every paragraph.
- Uniform paragraph shape and length across sections.
- A paper that reports everything the project did.
- The remedy is not a rewriting tool. It is: a narrower claim, sentences written by the author from his own outline, then language correction only. Non-native phrasing that is clear is acceptable in LNNS proceedings; uniform polish with an overloaded scope is what drew the comment.

### 3.7 Springer side

- Proceedings papers follow the volume editor's template; here that is the conference Word template, not the standard LNCS/LNNS LaTeX class.
- Springer Nature's general position (from memory; the policy pages redirected to a login today, so verify at springernature.com): an LLM cannot be an author; use of an LLM is to be documented in the Methods section or equivalent; AI-assisted copy editing of author-written text for readability, grammar and style does not need to be declared. The NT policy is stricter and adds that the Editorial Board may request a formal statement. Keep a short log of where AI was used (language edit, formatting, reference check) so that the statement can be written truthfully.

## 4. Limits of this research

- Local skills: frontmatter only, except `humanizer`, `no-ai-slop`, `scientific-thinking-scholar-evaluation` (partial body). `grilling`, `interview-me`, `socratic-tutor` judged from description.
- Public skills: README or API record only; no SKILL.md was audited for hidden instructions. Read any skill before installing it. Star counts are as returned by the GitHub API today.
- Page-budget numbers in 3.2 are estimates, not conference rules.
- Springer's AI policy text and past NT volume chapters could not be fetched (login redirect).
- The two `fable-hypotheses` files were identified from titles and one header only.

## Sources

- Conference: https://www.icnt.ba , https://www.icnt.ba/en/call-for-papers , https://www.icnt.ba/public/download/TemplateNT2027.pdf , https://www.icnt.ba/public/download/policyAi.pdf
- ACM SIGSOFT Empirical Standards: https://www2.sigsoft.org/EmpiricalStandards/docs/standards
- Skills: https://github.com/labarba/sciwrite , https://github.com/Imbad0202/academic-research-skills , https://github.com/K-Dense-AI/scientific-agent-skills , https://github.com/K-Dense-AI/claude-scientific-writer , https://github.com/WenyuChiou/academic-writing-skills , https://github.com/lcrawfurd/claude-skills , https://github.com/lingzhi227/agent-research-skills , https://github.com/neuromechanist/research-skills , https://github.com/xz-liu/mean-reviewer-skill , https://github.com/jingkarqi/writing-in-the-sciences-skill , https://github.com/O0000-code/awesome-academic-skills , https://github.com/anthropics/skills , https://github.com/blader/humanizer
- Tense guides: https://www.uah.edu/images/administrative/perl/resources/verbtensescientificmanuscripts.pdf , https://milnepublishing.geneseo.edu/medical-writing/chapter/2-when-to-use-the-past-and-present-tense-of-verbs/ , https://blog.mdpi.com/2026/03/20/verb-tenses/ (search-result summaries; pages not opened)
- CARS and hedging: Swales, Genre Analysis (1990); Hyland on hedging, as summarised in https://blogs.ubc.ca/dissertationbootcamp/files/2018/06/KELLYPatty_CARS-Model-Writer-Oriented-Discourse-Features.pdf (search-result summary)
