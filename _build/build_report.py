"""Builds the MarketingROI-PBI report pages (PBIR JSON) in the Campaign Ledger theme (_build/marketing_theme.py) on the shared kit pbir_kit.py.
Run with Power BI Desktop CLOSED:  python _build/build_report.py

Pages: 1 Overview, 2 Channels, 3 Campaigns, 4 Budget shift. Every page headline is a DAX title measure (folder 7 Titles) and every chart
has its P09 sentence (folder 8 So What) on a single line under it; each sentence's character cap comes from the width it gets here."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pbir_kit as k
import marketing_theme as th
th.apply(k)
from pbir_kit import (L, C, col, mea, cat_filter, series_color_by_value, series_color_by_measure, date_start_default, Page, PLAIN_CARD, NO_CHROME,
                      INK, MUTED, WHITE, LINE, W, H, M, G)
import measures_spec as ms

ROOT = Path(__file__).resolve().parents[1]
k.init(ROOT / "MarketingROI-PBI.Report")

# ------------------------------------------------------------------ fields
DC, DD = "Dim Campaign", "Dim Date"
CHAN, CAMP, OBJ = col(DC, "Channel"), col(DC, "Campaign Id"), col(DC, "Objective")
DATE, MS = col(DD, "Date"), col(DD, "Month Start")
FOOTER = mea("Footer Text")
D = lambda m: mea(f"Δ {m}")
DCOL = lambda m: mea(f"Δ {m} Color")
PAID_ONLY = cat_filter("paid_only", DC, "Is Paid", ["true"])
NO_ORGANIC = cat_filter("no_organic", DC, "Channel", ["'Organic'"], exclude=True)

NO_AXIS_TITLES = {"categoryAxis": [{"properties": {"showAxisTitle": L(False), "fontSize": L(10)}}],
                  "valueAxis": [{"properties": {"showAxisTitle": L(False), "gridlineShow": L(True), "fontSize": L(9)}}]}
LABELS = lambda fmt=None: {"labels": [{"properties": {"show": L(True), "fontSize": L(10), **({"labelDisplayUnits": L(fmt)} if fmt else {})}}]}
HIDE_VALUE_AXIS = {"valueAxis": [{"properties": {"show": L(False), "showAxisTitle": L(False)}}]}
LEGEND_TOP = {"legend": [{"properties": {"show": L(True), "position": L("Top"), "fontSize": L(9)}}]}
CHANNEL_COLORS = [series_color_by_value(DC, "Channel", c, h) for c, h in th.CH.items()]
CAT_PAD = {"categoryAxis": [{"properties": {"showAxisTitle": L(False), "fontSize": L(10), "innerPadding": L(30)}}]}

HINTS = {}            # (page/visual) -> category rows the visual must show without scrolling (check_report.py)
WIDTHS = {}           # So What measure -> width it gets (cap check below)
PX_PER_CHAR = 6.3     # 9 pt Segoe UI, average character width incl. digits


def hint(pg, name, rows):
    HINTS[f"{pg.name}/{name}"] = rows


def so_what(pg, name, measure, x, y, w, h=26):
    """P09 sentence on one line under a chart: card with the label hidden, 9 pt ink text."""
    WIDTHS[measure] = w
    pg.add(name, "cardVisual", x, y, w, h, roles={"Data": [(mea(measure), "So what")]}, alt=f"What this chart means ({measure})",
           objects={**PLAIN_CARD, "label": [{"properties": {"show": L(False)}, "selector": {"id": "default"}}],
                    "value": [{"properties": {"fontSize": L(9), "fontColor": C(INK)}, "selector": {"id": "default"}}]},
           container={**NO_CHROME, "padding": [{"properties": {"top": L(0), "bottom": L(0), "left": L(4), "right": L(4)}}]})


def pick(t, c, literal):
    """Default selection for a list slicer: general.filter with t[c] IN (literal), e.g. "'TikTok'" or "50000L"."""
    return {"Version": 2, "From": [{"Name": "s", "Entity": t, "Type": 0}],
            "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": c}}],
                                            "Values": [[{"Literal": {"Value": literal}}]]}}}]}


def ctrl(pg, name, field, label, x, y, w, h=56, mode="Dropdown", single=False, default=None, selected=None):
    """Slicer in the header band (y = 8) or in a controls row; default = date_start_default(...) for a Between date slicer."""
    obj = {"data": [{"properties": {"mode": L(mode), **({"startDate": default[1]} if default else {})}}],
           "header": [{"properties": {"show": L(True), "text": L(label), "fontColor": C(MUTED), "textSize": L(9)}}],
           "items": [{"properties": {"fontColor": C(INK), "textSize": L(10)}}]}
    if default or selected:
        obj["general"] = [{"properties": {"filter": {"filter": default[0] if default else selected}}}]
    if single:
        obj["selection"] = [{"properties": {"singleSelect": L(True)}}]
    pg.add(name, "slicer", x, y, w, h, roles={"Values": [field]}, alt=f"{label} filter", objects=obj,
           container={"background": [{"properties": {"show": L(True), "color": C(WHITE), "transparency": L(0)}}],
                      "border": [{"properties": {"show": L(True), "color": C(LINE), "radius": L(6)}}],
                      "padding": [{"properties": {"top": L(2), "bottom": L(2), "left": L(8), "right": L(8)}}]})


TOP, BOTTOM = 80, H - 38 - 6          # below the header band; above the footer
SW_H = 26
pages = []

# =====================================================================
# PAGE 1 - Overview: paid ROAS, spend and revenue vs the previous period of equal length
# =====================================================================
p = Page("overview", "1 Overview")
dw = 300
x0 = W - M - dw
p.header("Overview", "Paid = Google, Meta, TikTok  ·  change lines: the date range vs the period of equal length before it",
         title_measure=mea("Title Overview"), title_w=x0 - M)
ctrl(p, "slc_date", DATE, "Date range (default Jul–Dec 2025)", x0, 8, dw, mode="Between", default=date_start_default("2025-07-01", DD, "Date"))
p.cards([("card_roas", mea("Card Paid ROAS"), "Paid ROAS (revenue ÷ spend)", D("Paid ROAS"), DCOL("Paid ROAS")),
         ("card_spend", mea("Card Paid Spend"), "Paid spend", D("Paid Spend"), DCOL("Paid Spend")),
         ("card_rev", mea("Card Paid Revenue"), "Paid revenue", D("Paid Revenue"), DCOL("Paid Revenue"))], y=TOP)
ly = TOP + 88 + G
p.add("line_month", "lineChart", M, ly, W - 2 * M, BOTTOM - SW_H - 4 - ly,
      roles={"Category": [MS], "Y": [(mea("Paid Revenue"), "Paid revenue"), (mea("Paid Spend"), "Paid spend")]},
      title="Paid revenue and spend by month, TRY", subtitle="Months in the date range; revenue after returns, not profit",
      alt="Line chart of paid revenue and paid spend by month in Turkish lira for the selected date range",
      objects={**NO_AXIS_TITLES, **LEGEND_TOP, "categoryAxis": [{"properties": {"showAxisTitle": L(False), "fontSize": L(10), "axisType": L("Scalar")}}],
               "dataPoint": [series_color_by_measure(mea("Paid Revenue"), th.BRAND), series_color_by_measure(mea("Paid Spend"), th.ACCENT)],
               "lineStyles": [{"properties": {"strokeWidth": L(3), "showMarker": L(True)}}]},
      sort=[(MS, "Ascending")])
so_what(p, "sw_trend", "So What Trend", M, BOTTOM - SW_H, W - 2 * M)
p.no_filter()
p.footer(FOOTER)
pages.append(p)

# =====================================================================
# PAGE 2 - Channels: ROAS ranking and spend share vs revenue share (paid peers)
# =====================================================================
p = Page("channels", "2 Channels")
x0 = W - M - dw
p.header("Channels", "ROAS = revenue ÷ spend  ·  shares are within the selected paid channels  ·  Email is owned, Organic has no spend",
         title_measure=mea("Title Channels"), title_w=x0 - M)
ctrl(p, "slc_date", DATE, "Date range", x0, 8, dw, mode="Between")
h1 = 236
p.add("bar_roas", "clusteredBarChart", M, TOP, W - 2 * M, h1,
      roles={"Category": [CHAN], "Y": [(mea("ROAS"), "ROAS")], "Tooltips": [(mea("Spend"), "Spend, TRY"), (mea("Revenue"), "Revenue, TRY")]},
      title="ROAS by channel (revenue per TRY spent)", subtitle="Organic has no spend and no ROAS; Email is an owned channel, shown for reference",
      alt="Sorted bar chart of ROAS by channel: Email, Google, Meta, TikTok",
      objects={**NO_AXIS_TITLES, **LABELS(), **CAT_PAD, **HIDE_VALUE_AXIS, "dataPoint": CHANNEL_COLORS},
      sort=[(mea("ROAS"), "Descending")], filters=[NO_ORGANIC])
hint(p, "bar_roas", 4)
so_what(p, "sw_roas", "So What ROAS", M, TOP + h1 + 4, W - 2 * M)
y2 = TOP + h1 + 4 + SW_H + G
p.add("bar_share", "clusteredBarChart", M, y2, W - 2 * M, BOTTOM - SW_H - 4 - y2,
      roles={"Category": [CHAN], "Y": [(mea("Spend Share"), "Spend share"), (mea("Revenue Share"), "Revenue share")],
             "Tooltips": [(mea("Share Gap pp"), "Gap, pp")]},
      title="Share of paid spend vs share of paid revenue", subtitle="Revenue share above spend share = the channel earns more than its share of budget",
      alt="Clustered bar chart of spend share and revenue share for Google, Meta and TikTok",
      objects={**NO_AXIS_TITLES, **LABELS(), **CAT_PAD, **HIDE_VALUE_AXIS, **LEGEND_TOP,
               "dataPoint": [series_color_by_measure(mea("Spend Share"), th.GREY), series_color_by_measure(mea("Revenue Share"), th.BRAND)]},
      sort=[(col(DC, "Channel"), "Ascending")], filters=[PAID_ONLY])
hint(p, "bar_share", 3)
so_what(p, "sw_shares", "So What Shares", M, BOTTOM - SW_H, W - 2 * M)
p.no_filter()
p.footer(FOOTER)
pages.append(p)

# =====================================================================
# PAGE 3 - Campaigns: CPA vs CAC (the hook) and the campaign table
# =====================================================================
p = Page("campaigns", "3 Campaigns")
p.header("Campaigns", "CPA = spend ÷ orders  ·  CAC = spend ÷ new customers  ·  the source sets new customers = orders for 7 of 13 campaigns",
         title_measure=mea("Title Campaigns"), title_w=x0 - M)
ctrl(p, "slc_date", DATE, "Date range", x0, 8, dw, mode="Between")
sw = 600
p.add("scatter_cpa", "scatterChart", M, TOP, sw, BOTTOM - SW_H - 4 - TOP,
      roles={"Category": [CAMP], "Series": [CHAN], "X": [(mea("CPA"), "CPA, TRY")], "Y": [(mea("CAC"), "CAC, TRY")], "Size": [(mea("Spend"), "Spend, TRY")]},
      title="CPA vs CAC by paid campaign, TRY", subtitle="Bubble size = spend; CAC = CPA means no repeat orders credited (6 of 8 campaigns)",
      alt="Scatter chart of cost per order against cost per new customer for the eight paid campaigns, sized by spend and coloured by channel",
      objects={**LEGEND_TOP, "dataPoint": CHANNEL_COLORS,
               "categoryAxis": [{"properties": {"showAxisTitle": L(True), "titleText": L("CPA (TRY per order)"), "fontSize": L(9), "start": L(0)}}],
               "valueAxis": [{"properties": {"showAxisTitle": L(True), "titleText": L("CAC (TRY per new customer)"), "fontSize": L(9), "start": L(0)}}],
               "categoryLabels": [{"properties": {"show": L(True), "fontSize": L(8)}}]},
      filters=[PAID_ONLY])
so_what(p, "sw_campaigns", "So What Campaigns", M, BOTTOM - SW_H, sw)
tx = M + sw + G
p.add("tbl_campaigns", "tableEx", tx, TOP, W - M - tx, BOTTOM - TOP,
      roles={"Values": [(CAMP, "Campaign"), (CHAN, "Channel"), (mea("Spend K"), "Spend, K"), (mea("ROAS"), "ROAS"), (mea("CPA"), "CPA"), (mea("CAC"), "CAC"),
                        (mea("Repeat Credit"), "Orders per new customer")]},
      title="Campaigns with spend (Organic has none)", subtitle="Sorted by spend; spend in thousand TRY, CPA and CAC in TRY per order / new customer",
      alt="Table of the eleven campaigns with spend: channel, spend, ROAS, CPA, CAC and orders per new customer",
      objects={"values": [{"properties": {"fontSize": L(10)}}], "columnHeaders": [{"properties": {"fontSize": L(10), "wordWrap": L(True)}}],
               "grid": [{"properties": {"rowPadding": L(5)}}], "total": [{"properties": {"totals": L(False)}}]},
      sort=[(mea("Spend K"), "Descending")], filters=[NO_ORGANIC])
hint(p, "tbl_campaigns", 11)
p.no_filter()
p.footer(FOOTER)
pages.append(p)

# =====================================================================
# PAGE 4 - Budget shift (illustrative): donor, recipient, amount, sensitivity
# =====================================================================
p = Page("budget_shift", "4 Budget shift")
p.header("Budget shift", "Illustrative: returns are constant in this simulated data, so this sizes a test, not a forecast",
         title_measure=mea("Title Budget Shift"))
cw = (W - 2 * M - 3 * G) // 4
for i, (nm, fld, lab, sel) in enumerate((
        ("slc_donor", col("Donor Channel", "Donor"), "Move budget from (donor)", pick("Donor Channel", "Donor", "'TikTok'")),
        ("slc_recipient", col("Recipient Channel", "Recipient"), "Move budget to (recipient)", pick("Recipient Channel", "Recipient", "'Google'")),
        ("slc_amount", col("Shift Amount", "Shift Amount"), "Amount moved, TRY", pick("Shift Amount", "Shift Amount", "50000L")),
        ("slc_sens", col("Return Sensitivity", "Return Change %"), "Change in recipient return", pick("Return Sensitivity", "Return Change %", "0L")))):
    ctrl(p, nm, fld, lab, M + i * (cw + G), TOP, cw, single=True, selected=sel)
cy = TOP + 56 + G
p.cards([("card_forgone", mea("Card Revenue Forgone"), "Revenue forgone by the donor"),
         ("card_gained", mea("Card Revenue Gained"), "Revenue gained by the recipient"),
         ("card_net", mea("Card Net Revenue Change"), "Net revenue change"),
         ("card_break", mea("Card Break-even"), "Break-even change in recipient return")], y=cy)
ly = cy + 88 + G
p.add("line_sens", "lineChart", M, ly, W - 2 * M, BOTTOM - SW_H - 4 - ly,
      roles={"Category": [col("Return Sensitivity", "Return Change %")], "Y": [(mea("Net Revenue Change"), "Net revenue change"), (mea("Zero Line"), "Break-even")]},
      title="Net revenue change if the recipient's return on the extra spend changes, TRY",
      subtitle="0% = constant returns (the data's own behaviour); net revenue stays above the dashed 0 line until the break-even change on the card",
      alt="Line chart of net revenue change of the shift against a change of -30% to +30% in the recipient's return, with a zero line",
      objects={**NO_AXIS_TITLES, **LEGEND_TOP,
               "categoryAxis": [{"properties": {"showAxisTitle": L(False), "fontSize": L(10), "axisType": L("Scalar")}}],
               "dataPoint": [series_color_by_measure(mea("Net Revenue Change"), th.BRAND), series_color_by_measure(mea("Zero Line"), th.GREY)],
               "lineStyles": [{"properties": {"strokeWidth": L(3), "showMarker": L(True)}, "selector": {"metadata": "_Measures.Net Revenue Change"}},
                              {"properties": {"strokeWidth": L(1), "showMarker": L(False), "lineStyle": L("dashed")}, "selector": {"metadata": "_Measures.Zero Line"}}]},
      sort=[(col("Return Sensitivity", "Return Change %"), "Ascending")])
so_what(p, "sw_shift", "So What Shift", M, BOTTOM - SW_H, W - 2 * M)
p.no_filter(slicer_off={"slc_sens": ["line_sens"]})     # the chart shows the whole sensitivity band; the slicer drives the cards
p.footer(FOOTER)
pages.append(p)

# ------------------------------------------------------------------ guards
missing = [(pg.name, v["name"]) for pg in pages for v in pg.visuals
           if not any("altText" in x.get("properties", {}) for x in v.get("visual", {}).get("visualContainerObjects", {}).get("general", []))]
assert not missing, f"visuals without alt text: {missing}"
for m_, w_ in WIDTHS.items():   # every P09 sentence must fit its line: cap x 6.3 px <= width - padding
    assert ms.CAPS[m_] * PX_PER_CHAR <= w_ - 8, f"{m_}: cap {ms.CAPS[m_]} needs {ms.CAPS[m_] * PX_PER_CHAR:.0f}px, has {w_ - 8}"
HERE = Path(__file__).parent
(HERE / "row_hints.json").write_text(json.dumps(HINTS, indent=1), encoding="utf-8")
cfg_p = HERE / "check_config.json"
cfg = json.loads(cfg_p.read_text(encoding="utf-8")) if cfg_p.exists() else {}
cfg["title_chars"] = dict(ms.CAPS)
cfg["delta_chars"] = {f"Δ {m}": 30 for m in ("Paid ROAS", "Paid Spend", "Paid Revenue")}
cfg_p.write_text(json.dumps(cfg, indent=1, ensure_ascii=False), encoding="utf-8")
k.finish(pages)
