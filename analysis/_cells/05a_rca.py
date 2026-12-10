# %% [markdown]
# # 05 · Deep dives
# Root cause, poor-outcome decomposition, revenue bridge, cohorts, RFM, Pareto, and recommendations as tests with sample sizes. Each section states the method,
# shows the result with its uncertainty and ends with a so-what. Numbers that overlap `docs/reconciliation.md` are asserted against it.
#
# **Contents:** A. Root cause (drivers, decomposition, bridge) - B. Cohorts and time to second order - C. RFM and Pareto - D. Recommendations as tests.
# Add marketing funnel (CTR / conversion with Wilson CIs, cost per conversion with bootstrap CI) and inventory (damage / stock-out rate by category with
# chi-square) sections when the dataset has those tables; add "Considered and rejected" so reviewers see what was tried.
# %%
import sys, textwrap
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from scipy import stats
import statsmodels.api as sm, statsmodels.formula.api as smf
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import roc_auc_score
from IPython.display import display
from _setup import *
from data_io import *
d = facts()
H = headline_numbers(d)
END = d.date.max()
rng = np.random.default_rng(2026)
N = len(d)
LBL = cfg.get("outcome_label", "outcome")
assert "outcome" in d.columns, "map columns.outcome in config.json (a boolean 'bad thing' per row)"
rate = d.outcome.mean()
# Candidate drivers: categorical columns from config plus weekday, and numeric driver columns cut into quartile bands
DRIVERS = [c for c in cfg.get("drivers", []) if c in d.columns] + ["dow_name"]
for c in cfg.get("driver_numeric", []):
    if c in d.columns:
        d[c + " band"] = pd.qcut(d[c], 4, duplicates="drop").astype(str); DRIVERS.append(c + " band")
