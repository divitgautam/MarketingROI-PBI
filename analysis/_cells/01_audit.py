# %% [markdown]
# # 01 · Data audit in charts
# The audit itself is `_build/audit.py` → `docs/audit.md` (raw file, SHA-256 checked). This notebook draws the two audit findings that change
# how the report may be read, from the clean tables: (1) every must-hold rule and every flag with its count, (2) the generator artefact
# new_customers = conversions, which makes CPA equal CAC for 7 of 13 campaigns. Each chart ends with the decision it caused.
# %%
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from IPython.display import display
from _setup import *
from data_io import *
d = facts()
# %% [markdown]
# ## 1. Rules and flags
# Must-hold rules stop the build when broken (all 0 here). Flags are true facts about the data that the report has to explain.
# %%
must = {
    "duplicate (date, campaign)": int(d.duplicated(KEY).sum()),
    "null cells": int(d[cfg["numeric"] + ["cogs"]].isna().sum().sum()),
    "negative values": int((d[cfg["numeric"] + ["cogs"]] < 0).sum().sum()),
    "clicks > impressions": int((d.clicks > d.impressions).sum()),
    "conversions > clicks": int((d.conversions > d.clicks).sum()),
    "new customers > conversions": int((d.new_customers > d.conversions).sum()),
    "cogs > revenue": int((d.cogs > d.revenue).sum()),
    "Organic spend > 0": int(((d.channel == "Organic") & (d.spend > 0)).sum()),
}
eq = d.groupby("campaign_id").apply(lambda g: (g.new_customers == g.conversions).all())
flags = {
    "orders but zero revenue (all returned)": int(((d.conversions > 0) & (d.revenue == 0)).sum()),
    "revenue but zero orders": int(((d.conversions == 0) & (d.revenue > 0)).sum()),
    "Email rows with spend (owned channel)": int(((d.channel == "Email") & (d.spend > 0)).sum()),
    "Organic rows (channel = objective)": int((d.channel == "Organic").sum()),
    "rows where new customers = orders": int(d.campaign_id.isin(eq[eq].index).sum()),
}
assert not any(must.values()), must
assert flags["orders but zero revenue (all returned)"] == 81 and eq.sum() == 7 and {"TT01", "TT02"} <= set(eq[eq].index)
display(pd.Series(must, name="violations").to_frame(), pd.Series(flags, name="rows").to_frame())
# %%
fig, ax = new_fig(h=3.4, left=0.3)
lab, val = list(flags), list(flags.values())
bar_h(ax, lab, val, color=LTBRAND, highlight=[lab.index("rows where new customers = orders")], fmt=lambda v: f"{v:,} rows")
headline(fig, f"All {len(must)} must-hold rules pass; the flag that matters is new customers = orders on {eq.sum()} of 13 campaigns",
         f"Rows per data flag, out of {len(d):,} campaign-days. Each must-hold rule (key, nulls, negatives, funnel order, cogs, Organic spend) has 0 violations")
footnote(fig, "Source: data/clean/fact_campaign_day.csv. Decisions: zero-revenue order days stay in (real returns, they lower ROAS); Email is shown "
              "beside the paid channels, never in paid shares; Organic has no spend, so its ROAS is blank and its CPA/CAC are not shown.")
print(save(fig, "eda/01_audit_rules_flags"))
# %% [markdown]
# ## 2. The CPA = CAC artefact
# CAC / CPA = orders / new customers. It is exactly 1.0 wherever the generator set new customers equal to orders (both TikTok campaigns among them),
# so cost per order and cost per signup can only differ through the six campaigns credited with repeat orders.
# %%
c = d.groupby(["campaign_id", "channel"], as_index=False)[["conversions", "new_customers", "spend"]].sum()
c["ratio"] = (c.conversions / c.new_customers.where(c.new_customers > 0)).fillna(0)   # EM03: orders, no new customers
c = c.sort_values(["ratio", "campaign_id"], ascending=[False, True]).reset_index(drop=True)
fig, ax = new_fig(h=4.6, left=0.12)
ax.barh(np.arange(len(c)), c.ratio, color=[CH_COL[ch] if r > 1.0001 else LTGREY for ch, r in zip(c.channel, c.ratio)], height=.68)
none = c.new_customers == 0
ax.set_yticks(np.arange(len(c)), [f"{i} · {ch}" for i, ch in zip(c.campaign_id, c.channel)]); ax.invert_yaxis()
for y, (r, z) in enumerate(zip(c.ratio, none)):
    ax.text(r + .02, y, "no new customers: retention email, all orders are repeats" if z else f"{r:.2f}×" + ("" if r > 1.0001 else "  (= by construction)"), va="center", fontsize=8.5, color=INK)
ax.axvline(1, color=INK, lw=1, ls="--"); ax.set_xlim(0, c.ratio.max() * 1.3); ax.set_xlabel("Orders per new customer (= CAC / CPA)"); clean_axes(ax, "x")
pc = c[c.channel.isin(PAID) & (c.ratio > 1.0001)].set_index("campaign_id").ratio
assert (c.conversions > c.new_customers).sum() == 6 and none.sum() == 1
assert list(pc.index) == ["MT03", "GG01"]
headline(fig, f"Only 6 of 13 campaigns get repeat orders, and only two are paid: MT03 (Meta, {pc.MT03:.2f}×) and GG01 (Google, {pc.GG01:.2f}×)",
         "Orders ÷ new customers by campaign, full year. Grey = exactly 1.0 on every day (generator sets new customers = orders); EM03 has orders but no new customers")
footnote(fig, "Source: clean fact table. Decision: CPA vs CAC differences are reported as a property of the generator's repeat crediting (MT03 drives Meta's high CAC), "
              "not as customer behaviour; the 7 grey campaigns are labelled on the Campaigns page and in Q3.")
print(save(fig, "eda/02_cpa_cac_artefact"))
