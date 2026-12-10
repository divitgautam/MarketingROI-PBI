# %% [markdown]
# # 04 · Data science: the five brief questions
# Each question: **Question** → **Method** → **Result** (estimate, 95% interval) → **So what**.
# Intervals come from one bootstrap: the 51 complete ISO weeks are resampled with replacement and all channels move together
# (matched weeks), 5,000 draws, seed 42. Intervals are descriptive: they show how much the numbers move with the weeks that
# happen to be in the sample. The data are simulated, so none of this is causal and none of it is a market response.
# %%
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from IPython.display import display
from _setup import *
from data_io import *
d = facts()
R = reference()
w = complete_weeks(d[d.channel.isin(PAID)])
COLS = ["spend", "revenue", "conversions", "new_customers"]
W = w.groupby(["week_start", "channel"])[COLS].sum().unstack("channel")          # 51 weeks x (metric, channel)
A = complete_weeks(d[d.channel.isin(PAID) & (d.objective == "Acquisition")]).groupby(["week_start", "channel"])[COLS].sum().unstack("channel")
weeks = W.index
first_half = weeks.month <= 6
B, rng = 5000, np.random.default_rng(42)
IDX = rng.integers(0, len(weeks), (B, len(weeks)))                                # one set of draws reused by every question
assert len(weeks) == 51 and W.notna().all().all()


def ci(x):
    return np.percentile(x, [2.5, 97.5])


def draws(T, f):
    """Statistic f(summed table) on the full sample and on every bootstrap draw of weeks."""
    v = T.values
    full = f(pd.Series(v.sum(0), index=T.columns))
    return full, np.array([f(pd.Series(v[i].sum(0), index=T.columns)) for i in IDX])


# full-year paid numbers must match the reconciled reference before anything is estimated
tot = d[d.channel.isin(PAID)].groupby("channel")[COLS].sum()
for c in PAID:
    assert abs(tot.revenue[c] / tot.spend[c] - R[f"{c}_roas"]) < 1e-9, c
print("weeks:", len(weeks), "| H1 weeks:", first_half.sum(), "| H2 weeks:", (~first_half).sum(), "| draws:", B)
# %% [markdown]
# ## Q1. How did blended paid ROAS change between comparable periods?
# **Method.** Paid ROAS in the second half (Jul–Dec) over the first half (Jan–Jun), on complete weeks. Weeks are resampled within each half,
# so each draw keeps 25 + 26 weeks. The calendar-half figure on the report (+29.2%) uses every day; the weekly figure drops Jan 1–5 and Dec 29–31.
# %%
v = W.values
sp, rv = W["spend"].values, W["revenue"].values
h1, h2 = np.where(first_half)[0], np.where(~first_half)[0]
def roas_change(i1, i2):
    return (rv[i2].sum() / sp[i2].sum()) / (rv[i1].sum() / sp[i1].sum()) - 1
q1 = roas_change(h1, h2)
q1_b = np.array([roas_change(rng.choice(h1, len(h1)), rng.choice(h2, len(h2))) for _ in range(B)])
q1_lo, q1_hi = ci(q1_b)
cal = d[d.channel.isin(PAID)].assign(h2=lambda x: x.date.dt.month > 6).groupby("h2")[["spend", "revenue"]].sum()
cal_chg = (cal.revenue[True] / cal.spend[True]) / (cal.revenue[False] / cal.spend[False]) - 1
print(f"Q1 paid ROAS H2 vs H1: {q1:+.1%} (95% CI {q1_lo:+.1%} to {q1_hi:+.1%}); calendar halves {cal_chg:+.1%} (report)")
assert abs(cal_chg - 0.292) < 0.0005
fig, ax = new_fig(h=3.4, left=0.08)
ax.hist(q1_b * 100, bins=60, color=LTBRAND, edgecolor="white")
for x, ls in ((q1, "-"), (q1_lo, "--"), (q1_hi, "--")):
    ax.axvline(x * 100, color=BRAND, ls=ls, lw=1.6)
