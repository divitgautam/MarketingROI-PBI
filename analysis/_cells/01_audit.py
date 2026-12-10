# %% [markdown]
# # 01 · Data audit in charts
# One picture per quality problem found in `docs/audit.md`. The standard set: a null / duplicate / orphan matrix, a "does the stored
# number equal the recomputed one" scatter for every stored ratio, date logic (orders before registration, end before start), and a
# comparison of any two files that claim to hold the same facts. Every chart ends with the DECISION it caused (footnote).
# %%
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from IPython.display import display
from _setup import *
from data_io import *
# %% [markdown]
# ## 1. Null / duplicate / orphan matrix
# TODO: set `KEY` (primary key columns per table) and `LINK` (child column -> parent table) for this dataset. Tables not listed use the first column.
# %%
R = all_tables()
KEY = {}                                   # e.g. {"orders": ["order_id"], "order_items": ["order_id", "product_id"]}
LINK = {}                                  # e.g. {"orders": ("customer_id", "customers")}
rows = []
for n, t in R.items():
    key = KEY.get(n, [t.columns[0]])
    orphan = 0
    if n in LINK:
        col, par = LINK[n]
        orphan = int((~t[col].isin(R[par][col])).sum())
    rows.append({"table": n, "rows": len(t), "null cells": int(t.isna().sum().sum()), "duplicate rows": int(t.duplicated().sum()),
                 "duplicate keys": int(t.duplicated(key).sum()), "orphan child keys": orphan})
Q = pd.DataFrame(rows).set_index("table")
display(Q)
# TODO: assert the numbers you rely on, e.g. assert Q.loc["orders", "duplicate keys"] == 0
# %%
fig, ax = new_fig(h=max(3.0, .55 * len(Q) + 1.2), left=0.2)
issue = Q.drop(columns="rows")
flag = (issue > 0).astype(int)
sns.heatmap(flag, ax=ax, cmap=ListedColormap([LTBRAND, ACCENT]), cbar=False, linewidths=2, linecolor="white", vmin=0, vmax=1,
            annot=issue.map(lambda v: "0" if v == 0 else f"{v:,}"), fmt="", annot_kws={"fontsize": 10, "color": INK})
ax.set_xlabel(""); ax.set_ylabel(""); ax.tick_params(length=0, labelsize=9); ax.xaxis.tick_top()
ax.set_yticks(np.arange(len(Q)) + .5, [f"{n}  ({r:,})" for n, r in zip(Q.index, Q.rows)], rotation=0)
bad = [n for n in Q.index if (issue.loc[n] > 0).any()]
headline(fig, f"{len(Q) - len(bad)} of {len(Q)} tables are clean; problems sit in: {', '.join(bad[:4]) or 'none'}",
         "Count of problems per source table (light = none, accent = found). Row count in brackets.")
footnote(fig, "Source: " + str(DATA.name) + ". TODO: one sentence per problem with the decision it caused (e.g. 'duplicates are summed in the clean layer').")
print(save(fig, "eda/01_audit_quality_matrix"))
# %% [markdown]
# ## 2. Stored vs recomputed numbers
# TODO: for every ratio or total stored in a source file (ROAS, margin, order total vs item lines) scatter stored against recomputed.
# Points on the diagonal reconcile; a cloud means the stored field is unusable and the report must recompute it as SUM / SUM.
# The example compares the fact value with a recomputed value if `config.json -> derived` defines `value_check`; otherwise it uses the value against itself.
# %%
d = facts()
chk = d["value_check"] if "value_check" in d else d["value"]
match = int(np.isclose(d["value"], chk, atol=0.01).sum())
fig, ax = new_fig(h=4.6)
ax.scatter(chk, d["value"], s=7, alpha=.35, color=BRAND, linewidths=0)
m = max(chk.max(), d["value"].max())
ax.plot([0, m], [0, m], color=INK, lw=1, ls="--")
ax.set_xlim(0, m * 1.03); ax.set_ylim(0, m * 1.03); ax.set_xlabel("Recomputed value"); ax.set_ylabel("Stored value"); clean_axes(ax, "both")
note(ax, .98, .05, f"equal on {match:,} of {len(d):,} rows", transform=ax.transAxes, ha="right", va="bottom", fontsize=9.5,
     bbox=dict(fc="white", ec=LTGREY, boxstyle="round,pad=.4"))
headline(fig, f"Stored and recomputed value agree on {match / len(d):.0%} of rows", "Each dot is one row; points on the dashed line reconcile")
footnote(fig, "Source: fact table. TODO: state the decision (e.g. 'the report recomputes SUM / SUM; the stored ratio is never averaged').")
print(save(fig, "eda/02_stored_vs_recomputed"))
# %% [markdown]
# ## 3. Date logic and 4. file comparison
# TODO: (3) share of rows whose event date precedes the parent's start date (a histogram of the gap in days, negative in the accent colour);
# decide which date drives cohorts. (4) For two files with the same facts, bars of the same ratio side by side and a count of repeated keys.
# Add each as its own chart (`eda/03_...`, `eda/04_...`) with an action title and a decision footnote.
