# Research tools for literature search and data access (seen 2026-12-07)

Context: independent researcher, LLM agents for story point / effort estimation. The coding agent
already uses Semantic Scholar, arXiv, OpenAlex and Crossref APIs. Goal: find what is worth adding,
free or paid, and how to read paywalled papers legally.

How to read the prices below:
- "Seen" = I opened the official page on 2026-12-07 and the price was on it.
- "Not shown" = the official page opened but had no price in the text I could read.
- "Unverified" = the official page blocked automated access (HTTP 403/418) or had no price, so the
  number comes from a search result or third-party site. Check it yourself before paying.

---

## 1. Tools to find and follow literature

### Free, no paid tier needed

| Tool | What it gives | Price | Source |
|---|---|---|---|
| Google Scholar alerts | Email alerts for queries, authors, and "new citations to this paper". Best coverage of IEEE/ACM/Springer/theses. | Free. No API at all; scraping is against its terms. | General knowledge, not re-checked |
| Semantic Scholar Research Feeds + alerts | Feeds built from your Library folders (save 5 relevant, mark 3 not relevant), refresh daily, last 3 months only. Author, paper-citation and topic alerts by email, daily or weekly. | Free account | https://www.semanticscholar.org/faq (seen 2026-12-07) |
| arXiv listings / email | Daily new submissions per category. For this topic: cs.SE, plus cs.CL / cs.LG / cs.AI. | Free | General knowledge |
| Hugging Face Daily Papers | Community-curated trending AI papers, daily/weekly/monthly, email digest when logged in. Mostly LLM/ML, little SE. | Free to read; page shows no price | https://huggingface.co/papers (seen 2026-12-07) |
| Papers with Code successor | Meta shut Papers with Code in July 2025; the domain now redirects to Hugging Face "Trending Papers". No full SOTA leaderboards any more. Old data is on GitHub / HF. | Free | Search results, 2026-12-07 (several news sources) |
| alphaXiv | arXiv papers with discussion, "For You" and "Hot" feeds, researcher search, grounded literature review. Has an MCP server (26 tools: search, read paper text, feeds, researcher lookup, code repo reading). OAuth or API key. Model-backed tools use an "assistant quota" whose size is not stated. | No price on the pages I read | https://www.alphaxiv.org/ and https://www.alphaxiv.org/docs/mcp (seen 2026-12-07) |
| Scholar Inbox (Univ. of Tübingen) | Personal recommender: you rate papers, it trains a model for you and emails daily picks from arXiv, bioRxiv, medRxiv etc. Content-based, not popularity. Strong for ML, weak for IEEE/ACM SE venues (not preprints). | Free per the 2024 announcement; homepage text not readable | https://www.scholar-inbox.com/ (opened, no text); paper arXiv:2504.08385 |
| OpenReview | Reviews and submissions of ICLR, NeurIPS, some workshops. Useful for LLM-agent papers, less for SE. Python client `openreview-py`. | Free | General knowledge |
| Zotero (free tier) | Reference manager, browser connector, 300 MB free sync storage. Has a local and web API. | Free | https://www.zotero.org/storage (seen 2026-12-07) |
| ACM Digital Library "Basic" | Since 1 Jan 2026 all ACM publications are open access. Basic edition is free: PDFs of all ACM articles, abstracts, basic search, basic text and data mining. Premium (institutions only) adds the Guide to Computing Literature and analytics. | Free | ACM open access pages via search results 2026-12-07 (acm.org/openaccess, libraries.acm.org). Official pages returned 403 to me. |

### Freemium / paid

