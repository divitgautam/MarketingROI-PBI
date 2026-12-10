# Data science review: MarketingROI-PBI

Charts and numbers come from `analysis/03_forecast.ipynb`, `analysis/04_data_science.ipynb` and `analysis/05_deep_dives.ipynb`
(regenerate with `python analysis/_make_notebooks.py`). Data: elfakb `campaigns_daily.csv` (synthetic, MIT), 13 campaigns × 365 days of 2025,
amounts in TRY. Paid = Google, Meta, TikTok. Tools: Python, pandas, numpy, statsmodels.

## 0. Read this first: what the diagnostics say about the data

| Diagnostic | Result | What real data looks like |
|---|---|---|
| New customers vs orders | Equal for 6 of 8 paid campaigns (7 of 13 overall); only MT03 and GG01 get repeat orders | Repeat orders on every channel, varying with tenure |
| Clicks vs orders | Clicks were generated from orders (source notes) | Clicks drive orders, with noise and lags |
| Returns to spend | Constant: ROAS does not fall as spend rises | Diminishing returns (saturation) per channel |
| Weekday pattern | Weekend index 1.03×, p = 0.15 | Clear weekday/weekend cycles for most consumer brands |
| COGS share | A per-campaign setting, 43–67% of revenue | Varies by product mix and promotions |
| Growth | Smooth growth set by the generator, peak in late November | Seasonality plus shocks |

The data are simulated, so every relationship below describes the generator's settings. Each recommendation is a **test to run**, not a finding to act on.

## 1. Questions, methods, results

Method for all five: the 51 complete ISO weeks (Jan 6 – Dec 28, 2025) are resampled with replacement, all channels together (matched weeks),
5,000 draws, seed 42, 95% percentile intervals. Intervals are descriptive.