DRIVERS = list(dict.fromkeys(DRIVERS))
print(N, "rows |", f"{LBL} rate {rate:.1%}", "| drivers", DRIVERS)
# %% [markdown]
# ## A1. Root cause: what separates outcome rows from the rest?
# **Method.** Outcome rate per level of every candidate driver with Wilson 95% intervals and a chi-square test per driver (levels with fewer than 30 rows pooled out of the chart);
# a logistic model on all drivers with a likelihood-ratio test, and a cross-validated AUC as a predictability ceiling (0.5 = coin flip).
# A driver with a high-cardinality key (area, store) is shown as a funnel plot against binomial limits instead of a long list of levels.
# %%
tests, tabs = {}, {}
for col in DRIVERS:
    t = pd.crosstab(d[col], d.outcome).reindex(columns=[False, True], fill_value=0)
    t = t[t.sum(1) >= 30]
    if len(t) < 2:
        continue
    if col == "dow_name":
        t = t.reindex([x for x in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"] if x in t.index])
    else:
        t = t.loc[t.sum(1).sort_values(ascending=False).index[:12]]
    chi2, p, dof, _ = stats.chi2_contingency(t)
    tests[col] = (p, chi2, dof, np.sqrt(chi2 / (t.values.sum() * (min(t.shape) - 1))))
    k, n = t[True].values, t.sum(1).values
    lo, hi = wilson(k, n)
    tabs[col] = pd.DataFrame({"hit": k, "n": n, "rate": k / n, "lo": lo, "hi": hi}, index=t.index.astype(str))
f_str = " + ".join(f"C(Q('{c}'))" for c in tabs)
dd = d.assign(y=d.outcome.astype(int))
full = smf.logit(f"y ~ {f_str}", dd).fit(disp=0)
X = pd.get_dummies(d[list(tabs)].astype(str), drop_first=True)
cv = StratifiedKFold(5, shuffle=True, random_state=1)
auc = roc_auc_score(d.outcome, cross_val_predict(LogisticRegression(max_iter=2000, C=0.05), X, d.outcome, cv=cv, method="predict_proba")[:, 1])
print({k: f"p={v[0]:.2f}, V={v[3]:.3f}" for k, v in tests.items()}, f"| logit LR test p = {full.llr_pvalue:.2f} | CV AUC = {auc:.3f}")
# %%
nf = len(tabs)
ncol = 3 if nf > 2 else nf
nrow = int(np.ceil(nf / ncol))
fig, axs = new_fig(h=3.3 * nrow, nrows=nrow, ncols=ncol, left=0.15)
fig.subplots_adjust(wspace=.8, hspace=.4)
for ax, (name, tab) in zip(np.atleast_1d(axs).flat, tabs.items()):
    yy = np.arange(len(tab))
    ax.errorbar(tab.rate * 100, yy, xerr=[(tab.rate - tab.lo) * 100, (tab.hi - tab.rate) * 100], fmt="o", color=BRAND, capsize=2.5, ms=5, lw=1.2)
    ax.axvline(rate * 100, color=GREY, ls="--", lw=1)
    ax.set_yticks(yy, [f"{str(i)[:16]} ({n})" for i, n in zip(tab.index, tab.n)], fontsize=7.5); ax.invert_yaxis(); ax.set_xlabel(f"{LBL} rate, %", fontsize=8)
    clean_axes(ax, "x"); ax.set_title(f"{name}: {pfmt(tests[name][0])}", fontsize=9.5)
for ax in list(np.atleast_1d(axs).flat)[nf:]:
    ax.set_visible(False)
none = min(v[0] for v in tests.values()) > .05 and full.llr_pvalue > .05
headline(fig, f"No driver explains the {LBL} rate: it is about {rate:.0%} at every level" if none else f"The {LBL} rate varies by driver; TODO: name the strongest and its size",
         f"{LBL.capitalize()} rate (95% Wilson CI), dashed line = overall {rate:.1%}. Logistic model on all drivers: likelihood-ratio {pfmt(full.llr_pvalue)}; cross-validated AUC {auc:.2f} (0.5 = coin flip)")
footnote(fig, "Source: clean fact table. Levels under 30 rows omitted. About 1 level in 20 falls outside its interval by chance, so one outlier among many is not a finding. TODO: what a flat result points to.")
print(save(fig, "ds/rca_drivers"))
# %% [markdown]
# **Contribution view.** If one driver were the cause, some of its levels would carry many more outcome rows than the overall rate predicts. The waterfall shows that for the
# driver with the smallest p-value: each level's outcome rows minus the number expected at the overall rate; levels net to zero by construction, whiskers show the 95% noise band.
# %%
best = min(tests, key=lambda k: tests[k][0])
tb = tabs[best].copy()
tb["excess"] = tb.hit - tb.n * rate
tb["noise"] = 1.96 * np.sqrt(tb.n * rate * (1 - rate))
tb = tb.sort_values("excess", ascending=False)
n_out = int((tb.excess.abs() > tb.noise).sum())
fig, ax = new_fig(h=4.6, left=0.05)
waterfall(ax, [textwrap.fill(str(i), 11) + chr(10) + f"(n = {n})" for i, n in zip(tb.index, tb.n)], tb.excess.values, end_label="Net",
          fmt=lambda v: f"{v:+.0f}", total_fmt=lambda v: f"{v:+.0f}", err=[(v - h, v + h) for v, h in zip(tb.excess, tb.noise)])
ax.axhline(0, color=INK, lw=.8); plt.setp(ax.get_xticklabels(), fontsize=7.5)
headline(fig, f"By {best}, {n_out} of {len(tb)} levels sit outside their noise band ({len(tb) * .05:.1f} expected by chance); the largest gap is {tb.excess.max():+.0f} rows",
         f"{LBL.capitalize()} rows above (+) or below (-) the {rate:.1%} expectation per level ({best}: omnibus chi-square {pfmt(tests[best][0])}); whiskers = 95% noise band")
footnote(fig, "Source: clean fact table. Levels net to zero by construction. Totals are coloured by sign, not brand colour. A single level near its band is what comparing many levels produces.")
print(save(fig, "ds/rca_contribution"))
# %% [markdown]
# **So what.** TODO: a flat result means a fix aimed at one slice has nothing to hit; name the first real-world check (capacity by hour, promise by distance). A strong driver
# means size the prize: rows x gap x value, then propose the test in section D.
#
# ## A2. Poor-outcome decomposition: part A only, part B only, or both?
# **Method.** Split the outcome rows into exclusive groups by the parts in `config.json -> outcome_parts` (two boolean columns, e.g. late and low rating), test whether the two parts
# are independent (chi-square) and compare "both" with the count expected if independent. Value at risk is the sum per group: it adds two exposures only if the parts are independent.
# %%
parts = [p for p in cfg.get("outcome_parts", []) if p in d.columns]
if len(parts) == 2:
    a, b = parts
    d["group"] = np.select([d[a] & d[b], d[a], d[b]], ["Both", f"{a} only", f"{b} only"], "None")
    order = ["None", f"{a} only", f"{b} only", "Both"]
    gx = d.group.value_counts().reindex(order, fill_value=0)
    rev = d.groupby("group").value.sum().reindex(order, fill_value=0)
    exp_both = d[a].mean() * d[b].mean() * N
    ct = pd.crosstab(d[a], d[b]); chi_ind, p_ind = stats.chi2_contingency(ct)[:2]
    print(gx.to_dict(), "| both observed", int(gx["Both"]), "expected if independent", round(exp_both), "|", pfmt(p_ind))
    fig, ax = new_fig(h=4.2, left=0.2)
    share = gx / N
    ax.barh(range(4), share.values, color=[BRAND, ACCENT, MIDBRAND, DKACCENT], height=.62)
    for i, g in enumerate(order):
        lo, hi = wilson(gx[g], N)
        ax.errorbar(share[g], i, xerr=[[share[g] - lo], [hi - share[g]]], fmt="none", ecolor=INK, capsize=3, elinewidth=1)
        ax.text(hi + .01, i, f"{share[g]:.1%}" + chr(10) + f"{gx[g]:,} rows, {money(rev[g])}", va="center", fontsize=8.5)
    ax.set_yticks(range(4), order); ax.invert_yaxis(); ax.set_xlim(0, share.max() * 1.45); ax.xaxis.set_visible(False)
    ax.spines[["bottom", "left"]].set_visible(False); ax.tick_params(length=0)
    ax.set_title(f"Both = {gx['Both']} vs {exp_both:.0f} expected if independent ({pfmt(p_ind)})", fontsize=9)
    headline(fig, f"{LBL.capitalize()} is {'two independent problems' if p_ind > .05 else 'one linked problem'}: {share.iloc[1]:.0%} {a} only, {share.iloc[2]:.0%} {b} only, {share.iloc[3]:.0%} both",
             f"Exclusive groups of rows; {money(rev.iloc[1:].sum())} of value sits in the outcome groups. Whiskers: Wilson 95% intervals")
    footnote(fig, "Source: clean fact table. If the parts are independent, fixing one does not touch the other and value at risk adds two separate exposures. TODO: which group a fix can reach.")
    print(save(fig, "ds/rca_decomposition"))
else:
    print("TODO: set config.json -> outcome_parts to two boolean column names (e.g. is_late, low_rating) for the decomposition")
# %% [markdown]
# ## A3. Revenue bridge: volume, mix and price
# **Method.** Revenue = rows x average value, with the average split into category mix and within-category value:
# volume = (N1 - N0) x AOV0, mix = N1 x sum((share1 - share0) x AOV0 by category), price = N1 x sum(share1 x (AOV1 - AOV0) by category).
# The three effects add exactly to the revenue change (asserted). Uncertainty: mix and price by bootstrap (resampling rows within each period), volume by Poisson noise on the counts.
# %%
def effects(a, b):
    N0, N1 = len(a), len(b); aov0 = a.value.mean()
    ca = a.groupby("category").value.agg(["size", "mean"]); cb = b.groupby("category").value.agg(["size", "mean"])
    cats = ca.index.union(cb.index)
    s0 = ca["size"].reindex(cats, fill_value=0) / N0; s1 = cb["size"].reindex(cats, fill_value=0) / N1
    a0 = ca["mean"].reindex(cats).fillna(aov0); a1 = cb["mean"].reindex(cats).fillna(0)
    return np.array([(N1 - N0) * aov0, N1 * ((s1 - s0) * a0).sum(), N1 * (s1 * (a1 - a0)).sum()])
def bridge(a, b, nb=600):
    e = effects(a, b); tot = b.value.sum() - a.value.sum()
    assert abs(e.sum() - tot) < 1e-6 * max(1, abs(tot)), (e.sum(), tot)
    bs = np.array([effects(a.sample(len(a), replace=True, random_state=int(rng.integers(1e9))), b.sample(len(b), replace=True, random_state=int(rng.integers(1e9)))) for _ in range(nb)])
    ci = np.percentile(bs, [2.5, 97.5], axis=0).T
    half = 1.96 * np.sqrt(len(a) + len(b)) * a.value.mean()
    ci[0] = [e[0] - half, e[0] + half]
    return e, ci, tot
mm = d[d.is_full_month]
months = sorted(mm.month_start.unique())
W = 3                                           # window length in months
assert len(months) >= 2 * W, "need at least two windows of full months"
win_b, win_a = months[-W:], months[-2 * W:-W]   # TODO: use the same window a year earlier when 15+ full months exist
A, B = mm[mm.month_start.isin(win_a)], mm[mm.month_start.isin(win_b)]
e, ci, tot = bridge(A, B)
chg = B.value.sum() / A.value.sum() - 1
unit, div = ("M", 1e6) if abs(tot) >= 1e6 else ("K", 1e3) if abs(tot) >= 1e3 else ("", 1)
LB = ["Volume\n(rows)", "Mix\n(category)", "Price\n(basket)"]
fig, ax = new_fig(h=4.6, left=0.06)
waterfall(ax, LB, e / div, end_label="Total\nchange", fmt=lambda v: f"{v:+.2f}", total_fmt=lambda v: f"{v:+.2f}", err=[(x / div, y_ / div) for x, y_ in ci])
ax.axhline(0, color=INK, lw=.8)
excl = [bool(lo > 0 or hi < 0) for lo, hi in ci]
headline(fig, f"Last {W} full months are {chg:+.1%} on the {W} before: volume {e[0] / div:+.2f}{unit}, mix {e[1] / div:+.2f}{unit}, price {e[2] / div:+.2f}{unit}; "
              + ("an interval excludes zero" if any(excl) else "every interval includes zero"),
         f"Revenue change in {unit or 'currency units'} split into volume, mix and price effects with 95% intervals (bootstrap; volume by Poisson noise)")
footnote(fig, "Source: clean fact table, full months only. Bars start at zero change; totals coloured by sign. A move of a few percent is what a few hundred rows produce by chance: track a rolling 3-month total.")
print(save(fig, "ds/rca_revenue_bridge"))
