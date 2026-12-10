# %% [markdown]
# # 00 · Load and clean
# TODO: describe the source, then keep these four jobs: (1) load the clean tables, (2) assert shapes and keys, (3) prove personal
# columns are gone, (4) recompute the headline numbers and assert they equal `docs/reconciliation.md` (R1: reconcile first).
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
# TODO: list every table with its expected row count and key. Replace the loop with explicit asserts (`assert len(t) == 5000`).
# %%
T = all_tables()
shapes = pd.DataFrame({n: {"rows": len(t), "columns": t.shape[1],
                           "first column unique": bool(t.iloc[:, 0].is_unique)} for n, t in T.items()}).T
display(shapes)
d = facts()
assert d["id"].is_unique, "fact table key is not unique"
assert d["date"].notna().all() and d["value"].notna().all()
print("fact rows:", len(d), "| full months:", d.loc[d.is_full_month, "month_start"].nunique(),
      "| partial months:", sorted(d.loc[~d.is_full_month, "month_start"].dt.strftime("%Y-%m").unique()))
# %% [markdown]
# ## Privacy check
# Personal fields are dropped on load (`config.json: pii`). Assert none is left anywhere.
# %%
leak = {n: sorted(PII & set(t.columns)) for n, t in T.items()}
assert not any(leak.values()), leak
print("personal columns in loaded tables: none; the loader drops", sorted(PII))
# %% [markdown]
# ## Headline numbers vs `docs/reconciliation.md`
# TODO: put the reconciled values in `config.json -> "reference"` ({"revenue": 123.45, "orders": 5000, ...}; tolerance 0.5% for amounts).
# %%
H = headline_numbers(d)
rows = []
for k, v in H.items():
    ref = cfg.get("reference", {}).get(k)
    ok = "n/a" if ref is None else ("OK" if abs(v - ref) <= max(abs(ref) * .005, 1e-9) else "MISMATCH")
    rows.append((k, v, ref, ok))
    assert ok != "MISMATCH", (k, v, ref)
display(pd.DataFrame(rows, columns=["measure", "recomputed", "reconciliation.md", "check"]).style.format({"recomputed": "{:,.4f}", "reconciliation.md": "{:,.4f}"}, na_rep="-"))
