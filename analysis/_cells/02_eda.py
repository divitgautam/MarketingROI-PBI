# %% [markdown]
# # 02 · Exploratory data analysis
# What the cleaned data look like before any modelling: distributions, the time pattern, mix, correlations and the monthly trend with partial
# months marked. Read honestly: say when distributions are flat or correlations are zero; that is a finding (and often a sign of synthetic data).
# %%
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from scipy import stats
from IPython.display import display
from _setup import *
from data_io import *
d = facts()
H = headline_numbers(d)
NUM = [c for c in cfg.get("numeric", []) if c in d.columns]
print(len(d), "rows | value total", f"{H['revenue']:,.0f}", "| numeric columns", NUM)
# %% [markdown]
# ## 1. Distributions
# One panel per key numeric column: histogram, median line, share of the interesting tail. TODO: name the shape in each panel title
# (right-skewed, uniform, plateaus) and mark thresholds (late, low rating) in the accent colour.
# %%
cols = (["value"] + [c for c in NUM if c != "value"])[:4]
nr, nc = (1, len(cols)) if len(cols) <= 2 else (2, 2)
fig, axs = new_fig(h=4.2 if nr == 1 else 6.2, nrows=nr, ncols=nc)
for ax, c in zip(np.atleast_1d(axs).flat, cols):
    x = d[c].dropna()
    ax.hist(x, bins=min(40, max(8, x.nunique())), color=BRAND, alpha=.9)
    ax.axvline(x.median(), color=INK, lw=1, ls="--")
    ax.set_title(f"{c} (n = {len(x):,}), median {x.median():,.2f}"); ax.set_ylabel("Rows"); clean_axes(ax)
