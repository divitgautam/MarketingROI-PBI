# %% [markdown]
# # 02 · Exploratory data analysis
# What the campaign data look like before any modelling: the weekly trend by channel, spend against revenue by campaign, ROAS by channel and
# objective, the weekday pattern and the funnel ratios. Read with the audit in mind: the generator backs spend out of orders, so ratios are
# simulation settings and their stability across weeks is by construction, not evidence of a market response.
# %%
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from scipy import stats
from IPython.display import display
from _setup import *
from data_io import *
import matplotlib.dates as mdates
d = facts()
H = headline_numbers(d)
SRC = "Source: elfakb campaigns_daily.csv (synthetic, MIT), clean tables. Amounts in TRY."
print(len(d), "rows |", d.date.min().date(), "to", d.date.max().date())
# %% [markdown]
# ## 1. Weekly revenue by channel
# Complete ISO weeks only (Mon 2025-01-06 to Sun 2025-12-28, 51 weeks), so the first and last bars are not partial.
# %%
w = complete_weeks(d)
assert w.week_start.nunique() == 51
wk = w.pivot_table(index="week_start", columns="channel", values="revenue", aggfunc="sum")[CHANNELS] / 1e3
h1 = wk[wk.index < "2025-07-01"].mean(); h2 = wk[wk.index >= "2025-07-01"].mean()
chg = (h2 / h1 - 1)
fig, ax = new_fig(h=4.8, left=0.07)
for c in CHANNELS:
    ax.plot(wk.index, wk[c], color=CH_COL[c], lw=2.2 if c in PAID else 1.6, ls="-" if c in PAID else "--")
    ax.text(wk.index[-1] + pd.Timedelta(days=4), wk[c].iloc[-1], f"{c} {chg[c]:+.0%}", color=CH_COL[c], va="center", fontsize=9, fontweight="bold")
ax.set_ylim(0, wk.max().max() * 1.12); ax.set_xlim(wk.index[0], wk.index[-1] + pd.Timedelta(days=40))
ax.set_ylabel("Revenue per week, thousand TRY"); month_axis(ax, 1, "%b"); clean_axes(ax)
nov = d[d.date.dt.month == 11].revenue.sum() / (d.revenue.sum() / 12)
best = chg[PAID].idxmax()
headline(fig, f"Every channel earns more in H2; {best} grows most among paid channels ({chg[best]:+.0%} a week), and November peaks at {nov:.2f}× an average month",
         "Revenue per complete ISO week by channel (solid = paid, dashed = owned/organic). Labels: mean weekly revenue H2 vs H1")
footnote(fig, SRC + " 51 complete weeks; the 5 days before the first Monday and the 3 after the last Sunday are left out of weekly charts.")
assert (chg > 0).all()
print(save(fig, "eda/03_weekly_revenue_by_channel"))
display(pd.DataFrame({"H1 mean/week": h1, "H2 mean/week": h2, "change": chg}).style.format({"H1 mean/week": "{:,.1f}", "H2 mean/week": "{:,.1f}", "change": "{:+.1%}"}))
# %% [markdown]
# ## 2. Spend against revenue by campaign
# Each campaign's full-year spend and revenue; the dashed lines are constant ROAS. Organic has no spend and is left out (its revenue is in the note).
# %%
c = d.groupby(["campaign_id", "campaign_name", "channel", "objective"], as_index=False)[["spend", "revenue"]].sum()
c["roas"] = c.revenue / c.spend.where(c.spend > 0)
cs = c[c.spend > 0]
fig, ax = new_fig(h=5.0, left=0.08)
m = cs.spend.max() * 1.15
for r_, ls in ((1, ":"), (H["paid_roas_FY"], "--")):
    ax.plot([0, m / 1e3], [0, m * r_ / 1e3], color=GREY, lw=1, ls=ls)
    ax.text(m / 1e3, m * r_ / 1e3, f" ROAS {r_:.2f}" + (" (paid blend)" if r_ != 1 else " (break-even on revenue)"), fontsize=8, color=MUTED, va="center")
for _, r in cs.iterrows():
    ax.scatter(r.spend / 1e3, r.revenue / 1e3, s=70, color=CH_COL[r.channel], edgecolor="white", zorder=3)
    ax.annotate(f"{r.campaign_id} {r.roas:.1f}×", (r.spend / 1e3, r.revenue / 1e3), xytext=(6, -12) if r.campaign_id == "EM01" else (6, 4), textcoords="offset points", fontsize=8, color=INK)
ax.set_xlim(0, m / 1e3 * 1.25); ax.set_ylim(0, cs.revenue.max() / 1e3 * 1.15)
ax.set_xlabel("Spend, thousand TRY"); ax.set_ylabel("Revenue, thousand TRY"); clean_axes(ax, "both")
hi, lo = cs.loc[cs.roas.idxmax()], cs[cs.channel.isin(PAID)].pipe(lambda x: x.loc[x.roas.idxmin()])
headline(fig, f"Campaign ROAS ranges from {lo.roas:.1f}× ({lo.campaign_id}, {lo.channel}) to {hi.roas:.1f}× ({hi.campaign_id}, {hi.channel}); no campaign is below break-even on revenue",
         "Full-year spend and revenue per campaign, coloured by channel. Dotted = ROAS 1, dashed = blended paid ROAS")