ax.axvline(0, color=INK, lw=1)
ax.set_xlabel("Change in paid ROAS, second half vs first half, %"); ax.set_yticks([]); clean_axes(ax, grid=None)
headline(fig, f"Q1. Paid ROAS rose {q1:.0%} in the second half (95% CI {q1_lo:.0%} to {q1_hi:.0%}); the interval is far from zero",
         "Bootstrap distribution of the change, complete weeks resampled within each half")
footnote(fig, f"Source: clean fact table, Google + Meta + TikTok, 51 complete ISO weeks. The report's calendar-half figure is {cal_chg:+.1%}. Simulated data: the generator sets the growth.")
print(save(fig, "ds/04_q1_roas_change"))
# %% [markdown]
# ## Q2. Which channels' revenue shares trail their spend shares, and by how many points?
# **Method.** Revenue share minus spend share within the three paid channels, in percentage points, matched-week bootstrap.
# Three gaps are estimated, so the 98.3% Bonferroni interval is shown beside the 95% one.
# %%
def gaps(s):
    return {c: 100 * (s["revenue"][c] / s["revenue"].sum() - s["spend"][c] / s["spend"].sum()) for c in PAID}
full, bs = draws(W, gaps)
q2 = pd.DataFrame({"gap_pp": full, "full_year_pp": {c: R[f"{c}_share_gap_pp"] for c in PAID}})
bdf = pd.DataFrame(list(bs))
q2[["lo95", "hi95"]] = np.array([ci(bdf[c]) for c in PAID])
q2[["lo_bonf", "hi_bonf"]] = np.array([np.percentile(bdf[c], [100 * .05 / 6, 100 * (1 - .05 / 6)]) for c in PAID])
display(q2.round(2))
fig, ax = new_fig(h=3.2, left=0.12)
for k, c in enumerate(PAID):
    r = q2.loc[c]
    ax.plot([r.lo_bonf, r.hi_bonf], [k, k], color=LTGREY, lw=8, solid_capstyle="butt")
    ax.plot([r.lo95, r.hi95], [k, k], color=CH_COL[c], lw=4, solid_capstyle="butt")
    ax.plot(r.gap_pp, k, "o", color=INK, ms=7)
    ax.text(r.hi_bonf + .4, k, f"{r.gap_pp:+.1f} pp ({r.lo95:+.1f} to {r.hi95:+.1f})", va="center", fontsize=9)
ax.axvline(0, color=INK, lw=1); ax.set_yticks(range(3), PAID); ax.invert_yaxis(); ax.set_xlim(-12, 16)
ax.set_xlabel("Revenue share minus spend share, percentage points"); clean_axes(ax, grid="x")
headline(fig, f"Q2. TikTok's revenue share trails its spend share by {-q2.gap_pp['TikTok']:.1f} pp, Meta's by {-q2.gap_pp['Meta']:.1f} pp; Google's leads by {q2.gap_pp['Google']:.1f} pp",
         "Point = matched weeks; coloured bar = 95% interval; grey bar = 98.3% (Bonferroni for three gaps)")
footnote(fig, "Source: clean fact table, paid channels, 51 complete ISO weeks. Shares are within Google + Meta + TikTok. Full-year values on the report: Google +7.9, Meta -1.0, TikTok -6.9 pp.")
print(save(fig, "ds/04_q2_share_gaps"))
# %% [markdown]
# ## Q3. Which channel rankings change between cost per order (CPA) and cost per new customer (CAC)?
# **Method.** CPA = spend ÷ orders, CAC = spend ÷ new customers, per paid channel. Rank stability = share of bootstrap draws in which each
# channel holds its full-sample rank. **Artefact:** the source sets new customers = orders for 6 of the 8 paid campaigns; only MT03 (Meta retargeting)
# and GG01 (Google) get repeat orders, so the CAC ranking is driven by those two campaigns, not by channel behaviour.
# %%
def costs(s):
    return {**{f"CPA {c}": s["spend"][c] / s["conversions"][c] for c in PAID}, **{f"CAC {c}": s["spend"][c] / s["new_customers"][c] for c in PAID}}