**Q1. How did blended paid ROAS change between comparable periods?** Second half vs first half, weeks resampled within each half.
Result: **+28.2% (95% CI +21.9% to +35.1%)** on complete weeks; +29.2% on calendar halves (the report's figure). So what: the rise is real within this
data, but it is a generator setting (orders per click rose 22% for Google, 14% for Meta), not evidence that any channel improved.

**Q2. Which channels' revenue shares trail their spend shares, and by how much?** Revenue share − spend share within the paid channels.
Result: **TikTok −7.0 pp (−7.5 to −6.4)**, Meta −1.0 pp (−1.8 to −0.2), Google +7.9 pp (+7.1 to +8.7). All three keep their sign under the
Bonferroni 98.3% interval. So what: TikTok is the donor candidate; Meta's shortfall is small.

**Q3. Which channel rankings change between cost per order and cost per new customer?** Result: Meta is cheapest per order (142 TRY) in 97% of
draws and dearest per new customer (269 TRY) in 100%; TikTok is the reverse (149 TRY on both). So what: **the flip is an artefact**: MT03 (Meta retargeting)
is credited 5.2 orders per new customer while 6 of 8 paid campaigns have none. Do not rank channels on CAC from this source.

**Q4. Does the leading channel keep its lead across complete weeks and comparable objectives?** Result: Google's ROAS beats Meta's in **92% of weeks**
and TikTok's in 100%. On Acquisition campaigns only, Google leads Meta by **+2.41 ROAS (+2.18 to +2.63)** and Meta (2.24) falls below TikTok (2.33).
So what: Google's lead is stable; Meta's second place depends on its retargeting campaign.

**Q5. What return must the recipient earn to offset the revenue forgone at the donor?** Break-even change = donor ROAS ÷ recipient ROAS − 1, assuming
constant returns at the donor. Result: TikTok → Google **−49.8% (−52.4% to −47.0%)**; TikTok → Meta −39%; Meta → Google −17%. So what: moving
TikTok budget to Google pays unless Google's return on the extra spend halves, a margin wide enough to justify a pilot, not a move.

**Forecast (notebook 03).** Weekly paid revenue, rolling-origin backtest, 22 folds of 4 weeks: drift 12.7% MAPE, naive 12.8%, ETS 13.3%. No model
beats last week by a useful margin, and the late-November peak makes every model overshoot December. No forward forecast is published.

## 2. What the nulls mean

- **Weekday effect** (notebook 02): weekend index 1.03×, p = 0.15; even if real, a 3% swing is too small to schedule budget around.
- **Forecast models**: drift and naive differ by 0.1 point of MAPE over 22 folds; the data cannot tell them apart.
- **Meta vs TikTok on Acquisition only** (difference 0.09 ROAS): treated as a tie, not a ranking.

## 3. Recommendations (illustrative sizing)

Basis: 2025 paid spend 1.69M TRY, paid revenue 6.65M TRY. Scores 1–5 (5 = best; effort 5 = cheapest); priority = impact × confidence × effort.

| # | Recommendation | Evidence | Size (illustrative) | Impact | Conf. | Effort | Priority |
|---|---|---|---|---|---|---|---|
| 1 | Geo pilot: move part of TikTok's budget to Google | Q2, Q5; Google ahead in 92% of weeks | 50K TRY moved ≈ +115K TRY revenue at constant returns | 4 | 3 | 3 | 36 |
| 2 | Fix new-customer tracking before any CAC decision | Q3 artefact; 6 of 8 paid campaigns have CAC = CPA | Unblocks every CAC comparison | 3 | 5 | 4 | 60 |
| 3 | Report Meta retargeting (MT03) apart from Meta acquisition | Q4: Meta acquisition ROAS 2.24 < TikTok 2.33 | Avoids over-funding Meta acquisition | 3 | 4 | 5 | 60 |
| 4 | Check TikTok on gross margin before the next budget cycle | Gross-margin return 0.93 (below 1) vs Google 2.29 | Illustrative: COGS share is a generator setting | 3 | 2 | 5 | 30 |

## 4. Experiment design for the top test

**Geo pilot: TikTok → Google.** Hypothesis: at equal total budget, markets on the revised mix earn more paid revenue than markets on the current mix.
Unit: market (geo), randomised, never rows or days. Primary metric: paid revenue per market per week; guardrail: CAC within the agreed limit
(once tracking is fixed). Sizes (two-sided alpha 0.05, power 0.8, equal arms):

| Between-market CV | 5% lift | 10% lift | 15% lift |
|---|---|---|---|
| 10% | 63 | 16 | 7 |
| 20% | 252 | 63 | 28 |
| 30% | 566 | 142 | 63 |
| 50% | 1,570 | 393 | 175 |

Markets per arm. This dataset has no markets; week-to-week variation of paid revenue (14%) is only a floor. Real market data is required before quoting a size
or duration. Analysis: difference in means with pre-period adjustment (CUPED), pre-registered. Decision: expand only if the lift interval clears zero and CAC stays within the limit.

## 5. Data we would need

1. Market (geo) identifiers and market-level revenue, to size and run the pilot.
2. Customer ids, or at least true first-order flags, so CAC means new customers.
3. Clicks recorded independently of orders, to study the funnel.
4. Spend at varied levels per channel (or past budget changes), to estimate diminishing returns.
5. Returns and refunds, and product-level COGS, before any profit claim.

## 6. Reproduce

```
pip install -r analysis/requirements.txt
python analysis/_make_notebooks.py          # builds and executes every notebook, writes docs/eda and docs/ds
```

## 7. Deep dives (notebook `analysis/05_deep_dives.ipynb`)

### 7.1 Revenue bridge, first half to second half
Paid revenue rose from 2,464K to 4,190K TRY (+1,726K). About half came from more spend and half from a higher return: 53% from return when the
spend effect is taken first, 39% when the return effect is taken first. Google contributed 932K, Meta 727K, TikTok 68K.

### 7.2 What moved inside ROAS
ROAS = clicks per TRY × orders per click × revenue per order. Orders per click rose most (Google +21.6%, Meta +13.9%, TikTok +3.4%); Meta also bought
16% more clicks per TRY; revenue per order barely moved (−2.3% to +3.8%). Clicks were generated from orders, so these are simulation settings.

### 7.3 Gross-margin robustness
Gross-margin return (revenue − COGS) ÷ spend: Google 2.29, Meta 1.75, TikTok 0.93. The ranking is unchanged and the TikTok gap widens, because
TikTok's COGS share (60%) is the highest. Not a profit ROI: no overheads or returns.

### 7.4 Considered and rejected
| Considered | Why it is not shown |
|---|---|
| Marketing-mix model (adstock, saturation) | Returns are constant by construction; a fitted curve would invent diminishing returns |
| Multi-touch attribution | One row per campaign-day, no user paths |
| Cohort retention and RFM | No customer ids |
| Profit ROI as the headline | COGS share is a per-campaign generator setting; the brief rules out profit claims |
| Forward revenue forecast | The growth path is a generator setting |
| Causal lift from H1 vs H2 | Observational and simulated |
