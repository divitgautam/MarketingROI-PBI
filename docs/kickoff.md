# Kickoff: MarketingROI-PBI (portfolio P02 + P09, D:\Wolf\Portfolio\ROADMAP.md)

- **Decision / audience:** "Which marketing channel really pays back, and where should next quarter's budget move?"
  For a marketing head reviewing spend by channel and campaign; decision = shift budget between channels.
- **Type / gate:** Power BI; GATES.md "Power BI project" + ANALYSIS.md (complete analysis). Reference build
  `D:\Wolf\PBI\BlinkitSales-PBI`, toolkit `D:\Wolf\PBI\powerbi-modelling-mcp`.
- **Inputs:** a public multi-channel campaign dataset with spend, revenue (or conversion value), conversions, date,
  channel, campaign; licence allows portfolio use. ChatGPT shortlists 3 (prompts/next_chatgpt.md); Divit picks and
  downloads into `data/raw/`. No personal fields. facts_source = README reconciliation table.
- **Inputs checklist (before Step 1):** `data/raw/<file>` ✗ (waiting), `docs/brief.md` ✗ (ChatGPT).
- **Deliverables / exclusions:** `MarketingROI-PBI.pbip` (Overview, Channels, Campaigns, Budget shift pages), DAX
  "so what" narrative measure under every chart (P09), data audit, EDA, reconciliation, data science review (ROAS
  differences with CIs; attribution limits stated), budget-shift scenario framed as a test with sample size, executed
  notebooks, chart gallery, README, LinkedIn post, guide PDF, retro. Out of scope: Power BI Copilot (paid capacity),
  causal claims from observational data, multi-touch attribution unless the data has user paths.
- **Owners:** code Claude; planning ChatGPT; QA Antigravity.
- **Review gates (GATES.md top):** EGM on `docs/PLAN.md` before building: yes (multi-day plan). unslop: not a web UI.
- **First test:** does the dataset have both spend and revenue per channel per period? Smallest test: load it, group by
  channel × month, check no missing spend/revenue and totals match the file's stated totals. Fallback: next dataset on
  the shortlist.
- **Budget / deadline:** 3 export rounds; no API spend; Phase 0 = feature check (tools_and_trends.md dated line).
  Approval needed: dataset pick (recommend ChatGPT's first choice if its licence is clear).
- **Next handoff:** ChatGPT → `docs/brief.md` + dataset shortlist; then Claude writes `docs/PLAN.md`, runs EGM, builds.
