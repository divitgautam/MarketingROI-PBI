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


def headline_numbers(d):
    """The numbers every later notebook and the report must agree with."""
    cust = d.groupby("customer").size()
    h = {"revenue": d.value.sum(), "orders": len(d), "aov": d.value.mean(), "customers": d.customer.nunique(),
         "repeat_rate": (cust >= 2).mean()}
    if "outcome" in d:
        h["outcome_rate"] = d.outcome.mean()
        h["outcome_value"] = d.loc[d.outcome, "value"].sum()
    return h