full3, bs3 = draws(W, costs)
b3 = pd.DataFrame(list(bs3))
q3 = pd.DataFrame({m: {c: full3[f"{m} {c}"] for c in PAID} for m in ("CPA", "CAC")})
q3["CPA rank"], q3["CAC rank"] = q3.CPA.rank().astype(int), q3.CAC.rank().astype(int)
for m in ("CPA", "CAC"):
    rk = b3[[f"{m} {c}" for c in PAID]].rank(axis=1)
    q3[f"{m} rank held"] = [np.mean(rk[f"{m} {c}"] == q3.loc[c, f"{m} rank"]) for c in PAID]
    q3[[f"{m} lo", f"{m} hi"]] = np.array([ci(b3[f"{m} {c}"]) for c in PAID])
p_flip = np.mean((b3[[f"CPA {c}" for c in PAID]].idxmin(axis=1) == "CPA Meta") & (b3[[f"CAC {c}" for c in PAID]].idxmax(axis=1) == "CAC Meta"))
display(q3.round(3))
print(f"Meta cheapest CPA and dearest CAC in {p_flip:.1%} of draws")
for c in PAID:
    assert abs(q3.CPA[c] - R[f"{c}_cpa"]) / R[f"{c}_cpa"] < 0.02 and abs(q3.CAC[c] - R[f"{c}_cac"]) / R[f"{c}_cac"] < 0.02, c
fig, (a1, a2) = new_fig(h=3.4, ncols=2, left=0.1)
for ax, m in ((a1, "CPA"), (a2, "CAC")):
    o = q3.sort_values(m)
    ax.barh(range(3), o[m], color=[CH_COL[c] for c in o.index], xerr=[o[m] - o[f"{m} lo"], o[f"{m} hi"] - o[m]], ecolor=INK, capsize=3)
    for k, c in enumerate(o.index):
        ax.text(o[f"{m} hi"][c] + 4, k, f"{o[m][c]:.0f} TRY · rank held {o[f'{m} rank held'][c]:.0%}", va="center", fontsize=8.5)
    ax.set_yticks(range(3), o.index); ax.invert_yaxis(); ax.set_xlim(0, 400); clean_axes(ax, grid="x")
    ax.set_title(f"{m}: spend per {'order' if m == 'CPA' else 'new customer'}, TRY (95% interval)")
headline(fig, f"Q3. Meta is cheapest per order in {q3['CPA rank held']['Meta']:.0%} of draws and dearest per new customer in {q3['CAC rank held']['Meta']:.0%}: one campaign flips the rank",
         "Paid channels, cheapest first; 'rank held' = share of draws with the full-sample rank")
footnote(fig, "Source: clean fact table, 51 complete ISO weeks. The source sets new customers = orders for 6 of 8 paid campaigns; Meta's CAC is high because MT03 "
              "(retargeting) is credited 5.2 orders per new customer. The ranking change is an artefact of the generator, not channel behaviour.")
print(save(fig, "ds/04_q3_cpa_vs_cac"))
# %% [markdown]
# ## Q4. Does the leading channel keep its lead across complete weeks and comparable objectives?
# **Method.** (a) Share of complete weeks in which Google's ROAS beats each other paid channel. (b) The same comparison on Acquisition campaigns
# only, which removes Meta's retargeting campaign (MT03) and Google's mix advantage; difference in ROAS with a matched-week 95% interval.
# %%
roas_w = W["revenue"] / W["spend"]
beat = {c: float((roas_w["Google"] > roas_w[c]).mean()) for c in ("Meta", "TikTok")}
def diff(s):
    r = s["revenue"] / s["spend"]
    return {"Google - Meta": r["Google"] - r["Meta"], "Google - TikTok": r["Google"] - r["TikTok"]}
