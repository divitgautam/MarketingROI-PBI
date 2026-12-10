"""Live R1 check: every KPI in data/clean/reference_kpis.json, plus the Overview comparison and the Budget shift defaults, against DAX
on the open model. Adapted from LookerMigration-PBI/_build/reconcile.py.
Needs Power BI Desktop open on MarketingROI-PBI.pbip after Refresh, and `pbi connect` (pbi-cli).
Run:  python _build/reconcile_dax.py      exit 0 = every check passes; writes docs/review/reconcile_dax.md"""
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = json.loads((ROOT / "data" / "clean" / "reference_kpis.json").read_text(encoding="utf-8"))
f = pd.read_csv(ROOT / "data" / "clean" / "fact_campaign_day.csv", parse_dates=["date"]).merge(pd.read_csv(ROOT / "data" / "clean" / "dim_campaign.csv"), on="campaign_id")
ch = lambda c, m: f"CALCULATE ( {m}, 'Dim Campaign'[Channel] = \"{c}\" )"
half = lambda h, m: f"CALCULATE ( {m}, 'Dim Date'[Half] = \"{h}\" )"
share = lambda c, m: f"MAXX ( FILTER ( SUMMARIZECOLUMNS ( 'Dim Campaign'[Channel], \"s\", {m} ), 'Dim Campaign'[Channel] = \"{c}\" ), [s] ) * 100"
DAX = {"spend": "[Spend]", "revenue": "[Revenue]", "roas": "[ROAS]", "cpa": "[CPA]", "cac": "[CAC]", "conv_rate_pct": "[Conversion Rate] * 100",
       "spend_share_pct": "[Spend Share]", "revenue_share_pct": "[Revenue Share]", "share_gap_pp": "[Share Gap pp]"}

CHECKS = []   # (label, DAX, expected, tolerance: relative for numbers, None for text)
for key, exp in REF.items():
    if key.startswith("paid_roas_"):
        lab = key.split("_")[-1]
        CHECKS.append((key, "[Paid ROAS]" if lab == "FY" else half(lab, "[Paid ROAS]"), exp, 1e-6))
        continue
    c, m = key.split("_", 1)
    if m.endswith(("share_pct", "gap_pp")):
        CHECKS.append((key, share(c, DAX[m]) if m != "share_gap_pp" else f"MAXX ( FILTER ( SUMMARIZECOLUMNS ( 'Dim Campaign'[Channel], \"s\", [Share Gap pp] ), 'Dim Campaign'[Channel] = \"{c}\" ), [s] )", exp, 1e-6))
    else:
        CHECKS.append((key, ch(c, DAX[m]), exp, 1e-6))

# Overview default (Jul-Dec) vs the previous period of equal length (Jan-Jun)
h2 = f[f.is_paid & (f.date.dt.month >= 7)]
sp = h2.spend.sum()
tr = lambda v: f"{v / 1e6:.2f}M TRY" if abs(v) >= 1e6 else f"{v / 1e3:.1f}K TRY" if abs(v) >= 1e3 else f"{v:,.0f} TRY"
chg = REF["paid_roas_H2"] / REF["paid_roas_H1"] - 1
CHECKS += [("H2 change line", half("H2", "[Δ Paid ROAS]"), f"▲ {chg:.1%} vs Jan 1–Jun 30", None),
           ("H2 headline", half("H2", "[Title Overview]"), f"Paid ROAS {REF['paid_roas_H2']:.2f}× on {tr(sp)} spend, up {chg:.1%} on Jan 1–Jun 30", None),
           ("Full year has no prior period", "[Δ Paid ROAS]", "No comparable period", None)]
# Budget shift defaults: TikTok -> Google, 50,000 TRY, sensitivity 0
g, t = REF["Google_roas"], REF["TikTok_roas"]
CHECKS += [("Shift: revenue forgone", "[Revenue Forgone]", 50000 * t, 1e-6), ("Shift: revenue gained", "[Revenue Gained]", 50000 * g, 1e-6),
           ("Shift: net change", "[Net Revenue Change]", 50000 * (g - t), 1e-6), ("Shift: break-even", "[Break-even Sensitivity]", t / g - 1, 1e-6),
           ("Campaigns headline", "[Title Campaigns]", "Meta: cheapest paid orders (142 TRY), dearest new customers (269 TRY)", None),
           ("Shares sentence", "[So What Shares]", f"Google earns {REF['Google_share_gap_pp']:+.1f} pp more revenue share than spend share; "
            f"TikTok {REF['TikTok_share_gap_pp']:+.1f} pp. Next: test the shift before moving budget.", None)]

rows = ",\n  ".join((f'ROW ( "i", {i}, "v", FORMAT ( {e}, "0.000000000" ) & "" )' if tol is not None else f'ROW ( "i", {i}, "v", {e} & "" )')
                    for i, (_, e, _, tol) in enumerate(CHECKS))
q = ROOT / "_build" / "reconcile_dax.dax"
q.write_text(f"EVALUATE UNION (\n  {rows}\n)\n", encoding="utf-8")
p = subprocess.run(["pbi", "--json", "dax", "execute", "--file", str(q)], capture_output=True, text=True, encoding="utf-8", env={**__import__("os").environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"})
try:
    got = {int(float(r["[i]"])): r["[v]"] for r in json.loads(p.stdout)["rows"]}
except (ValueError, KeyError, TypeError):
    print((p.stdout + p.stderr)[:2000]); sys.exit("could not read the query result (is Desktop open, refreshed, and `pbi connect` done?)")

out, bad = ["# Live reconciliation: reference_kpis.json and page defaults vs DAX", "", "| Check | Expected | DAX result | OK |", "|---|---|---|---|"], 0
for i, (label, _, exp, tol) in enumerate(CHECKS):
    v = got.get(i)
    if exp is None:                       # Organic ROAS: blank on both sides
        ok = v in (None, "")
    elif tol is None:
        ok = v == exp
    else:
        try: ok = v not in (None, "") and abs(float(v) - exp) <= tol * max(1, abs(exp))
        except ValueError: ok = False
    bad += not ok
    out.append(f"| {label} | {exp} | {v} | {'yes' if ok else '**NO**'} |")
    if not ok: print(f"FAIL {label}: expected {exp!r}, got {v!r}")
out.append(f"\n{len(CHECKS) - bad} of {len(CHECKS)} checks pass.")
(ROOT / "docs" / "review").mkdir(parents=True, exist_ok=True)
(ROOT / "docs" / "review" / "reconcile_dax.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"{len(CHECKS) - bad}/{len(CHECKS)} checks pass")
sys.exit(1 if bad else 0)
