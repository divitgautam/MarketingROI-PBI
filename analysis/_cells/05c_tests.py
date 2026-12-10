# %% [markdown]
# ## C. Pilot sizing (illustrative: market data is required before quoting a real size)
# The brief's test: randomise comparable markets (geos) to the current mix or the revised mix (TikTok → Google) at equal budgets, primary metric
# = paid revenue per market per week. Markets per arm depend on how much revenue varies between markets (coefficient of variation, CV),
# which this dataset does not contain. The grid shows the range; the weekly CV of total paid revenue here is a floor, not an estimate.
# Two-sided alpha 0.05, power 0.8, equal arms. Decision rule: expand only if the revenue-lift interval clears zero and CAC stays within the agreed limit.
# %%
wk = complete_weeks(d[d.channel.isin(PAID)]).groupby("week_start").revenue.sum()
cv_floor = float(wk.pct_change().dropna().std())
CVS, MDES = [0.10, 0.20, 0.30, 0.50], [0.05, 0.10, 0.15]
grid_ = pd.DataFrame([[n_mean(cv, mde) for mde in MDES] for cv in CVS], index=[f"CV {cv:.0%}" for cv in CVS], columns=[f"lift {m:.0%}" for m in MDES])
display(grid_)
print(f"week-to-week CV of paid revenue (floor): {cv_floor:.1%}")
fig, ax = new_fig(h=3.2, left=0.1)
heat(ax, grid_, fmt="{:,.0f}", cmap=SEQ_LIGHT, xlabels=list(grid_.columns), ylabels=list(grid_.index), cbar_label="markets per arm")
headline(fig, f"Detecting a 10% revenue lift needs {grid_.loc['CV 20%', 'lift 10%']} markets per arm at 20% between-market variation; {grid_.loc['CV 50%', 'lift 10%']} at 50%",
         "Markets per arm for a two-arm geo pilot, by between-market variation (rows) and minimum lift to detect (columns)")
footnote(fig, f"Illustrative: this dataset has no markets. Week-to-week variation of paid revenue here is {cv_floor:.0%}, a floor for real between-market variation. "
              "Add weeks of pre-period per market (CUPED) to cut these numbers.")
print(save(fig, "ds/05_pilot_sizes"))
# %% [markdown]
# ## D. Analyses considered and rejected
# | Considered | Why it is not shown |
# |---|---|
# | Marketing-mix model (adstock, saturation curves) | Returns are constant by construction; a fitted saturation curve would invent diminishing returns the generator does not have. |
# | Multi-touch attribution | One row per campaign-day, no user paths. |
# | Cohort retention and RFM | No customer ids; new customers are counts only. |
# | Profit ROI as the headline | COGS is a per-campaign generator setting (43–67% of revenue) and the brief rules out profit claims; the gross-margin check below is robustness only. |
# | Forward revenue forecast | The growth path is a generator setting (notebook 03 is a backtest only). |
# | Weekday effects as an action | Weekend index 1.03×, p = 0.15 (notebook 02): no effect worth scheduling around. |
# | Causal lift from H1 vs H2 | Observational and simulated; the before/after change mixes spend growth with conversion settings. |
# %% [markdown]
# ### Robustness: does gross margin change the ranking?
# Gross-margin return = (revenue − COGS) ÷ spend. Not a profit ROI (no overheads, no returns cost); only a check that the TikTok → Google ordering survives margin.
# %%
gm = d[d.channel.isin(PAID)].groupby("channel")[["spend", "revenue", "cogs"]].sum()
gm["ROAS"] = gm.revenue / gm.spend
gm["COGS share"] = gm.cogs / gm.revenue
gm["gross-margin return"] = (gm.revenue - gm.cogs) / gm.spend
display(gm[["ROAS", "COGS share", "gross-margin return"]].round(3))
assert list(gm.sort_values("ROAS").index) == list(gm.sort_values("gross-margin return").index), "margin changes the ranking"
print("ranking unchanged by margin; TikTok's COGS share is the highest, so margin widens the TikTok gap")