fa, ba = draws(W, diff)
fq, bq = draws(A, diff)
q4 = pd.DataFrame({"all paid": fa, "acquisition only": fq})
for lab, bs_ in (("all paid", ba), ("acquisition only", bq)):
    b_ = pd.DataFrame(list(bs_))
    q4[[f"{lab} lo", f"{lab} hi"]] = np.array([ci(b_[k]) for k in q4.index])
acq_roas = A["revenue"].sum() / A["spend"].sum()
display(q4.round(2)); print("Google beats, share of weeks:", {k: f"{v:.0%}" for k, v in beat.items()}); print("Acquisition-only ROAS:", acq_roas.round(2).to_dict())
fig, (a1, a2) = new_fig(h=3.6, ncols=2, gridspec_kw={"width_ratios": [1.5, 1], "wspace": 0.42}, left=0.08)
for c in PAID:
    a1.plot(roas_w.index, roas_w[c], color=CH_COL[c], lw=1.6, label=c)
a1.set_ylim(0, roas_w.values.max() * 1.1); a1.set_ylabel("ROAS per complete week"); clean_axes(a1); month_axis(a1, 2); a1.legend(loc="upper left", ncol=3, fontsize=8)
a1.set_title(f"Google beats Meta in {beat['Meta']:.0%} of weeks and TikTok in {beat['TikTok']:.0%}")
for k, lab in enumerate(q4.index):
    for j, (col, colr) in enumerate((("all paid", BRAND), ("acquisition only", ACCENT))):
        y = k + (j - .5) * .3
        a2.plot([q4[f"{col} lo"][lab], q4[f"{col} hi"][lab]], [y, y], color=colr, lw=4, solid_capstyle="butt", label=col if k == 0 else None)
        a2.plot(q4[col][lab], y, "o", color=INK, ms=5)
a2.axvline(0, color=INK, lw=1); a2.set_yticks(range(2), q4.index); a2.invert_yaxis(); a2.legend(loc="center left", fontsize=8); clean_axes(a2, grid="x")
a2.set_title("ROAS difference, 95% interval")
headline(fig, f"Q4. Google keeps its lead: ahead of Meta in {beat['Meta']:.0%} of weeks, and still ahead on Acquisition campaigns only (+{q4['acquisition only']['Google - Meta']:.2f} ROAS)",
         "Left: weekly paid ROAS by channel. Right: Google minus each rival, all paid campaigns vs Acquisition campaigns only")
footnote(fig, f"Source: clean fact table, 51 complete ISO weeks. Acquisition only drops MT03 (Meta retargeting); Google and TikTok are all Acquisition. "
              f"Acquisition-only ROAS: Google {acq_roas['Google']:.2f}, TikTok {acq_roas['TikTok']:.2f}, Meta {acq_roas['Meta']:.2f}: without retargeting, Meta ranks last.")
print(save(fig, "ds/04_q4_lead_stability"))
# %% [markdown]
# ## Q5. What return must the recipient earn to offset the revenue forgone at the donor?
# **Method.** For equal spend moved, the shift breaks even when the recipient's return on the extra spend equals the donor's ROAS.
# Break-even change in the recipient's return = donor ROAS ÷ recipient ROAS − 1. This assumes the donor loses revenue at its average ROAS
# (constant returns, which is how the data were simulated). Matched-week 95% interval for each donor → recipient pair.
# %%
pairs = [("TikTok", "Google"), ("TikTok", "Meta"), ("Meta", "Google")]
def be(s):
    r = s["revenue"] / s["spend"]
    return {f"{a} → {b}": r[a] / r[b] - 1 for a, b in pairs}