headline(fig, "TODO: name the shape of the key distributions in one sentence", "Distribution of the main numeric measures, full period")
footnote(fig, "Source: clean fact table. TODO: say what the accent colour marks and any caveat.")
print(save(fig, "eda/06_distributions"))
# %% [markdown]
# ## 2. Time pattern heatmap
# Weekday by hour when the data has an hour; otherwise weekday by month. A colour scale that starts at zero means a flat picture is flat demand.
# Test uniformity with chi-square before writing "rush hour" in a title.
# %%
cols_t = "hour" if "hour" in d.columns else "month_start"
hw = d.pivot_table(index="dow_name", columns=cols_t, values="id", aggfunc="count", fill_value=0).reindex(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
if cols_t == "month_start":
    hw.columns = [c.strftime("%b %y") for c in hw.columns]
chi = stats.chi2_contingency(hw.values)
p_dow = stats.chisquare(d.dow.value_counts().sort_index()).pvalue
fig, ax = new_fig(h=4.2, left=0.06)
sns.heatmap(hw, ax=ax, cmap=SEQ_LIGHT, vmin=0, annot=True, fmt="d", annot_kws={"fontsize": 7}, linewidths=.5, linecolor="white", cbar_kws={"shrink": .8, "label": "Rows in the cell"})
ax.set_xlabel("Hour of day" if cols_t == "hour" else "Month"); ax.set_ylabel(""); ax.tick_params(length=0)
flat = chi[1] > .05
headline(fig, "No weekday or time-of-day pattern: counts differ only by sampling noise" if flat else "TODO: describe the peak (day and hour) and its size vs the average",
         f"Rows by weekday and {'hour' if cols_t == 'hour' else 'month'}. Weekday uniform: {pfmt(p_dow)}; independence of the two: {pfmt(chi[1])}")
footnote(fig, "Source: clean fact table. Colour scale starts at zero, so a flat picture means flat demand. Single cells are small counts and noisy.")
print(save(fig, "eda/07_time_heatmap"))
# %% [markdown]
# ## 3. Mix with confidence intervals
# Share by category (bars from zero, sorted, top item in the accent colour) and by a second dimension with Wilson 95% intervals and a chi-square test against equal shares.
# TODO: use value or line value for the first panel, whichever reconciles with the headline revenue.
# %%
cat = d.groupby("category")["value"].sum().sort_values(ascending=False)
cnt = d.category.value_counts()
lo, hi = wilson(cnt.values, len(d))
chi_c = stats.chisquare(cnt.values).pvalue
top = cnt.index[:8]
fig, (a1, a2) = new_fig(h=4.8, ncols=2, gridspec_kw={"width_ratios": [1.5, 1]}, left=0.17)
bar_h(a1, list(cat.index[:10]), (cat / cat.sum()).values[:10], fmt=lambda v: f"{v:.1%}", highlight=[0])
a1.set_title("Share of value by category (top 10)")
x = np.arange(len(top)); sh = (cnt[top] / len(d)).values
a2.bar(x, sh, color=BRAND, width=.55, yerr=[sh - lo[:len(top)], hi[:len(top)] - sh], error_kw=dict(ecolor=INK, capsize=3, elinewidth=1))
a2.set_xticks(x, [str(t)[:10] for t in top], rotation=40, ha="right"); a2.set_ylim(0, max(hi[:len(top)]) * 1.15); a2.yaxis.set_visible(False)
a2.spines["left"].set_visible(False); a2.tick_params(length=0); a2.set_title(f"Share of rows (95% CI), {pfmt(chi_c)} vs equal")
headline(fig, f"{cat.index[0]} leads at {cat.iloc[0] / cat.sum():.1%} of value; TODO: say whether the mix is concentrated or even",
         "Left: category share of value. Right: category share of rows with Wilson intervals")
footnote(fig, "Source: clean fact table. Bars start at zero. Accent = top category. TODO: caveat on which value is used.")
print(save(fig, "eda/08_mix"))
# %% [markdown]
# ## 4. Correlation heatmap (Spearman)
# Lower triangle, diverging scale centred on 0 with fixed limits -1..1. Name the mechanical pairs (price x quantity = line value) and say that everything else is noise
# if it is within about 2 / sqrt(n) of zero.
# %%
if len(NUM) >= 3:
    C = d[NUM].corr(method="spearman")
    mask = np.triu(np.ones_like(C, dtype=bool), k=1)
    off = C.values[np.tril_indices(len(C), -1)]
    fig, ax = new_fig(h=5.0, left=0.12, pad=0.7)
    sns.heatmap(C, mask=mask, ax=ax, cmap=DIV, center=0, vmin=-1, vmax=1, annot=True, fmt=".2f", annot_kws={"fontsize": 8}, linewidths=.6, linecolor="white", cbar_kws={"shrink": .7, "label": "Spearman correlation"})
    ax.tick_params(length=0); plt.setp(ax.get_xticklabels(), rotation=35, ha="right")
    headline(fig, f"Strongest pairwise correlation is {np.abs(off).max():.2f}; noise alone gives about +/-{2 / np.sqrt(len(d)):.2f} at n = {len(d):,}",
             "Spearman correlation between numeric measures, lower triangle")
    footnote(fig, "Source: clean fact table. TODO: name built-in links (formulas) and the pairs that matter for the brief.")
    print(save(fig, "eda/09_correlation_heatmap"))
else:
    print("TODO: add numeric columns to config.json -> numeric (at least 3) for the correlation heatmap")
# %% [markdown]
# ## 5. Monthly trend with the partial months marked
# Full months as a line from a zero baseline, partial months as hollow grey markers, the mean of full months as a dashed reference, row count below.
# Partial months are excluded from trends, year-on-year and the forecast.
# %%
m = d.groupby("month_start").agg(revenue=("value", "sum"), orders=("id", "size"))
m["full"] = m.index.isin(d.loc[d.is_full_month, "month_start"])
full = m[m.full]
mean_full = full.revenue.mean()
unit, div = ("M", 1e6) if mean_full >= 1e6 else ("K", 1e3) if mean_full >= 1e3 else ("", 1)
fig, (a1, a2) = new_fig(h=5.4, nrows=2, sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
a1.plot(full.index, full.revenue / div, color=BRAND, marker="o", ms=4, lw=2, solid_joinstyle="miter")
for i, (dt, r) in enumerate(m[~m.full].revenue.items()):
    a1.plot(dt, r / div, marker="o", mfc="white", mec=GREY, color=GREY, ms=6, ls="none")
    a1.annotate("partial month\n(not comparable)", (dt, r / div), xytext=(0, 14), textcoords="offset points", ha="center", fontsize=8, color=MUTED)
a1.axhline(mean_full / div, color=GREY, ls="--", lw=1)
a1.set_ylim(0, full.revenue.max() / div * 1.25); a1.set_ylabel(f"{cfg['value_label']}, {unit}".strip(", ")); clean_axes(a1)
a1.set_title(f"{cfg['value_label']} by month, zero baseline")
a2.bar(m.index, m.orders, width=20, color=[BRAND if f else LTGREY for f in m.full]); a2.set_ylabel("Rows"); clean_axes(a2); a2.set_title("Rows per month (grey = partial)")
cv = full.revenue.std() / mean_full
headline(fig, f"{cfg['value_label']} averages {mean_full / div:,.2f}{unit} a month (CV {cv:.0%}); TODO: say whether there is a trend or season",
         "Monthly total and row count; partial months shown hollow and excluded from the mean")
footnote(fig, "Source: clean fact table. Partial months are excluded from trends, year-on-year and the forecast.")
print(save(fig, "eda/10_monthly_trend"))
