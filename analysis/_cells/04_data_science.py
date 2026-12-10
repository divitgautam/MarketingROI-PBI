# %% [markdown]
# # 04 · Data science: the key questions
# One chart per key question of `docs/data_science_review.md`. Every question uses the same template and carries its uncertainty:
#
# **Question** (decision it informs) -> **Method** (test, interval type, why) -> **Result** (estimate, 95% CI, p, effect size) -> **So what** (action, or "do not act").
#
# Nulls are results: state the smallest effect the interval still allows. Observational data never proves causality; say "associated with".
# TODO: replace the two example questions with the brief's questions (delay -> rating, spend -> revenue, channel differences, segment value ...).
# %%
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from scipy import stats
import statsmodels.api as sm, statsmodels.formula.api as smf
from IPython.display import display
from _setup import *
from data_io import *
d = facts()
END = d.date.max()
rng = np.random.default_rng(42)
HAS_OUT = "outcome" in d.columns
LBL = cfg.get("outcome_label", "outcome")
# %% [markdown]
# ## Q1. Does the outcome change the next order within 60 days?
# **Method.** Orders with at least 60 days of follow-up (so the window is fully observed); reorder within 60 days by outcome with Wilson 95% intervals;
# logistic regression with customer-clustered standard errors for the odds ratio. Censoring: the last 60 days are excluded, not counted as "no reorder".
# %%
if HAS_OUT:
    s = d.sort_values(["customer", "date", "id"]).copy()
    s["next_date"] = s.groupby("customer").date.shift(-1)
    s["to_next"] = (s.next_date - s.date).dt.days
    el = s[(END - s.date).dt.days >= 60].copy()
    el["re60"] = (el.to_next <= 60).astype(int)
    el["out_i"] = el.outcome.astype(int)
    f = smf.logit("re60 ~ out_i", el).fit(disp=0, cov_type="cluster", cov_kwds={"groups": el.customer})
    OR, ci, p = float(np.exp(f.params.iloc[1])), np.exp(f.conf_int().iloc[1]).values, float(f.pvalues.iloc[1])
    g = el.groupby("outcome").re60.agg(["sum", "size"]).reindex([False, True])
    g["rate"] = g["sum"] / g["size"]; g["lo"], g["hi"] = wilson(g["sum"], g["size"])
    print(f"n = {len(el):,} | reorder within 60 days: no {g.rate[False]:.1%}, yes {g.rate[True]:.1%} | OR {OR:.2f} (95% CI {ci[0]:.2f} to {ci[1]:.2f}), {pfmt(p)}")
    fig, (a1, a2) = new_fig(h=4.4, ncols=2, gridspec_kw={"width_ratios": [1.2, 1]})
    a1.bar(range(2), g.rate, color=[BRAND, ACCENT], width=.55, yerr=[g.rate - g.lo, g.hi - g.rate], error_kw=dict(ecolor=INK, capsize=3, elinewidth=1))
    for i, (r, n, h_) in enumerate(zip(g.rate, g["size"], g.hi)):
        a1.text(i, h_ + g.hi.max() * .03, f"{r:.1%}", ha="center", fontsize=9.5, fontweight="bold"); a1.text(i, g.hi.max() * .02, f"n = {n:,}", ha="center", fontsize=8, color="white" if i == 0 else INK)
    a1.set_xticks(range(2), [f"No {LBL}", LBL.capitalize()]); a1.set_ylim(0, g.hi.max() * 1.3); a1.yaxis.set_visible(False); a1.spines["left"].set_visible(False); a1.tick_params(length=0)
    a1.set_title("Reordered within 60 days (95% Wilson CI)")
    a2.errorbar(OR, 0, xerr=[[OR - ci[0]], [ci[1] - OR]], fmt="o", color=BRAND, capsize=4, ms=7)
    a2.axvline(1, color=INK, lw=1); a2.set_ylim(-1, 1); a2.set_yticks([]); a2.set_xlabel("Odds ratio for reorder (1 = no effect)"); clean_axes(a2, "x")
    a2.text(OR, .35, f"OR {OR:.2f} ({ci[0]:.2f} to {ci[1]:.2f}), {pfmt(p)}", ha="center", fontsize=8.5); a2.set_title("Effect on reorder odds, customer-clustered")
    sig = ci[0] > 1 or ci[1] < 1
    headline(fig, (f"{LBL.capitalize()} is associated with {'fewer' if OR < 1 else 'more'} reorders" if sig else f"{LBL.capitalize()} has no detectable effect on 60-day reorders")
                  + f": OR {OR:.2f} (95% CI {ci[0]:.2f} to {ci[1]:.2f})",
             f"{len(el):,} rows with 60+ days of follow-up. TODO: state the smallest effect the interval still allows")
    footnote(fig, "Source: clean fact table. Observational, not causal. A null with a wide interval is not proof of no effect. TODO: add the decision.")
    print(save(fig, "ds/reorder_after_outcome"))