f5, b5 = draws(W, be)
b5 = pd.DataFrame(list(b5))
q5 = pd.DataFrame({"break_even_change": f5})
q5[["lo", "hi"]] = np.array([ci(b5[k]) for k in q5.index])
q5["full_year"] = [R[f"{a}_roas"] / R[f"{b}_roas"] - 1 for a, b in pairs]
display(q5.round(3))
assert abs(q5.full_year["TikTok → Google"] - (-0.496)) < 0.001
fig, ax = new_fig(h=3.0, left=0.14)
for k, lab in enumerate(q5.index):
    r = q5.loc[lab]
    ax.plot([r.lo * 100, r.hi * 100], [k, k], color=BRAND, lw=5, solid_capstyle="butt")
    ax.plot(r.break_even_change * 100, k, "o", color=INK, ms=7)
    ax.text(r.hi * 100 + 1.5, k, f"{r.break_even_change:+.0%} ({r.lo:+.0%} to {r.hi:+.0%})", va="center", fontsize=9)
ax.axvline(0, color=INK, lw=1); ax.set_yticks(range(len(q5)), q5.index); ax.invert_yaxis(); ax.set_xlim(-70, 20)
ax.set_xlabel("Largest fall in the recipient's return before the shift loses revenue, %"); clean_axes(ax, grid="x")
headline(fig, f"Q5. Moving TikTok budget to Google pays while Google's return on it falls by less than {-q5.break_even_change['TikTok → Google']:.0%}",
         "Break-even change in the recipient's return on the moved spend, by donor → recipient pair, 95% interval")
footnote(fig, "Source: clean fact table, 51 complete ISO weeks. Assumes constant returns at the donor (as simulated). Real diminishing returns would shrink the margin: "
              "this sizes a test, it does not justify a move.")
print(save(fig, "ds/04_q5_break_even"))
# %% [markdown]
# ## Summary and multiple comparisons
# Eleven intervals are reported across Q1–Q5. With that many, one could miss its nominal 95% coverage by chance; the Bonferroni interval
# for Q2 shows the conclusions do not depend on it. The answers are descriptive on simulated data and name a test, not a budget move.
# %%
summary = pd.DataFrame([
    ("Q1", "Paid ROAS change, H2 vs H1", f"{q1:+.1%}", f"{q1_lo:+.1%} to {q1_hi:+.1%}"),
    ("Q2", "TikTok revenue share − spend share", f"{q2.gap_pp['TikTok']:+.1f} pp", f"{q2.lo95['TikTok']:+.1f} to {q2.hi95['TikTok']:+.1f}"),
    ("Q2", "Google revenue share − spend share", f"{q2.gap_pp['Google']:+.1f} pp", f"{q2.lo95['Google']:+.1f} to {q2.hi95['Google']:+.1f}"),
    ("Q3", "Meta cheapest CPA and dearest CAC", f"{p_flip:.0%} of draws", "artefact of MT03 crediting"),
    ("Q4", "Google weeks ahead of Meta", f"{beat['Meta']:.0%} of 51", "descriptive"),
    ("Q4", "Meta − TikTok ROAS, acquisition only", f"{acq_roas['Meta'] - acq_roas['TikTok']:+.2f}", "Meta's lead needs MT03"),
    ("Q4", "Google − Meta ROAS, acquisition only", f"{q4['acquisition only']['Google - Meta']:+.2f}", f"{q4['acquisition only lo']['Google - Meta']:+.2f} to {q4['acquisition only hi']['Google - Meta']:+.2f}"),
    ("Q5", "Break-even, TikTok → Google", f"{q5.break_even_change['TikTok → Google']:+.1%}", f"{q5.lo['TikTok → Google']:+.1%} to {q5.hi['TikTok → Google']:+.1%}"),
], columns=["Q", "Estimate of", "Value", "95% interval"])
display(summary)
summary.to_csv(DOCS / "ds" / "04_summary.csv", index=False)