| Tool | Free tier | Paid tier and what it adds | Price status |
|---|---|---|---|
| Connected Papers | All features, 5 graphs per month | Academic: unlimited graphs. Business also exists. | Academic about $3/month billed yearly ($36/yr) by most third-party sites; some say $6. Official page shows no price in text. Unverified. |
| Litmaps | 100 articles, 1-2 maps, monthly alert summary, up to 20 search inputs | Pro: daily alerts, advanced search, unlimited maps/inputs | Pro $10/month or $120/year (seen https://www.litmaps.com/pricing, 2026-12-07). Education price needs academic email; country discounts. No API or export mentioned. |
| ResearchRabbit | Search 320M+ articles, collections, multi-seed search, Zotero import | RR+: Zotero sync, alerts for new papers, filters, more seeds, projects | RR+ $10/month yearly, $12.50/month monthly; 100+ countries get discounts (seen https://www.researchrabbit.ai/pricing, 2026-12-07). No API. |
| Elicit | Unlimited search over 138M+ papers, summaries, chat with full text, limited Research Agent / Reports | Pro: more agent/report usage, systematic review (screen 5,000 papers), custom extraction, **API access**. Scale: 5x usage, no API listed. | Pro $49/user/month billed yearly ($588/yr); Scale $229/month yearly. No monthly-billing price shown. (seen https://elicit.com/pricing, 2026-12-07) |
| Consensus | Basic search, limited AI analysis, some Deep Searches | Pro / Deep: more usage, Deep Searches. Search API only for Team/Enterprise (with approval). Help-center mirror says Pro includes 500 API & MCP calls/month. | Official page shows no amounts. Third-party: Pro about $20/month monthly, about $12/month yearly; 40% student discount. Unverified. |
| scite | Trial only (7 days) | Basic: Assistant, Smart Citations (supporting / contrasting citations), 250 MCP credits/month, citation alerts. Pro: **API access**, 2,500 MCP credits/month, bigger collections. | Basic $12/month, Pro $40/month; yearly billing cheaper (savings $96 / $120 shown) (seen https://scite.ai/pricing, 2026-12-07). |
| Undermind | Deep searches, reports, chat, **connection to your agents (Claude, ChatGPT)**, standard rate limits | Pro: latest models, deepest full-text analysis, 10x usage, unlimited workspaces | Pro $16/month billed yearly (20% cheaper than monthly) (seen https://www.undermind.ai/pricing, 2026-12-07). No developer API listed; agent connection is via its "Connect your agents" feature. |
| Zotero Storage | 300 MB | 2 GB $20/yr, 6 GB $60/yr, unlimited $120/yr | Seen https://www.zotero.org/storage, 2026-12-07. Alternative: keep PDFs on your own WebDAV for free. |

---

## 2. APIs and exports the agent could use

What the agent already has (all free):

| API | Status in Dec 2026 | Source |
|---|---|---|
| Semantic Scholar Graph API | Works without key, but the anonymous pool is shared by everyone and throttled. A personal key gives 1 request/second on all endpoints, sometimes more after review. Key is needed for bulk dataset downloads (S2AG, S2ORC). Request form on the API page; the page does not show any price. | https://www.semanticscholar.org/product/api and /product/api/tutorial (seen 2026-12-07) |
| OpenAlex | **Key is now required.** Free account key = $1 of usage per day. Single work lookup by ID/DOI is free; list+filter $0.10 per 1,000 calls; search $1 per 1,000 calls; PDF download $10 per 1,000. So about 1,000 searches/day free. Pay-as-you-go top-ups in $1 steps; Member plan $5,000/yr. | https://help.openalex.org/access/pricing/ and /access/example-costs/ (seen 2026-12-07) |
| arXiv API, Crossref API | Free. Crossref asks for a `mailto` for the polite pool. | General knowledge |

Free additions that really help:

1. **Semantic Scholar API key** - if not done yet. Stops 429 errors, gives stable 1 RPS. Free.
2. **OpenAlex key** - must have now; without it the agent gets very little. Free $1/day is enough for literature work.
3. **Unpaywall API** - give a DOI, get the legal open-access PDF location. Free, needs an email
   parameter (official page did not render for me; terms from general knowledge).
4. **CORE API** - full texts from repositories (many Ukrainian and EU university repositories). Free key
   for non-commercial use (official page returned 403; from general knowledge).
5. **alphaXiv MCP** - arXiv full text + researcher lookup + feeds via MCP, free account, quota unknown.
6. **Undermind free tier via agent connection** - a deep-search engine the agent can call. This is the
   one tool here that does something different from the agent's own search: it reads many papers in
   full and ranks them for a long natural-language question.
7. **Hugging Face Daily Papers** - simple JSON endpoint (`https://huggingface.co/api/daily_papers`) for
   a daily "what is new in LLM agents" scan. Free (endpoint from general knowledge).
8. **Zotero API** - lets the agent read and add to your library, so its results land where you read.

Paid APIs and what they add over the free ones:

- **Elicit Pro ($49/month yearly)**: API + systematic review screening and data extraction tables. Useful
  if you run a formal SLR with hundreds of papers. For finding papers, it uses the same kind of
  corpus as Semantic Scholar/OpenAlex. Low extra value for the agent.
- **scite Pro ($40/month)**: API + Smart Citations (who supports or contradicts a claim). Unique data,
  but for SE effort estimation the citation contexts are thin. Nice to have, not needed.
- **Consensus**: API only for Team/Enterprise. Not useful for one person.
- **Undermind Pro ($16/month yearly)**: more and deeper searches through the same agent connection.
  Only worth it if the free tier limits get in the way.
- **Litmaps, ResearchRabbit, Connected Papers**: no API. They are visual tools for you, not for the agent.
  The agent can already do citation-graph walks with the Semantic Scholar API (references/citations
  endpoints), which is what these tools do underneath.

Honest summary: for the agent, the free S2 + OpenAlex + Unpaywall + CORE stack covers almost all
metadata and open-access full text. Paid tools mostly add AI summaries on top of the same data.
The real gaps are (a) paywalled full text and (b) Google Scholar coverage of non-indexed venues,
and no paid tool above fixes (b).

---

## 3. Legal access to paywalled papers

### ACM
- Since 1 January 2026 the whole ACM Digital Library is open access; the free Basic edition gives PDFs
  of all ACM articles. **Do not buy ACM DL for reading.** (ACM open access pages via search, 2026-12-07.)
- ACM membership: search results show Professional $99, Professional + DL $198, plus special rates for
  developing countries. The official pages returned 403 to me. Unverified, and now mostly not needed.

### IEEE
- IEEE Xplore individual access requires IEEE membership plus the Member Digital Library subscription.
  IEEE help pages say 25 full-text downloads per month, unused ones carry over (max 35 in a month).
- Price: an undated IEEE trial page says US$48 per month after a 30-day free trial; an older society
  page says US$35. Official IEEE pages blocked me (403/418). **Unverified.** IEEE membership dues also
  apply and IEEE has reduced dues for lower-income countries; amount not checked.
- IEEE Computer Society Digital Library (only CS magazines/transactions, e.g. TSE, Software): a
  search result shows $139/yr for CS members and $339/yr for non-members, undated. Unverified.
- Practical note: most IEEE TSE / ICSE / ASE papers on effort estimation have an arXiv or author
  preprint. Unpaywall + Semantic Scholar `openAccessPdf` + author emails cover most of them.

### Through Sumy State University (the professor)
- Ukraine has a national licence: the Ministry of Education and Science confirmed free access to
  **Scopus and Web of Science for 2026** for universities and research institutions, coordinated by
  the State Scientific and Technical Library of Ukraine. A Ministry news item (19 Nov 2026, Ukrainian)
  says Clarivate extended WoS access into 2027. (mon.gov.ua and kmu.gov.ua via search, 2026-12-07;
  the English Ministry page returned 403 to me.)
- **Research4Life**: free access for Ukrainian institutions runs until the end of 2027 (per a Ukrainian
  university news page). Research4Life covers many big publishers (Elsevier, Springer Nature, Wiley,
  etc.). SumDU library has a Research4Life page:
  https://library.sumdu.edu.ua/en/e-resources/electronic-resources/research4life (403 to me).
- SumDU library pages show Scopus and WoS via the university network, with remote access after
  registration with a **corporate (university) email**. IEEE Xplore was offered at SumDU in Oct 2021,
  on campus only, looks like a trial. I found no 2025-2026 confirmation of IEEE access.
- What to ask: if the professor can get you an affiliated status (co-researcher, external PhD/applicant,
  or guest account) with a `@sumdu.edu.ua` email, you get Scopus, WoS, Research4Life and whatever
  remote access the library supports. This is the single biggest legal upgrade, and it is free.
  Scopus and WoS also give better search than Google Scholar for SE venues, but their APIs need an
  institutional key, so the agent would use them only if the library allows it.

### Open access tools
- Unpaywall (API and browser extension), CORE, Semantic Scholar `openAccessPdf` field, OpenAlex
  `open_access.oa_url`, arXiv, author home pages, and simply emailing the author (most reply).
- Not suggested: Sci-Hub or any shadow library.

---

## 4. Datasets for story point / effort estimation beyond TAWOS

| Dataset | What | Where |
|---|---|---|
| TAWOS (Tawosi, Moussa, Sarro, MSR 2022) | 44 open-source Jira projects, ~500k issues, with story points. Baseline you already use. | GitHub `SOLAR-group/TAWOS` |
| Deep-SE / Choetkiertikul et al. (TSE 2018) | 23,313 issues from 16 open-source projects with story points. Used by Deep-SE, GPT2SP and most follow-up work; needed for comparison with old papers. | GitHub `morakotch/datasets` (from the paper) |
| Porru et al. (PROMISE 2016) | Story point dataset from 8 open-source projects, issue type and text features. | Linked from the paper |
| Public Jira Dataset (Montgomery, Lüders, Maalej, MSR 2022) | 16 public Jira instances, 1,822 projects, 2.7M issues. Raw Jira data: you can extract new story-point projects not in TAWOS. Some versions were restricted for personal data; v7 (June 2025) is listed as open. | Zenodo concept DOI 10.5281/zenodo.5882881 |
| Ortu et al. Jira dataset (MSR 2015) | ~700k issues from Apache, Spring, JBoss, CodeHaus; older, overlaps others. | Search "Jira social repository Ortu" |
| PROMISE / SEACRAFT classic effort sets | Desharnais, Maxwell, China, COCOMO81, NASA93, Kitchenham, Albrecht. Project-level effort (person-hours), not story points. Useful for "does the LLM agent also work on classic effort data". | Zenodo (SEACRAFT moved there), many GitHub mirrors |
| ISBSG | Large commercial project-level effort repository. Paid; price not checked. | isbsg.org |
| Neo dataset (Florida Polytechnic, 2025) | 40,014 user stories from 34 projects, used to compare 20 LLMs on story points and story generation. On IEEE DataPort, access for subscribers. | ieee-dataport.org (search result) |
| LLM post-mortem study (Villarrubia, 2025) | 12 user stories, 10 LLMs vs 42 developers, T-shirt sizes vs real effort. Small, good for human-vs-LLM comparison. | https://data.mendeley.com/datasets/4x529fdhp3 |
| Industrial user stories with GenAI estimates | 100+ user stories from 10 industrial projects, actual person-hours, expert and 4 GenAI estimates. | https://data.mendeley.com/datasets/ytmwsf2997 |
| Recent LLM papers with data | Bui, Dam, Hoda (Sep 2025, arXiv:2509.14483) multi-agent effort estimation; Shetty et al. (Mar 2026, arXiv:2603.06276) LLM comparative judgement for story points, code and data on GitHub. | arXiv |

Contamination note: TAWOS and the Choetkiertikul issues are public Jira text and are very likely in
LLM training data. A post-cutoff slice of the Public Jira Dataset (issues created after the model's
cutoff) or a fresh scrape of public Jira instances is the cleanest way to show the agent is not
remembering answers.

---

## 5. Recommendation

**Set up today, free:**
1. Semantic Scholar API key (request form) and an OpenAlex account key ($1/day free; key now required).
2. Add Unpaywall (email parameter) and CORE (free key) to the agent for legal full text.
3. Connect Undermind free tier and alphaXiv MCP to the agent; see if they find papers the agent missed.
4. For yourself: Google Scholar alerts (topic queries + "new citations" on TAWOS, Deep-SE, GPT2SP),
   Semantic Scholar Research Feed, Scholar Inbox, arXiv cs.SE daily, HF Daily Papers.
5. Zotero free; ACM DL is free now, no purchase needed.
6. Ask the professor for a SumDU affiliation and corporate email: Scopus, WoS (2026, likely 2027) and
   Research4Life (to end of 2027) are free through Ukraine's national licence.

**Paid, at most these:**
1. **Undermind Pro - $16/month billed yearly (~$192/yr).** Only if the free tier limits hit. It is the
   one tool that adds a different search method (deep full-text ranking) that the agent can call.
2. **Zotero Storage 2 GB - $20/yr.** Cheap, keeps PDFs synced between you and the agent's workflow.
   Skip if you use your own WebDAV.
3. **Optional, only if SumDU access does not work out: IEEE membership + Member Digital Library**
   (about $35-48/month for 25 downloads plus dues, unverified). Most IEEE SE papers have preprints,
   so try a month of Unpaywall + author emails first.

**Not worth buying now:** Elicit Pro ($49/month), scite Pro ($40/month), Consensus, Litmaps Pro,
ResearchRabbit+, Connected Papers Academic, ACM membership. They mostly repackage the same Semantic
Scholar / OpenAlex data with AI summaries, or give visual maps without an API. Revisit Elicit only if
you start a formal systematic literature review with large screening and extraction.
