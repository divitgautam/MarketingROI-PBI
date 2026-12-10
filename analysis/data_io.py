"""Loading helpers. Personal fields never enter memory: every table is read without the columns listed in config.json "pii".

    d = facts()                  # fact table + joins, canonical column names (id, date, customer, value, category, outcome, hour)
    monthly(d)                   # monthly sum of value over full months
"""
import numpy as np
import pandas as pd

from _setup import cfg, DATA

PII = set(cfg.get("pii", []))
CANON = {k: v for k, v in cfg["columns"].items() if v}


def table(name):
    """Read DATA/<name>.parquet (or .csv) without personal columns."""
    p = DATA / f"{name}.parquet"
    if p.exists():
        df = pd.read_parquet(p)
    else:
        df = pd.read_csv(DATA / f"{name}.csv", usecols=lambda c: c not in PII)
    return df.drop(columns=[c for c in df.columns if c in PII])


def all_tables():
    """Every parquet/csv in the data folder, keyed by name (for the audit)."""
    names = sorted({p.stem for p in DATA.glob("*.parquet")} | {p.stem for p in DATA.glob("*.csv")})
    return {n: table(n) for n in names}


def facts():
    """Fact table joined to the dimensions in config "joins" ([{"table": "dim_x", "key": "x_id", "cols": ["a", "b"]}]),
    renamed to canonical column names, plus month_start, dow, dow_name, is_full_month, outcome as bool."""
    d = table(cfg["fact_table"])
    for j in cfg.get("joins", []):
        d = d.merge(table(j["table"])[[j["key"], *j["cols"]]], on=j["key"], how="left", validate="m:1")
    for new, expr in cfg.get("derived", {}).items():
        d[new] = d.eval(expr)
    d = d.rename(columns={v: k for k, v in CANON.items()})
    d["date"] = pd.to_datetime(d["date"])
    d["month_start"] = d["date"].dt.to_period("M").dt.to_timestamp()
    d["dow"] = d["date"].dt.dayofweek
    d["dow_name"] = d["date"].dt.day_name().str[:3]
    first, last = d["date"].min(), d["date"].max()
    partial = set()
    if first.day > 1:
        partial.add(first.to_period("M").to_timestamp())
    if last < last + pd.offsets.MonthEnd(0):
        partial.add(last.to_period("M").to_timestamp())
    d["is_full_month"] = ~d["month_start"].isin(partial)
    if "outcome" in d:
        d["outcome"] = d["outcome"].astype(bool)
    return d


def monthly(d, col="value", how="sum", full_only=True):
    x = d[d.is_full_month] if full_only else d
    return x.groupby("month_start")[col].agg(how)


CH_COL = cfg["channel_colors"]
CHANNELS, PAID = cfg["channels"], cfg["paid"]
KEY = cfg["key"]


def reference():
    """The R1 KPIs written by _build/reconcile.py (one source of truth; never copied into config)."""
    import json
    return json.loads((DATA / "reference_kpis.json").read_text(encoding="utf-8"))


def complete_weeks(d):
    """Rows inside the complete ISO weeks (Mon 2025-01-06 .. Sun 2025-12-28, 51 weeks), with week_start."""
    a, b = (pd.Timestamp(x) for x in cfg["complete_weeks"])
    x = d[(d.date >= a) & (d.date <= b)].copy()
    x["week_start"] = x.date - pd.to_timedelta(x.date.dt.dayofweek, unit="D")
    return x


def _div(a, b):
    return None if b == 0 else a / b


def headline_numbers(d):
    """The 42 KPIs in reference_kpis.json, recomputed from the clean fact table (same keys, same definitions)."""
    k, paid = {}, d[d.channel.isin(PAID)]
    for lab, months in (("FY", None), ("H1", range(1, 7)), ("H2", range(7, 13))):
        x = paid if months is None else paid[paid.date.dt.month.isin(months)]
        k[f"paid_roas_{lab}"] = _div(x.revenue.sum(), x.spend.sum())
    g = d.groupby("channel")[["spend", "revenue", "conversions", "new_customers", "clicks"]].sum()
    for c in CHANNELS:
        r = g.loc[c]
        sp = round(r.spend, 2)
        k |= {f"{c}_spend": sp, f"{c}_revenue": round(r.revenue, 2), f"{c}_roas": _div(r.revenue, r.spend),
              f"{c}_cpa": _div(r.spend, r.conversions), f"{c}_cac": _div(r.spend, r.new_customers),
              f"{c}_conv_rate_pct": _div(100 * r.conversions, r.clicks)}
    ps, pr = g.loc[PAID, "spend"].sum(), g.loc[PAID, "revenue"].sum()
    for c in PAID:
        k[f"{c}_spend_share_pct"] = 100 * g.loc[c, "spend"] / ps
        k[f"{c}_revenue_share_pct"] = 100 * g.loc[c, "revenue"] / pr
        k[f"{c}_share_gap_pp"] = k[f"{c}_revenue_share_pct"] - k[f"{c}_spend_share_pct"]
    return k
