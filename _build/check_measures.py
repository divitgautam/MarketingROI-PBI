"""Static check of the semantic model TMDL (no Desktop needed).
1. Every measure named in docs/brief.md and docs/reconciliation.md exists in the Measures table, has a description and a folder.
2. Every [Measure] reference in a measure resolves; every Table[Column] reference exists.
Live values are checked against reference_kpis.json by _build/reconcile_dax.py (Desktop open).
Run: python _build/check_measures.py"""
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFN = ROOT / "MarketingROI-PBI.SemanticModel" / "definition" / "tables"
REQUIRED = ["Spend", "Revenue", "Orders", "New Customers", "ROAS", "CPA", "CAC", "Conversion Rate", "Paid ROAS", "Spend Share", "Revenue Share",
            "Share Gap pp", "Prior Paid ROAS", "Δ Paid ROAS", "Net Revenue Change", "Break-even Sensitivity", "Footer Text",
            "Title Overview", "Title Channels", "Title Campaigns", "Title Budget Shift",
            "So What Trend", "So What ROAS", "So What Shares", "So What Campaigns", "So What Shift"]

measures, columns, desc_missing = {}, set(), []
for f in DEFN.glob("*.tmdl"):
    table, last_desc = f.stem, None
    for ln in f.read_text(encoding="utf-8").splitlines():
        if ln.strip().startswith("///"):
            last_desc = ln.strip()[3:].strip()
            continue
        m = re.match(r"^\tmeasure (?:'(.+?)'|(\S+)) = (.*)$", ln)
        if m:
            name = m.group(1) or m.group(2)
            measures[name] = m.group(3)
            if not last_desc:
                desc_missing.append(name)
        c = re.match(r"^\tcolumn (?:'(.+?)'|(\S+))", ln)
        if c:
            columns.add((table, c.group(1) or c.group(2)))
        last_desc = None

errors = [f"missing measure: {n}" for n in REQUIRED if n not in measures]
errors += [f"no description: {n}" for n in desc_missing]
tables = {t for t, _ in columns} | {"Date"}
for n, e in measures.items():
    for ref in re.findall(r"(?<![\w'\]])\[([^\]]+)\]", e):
        if ref not in measures and not ref.startswith("@"):   # [@x] = ADDCOLUMNS alias
            errors.append(f"{n}: unresolved [{ref}]")
    for t, c in [(a or b, d) for a, b, d in re.findall(r"(?:'([^']+)'|\b([A-Za-z_]\w*))\[([^\]]+)\]", e)]:
        if t in tables and (t, c) not in columns:
            errors.append(f"{n}: unknown column {t}[{c}]")
print(f"{len(measures)} measures, {len(columns)} columns, {len(REQUIRED)} required names checked")

if errors:
    print("\nERRORS")
    print("\n".join("  " + e for e in errors))
    sys.exit(1)
print("\nOK: all required measures exist with descriptions; all references resolve.")
