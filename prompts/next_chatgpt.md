# For ChatGPT: brief + dataset shortlist (written by Claude, 2026-12-10)

**Paste into:** ChatGPT (Codex desktop). Divit pastes one line: `[ChatGPT] Read D:\Wolf\PBI\MarketingROI-PBI\prompts\next_chatgpt.md and do it.`
**Staging (if you cannot write to the destination):** give the two files in chat; Claude places them and checks SHA-256.

**Context:** New Power BI portfolio project: Marketing Campaign ROI Tracker (P02 in D:\Wolf\Portfolio\ROADMAP.md),
which also carries P09 "a so-what line under every chart". Planning lane is yours; Claude builds.
**Read first:** `D:\Wolf\PBI\MarketingROI-PBI\docs\kickoff.md`, `D:\Wolf\Portfolio\ROADMAP.md`,
`D:\Wolf\PBI\_knowledge\dataviz_playbook.md` (skim), `D:\Wolf\PBI\powerbi-modelling-mcp\docs\ANALYSIS.md` (skim).
**Do:**
1. `docs/dataset_shortlist.md`: 3 public datasets with spend AND revenue/conversion value by channel and date (and
   campaign if possible). For each: URL, licence (quote the licence name), rows, date range, columns, missing fields,
   whether a sign-in is needed, red flags (synthetic? too clean?). Rank them; first = your pick with one reason.
2. `docs/brief.md` (≤ 1 page): question, audience, 4 pages with one decision each, the KPIs with exact definitions
   (ROAS, CAC, CPA, conversion rate, revenue share), 5 analysis questions the data can answer honestly, what we will NOT
   claim (attribution, causality), and the LinkedIn hook in one line.
**Constraints:** no paid datasets; licence must allow public portfolio use; never invent numbers; no personal data.
**Done when:** both files exist. Log ≤ 6 lines in `D:\Wolf\PBI\MarketingROI-PBI\HANDOFF.md` (UTC time), move this file
to `prompts\done\2026-12-10_chatgpt_brief.md`.
