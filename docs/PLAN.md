# PLAN: MarketingROI-PBI (portfolio P02 campaign ROI tracker + P09 DAX narrative sentences)

Revised 2026-12-10 after the EGM review (`docs/review/egm_PLAN.md`, stage reports in `docs/review/egm/`).

- **Dataset:** shortlist #1, elfakb `campaigns_daily.csv` (synthetic, MIT). Approved by Divit and downloaded on
  2026-12-10. URL at the pinned commit, SHA-256 and row count are in `data/SOURCE.md`.
- **Inputs:** `docs/brief.md` (questions Q1-Q5, KPI contract, test design, limits, hook) and `docs/kickoff.md`.
  From the toolkit `D:\Wolf\PBI\powerbi-modelling-mcp`: `docs/ANALYSIS.md`, `docs/WORKFLOW.md`, `docs/LESSONS.md`.
  Also `D:\Wolf\Wolf-Agent-System\GATES.md` §"Power BI project".
- **Reference build:** `D:\Wolf\PBI\BlinkitSales-PBI`. Toolkit v1.5.0.

## 0. Decision and success
- **Decision (illustrative, synthetic data):** which paid channel (Google, Meta, TikTok) would get a controlled pilot
  budget increase next quarter, and which paid channel's budget funds it (fixed total).
- **Success:**
  - Each brief question Q1-Q5 is answered with a 95% interval and either a named donor/recipient pair or
    "no clear winner".
  - The four pages carry the answer, with a P09 sentence under every chart.
  - R1 passes.
  - The scorecard reaches ≥ 9.5/10 within 3 export rounds.
  - BPA is clean.
  - ANALYSIS.md phases apply as set out in §1.
  - The project is published (§8) and a retro is written.
- **Glossary:**
  - **P02 / P09:** roadmap items in `D:\Wolf\Portfolio\ROADMAP.md`.
  - **R1:** pandas on the raw CSV (before any filter) = clean tables = DAX. Totals by channel × month are equal at
    2 dp. KPIs match `data/clean/reference_kpis.json` to 1e-6 relative.
  - **BPA:** Best Practice Analyzer rules, run by preflight; zero errors.
  - **Preflight:** `python D:\Wolf\PBI\powerbi-modelling-mcp\toolkit\preflight.py .`, which runs model lint, BPA and
    the layout and text check.
  - **Scorecard:** `D:\Wolf\PBI\_knowledge\dashboard_scorecard.md`, scored by Claude from the PDF.
  - **EGM:** the `/egm:egm-review` plan review.

## 1. Scope facts
| Channel | Paid (peer set) | Sort | Note |
|---|---|---|---|
| Google | yes | 1 | GG01 gets repeat orders |
| Meta | yes | 2 | MT03 gets repeat orders |
| TikTok | yes | 3 | no repeat orders, so CPA = CAC |
| Email | no (owned; has spend) | 4 | shown separately |
| Organic | no (spend 0) | 5 | shown separately; also an objective value |

- "Blended paid ROAS" and all shares use the paid peer set only.
- Amounts are TRY (generator `CURRENCY = "TRY"`); no other currency symbol is shown.
- Phase order and naming follow ANALYSIS.md, except that reconciliation runs straight after the audit (R1 first).
- How each ANALYSIS phase applies here:
  - Phase 5 forecast: a backtest diagnostic only.
  - Phase 7: funnel and revenue bridge; cohorts and RFM rejected (no customer grain).
  - Phase 8: sizing as a function of variance (§7).

## 2. Phase 0: setup (done 2026-12-10)
1. **Feature check.** Read the newest Power BI feature summary, the Excel "What's New" and the pandas notes. Add one dated
   line to `D:\Wolf\PBI\_knowledge\tools_and_trends.md` naming the GA features this build will use. Previews are used
   only with a fallback.
2. **Download:** done (`data/SOURCE.md`).
3. **Kit.** Kept from the toolkit (v1.5.0): `pbir_kit.py`, `colorbrewer.py`, `guide_kit.py`.
   - Copied from Blinkit as templates to rewrite in Phase 4: `make_semantic_model.py`, `tables_spec.py`,
     `measures_spec.py`, `build_report.py`, `check_measures.py`, `make_project_guide.py`, and `marketing_theme.py`
     (from blinkit_theme).
   - Copied from RetailPulse: `check_text_lengths.py`.
   - New here: `audit.py`, `prepare.py`, `reconcile.py`.
   - Analysis template in `analysis/`; venv `.venv` (Python 3.13, pandas 3.1.2).
