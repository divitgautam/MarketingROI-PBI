# Marketing Campaign ROI Tracker · Dataset shortlist

10 December 2026 · P02 + P09 · Divit selects one source. All three are free, synthetic and available without sign-in. Counts below exclude headers. Dates are inclusive minima and maxima measured in the named CSVs. Use only the linked aggregate file from each project. No person-level data is needed.

## 1. Recommended · Campaigns daily, elfakb

**Why first:** This is the only shortlisted table with new customer signups and orders counted separately by campaign and day, so CAC and CPA can answer different questions.

[Download CSV](https://raw.githubusercontent.com/elfakb/marketing-analytics-ltv-cac/ad4054752862f0e109ca2d89286993efc0fa6a6c/data/raw/campaigns_daily.csv) · [Generator](https://github.com/elfakb/marketing-analytics-ltv-cac/blob/ad4054752862f0e109ca2d89286993efc0fa6a6c/src/generate_data.py) · [“MIT License”](https://github.com/elfakb/marketing-analytics-ltv-cac/blob/ad4054752862f0e109ca2d89286993efc0fa6a6c/LICENSE)

- **Coverage** — 4,745 rows, 1 Jan–31 Dec 2025. All 13 campaigns have a row for every day. Google, Meta, TikTok, Email and Organic. No sign-in.
- **Columns** — date, campaign_id, channel, campaign_name, objective, spend, impressions, clicks, leads, conversions, new_customers, revenue, cogs.
- **Checks** — 4,745 distinct date and campaign ID pairs. No empty spend or revenue fields. Organic spend totals zero. Use Google, Meta and TikTok for the paid-media comparison. Keep Email and Organic visible as separate context.
- **Missing** — verified first-time purchasers, full acquisition costs, customer paths, incremental outcomes and an explicit currency column. The generator counts new customers on signup dates and orders on order dates. Label CAC as spend per new signup. Confirm the currency before adding a symbol.
- **Red flags** — The generator works backwards from orders to clicks using channel assumptions. The complete daily grid and apparent efficiency differences reflect the simulation. Use it to demonstrate analysis and test design. The repository’s MIT notice contains a placeholder author. Credit elfakb separately and preserve the notice verbatim.

## 2. Marketing Campaigns & Conversions · Analytics Engineering, daily export by Hoedong Kim

[Download aggregate CSV](https://raw.githubusercontent.com/hoedongkim/marketing-crm-analytics/bea071dd22b0a69b5a219f8e8b5a16872c244152/exports/FCT_CAMPAIGN_DAILY_ACTIVITY.csv) · [Original dataset](https://www.analyticsengineering.com/datasets/marketing-campaigns) · [Export methodology](https://github.com/hoedongkim/marketing-crm-analytics) · [“Creative Commons Attribution 4.0 International”](https://creativecommons.org/licenses/by/4.0/)

- **Coverage** — 13,760 campaign-day rows, 4 Jan 2023–23 Dec 2025. Affiliate, display, paid search, paid social and video. No sign-in.
- **Columns** — CAMPAIGN_ID, ACTIVITY_DATE, ACTIVITY_MONTH, CHANNEL, OBJECTIVE, IS_IN_FLIGHT, IMPRESSIONS, CLICKS, SPEND, BUDGET_PRORATED, LEADS, CONVERSIONS, TRIALS, PURCHASES, REVENUE.
- **Missing** — first-time customer counts, acquisition overhead and linked click-to-order cohorts. Use purchase CPA where appropriate and suppress CAC.
- **Red flags** — Synthetic. Conversions include trials and purchases. Outcomes can land after the campaign stops. Retain post-flight revenue, use actual spend and compare complete campaigns with time for outcomes to arrive. This extra timing work puts it second despite its longer history.
- **Credit** — Cite Analytics Engineering’s Marketing Campaigns & Conversions Dataset v1.0.0, Hoedong Kim’s daily export, both links and CC BY 4.0. Identify filtering and aggregation changes. The repository separately licenses its code under MIT.

## 3. CoreLogicLabs · Ad campaigns

[Download CSV](https://raw.githubusercontent.com/CoreLogicLabs/marketing-ad-performance-dashboard/207ecb7ddb09befc7fb985397b1e377ac852db7c/data/ad_campaigns.csv) · [Source and generator notes](https://github.com/CoreLogicLabs/marketing-ad-performance-dashboard) · [“MIT License”](https://github.com/CoreLogicLabs/marketing-ad-performance-dashboard/blob/207ecb7ddb09befc7fb985397b1e377ac852db7c/LICENSE)

- **Coverage** — 2,184 rows, 21 Dec 2025–20 Jun 2026. Twelve channel–campaign combinations across Google Ads, LinkedIn Ads, Meta Ads and TikTok Ads. No sign-in.
- **Columns** — date, channel, campaign, impressions, clicks, spend, conversions, revenue.
- **Missing** — campaign ID, new customers, order type, margin and attribution window. Use channel plus campaign as the campaign key. Report CPA per conversion and omit CAC.
- **Red flags** — Fixed-seed synthetic data with preset channel economics. Campaign labels repeat across platforms. December and June are partial months. Its short window limits seasonal comparisons.

## Before building

For both MIT sources, retain the original copyright and permission notices with distributed copies or substantial extracts. Credit the source and disclose the simulation in the README and report. Build original visuals and analysis. [MIT terms](https://opensource.org/license/mit)

After Divit approves a source, save just its CSV in data/raw/ outside version control. Record the revision and SHA-256. Validate the schema, dates, grain, missing values, units and zero denominators. Reconcile channel × month sums to the raw totals, then compare against any published controls at the same grain. Record the results in the README before ranking channels.
