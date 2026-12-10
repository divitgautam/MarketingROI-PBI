# %% [markdown]
# ## B. Cohort analysis and time to second order
# **Method.** Customers are grouped by the month of their first row (use the registration date only if it passes the audit). Retention = share of a cohort with a row
# in month k after its first; cells beyond the data end are masked (a partial last month is not "no activity"). Revenue per acquired customer is cumulated by k.
# Time to the second order uses Kaplan-Meier because customers without a second order are censored at the data end, not "never".
# %%
fo_ = d.groupby("customer").date.min().rename("first")
c = d.merge(fo_, on="customer")
c["cohort"] = c["first"].dt.to_period("M"); c["cm"] = c.date.dt.to_period("M")
c["k"] = (c.cm.dt.year - c.cohort.dt.year) * 12 + (c.cm.dt.month - c.cohort.dt.month)
coh = c.groupby(["cohort", "k"]).customer.nunique().unstack(fill_value=0)
size = coh[0]
ret = coh.div(size, axis=0).astype(float)
last_m = c.cm.max()
for ch_ in ret.index:
    for k in ret.columns:
        if (ch_ + int(k)) > last_m:
            ret.loc[ch_, k] = np.nan
KMAX = min(12, int(ret.columns.max()))
mean_k = {k: float(ret[k].mean()) for k in range(1, min(7, KMAX + 1))}
print("mean retention M+1..:", {k: round(v, 3) for k, v in mean_k.items()}, "| cohorts", len(ret), "| sizes", int(size.min()), "to", int(size.max()))
# %%
rp = ret.loc[:, 1:KMAX].copy()
rp.index = [f"{p.strftime('%b-%y')}  (n = {int(size[p])})" for p in rp.index]
allrow = ret.loc[:, 1:KMAX].mean().to_frame().T; allrow.index = ["All cohorts, mean"]
M = pd.concat([rp, allrow]) * 100
fig, ax = new_fig(h=max(4.5, .28 * len(M) + 1.8), left=0.14)
ann = M.map(lambda v: "" if pd.isna(v) else f"{v:.0f}")
sns.heatmap(M, ax=ax, cmap=SEQ_LIGHT, vmin=0, vmax=max(10, np.nanmax(M.values)), annot=ann, fmt="", annot_kws={"fontsize": 7.5}, linewidths=.5, linecolor="white", cbar_kws={"shrink": .7, "label": "% of cohort ordering in month k"})
ax.axhline(len(rp), color=INK, lw=1.2); ax.set_xlabel("Months since first order"); ax.set_ylabel(""); ax.tick_params(length=0); plt.setp(ax.get_yticklabels(), rotation=0, fontsize=8)
ax.set_xticklabels([f"M+{k}" for k in range(1, KMAX + 1)], rotation=0)
flatr = np.nanstd(list(mean_k.values())) < .02
headline(fig, f"Retention is flat at about {np.mean(list(mean_k.values())):.0%} in every month after the first order: no decay" if flatr else "TODO: describe the retention curve (decay, plateau, where it flattens)",
         "Share of each first-month cohort that orders again k months later (blank = month not yet observed). Cohort size in brackets; scale starts at 0")
footnote(fig, "Source: clean fact table; cohort = month of the first row in the data (the first month may hold customers who ordered earlier). Small cohorts are noisy.")
print(save(fig, "ds/cohort_retention"))
# %%
from statsmodels.duration.survfunc import SurvfuncRight
s2 = d.sort_values(["customer", "date", "id"])
g1 = s2.groupby("customer").date.agg(["min", lambda x: x.iloc[1] if len(x) > 1 else pd.NaT]); g1.columns = ["first", "second"]
g1["event"] = g1.second.notna().astype(int)
g1["days"] = np.where(g1.event == 1, (g1.second - g1["first"]).dt.days, (END - g1["first"]).dt.days)
obs = g1[g1.event == 1].days
sf = SurvfuncRight(g1.days.values.astype(float), g1.event.values)
t_, cdf = sf.surv_times, 1 - sf.surv_prob
t_med = float(t_[np.argmax(cdf >= .5)]) if (cdf >= .5).any() else np.nan
share_obs = g1.event.mean()
print(f"observed second orders n = {len(obs):,}, median {obs.median():.0f} days | Kaplan-Meier median {t_med} | {1 - share_obs:.0%} not reordered yet")
fig, (a1, a2) = new_fig(h=4.6, ncols=2)
grid_t = np.linspace(0, float(t_.max()), 200)
a1.step(t_, cdf * 100, where="post", color=BRAND, lw=2)
a1.set_xlabel("Days since first order"); a1.set_ylabel("% of customers who have reordered (Kaplan-Meier)"); a1.set_ylim(0, 100); clean_axes(a1, "both")
if not np.isnan(t_med):
    a1.axvline(t_med, color=INK, ls="--", lw=1); a1.text(t_med + 5, 8, f"median {t_med:.0f} days", fontsize=9)
