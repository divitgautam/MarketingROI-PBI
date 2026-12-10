# %% [markdown]
# # 00 · Load and clean
# Source: elfakb `campaigns_daily.csv` (synthetic, MIT, pinned commit ad40547; see `data/SOURCE.md`), 13 campaigns × 365 days of 2025,
# amounts in TRY. `_build/prepare.py` is the only writer of `data/clean/`; this notebook (1) loads the two clean tables,
# (2) asserts shapes and the composite key, (3) recomputes the 42 KPIs and asserts they equal `reference_kpis.json` (R1).
# Every later notebook starts from the same loader (`data_io.facts()`), so a number can only differ if the data differ.
# %%
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from IPython.display import display
from _setup import *
from data_io import *
pd.set_option("display.width", 160); pd.set_option("display.max_columns", 40)
# %% [markdown]
# ## Table shapes and keys
# Fact grain = one row per (date, campaign_id). The dimension has one row per campaign; channel, objective and the paid flag live there.
# %%
T = all_tables()
F, D = T["fact_campaign_day"], T["dim_campaign"]
assert len(F) == 4745 and not F.duplicated(KEY).any(), "fact grain is not (date, campaign_id)"
assert len(D) == 13 and D.campaign_id.is_unique
assert set(F.campaign_id) == set(D.campaign_id), "orphan or unused campaign"
assert F.date.nunique() == 365
d = facts()
assert len(d) == len(F) and d.channel.notna().all()
display(pd.DataFrame({n: {"rows": len(t), "columns": t.shape[1]} for n, t in T.items() if n != "reference_kpis"}).T)
display(D.sort_values(["channel_sort", "campaign_id"]).set_index("campaign_id"))
# %% [markdown]
# ## Privacy check
# The source has no personal fields (campaign-day aggregates only); the loader would drop any listed in `config.json: pii`.
# %%
assert not cfg["pii"] and not any(c in t.columns for t in T.values() for c in ("email", "customer_id", "name", "phone"))
print("personal columns: none in the source")
# %% [markdown]
# ## Headline KPIs vs `reference_kpis.json` (R1)
# Same keys and definitions as `_build/reconcile.py`; tolerance 1e-6 relative. Organic ROAS is blank (zero spend) on both sides.
# %%
H, R = headline_numbers(d), reference()
assert set(H) == set(R)
rows = []
for k, ref in R.items():
    v = H[k]
    ok = (v is None and ref is None) or (v is not None and ref is not None and abs(v - ref) <= 1e-6 * max(1, abs(ref)))
    rows.append((k, v, ref, "OK" if ok else "MISMATCH"))
    assert ok, (k, v, ref)
display(pd.DataFrame(rows, columns=["kpi", "recomputed", "reference", "check"]).style.format({"recomputed": "{:,.4f}", "reference": "{:,.4f}"}, na_rep="-"))
print(f"{len(rows)} of {len(R)} KPIs equal the reconciled values")