footnote(fig, SRC + f" Organic (OR01, OR02) has no spend and {c[c.channel == 'Organic'].revenue.sum() / 1e6:.2f}M TRY revenue, so it has no ROAS. Revenue ROAS, not profit.")
assert (cs.roas > 1).all()
print(save(fig, "eda/04_spend_vs_revenue_campaign"))
# %% [markdown]
# ## 3. ROAS by channel and objective
# Blank cells mean the channel runs no campaign with that objective; Acquisition is the only objective all three paid channels share.
# %%
t = d[d.spend > 0].groupby(["channel", "objective"])[["revenue", "spend"]].sum()
roas = (t.revenue / t.spend).unstack().reindex([x for x in CHANNELS if x != "Organic"])
acq = roas["Acquisition"][PAID]
assert acq.notna().all()
fig, ax = new_fig(h=3.6, left=0.1)
heat(ax, roas, fmt="{:.2f}×", cmap=SEQ_LIGHT, vmin=0, cbar_label="ROAS (revenue ÷ spend)", fs=10)
ax.set_yticklabels(ax.get_yticklabels(), rotation=0)
headline(fig, f"Within Acquisition, the one objective all paid channels run, {acq.idxmax()} returns {acq.max():.2f}× and {acq.idxmin()} {acq.min():.2f}×",
         "ROAS by channel and campaign objective, full year (blank = no campaign of that kind)")
footnote(fig, SRC + " ROAS here is set by the generator's cost per order and order value per campaign, so it compares settings, not markets.")
print(save(fig, "eda/05_roas_channel_objective"))
display(roas.style.format("{:.2f}", na_rep="-"))
# %% [markdown]
# ## 4. Weekday pattern
# Orders per day by weekday as an index of each channel's own daily mean (1.00 = average day). 2025 has 53 Wednesdays, so the test uses
# expected counts in proportion to the number of each weekday.
# %%
dw = d.groupby(["channel", "dow_name", "dow"], as_index=False).agg(conv=("conversions", "sum"), days=("date", "nunique"))
dw["per_day"] = dw.conv / dw.days
dw["index"] = dw.per_day / dw.groupby("channel").per_day.transform("mean")
idx = dw.pivot(index="channel", columns="dow", values="index").reindex(CHANNELS)
idx.columns = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
tot = d.groupby("dow").agg(conv=("conversions", "sum"), days=("date", "nunique"))
exp = tot.conv.sum() * tot.days / tot.days.sum()
p = stats.chisquare(tot.conv, exp).pvalue
fig, ax = new_fig(h=3.6, left=0.08)
heat(ax, idx, fmt="{:.2f}", cmap=DIV, center=1, vmin=0.8, vmax=1.2, cbar_label="Index vs channel's average day", fs=9)
ax.set_yticklabels(ax.get_yticklabels(), rotation=0)
we = idx[["Sat", "Sun"]].mean().mean()          # same definition as docs/audit.md
headline(fig, f"No weekday pattern is detected (chi-square {pfmt(p)}); Saturday and Sunday average {we:.2f}× a channel's typical day",
         "Orders per day by weekday, as an index of each channel's average day (blue above 1, red below)")
footnote(fig, SRC + " Test: all orders by weekday against counts proportional to the number of each weekday in 2025. Single cells are noisy.")
assert p > .05
print(save(fig, "eda/06_weekday_index"))
# %% [markdown]
# ## 5. Funnel ratios with Wilson intervals
# Click-through (clicks ÷ impressions) and conversion rate (orders ÷ clicks) per channel with 95% Wilson intervals. The generator derives clicks
# from orders, so these rates describe its settings; the report shows them as context, not as a funnel to optimise.
# %%
f = d.groupby("channel")[["impressions", "clicks", "conversions"]].sum().reindex(CHANNELS)
ctr, cvr = f.clicks / f.impressions, f.conversions / f.clicks
assert abs(100 * cvr["Google"] - H["Google_conv_rate_pct"]) < 1e-9
fig, (a1, a2) = new_fig(h=3.8, ncols=2, left=0.09)
for ax, (num, den, rate, lab) in zip((a1, a2), ((f.clicks, f.impressions, ctr, "Click-through rate"), (f.conversions, f.clicks, cvr, "Conversion rate (orders ÷ clicks)"))):
    lo, hi = wilson(num.values, den.values)
    y = np.arange(len(CHANNELS))
    ax.barh(y, rate, color=[CH_COL[c] for c in CHANNELS], height=.62)
    ax.errorbar(rate, y, xerr=[rate - lo, hi - rate], fmt="none", ecolor=INK, capsize=3, elinewidth=1)
    for yi, (v, h_) in enumerate(zip(rate, hi)):
        ax.text(h_ + rate.max() * .02, yi, f"{v:.2%}", va="center", fontsize=8.5, color=INK)
    ax.set_yticks(y, CHANNELS); ax.invert_yaxis(); ax.set_xlim(0, rate.max() * 1.25); ax.set_title(lab); clean_axes(ax, "x")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.1%}"))
headline(fig, f"{cvr.idxmax()} converts the most clicks ({cvr.max():.2%}) and {cvr.idxmin()} the fewest ({cvr.min():.2%})",
         "Click-through and conversion rate by channel, full year, with 95% Wilson intervals")
footnote(fig, SRC + " Clicks are generated from orders, so these rates are generator settings; intervals are narrow because counts are large.")
print(save(fig, "eda/07_funnel_ratios"))
display(pd.DataFrame({"CTR": ctr, "CVR": cvr}).style.format("{:.3%}"))
