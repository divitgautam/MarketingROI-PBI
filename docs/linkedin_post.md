# LinkedIn post: MarketingROI-PBI

**Attach, in this order:**
1. `docs/key_insights.png` (portrait)
2. `docs/approach.png`
3. `docs/dashboard/02_channels.png`
4. `docs/dashboard/03_campaigns.png` (the hook: cheapest orders, dearest new customers)
5. `docs/dashboard/04_budget_shift.png`
6. `docs/ds/04_q3_cpa_vs_cac.png` (why the hook is an artefact)
7. `docs/ds/04_q5_break_even.png`
8. `docs/ds/05_revenue_bridge.png`

Upload as one multi-image post. If you want fewer, keep 1, 4, 5 and 6.

Repo: github.com/divitgautam/MarketingROI-PBI is **private**. Make it public before posting, or drop the link line.
The post text is about 2,500 characters (LinkedIn's limit is 3,000); check the count before posting.

---

## Post text (copy from here)

Would you move next quarter's budget if the channel with the cheapest orders also had the most expensive new customers?

That is what a campaign log showed me. Meta: 142 TRY per paid order, the lowest of the three paid channels, and 269 TRY per new customer, the highest.

Then I checked how the numbers were made. In this dataset, 6 of 8 paid campaigns record every order as a new customer. Only one Meta retargeting campaign is credited repeat orders (5.2 per new customer). The flip is a tracking artefact, not channel behaviour. Ranking channels on CAC here would move money for the wrong reason.

The project: a four-page Power BI report and a statistical review of 13 campaigns over 2025 (simulated data, amounts in Turkish lira). The question: which paid channel should fund a pilot budget increase for which other one?

What held up:
- Return per TRY spent: Google 4.64x, Meta 3.83x, TikTok 2.34x.
- TikTok takes 17.0% of paid spend but brings 10.1% of paid revenue.
- Google beats Meta in 92% of complete weeks.
- On acquisition campaigns alone, Meta (2.24x) falls below TikTok (2.33x). Its second place depends on retargeting.
- Moving 50K TRY from TikTok to Google adds about 115K TRY at constant returns, and still breaks even if Google's return on that money halves (-50%, interval -52% to -47%).

What I did not claim: the data come from a generator with constant returns, so these are settings, not market response. The output is a test design, not a budget move: a geo pilot that randomises markets to the current or revised mix at equal spend. At 20% variation between markets, detecting a 10% revenue lift needs about 63 markets per arm, so real market data comes first.

How it was made: 42 KPIs reconciled two ways in Python; a semantic model (63 DAX measures) and report generated from code; 51 live checks of every card, title and sentence against Python. Titles and the sentence under each chart are DAX, so they change with the slicers. Scored after each export: 5.0 (one wrong sentence) to 9.0 to 9.75 out of 10. Behind it: six notebooks with bootstrap intervals, a revenue bridge and a pilot sizing grid.

The lesson I keep relearning: check how a metric is recorded before you rank anything on it.

Data: elfakb/marketing-analytics-ltv-cac (MIT, synthetic).
Code, review and a step-by-step guide: https://github.com/divitgautam/MarketingROI-PBI

Which metric in your marketing reports would you audit first?

#PowerBI #MarketingAnalytics #DAX #Python
