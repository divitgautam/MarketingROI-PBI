# %% [markdown]
# ## D. Recommendations as tests, with sample sizes
# Every recommendation becomes a test with a unit, a primary metric, a baseline, a minimum detectable effect (MDE), a per-arm sample size and a decision rule.
# Sizes use the **observed** variance of this data (two-sided alpha 0.05, power 0.8, equal arms). Dollar sizing is illustrative: label it so, state the basis (last 12 full months) and never present it as a forecast.
#
# Add here when the dataset has them: marketing funnel (CTR, click-to-conversion with Wilson CIs; cost per conversion with bootstrap CI; incrementality holdout) and inventory
# (damage / stock-out rate by category with chi-square; received vs sold). Close with "Analyses considered and rejected" (what was tried and why it is not shown).
# %%
months = monthly(d)
ltm = months.iloc[-12:].sum() if len(months) >= 12 else months.sum() * 12 / len(months)
aov, sd = float(d.value.mean()), float(d.value.std())
p0 = float(d.outcome.mean())
tab = pd.DataFrame([
    ("Reduce the outcome rate by 3 points", f"proportion, baseline {p0:.1%}", n_prop(p0 - .03, .03)),
    ("Reduce the outcome rate by 5 points", f"proportion, baseline {p0:.1%}", n_prop(p0 - .05, .05)),
    ("Lift value per row by 5%", f"mean, SD {sd:,.0f}", n_mean(sd, .05 * aov)),
    ("Lift value per row by 10%", f"mean, SD {sd:,.0f}", n_mean(sd, .10 * aov)),
], columns=["Detect", "Basis", "Rows (or customers) per arm"])
display(tab)
rows_per_day = len(d) / ((d.date.max() - d.date.min()).days + 1)
print(f"{rows_per_day:.1f} rows a day -> the 5-point test needs about {2 * tab.iloc[1, 2] / rows_per_day:.0f} days of traffic if every row can be randomised")
fig, ax = new_fig(h=3.4, left=0.3)
bar_h(ax, list(tab["Detect"]), tab.iloc[:, 2].values, fmt=lambda v: f"{v:,.0f} per arm", highlight=[])
headline(fig, f"A {tab.iloc[1, 0].split(' by ')[1]} change in the outcome rate needs {tab.iloc[1, 2]:,} rows per arm; a 5% lift in value needs {tab.iloc[2, 2]:,}",
         "Per-arm sample size, two-sided alpha 0.05, power 0.8, observed baseline and variance. Smaller effects need many times more")
footnote(fig, f"Source: clean fact table; last 12 full months = {money(ltm)} (illustrative sizing basis). Sample sizes are for randomised arms; observational data cannot replace the test.")
print(save(fig, "ds/test_sample_sizes"))
