# Marketing Campaign ROI Tracker · Power BI brief

**Decision for the head of marketing** — Which paid channel merits a controlled budget increase next quarter, and which channel should fund it?

**Scope** — Proposed source: elfakb’s synthetic 2025 campaign-day data, subject to Divit’s approval. Compare Google, Meta and TikTok over common complete periods. Show Email and Organic separately. Reconcile the full dataset before filtering.

## Four pages, one decision each

| Page | Evidence | Decision |
|---|---|---|
| Overview | Monthly spend and revenue with blended ROAS versus the prior comparable period | Keep the current mix or investigate a decline. |
| Channels | Ranked ROAS beside spend, revenue share and spend share | Select one donor and one recipient for a test. |
| Campaigns | Campaign CPA versus signup CAC, sized by spend and grouped by objective | Choose the campaign to review before moving funds. |
| Budget shift | Fixed-total scenario with a break-even return and sensitivity range | Approve a pilot or hold the budget. |

**P09** — Put one filter-aware DAX sentence under every chart. Name the comparison, its magnitude and the next action. Example: “{Channel} received {spend share} of spend and accounted for {revenue share} of revenue. Review its largest campaign.” Show “No comparable period” when appropriate.

## KPI contract

Sum inputs in the current filter context before dividing. Return blank for missing or zero denominators. Show spend with its outcome. Use source currency units.

| KPI | Definition |
|---|---|
| ROAS | Total reported revenue ÷ total spend, expressed as a multiple. |
| CAC · signup proxy | Total spend ÷ total new customers recorded by signup date. Excludes overhead. |
| CPA · order | Total spend ÷ total conversions. The generator counts orders, including repeat orders. |
| Conversion rate | 100 × total orders ÷ total clicks. This is a period ratio, not a matched user probability. |
| Revenue share | 100 × row revenue ÷ revenue across all selected peers. Retain date, objective and slicer selections. Use the same denominator scope for spend share. |

## Five questions

1. How did blended paid ROAS change between comparable periods?
2. Which channels’ revenue shares trail their spend shares, and by how many percentage points?
3. Which channel rankings change when comparing cost per order with cost per signup?
4. Does the leading channel keep its lead across complete weeks and comparable objectives?
5. What return must the recipient earn to offset revenue forgone at the donor’s assumed marginal return?

**Test design** — Label the scenario illustrative. For equal spend moved, break-even occurs when the two marginal returns match. Estimate descriptive 95% intervals for ROAS differences by resampling matched weeks together. For a future pilot, randomise comparable markets to the current or revised mix at equal budgets. Size each arm from market-level variance and an agreed minimum lift at 5% significance and 80% power. Market data is required before quoting sample size or duration. Expand only if the revenue lift interval clears zero and signup CAC stays within the agreed limit.

**Limits** — Synthetic relationships cannot establish causal lift, multi-touch attribution, profit ROI or future returns. Clicks were generated from orders. Treat conversion patterns as simulation outputs.

**LinkedIn hook** — Would you move next quarter’s budget if the channel with the cheapest orders also had the most expensive new signups?
