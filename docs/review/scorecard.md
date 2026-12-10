# Scorecard: MarketingROI-PBI · 2026-12-10 · reviewer: Claude (expert rubric v1)

## Round 1 (docs/review/round1.pdf): 5.0 / 10 (gated)

Evidence: round1.pdf (4 pages), `_build/reconcile_dax.py` 50/50, `_build/check_text_lengths.py` all within caps, preflight PASSED, BPA 27/27.

| # | Criterion | Score | Evidence | Fix to reach 1.0 |
|---|---|---|---|---|
| 1 | Purpose and message | 1 | Every headline states the finding (Overview: paid ROAS 4.36×, +29.2% on Jan–Jun) | — |
| 2 | Data trust and accuracy | 0.5 | KPIs 50/50 live, but the Channels sentence showed "+0.0 pp" for both gaps | Compute the gaps in the sentence against the selection's paid totals |
| 3 | KPI design | 1 | Three paid cards with prior-period lines; definitions in the header | — |
| 4 | Chart choice and honesty | 0.75 | Bars from zero, scatter for CPA vs CAC; subtitle promised a diagonal that isn't drawn | Reword the subtitle |
| 5 | Layout and hierarchy | 0.75 | Pages 1–3 clean; page 4 exported cropped (Desktop zoom) | Ctrl+0 on every page before export |
| 6 | Colour and accessibility | 1 | Okabe-Ito channels, RdBu change lines, alt text on all 44 visuals | — |
| 7 | Declutter, text, formatting | 0.5 | Indian digit grouping in a TRY table (4,37,804); a Total row that mixes Email into ROAS | Amounts in K; total row off |
| 8 | Interaction, navigation, devices | 0.75 | Navigator and date slicers work; budget pickers show "All" while the page uses TikTok → Google | Default selections on the pickers |
| 9 | Insight and action | 1 | Each chart has a P09 sentence with a next step; hook (Meta cheapest orders, dearest new customers) is the Campaigns headline | — |
| 10 | Model and engineering | 1 | Generated model and report, live reconcile, text-length cases, BPA clean | — |
| | Gates applied | max 5 | A number on a page (Channels sentence) did not reconcile; page 4 cropped (max 7) | |
| | **Total** | **5.0 / 10** | Ungated sum 8.25 | |

Top 3 fixes (done for round 2, 2026-12-10):
1. So What Shares computes gaps against the selected paid totals; now "Google +7.9 pp … TikTok -6.9 pp" (matches R1 +7.95 / −6.91) and is a reconcile_dax check.
2. Spend and Revenue in thousands (`#,##0.0,"K"`), table total row off, scatter subtitle corrected.
3. Budget pickers default to TikTok → Google, 50,000 TRY; export instructions include Ctrl+0 on each page.