4. **Licence.** Copy the MIT notice verbatim from the repo `LICENSE` at commit ad40547 into `data/LICENSE_source.txt`
   (fetch needs Divit's OK). Credit elfakb in README and report.

## 3. Phase 1: audit (`_build/audit.py` → `docs/audit.md`, `docs/audit/*.png`)
- **Must hold (asserted):**
  - grain: one row per date × campaign_id, 4,745 pairs;
  - full 2025 calendar for 13 campaigns;
  - no nulls; no negatives; Organic spend = 0;
  - clicks ≤ impressions; conversions ≤ clicks; new_customers ≤ conversions; cogs ≤ revenue;
    leads ≥ new_customers.
- **Flags (counted, each with a decision):**
  - revenue above 0 where conversions = 0;
  - conversions above 0 where revenue = 0 (all orders returned);
  - Email has spend;
  - Organic is both a channel and an objective;
  - new_customers = conversions on every row, by campaign.
- **Synthetic diagnostics, stated in the first paragraph of `docs/audit.md` and in the README data section:**
  - spend follows conversions (constant returns, generator settings);
  - weekday pattern, with a chi-square test on weekday conversion counts;
  - monthly seasonality and the November spike;
  - cost-per-conversion dispersion;
  - no geo column.

## 4. Phase 3 (run second): reconciliation, R1 (`_build/prepare.py`, `_build/reconcile.py` → `docs/reconciliation.md`)
- **The single clean path:** `prepare.py` is the only writer of `data/clean/` (`fact_campaign_day.csv` with every
  numeric column including cogs, and `dim_campaign.csv` with channel, is_paid and channel_sort). The model, the notebooks
  and the checks read only `data/clean/`.
- **reconcile.py:**
  - Path A reads the raw CSV with the csv module (Decimal sums). Path B reads `data/clean/` with pandas.
  - Totals by channel × month × measure must be equal at 2 dp.
  - The headline KPIs from both paths must agree: blended paid ROAS (FY, H1, H2); ROAS, CPA, signup CAC and conversion
    rate per channel; paid spend and revenue shares and their gap.
  - It writes the expected values to `data/clean/reference_kpis.json`. The DAX measures must match these.

## 5. Phase 2: EDA and notebooks (`analysis/`)
- **Notebook build.** Edit only `analysis/_cells/*.py` and `analysis/config.json`; build with
  `.venv\Scripts\python analysis\_make_notebooks.py` and never edit the `.ipynb` files.
- **config.json and data_io:**
  - config.json: `fact_table` fact_campaign_day, join dim_campaign on campaign_id, date = date, value = revenue,
    category = channel; customer and hour null; `reference` from `reference_kpis.json`.
  - In `analysis/data_io.py`, replace the single-id check with the composite key (date, campaign_id) and rewrite
    `headline_numbers()` to return the brief's KPIs.
- **Template cleanup.** Delete `_cells/05b_cohort_rfm.py` and remove it from `BOOKS` in `_make_notebooks.py` in the
  same step. 05c is a section of 05_deep_dives.
- **EDA charts:**
  - weekly trend per channel (complete ISO weeks only: Monday 2025-01-06 to Sunday 2025-12-28, 51 weeks);
  - spend vs revenue per campaign;
  - ROAS by channel and objective;
  - weekday heatmap;
  - funnel ratios with Wilson CIs.

## 6. Phase 4: model and report (WORKFLOW phases 3–7)
- **Model** (`make_semantic_model.py` + `tables_spec.py` + `measures_spec.py`):
  - Tables: Fact Campaign Day; Dim Date (marked); Dim Campaign (campaign, objective, channel, is_paid, channel_sort).
    Every channel field comes from Dim Campaign.
  - Disconnected tables: Donor Channel and Recipient Channel (paid only); what-if Shift Amount and Return Sensitivity
    (±30%).
- **Measures:**
  - KPI contract per the brief.
  - Shares = row ÷ `CALCULATE(x, ALLSELECTED('Dim Campaign'), 'Dim Campaign'[is_paid] = TRUE)` at the visual's level.
    Pattern: Blinkit `Category Share`.
  - Comparison = the previous period of equal length. The Overview date slicer defaults to Jul–Dec 2025, so the prior
    period is Jan–Jun.
  - Names: `Title <Page>` (pattern: Blinkit `Title Marketing`, slicer-aware); `So What <Visual>` (P09).
  - P09 sentences are built from shared helper measures (comparison, magnitude, next action). Each sentence has a
    character cap and a shorter fallback, and returns "No comparable period" when the prior period is blank.
- **Pages (visuals):**
  - **Overview:** 3 KPI cards (paid ROAS, spend, revenue, each vs the prior period) and a monthly spend and revenue
    line.
  - **Channels:** ranked ROAS bar, and spend share vs revenue share with the gap in pp.
  - **Campaigns:** CPA vs CAC scatter sized by spend, grouped by objective (paid only), and a campaign table.
  - **Budget shift:** donor and recipient pickers, shift amount, revenue forgone vs gained, a break-even line where the
    recipient return equals the donor ROAS, and a sensitivity band. Labelled "Illustrative".
  - Every chart has a P09 sentence below it. Colours: brand palette for channels, ColorBrewer for magnitudes.
- **Checks:**
  - Static: `check_measures.py`.
  - Live DAX: `reconcile_dax.py` (adapted from `D:\Wolf\PBI\LookerMigration-PBI\_build\reconcile.py`) compares the
    KPIs with `reference_kpis.json`. `check_text_lengths.py` runs the longest P09 and title strings under these cases:
    all channels, one channel, one objective, one month, an empty selection, and Organic selected.
  - Its maxima go into `_build/check_config.json` `title_chars`. `build_report.py` calls `hint()` for every bar chart
    and table (row_hints.json).
- **Export.** Run preflight before every export, then export the PDF and write the scorecard to
  `docs/review/scorecard.md`. If round 3 is still below 9.5, stop and report to Divit.

## 7. Phases 5–8: analysis beyond the dashboard
- **Forecast** (`03_forecast`). Weekly paid revenue over complete weeks. Models: naive, drift and ETS (statsmodels
  ExponentialSmoothing, additive trend), rolling origin with START = 26 and H = 4. Presented as a backtest diagnostic of
  the simulation, not a forecast of returns.
- **Data-science review** (`04_data_science`, `docs/data_science_review.md`):
  - one chart per question Q1-Q5;
  - ROAS differences with 95% bootstrap intervals (2,000 draws, seed 42), resampling the same complete weeks for both
    channels;
  - rank stability across weeks and within Acquisition (the only objective in all three paid channels);
  - CPA vs CAC rank changes, with the 7-campaign artefact labelled;
  - break-even at constant returns;
  - a note on multiple comparisons; null results stated.
- **Deep dives** (`05_deep_dives`), three only:
  1. Revenue bridge, H1 → H2 on daily averages: volume = Δ spend/day × H1 paid ROAS; mix = Σ Δ share × H1 channel
     ROAS × H2 spend/day; rate = the remainder. Adapted from `_cells/05a_rca.py` A3.
  2. Funnel by channel with Wilson CIs.
  3. A "considered and rejected" list: cohorts, RFM, response curves.
- **Tests** (05c). A geo pilot that randomises comparable markets to the current or revised mix at equal budgets:
  - metric: paid revenue per market-week; guardrail: signup CAC; decision rule from the brief;
  - per-arm n as a table over assumed market-level CV (0.1–0.5) and MDE (5–20%), α 0.05, power 0.8, labelled
    illustrative (the data have no geo column).

## 8. Phase 9: publish
- README: reconciled numbers, an analysis section, source credit and a synthetic-data and TRY disclosure.
- `docs/linkedin_post.md`: approach diagram, key-insights card, page images, and the brief's hook, checked against the
  artefact note.
- `docs/MarketingROI-PBI_Project_Guide.pdf` via `_build/make_project_guide.py`.
- GitHub repo: made public only after Divit approves.
- Retro folded into WORKFLOW.md and LESSONS.md.

## 9. Risks and not claimed
- **Not claimed:** causal lift; multi-touch attribution; profit ROI (cogs exists, but the brief excludes profit claims
  on simulated margins); future returns; conversion-rate behaviour (clicks were generated from orders).
- **Generator decides the ratios.** Spend is backed out from conversions, so ROAS, CPA and CAC are simulation settings
  and the bootstrap intervals are narrow by construction. Mitigation: say so on every page footer and in the review.
- **CPA = CAC by construction** for 7 of 13 campaigns, including TikTok. The hook holds (Meta has the lowest paid CPA
  and the highest CAC), but only because of MT03's repeat crediting. Mitigation: label it in Q3, on the Campaigns page
  and in the post.
- **Export budget:** 3 rounds. Mitigation: preflight and the text-length cases run before each export. If time runs
  short, cut the forecast first, then deep dive 3.

## 10. Why this dataset
Only #1 records signups and orders separately, so CAC can differ from CPA. #2 has no new-customer counts and
post-flight revenue; #3 has no campaign key and partial months (`docs/dataset_shortlist.md`).

## 11. Roles, gates, files
- **Roles:**
  - Claude: all build.
  - ChatGPT: LinkedIn copy review.
  - Antigravity (QA agent): reruns the notebooks from scratch and checks README numbers before the first export; checks
    the PDF after it. Each pass gets its own prompt file.
  - Divit: publishing decisions.
- **Gates:** EGM (done); R1; preflight and BPA; scorecard ≥ 9.5; no paid API calls.
- **Files Claude writes:** `_build/*.py`, `_build/row_hints.json`, `_build/check_config.json`; `analysis/_cells/*.py`,
  `analysis/config.json`, `analysis/data_io.py`, `analysis/_make_notebooks.py` (BOOKS only), generated
  `analysis/*.ipynb`; `data/clean/*` (gitignored), `data/LICENSE_source.txt`;
  `MarketingROI-PBI.pbip`, `.SemanticModel/`, `.Report/`; `docs/*.md`, `docs/audit/`, `docs/eda/`, `docs/ds/`,
  `docs/review/`; `README.md`, `STATE.md`, `HANDOFF.md`, `.gitignore`, `prompts/*.md`.
- **Deleted:** `analysis/_cells/05b_cohort_rfm.py`.
- **Estimate:** 4–5 sessions (this one: setup, audit, reconcile; then notebooks, model and report, publish).
