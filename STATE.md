# STATE (overwrite, ≤ 30 lines; read before HANDOFF.md). Updated 2026-12-10 (Phase 2 notebooks) by Claude.

**Project / current item:** MarketingROI-PBI (portfolio P02 + P09). EGM, Phase 0, audit, R1 and Phase 2 notebooks (00–02) done; next Phase 4 model/report
**Writer:** none (idle)
**Score / gates:** EGM done (docs/review/egm_PLAN.md: every Blocker/Major fixed or declined with a reason); audit must-hold checks pass; R1 passes (360 totals equal at 2 dp, 42 KPIs agree)
**Toolkit:** powerbi-modelling-mcp v1.5.0 (pbir_kit KIT_VERSION 1.5.0); venv .venv Python 3.13, pandas 3.1.2
**Approved by Divit:** dataset #1 elfakb campaigns_daily.csv (2026-12-10)
**Key facts (docs/audit.md, docs/reconciliation.md):**
- Currency is TRY (generator config). Spend is backed out from conversions, so ROAS/CPA/CAC are generator settings (constant returns).
- new_customers = conversions on every row for 7 of 13 campaigns (TikTok both); CPA vs CAC differences come from repeat-crediting campaigns.
- Blended paid ROAS FY 3.9357; H1 3.3761 → H2 4.3607 (+29.2%). Google 4.64, Meta 3.83, TikTok 2.34. Hook holds: Meta lowest paid CPA (141.86) and highest CAC (268.70).
**Open (owner: task):**
1. Divit: review PLAN.md (revised), egm_PLAN.md decisions, audit.md, reconciliation.md
2. Done 2026-12-10: elfakb MIT LICENSE in data/LICENSE_source.txt (copyright line is the placeholder `<Your Name>`; credit elfakb)
3. Done 2026-12-10: Phase 2 notebooks 00–02 executed (42 KPIs = reference; 7 charts in docs/eda). Channel colours Okabe-Ito in analysis/config.json (reuse in the Phase 4 theme)
4. Claude (fresh session): Phase 4 model/report (rewrite Blinkit template files in _build); notebooks 03–05 come after the model (Phases 5–8)
**Budgets used / left:** export rounds 0/3 · API none
**Next step:** fresh session for Phase 4 (model and report); Divit's review of PLAN/audit/R1 still open
**Links:** roadmap D:\Wolf\Portfolio\ROADMAP.md · gates D:\Wolf\Wolf-Agent-System\GATES.md#power-bi-project