a1.set_title("Cumulative share reordered (censoring handled)")
a2.hist(obs, bins=20, color=BRAND, alpha=.85); a2.axvline(obs.median(), color=INK, ls="--", lw=1)
a2.set_xlabel(f"Days from first to second order (customers who reordered, n = {len(obs):,})"); a2.set_ylabel("Customers"); clean_axes(a2)
a2.set_title("Observed reorders only (understates the wait)")
headline(fig, f"Half of new customers have reordered after about {t_med / 30.4:.0f} months (Kaplan-Meier); {1 - share_obs:.0%} have not reordered yet" if not np.isnan(t_med)
              else f"Fewer than half of new customers reorder inside the data window; {1 - share_obs:.0%} have not reordered yet",
         "Left: Kaplan-Meier share who have placed a second order. Right: observed gaps for those who did")
footnote(fig, "Source: clean fact table. Customers with no second order are censored at the data end, not counted as never. The histogram covers observed reorders only.")
print(save(fig, "ds/time_to_second_order"))
# %% [markdown]
# **So what.** TODO: a flat retention curve means no cohort effect to manage; a long reorder cycle makes a short-window KPI (60-day reorder) harsh. Name the natural test (win-back nudge at day ~ the median gap).
#
# ## C. RFM segmentation, Pareto and the fair null
# **Method.** Recency (days since last row), frequency (rows) and monetary value (sum) scored in quintiles (5 = best; frequency ties broken by value, recency by rank), then grouped into six
# actionable segments. To judge whether the segments are real, the same procedure is run on **random assignment**: the same rows reassigned to customers at random.
# **The null must keep the data's structure.** If every customer in the data has at least one row, the null must give every customer at least one row too
# (assign one row to each customer first, the rest at random). A plain shuffle can leave customers empty and produces a null that is too concentrated or too flat; a mismatched null
# once gave a Gini of 0.42 where the fair null was 0.347.
# %%
def rfm(df, end=END):
    r = df.groupby("customer").agg(last=("date", "max"), f=("id", "size"), m=("value", "sum"))
    r["r_days"] = (end - r["last"]).dt.days
    r["R"] = pd.qcut(r.r_days.rank(method="first"), 5, labels=[5, 4, 3, 2, 1]).astype(int)
    r["F"] = pd.qcut((r.f * 1e9 + r.m).rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    r["M"] = pd.qcut(r.m.rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    R_, F_ = r.R, r.F
    r["segment"] = np.select([(R_ >= 4) & (F_ >= 4), (R_ >= 3) & (F_ >= 3), (R_ <= 2) & (F_ >= 3), (R_ >= 4) & (F_ <= 2), (R_ == 3) & (F_ <= 2)],
                             ["Champions", "Loyal", "At risk", "New / recent", "Needs attention"], "Hibernating")
    return r
def reassign(df, rng):
    """Fair null: every customer keeps at least one row; the remaining rows go to random customers."""
    cust = df.customer.unique(); nc, n = len(cust), len(df)
    perm = rng.permutation(n); idx = np.empty(n, dtype=int)
    idx[perm[:nc]] = np.arange(nc); idx[perm[nc:]] = rng.integers(0, nc, n - nc)
    return df.assign(customer=cust[idx])
rf = rfm(d)
SEGS = rf.groupby("segment").agg(customers=("m", "size"), revenue=("m", "sum"), orders=("f", "mean"), recency=("r_days", "mean"))
SEGS["cust_share"] = SEGS.customers / SEGS.customers.sum(); SEGS["rev_share"] = SEGS.revenue / SEGS.revenue.sum()
SEGS = SEGS.sort_values("rev_share", ascending=False)
display(SEGS.round(3))
assert SEGS.customers.sum() == d.customer.nunique() and abs(SEGS.revenue.sum() - d.value.sum()) < 1e-6 * d.value.sum()
sim = []
for _ in range(100):
    sg = rfm(reassign(d, rng)).groupby("segment").agg(rev=("m", "sum"))
    sim.append((sg.rev / sg.rev.sum()).reindex(SEGS.index).fillna(0).values)
sim = np.array(sim)
top_seg = SEGS.index[0]
obs_share, sim_share = SEGS.rev_share.iloc[0], sim[:, 0]
print(f"{top_seg} revenue share observed {obs_share:.1%} | random assignment mean {sim_share.mean():.1%} (95% range {np.percentile(sim_share, 2.5):.1%} to {np.percentile(sim_share, 97.5):.1%})")
# %%
fig, (a1, a2) = new_fig(h=4.9, ncols=2, gridspec_kw={"width_ratios": [1.15, 1]}, left=0.13)
y = np.arange(len(SEGS)); h_ = .36
a1.barh(y - h_ / 2, SEGS.cust_share, height=h_, color=GREY, label="share of customers")
a1.barh(y + h_ / 2, SEGS.rev_share, height=h_, color=BRAND, label="share of revenue")
for i, (n, r) in enumerate(SEGS.iterrows()):
    a1.text(r.rev_share + .006, i + h_ / 2, f"{r.rev_share:.1%}", va="center", fontsize=8.5, fontweight="bold")
    a1.text(r.cust_share + .006, i - h_ / 2, f"{r.cust_share:.1%}  ({int(r.customers)})", va="center", fontsize=8, color=MUTED)
    lo, hi = np.percentile(sim[:, i], [2.5, 97.5])
    a1.plot([lo, hi], [i + h_ / 2 + .27] * 2, color=INK, lw=1.2); a1.plot([lo, lo], [i + h_ / 2 + .22, i + h_ / 2 + .32], color=INK, lw=1); a1.plot([hi, hi], [i + h_ / 2 + .22, i + h_ / 2 + .32], color=INK, lw=1)
a1.set_yticks(y, SEGS.index); a1.invert_yaxis(); a1.set_xlim(0, max(.5, SEGS[["cust_share", "rev_share"]].values.max() * 1.3)); a1.xaxis.set_visible(False); a1.spines[["bottom", "left"]].set_visible(False); a1.tick_params(length=0)
a1.legend(loc="lower right"); a1.set_title("Segment size vs revenue (black line = range under random assignment)", fontsize=9.5)
hm = rf.pivot_table(index="R", columns="F", values="m", aggfunc="mean").sort_index(ascending=False)
cn = rf.pivot_table(index="R", columns="F", values="m", aggfunc="size").sort_index(ascending=False)
sns.heatmap(hm, ax=a2, cmap=SEQ_LIGHT, vmin=0, annot=hm.map(lambda v: f"{v:,.0f}") + "\nn=" + cn.astype(str), fmt="", annot_kws={"fontsize": 7.5}, linewidths=.6, linecolor="white", cbar_kws={"shrink": .7, "label": "revenue per customer"})
a2.set_xlabel("Frequency score (5 = most rows)"); a2.set_ylabel("Recency score (5 = most recent)"); a2.tick_params(length=0); a2.set_title("Revenue per customer by R and F score", fontsize=9.5)
real = obs_share > np.percentile(sim_share, 97.5)
headline(fig, f"{top_seg} are {SEGS.cust_share.iloc[0]:.0%} of customers and {obs_share:.0%} of revenue; random assignment gives {sim_share.mean():.0%}, so the segments are "
              + ("more than frequency arithmetic" if real else "partly mechanical"),
         "RFM quintile scores grouped into six segments; the black line is the 95% range when rows are randomly reassigned to customers (every customer keeps one row)")
footnote(fig, "Source: clean fact table. Recency measured to the last date in the data. Frequency drives the segments; treat segment gaps as hypotheses until a targeted test confirms them.")
print(save(fig, "ds/rfm_segments"))
# %%
cr = rf.m.sort_values(ascending=False).values
cumshare = np.cumsum(cr) / cr.sum(); nc = len(cr); xx = np.arange(1, nc + 1) / nc
def gini(v):
    v = np.sort(np.asarray(v, float)); n = len(v)
    return float((2 * np.arange(1, n + 1) - n - 1) @ v / (n * v.sum()))
g_obs = gini(cr); g_ci = boot_ci(cr, gini, n=400)
top10, top20 = cumshare[max(int(nc * .1) - 1, 0)], cumshare[max(int(nc * .2) - 1, 0)]
sims, simg, simo = [], [], []
for _ in range(200):
    r_ = reassign(d, rng).groupby("customer").value.agg(["sum", "size"])
    rv = r_["sum"].values
    simg.append(gini(rv)); sims.append(np.cumsum(np.sort(rv)[::-1]) / rv.sum()); simo.append(np.bincount(r_["size"].values, minlength=14)[:14] / nc)
sims = np.array(sims); simo = np.array(simo)
opc = rf.f.value_counts().sort_index().reindex(range(1, 14), fill_value=0) / nc
print(f"top 10% {top10:.1%}, top 20% {top20:.1%}, Gini {g_obs:.3f} (95% CI {g_ci[0]:.3f} to {g_ci[1]:.3f}) | fair-null Gini {np.mean(simg):.3f} | var/mean of rows per customer {rf.f.var():.2f}/{rf.f.mean():.2f}")
fig, (a1, a2) = new_fig(h=4.8, ncols=2)
a1.fill_between(xx, np.percentile(sims, 2.5, axis=0), np.percentile(sims, 97.5, axis=0), color=LTGREY, alpha=.9, label="random assignment (95% range)", lw=0)
a1.plot(xx, cumshare, color=BRAND, lw=2.5, label="observed"); a1.plot([0, 1], [0, 1], color=GREY, ls=":", lw=1)
a1.scatter([.2], [top20], color=BRAND, zorder=5)
a1.annotate(f"top 20% of customers = {top20:.1%} of revenue\n(top 10% = {top10:.1%})", (.2, top20), xytext=(.33, .30), fontsize=9, arrowprops=dict(arrowstyle="-", color=GREY))
a1.set_xlabel("Share of customers, biggest first"); a1.set_ylabel("Cumulative share of revenue"); a1.set_xlim(0, 1); a1.set_ylim(0, 1.02); clean_axes(a1, "both"); a1.legend(loc="lower right")
a1.set_title(f"Pareto curve: Gini {g_obs:.3f} (95% CI {g_ci[0]:.2f} to {g_ci[1]:.2f}); fair null {np.mean(simg):.3f}")
xs = np.arange(1, 10)
a2.bar(xs - .2, opc.loc[1:9].values * 100, width=.4, color=BRAND, label="observed")
a2.bar(xs + .2, simo[:, 1:10].mean(0) * 100, width=.4, color=LTGREY, label="random assignment")
a2.set_xticks(xs); a2.set_xlabel("Rows per customer"); a2.set_ylabel("% of customers"); clean_axes(a2); a2.legend()
a2.set_title(f"Variance {rf.f.var():.2f} vs mean {rf.f.mean():.2f} of rows per customer")
close = g_obs - np.mean(simg) < .05
headline(fig, f"The top 20% of customers hold {top20:.0%} of revenue (Gini {g_obs:.2f} vs {np.mean(simg):.2f} under a fair random null); "
              + ("concentration is close to random" if close else "concentration is above chance"),
         "Customer revenue concentration (left) and rows per customer (right) against 200 random reassignments of the same rows, every customer keeping at least one")
footnote(fig, "Source: clean fact table. Random band: reassignment in which every customer keeps at least one row, as in the data. A plain shuffle is the wrong null. Real retail is often 60 to 80% in the top 20%.")
print(save(fig, "ds/pareto_customers"))
# %% [markdown]
# **So what.** TODO: say whether RFM groups are usable (compare with the random null) and what replaces a null stored segment in CRM; if the observed curve sits on the null band there is no loyalty signal to exploit.
