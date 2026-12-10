# PLAN: MarketingROI-PBI (portfolio P02 + P09)

Inputs: `docs/kickoff.md`, `docs/brief.md` (ChatGPT, SHA-256 2e21e072…), `docs/dataset_shortlist.md` (c1dc1548…),
`D:\Wolf\PBI\powerbi-modelling-mcp\docs\ANALYSIS.md`, GATES.md "Power BI project", WORKFLOW.md + LESSONS.md (toolkit docs).
Reference build: `D:\Wolf\PBI\BlinkitSales-PBI` (analysis template, `_build` kit). Status: **waiting for Divit's dataset
pick**. This plan assumes shortlist #1 (elfakb `campaigns_daily.csv`, synthetic, MIT); §9 says what changes for #2 or #3.

## 0. Decision and success
- Decision: which paid channel (Google, Meta, TikTok) gets a controlled budget increase next quarter, and which funds it.
- Success: every KPI reconciled (R1) against pandas; scorecard ≥ 9.5 (`D:\Wolf\PBI\_knowledge\dashboard_scorecard.md`);
  BPA clean; complete analysis per ANALYSIS.md phases 1–9; published (README, LinkedIn post, guide PDF), retro written.
- Not claimed: causal lift, multi-touch attribution, profit ROI, future returns (synthetic data, brief "Limits").

## 1. Phase 0: setup (≈ 1 h)
1. Feature check: newest Power BI feature summary, Excel and pandas/Polars notes; one dated line in
   `D:\Wolf\PBI\_knowledge\tools_and_trends.md`; GA features only.
2. Divit downloads the chosen CSV to `data/raw/` (gitignored). Record URL at the pinned commit, file SHA-256, rows.
3. Copy the toolkit template (`template/analysis`, `template/docs/*.md`, `_build` kit from BlinkitSales-PBI), venv,
   `pip install -r analysis/requirements.txt`. Stamp the toolkit version in STATE.md.
4. Licence: keep the MIT notice verbatim in `data/LICENSE_source.txt` and credit elfakb in README and report.

## 2. Phase 1: audit (`analysis/01_audit`, `docs/audit.md`)
- Schema, types, grain = one row per date × campaign_id (assert 4,745 distinct pairs), date range 2025-01-01..12-31,
  13 campaigns × 365 days, no nulls in spend/revenue, Organic spend = 0, non-negative numbers.
- Logic checks: clicks ≤ impressions, conversions ≤ clicks, new_customers ≤ conversions (flag, do not fix), revenue
  > 0 where conversions = 0, cogs ≤ revenue.
- Synthetic diagnostics (ANALYSIS honesty rule): day-of-week flatness, dispersion, correlations; state the result up front.
- Currency: no column; check the generator for a unit; if none, label "currency units" and show no symbol.
- Every finding gets a decision (keep / exclude / label).

## 3. Phase 2: reconciliation (R1, `analysis/00_load_clean`, `docs/reconciliation.md`)
- Raw totals (spend, revenue, conversions, new_customers, clicks) by channel × month computed in pandas from the raw
  CSV **before** any filter; the clean tables must sum to the same totals (assert, tolerance 0).
- Headline KPIs recomputed independently: blended paid ROAS, ROAS per channel, CPA, signup CAC, conversion rate,
  revenue and spend share per channel; these numbers are the samples the DAX measures must match (`check_measures.py`).

## 4. Phase 3: EDA (`analysis/02_eda`, `docs/eda/`)
Daily/weekly trend per channel (partial weeks marked), spend vs revenue scatter per campaign, ROAS distribution by
channel and objective, day-of-week heatmap, funnel ratios (impressions → clicks → conversions → new customers).

## 5. Phase 4: model and report (WORKFLOW phases 3–7)
- Model (`_build/make_semantic_model.py`): Fact Campaign Day; Dim Date (marked), Dim Campaign (id, name, objective,
  channel), Dim Channel (paid flag, sort order). Measures from `_build/measures_spec.py` with the brief's KPI contract:
  sum inputs then divide, `DIVIDE` blanks zero denominators, shares keep date/objective/slicer context
  (`ALLSELECTED` over Dim Channel only). BPA (`bpa_check.py`) clean.
- Pages (brief): Overview, Channels, Campaigns, Budget shift. Each page: one decision, action title as a DAX title
  measure (slicer-aware), comparison on every KPI card, brand palette for channels, ColorBrewer for magnitudes.
- **P09 dynamic commentary:** one filter-aware DAX "so what" measure under every chart, built from a small pattern
  library (comparison, magnitude, next action) as in the brief's example; returns "No comparable period" when the
  prior period is blank; length ≤ 2 lines at the visual's width (preflight checks clipping). Tested by
  `check_measures.py` cases: all channels, one channel, one objective, one month, an empty selection.
- Budget shift page: fixed total, donor and recipient pickers (field parameters or what-if), break-even return line,
  sensitivity range; labelled "Illustrative".
- Preflight before every export; PDF export; scorecard to `docs/review/scorecard.md`; fix and re-score to ≥ 9.5.

## 6. Phase 5–8: analysis beyond the dashboard
- Forecast (`03_forecast`): weekly revenue per paid channel, rolling-origin backtest of naive / seasonal-naive / ETS,
  winner with an 80% band. Labelled as simulation behaviour.
- Data-science review (`04_data_science`, `docs/data_science_review.md`): one chart per brief question 1–5; ROAS
  differences with 95% bootstrap intervals resampling matched weeks; rank stability across complete weeks and
  objectives; CPA vs CAC rank changes; break-even marginal return; multiple-comparison note; nulls reported.
- Deep dives as the data allows (`05_deep_dives`): revenue bridge (volume / mix / rate) between halves of the year;
  marketing funnel by channel; diminishing returns check (spend vs revenue curve per channel, log fit) feeding the
  marginal-return assumption; "considered and rejected" list (cohorts, RFM: no customer-level data).
- Recommendations as tests (`05c_tests`): geo pilot (randomise markets to current vs revised mix), metric, guardrail
  (signup CAC), MDE, per-arm n stated as "needs market-level variance", decision rule from the brief.

## 7. Phase 9: publish
README (reconciled numbers, analysis section, source credit and synthetic-data disclosure), `docs/linkedin_post.md`
with approach diagram, key-insights card and page images (brief's hook), project guide PDF
(`_build/make_project_guide.py`), GitHub repo (Divit OKs going public), retro folded into WORKFLOW.md / LESSONS.md.

## 8. Roles, gates, budget
- Claude: all build. ChatGPT: LinkedIn copy review. Antigravity: QA after the scorecard (rerun notebooks from scratch,
  numbers vs README, PDF check) with a prompt file. Divit: dataset pick + download, publishing.
- Gates: EGM on this plan before building (`docs/review/egm_PLAN.md`); BPA; preflight; scorecard ≥ 9.5; reconciliation
  asserts. No API spend. 3 export rounds.
- Estimate: 3–4 sessions (setup + audit + reconcile; model + report; analysis notebooks; publish).

## 9. If Divit picks another dataset
- #2 Analytics Engineering export: 2023–2025, 5 channels, CC BY 4.0 credit; drop CAC (no new customers), use purchase
  CPA; handle post-flight revenue (compare complete campaigns only); year-over-year becomes possible.
- #3 CoreLogicLabs: 6 months, partial Dec and Jun excluded from trends; channel + campaign key; no CAC.
