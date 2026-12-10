# %% [markdown]
# # 05 · Deep dives
# A. Revenue bridge, first half to second half: how much of the paid revenue change came from more spend and how much from a higher return, by channel.
# B. What moved inside ROAS: clicks per TRY, orders per click, revenue per order.
# C. Pilot sizing (illustrative). D. Analyses considered and rejected.
# Simulated data: these decompositions describe the generator's settings. Clicks were generated from orders, so the funnel ratios are outputs, not behaviour.
# %%
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from IPython.display import display
from _setup import *
from data_io import *
d = facts()
R = reference()
p = d[d.channel.isin(PAID)].assign(half=lambda x: np.where(x.date.dt.month <= 6, "H1", "H2"))
g = p.groupby(["half", "channel"])[["spend", "revenue", "clicks", "conversions"]].sum()
H1, H2 = g.loc["H1"], g.loc["H2"]
assert abs(g.revenue.sum() - sum(R[f"{c}_revenue"] for c in PAID)) < 0.01
# %% [markdown]
# ## A. Revenue bridge: spend effect vs return effect
# For each channel, ΔRevenue = ΔSpend × ROAS(H1) + Spend(H2) × ΔROAS. The two parts add up exactly to the change; the order (spend first)
# is a convention, so the split is shown alongside the alternative order to show how much it matters.
# %%
roas1, roas2 = H1.revenue / H1.spend, H2.revenue / H2.spend
br = pd.DataFrame({"spend effect": (H2.spend - H1.spend) * roas1, "return effect": H2.spend * (roas2 - roas1)})
br["alt spend effect"] = (H2.spend - H1.spend) * roas2
br["alt return effect"] = H1.spend * (roas2 - roas1)
br["total"] = H2.revenue - H1.revenue
assert np.allclose(br["spend effect"] + br["return effect"], br.total) and np.allclose(br["alt spend effect"] + br["alt return effect"], br.total)
display((br / 1e3).round(1))
steps = [(f"{c} spend", br["spend effect"][c]) for c in PAID] + [(f"{c} return", br["return effect"][c]) for c in PAID]
fig, ax = new_fig(h=4.2, left=0.06)
waterfall(ax, [s[0].replace(" ", "\n") for s in steps], [s[1] / 1e3 for s in steps], start_label="H1 paid\nrevenue", start=H1.revenue.sum() / 1e3,
          end_label="H2 paid\nrevenue", fmt=lambda v: f"{v:+,.0f}K", total_fmt=lambda v: f"{v:,.0f}K")
spend_part, ret_part = br["spend effect"].sum(), br["return effect"].sum()
alt_ret = br["alt return effect"].sum() / br.total.sum()
headline(fig, f"Second-half paid revenue rose {br.total.sum() / 1e3:,.0f}K TRY, about half from more spend and half from a higher return ({alt_ret:.0%}–{ret_part / br.total.sum():.0%} from return)",
         "Paid revenue bridge, Jan–Jun to Jul–Dec, thousand TRY: spend effect at first-half ROAS, then the return effect at second-half spend")
footnote(fig, f"Source: clean fact table, paid channels, calendar halves. Reverse order (return first): {br['alt return effect'].sum() / br.total.sum():.0%} from return. "
              "Simulated data: the generator raises both spend and conversion over the year.")
print(save(fig, "ds/05_revenue_bridge"))
# %% [markdown]
# ## B. What moved inside ROAS
# ROAS = clicks per TRY × orders per click × revenue per order. Percent change H1 → H2 of each factor; the log changes add up to the ROAS change.
# %%
f = pd.DataFrame({h: pd.DataFrame({"clicks per TRY": G.clicks / G.spend, "orders per click": G.conversions / G.clicks,
                                   "revenue per order": G.revenue / G.conversions}).stack() for h, G in (("H1", H1), ("H2", H2))})
chg = (f.H2 / f.H1 - 1).unstack()
lg = (f.H2 / f.H1).apply(np.log).unstack()
assert np.allclose(lg.sum(axis=1).to_numpy(), np.log((roas2 / roas1).reindex(lg.index).to_numpy()))
chg["ROAS"] = roas2 / roas1 - 1
display((chg * 100).round(1))
fig, ax = new_fig(h=3.4, left=0.1)
cols = ["clicks per TRY", "orders per click", "revenue per order"]
heat(ax, chg[cols] * 100, fmt="{:+.1f}%", cmap=DIV, center=0, xlabels=cols, ylabels=list(chg.index), cbar_label="% change, H2 vs H1")
top = chg[cols].stack().abs().idxmax()
headline(fig, f"The return rose mostly through {top[1]} ({chg.loc[top[0], top[1]]:+.0%} for {top[0]}); revenue per order barely moved",
         "Percent change of each ROAS factor, second half vs first half, paid channels")
footnote(fig, "Source: clean fact table. Clicks were generated from orders in the source, so these ratios are simulation settings, not customer behaviour.")
print(save(fig, "ds/05_roas_factors"))
