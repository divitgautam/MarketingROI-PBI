# MarketingROI-PBI: Paid Channel Return and a Budget-Shift Test

A four-page Power BI report and a statistical review of a daily campaign log (13 campaigns × 365 days of 2025, amounts in Turkish lira),
built from code: Python audit and reconciliation, a TMDL semantic model, a PBIR report, automated checks and a 10-point scorecard (final 9.75/10).
The question it answers: **which paid channel should fund a controlled budget increase for which other one next quarter?**

![Approach](docs/approach.png)

> **Read this first.** The data are **simulated** (elfakb, MIT licence; see Credits). Spend, orders and revenue come from a generator with
> constant returns, so every ratio is a generator setting, not market behaviour. The source also sets new customers equal to orders for 7 of
> 13 campaigns. The report and the review size a **test**; they do not forecast returns or prove causal lift. Amounts are in TRY.

## The brief, answered

| Question | Answer (95% interval, matched complete weeks) |
|---|---|
| How did blended paid ROAS change between comparable periods? | +29.2% Jul–Dec vs Jan–Jun (3.38× → 4.36×); weekly bootstrap +28.2% (+21.9% to +35.1%) |
| Which channels' revenue shares trail their spend shares? | TikTok −6.9 pp (17.0% of spend, 10.1% of revenue), Meta −1.0 pp; Google +7.9 pp |
| Which rankings change between cost per order and per new customer? | Meta: cheapest paid orders (142 TRY), dearest new customers (269 TRY). An artefact of one retargeting campaign (MT03) |
| Does the leader keep its lead? | Google beats Meta in 92% of weeks; on acquisition campaigns only, Google 4.65 vs TikTok 2.33 vs Meta 2.24 |
| What return must the recipient earn to break even? | TikTok → Google breaks even if Google's return on the moved spend falls 49.8% (47.0% to 52.4%) |

**Recommendation (illustrative):** run a geo pilot that moves part of TikTok's budget to Google at equal total spend, and fix new-customer
tracking before any CAC-based decision. Moving 50K TRY at constant returns would add about 115K TRY of revenue; real diminishing returns would shrink that.

## Key findings

![Key insights](docs/key_insights.png)

- **Paid return 3.94× in 2025** on 1.69M TRY of spend: Google 4.64×, Meta 3.83×, TikTok 2.34×. Email (13.19×) is an owned channel and Organic has no spend.
- **TikTok under-earns its budget share** by 6.9 points; the gap holds under a Bonferroni-adjusted interval.
- **The CPA–CAC flip is not channel behaviour.** 6 of 8 paid campaigns record every order as a new customer; Meta's MT03 is credited 5.2 orders per new customer.
- **Meta's second place depends on retargeting.** Without MT03, Meta's acquisition ROAS (2.24) is below TikTok's (2.33).
- **Gross margin widens the gap.** (Revenue − COGS) ÷ spend: Google 2.29, Meta 1.75, TikTok 0.93. Not a profit ROI; COGS share is a generator setting.
- **No forecast.** In a 22-fold backtest, drift (12.7% MAPE) barely beats "same as last week" (12.8%); the growth path is the generator's.

## The report

| Page | What it shows |
|---|---|
| 1 Overview | Paid ROAS, spend and revenue with change against the previous comparable period; monthly trend. Default range Jul–Dec 2025 |
| 2 Channels | ROAS by channel; share of paid spend vs share of paid revenue |
| 3 Campaigns | CPA vs CAC by paid campaign (bubble = spend); campaign table with orders per new customer |
| 4 Budget shift | What-if: donor, recipient, amount and the recipient's return; revenue forgone, gained, net and break-even |

Every page title and the sentence under each chart are DAX measures, so they change with the date slicer and the what-if choices.

| | |
|---|---|
| ![Overview](docs/dashboard/01_overview.png) | ![Channels](docs/dashboard/02_channels.png) |
| ![Campaigns](docs/dashboard/03_campaigns.png) | ![Budget shift](docs/dashboard/04_budget_shift.png) |

## Analysis notebooks

| Notebook | Contents |
|---|---|
| `00_load_clean` | Load, joins, asserts, the 42-KPI check against `reference_kpis.json` |
| `01_audit` | Rules and flags; the CPA = CAC artefact |
| `02_eda` | Weekly revenue by channel, spend vs revenue by campaign, ROAS by channel × objective, weekday index, funnel with Wilson intervals |
| `03_forecast` | Rolling-origin backtest of naive, drift and ETS (diagnostic only) |
| `04_data_science` | The five brief questions with a matched-week bootstrap (5,000 draws) and a multiple-comparisons note |
| `05_deep_dives` | Revenue bridge (spend vs return effect), ROAS factors, geo pilot sizing grid, gross-margin check, analyses rejected |

The full write-up, with methods, nulls, recommendations and the experiment design, is in [docs/data_science_review.md](docs/data_science_review.md).

## How it is built

1. **Audit and reconcile (Python).** `_build/audit.py` and `_build/reconcile.py` compute 42 headline KPIs two independent ways (`docs/reconciliation.md`).
2. **Model (TMDL).** `_build/make_semantic_model.py` writes 9 tables (fact, campaign and date dimensions, what-if tables) and 63 measures from `_build/measures_spec.py`.
3. **Report (PBIR).** `_build/build_report.py` builds 4 pages and 44 visuals on the page kit (`_build/pbir_kit.py`), with alt text on every visual.
4. **Checks.** Preflight (model lint, Best Practice Analyzer 27/27, layout and text fit); `_build/reconcile_dax.py` runs 51 live checks against the open model; `_build/check_text_lengths.py` evaluates every title and sentence across slicer cases.
5. **Score.** Three export rounds against a 10-criterion scorecard: 5.0 (one wrong number) → 9.0 → 9.75 (`docs/review/scorecard.md`).

## Data caveats

- Simulated data with constant returns: ROAS, CPA and CAC are settings, and bootstrap intervals are narrow by construction.
- New customers = orders for 7 of 13 campaigns; only MT03 and GG01 get repeat orders. EM03 records no new customers.
- Clicks were generated from orders, so funnel ratios are outputs, not behaviour.
- Revenue is after returns, not profit. Weeks in the statistics are the 51 complete ISO weeks (Jan 6 – Dec 28, 2025).

## Reproduce

```
py -3.13 -m venv .venv
.venv\Scripts\pip install -r analysis\requirements.txt
# put campaigns_daily.csv in data/raw (see data/SOURCE.md for the pinned URL and SHA-256)
.venv\Scripts\python _build\prepare.py
.venv\Scripts\python _build\reconcile.py
.venv\Scripts\python _build\make_semantic_model.py
.venv\Scripts\python _build\build_report.py
.venv\Scripts\python analysis\_make_notebooks.py
```

Open `MarketingROI-PBI.pbip` in Power BI Desktop, set the `ProjectFolder` parameter to this folder and Refresh.

## Credits and licence

Data: [elfakb/marketing-analytics-ltv-cac](https://github.com/elfakb/marketing-analytics-ltv-cac), `data/raw/campaigns_daily.csv` at commit
`ad4054752862f0e109ca2d89286993efc0fa6a6c`, MIT licence (copy in `data/LICENSE_source.txt`). The CSV itself is not committed.
Report, model and analysis code: Divit Gautam. Toolkit: [powerbi-modelling-mcp](https://github.com/divitgautam/powerbi-modelling-mcp).