else:
    print("TODO: map columns.outcome in config.json to run Q1")
# %% [markdown]
# ## Q2. Does value differ between groups?
# **Method.** Mean value per group with bootstrap 95% CIs; Kruskal-Wallis (rank-based, robust to skew) and eta-squared (share of variance explained).
# Replace `GROUP` with the dimension in the brief (stored segment, channel, region).
# %%
GROUP = "category" if "category" in d.columns else None
if GROUP:
    top = d[GROUP].value_counts().index[:6]
    x = d[d[GROUP].isin(top)]
    p_kw = stats.kruskal(*[g.value for _, g in x.groupby(GROUP)]).pvalue
    eta = smf.ols(f"value ~ C({GROUP})", x).fit().rsquared
    mu = x.groupby(GROUP).value.mean().reindex(top)
    cis = np.array([boot_ci(x[x[GROUP] == t].value.values, n=1000) for t in top])
    fig, ax = new_fig(h=4.4)
    ax.bar(range(len(top)), mu, color=BRAND, width=.6, yerr=[mu - cis[:, 0], cis[:, 1] - mu], error_kw=dict(ecolor=INK, capsize=3, elinewidth=1))
    for i, v in enumerate(mu):
        ax.text(i, cis[i, 1] * 1.02, f"{v:,.0f}", ha="center", fontsize=9.5, fontweight="bold")
    ax.set_xticks(range(len(top)), [f"{str(t)[:12]}\n(n = {int((x[GROUP] == t).sum()):,})" for t in top]); ax.set_ylim(0, cis[:, 1].max() * 1.18); ax.yaxis.set_visible(False)
    ax.spines["left"].set_visible(False); ax.tick_params(length=0)
    same = p_kw > .05
    headline(fig, f"Groups of {GROUP} {'behave alike' if same else 'differ in value'}: Kruskal-Wallis {pfmt(p_kw)}, {eta:.2%} of variance explained",
             f"Mean value per row for the six largest groups, bootstrap 95% CI. Eta-squared {eta:.4f}")
    footnote(fig, "Source: clean fact table. Bars start at zero. TODO: the action (e.g. 'do not target on this field').")
    print(save(fig, "ds/group_value"))
# %% [markdown]
# ## Question template for the rest
# Copy this block per question. Keep the chart to one idea; the headline carries the estimate and the interval.
#
# ```python
# # Q3. <question as a sentence>?  Method: <test, interval>.  Assumptions: <independence, censoring, multiple comparisons>.
# est, ci, p = ...
# print(f"{est:+.3f} (95% CI {ci[0]:+.3f} to {ci[1]:+.3f}), {pfmt(p)}")
# fig, ax = new_fig(...); ...
# headline(fig, f"<finding>: {est:+.2f} (95% CI {ci[0]:+.2f} to {ci[1]:+.2f})", "<what is plotted, n, test>")
# footnote(fig, "Source ... Observational, not causal. <decision>")
# save(fig, "ds/<name>")
# ```
