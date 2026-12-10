"""Measures for MarketingROI-PBI. Definitions mirror _build/reconcile.py (docs/reconciliation.md, data/clean/reference_kpis.json).
MEASURES = [(name, DAX, formatString, displayFolder, description)]

Naming: `Title <Page>` = slicer-aware page headline; `So What <Visual>` = the P09 sentence under a chart (comparison, size,
next action), each with a character cap and a shorter fallback; `Δ <KPI>` = card change line vs the previous period of equal length."""
F, DC, DD = "'Fact Campaign Day'", "'Dim Campaign'", "'Dim Date'"
TRY, X2, PCT, PP, INT = "#,##0", "0.00", "0.0%", "+0.0;-0.0;0.0", "#,##0"
KTRY = '#,##0.0,"K"'      # thousands: Desktop shows #,##0 with the Windows locale's grouping (4,37,804 on en-IN)
UP, DOWN, FLAT = "▲ ", "▼ ", "● "
GOOD, BAD, NEUTRAL = "#2166AC", "#B2182B", "#5B6C86"   # RdBu ends (colourblind-safe) and the muted text grey
CAPS = {}                                              # measure -> declared max characters (written to check_config.json)
MEASURES = []


def add(name, expr, fmt, folder, desc):
    MEASURES.append((name, expr, fmt, folder, desc))


def fm(x, p):
    return f'FORMAT ( {x}, "{p}", "en-US" )'


def tr(v):
    """DAX text for an amount in VAR/expression v: 1.82M TRY, 748.4K TRY or 950 TRY."""
    return (f'IF ( ABS ( {v} ) >= 1000000, {fm(f"DIVIDE ( {v}, 1000000 )", "0.00")} & "M TRY", '
            f'IF ( ABS ( {v} ) >= 1000, {fm(f"DIVIDE ( {v}, 1000 )", "0.0")} & "K TRY", {fm(v, "#,##0")} & " TRY" ) )')


def capped(name, long, short, cap, folder, desc):
    """Text measure that returns `long` when it fits in `cap` characters, else `short` (both are DAX text expressions)."""
    CAPS[name] = cap
    add(name, f"VAR l = {long} RETURN IF ( LEN ( l ) <= {cap}, l, {short} )", None, folder, desc + f" At most {cap} characters.")


# ---- 1 Base
B = "1 Base"
for n, c, d in (("Spend", "Spend", "Media spend in TRY."), ("Revenue", "Revenue", "Revenue in TRY after returns."),
                ("Orders", "Orders", "Orders (the source's conversions)."), ("New Customers", "New Customers", "First-time customers."),
                ("Clicks", "Clicks", "Clicks."), ("Impressions", "Impressions", "Impressions."), ("Leads", "Leads", "Leads.")):
    add(n, f"SUM ( {F}[{c}] )", KTRY if n in ("Spend", "Revenue") else INT, B, d + (" Shown in thousands (K)." if n in ("Spend", "Revenue") else ""))

# ---- 2 KPIs (ratios of sums, never averages of daily ratios)
K = "2 KPIs"
add("ROAS", "DIVIDE ( [Revenue], [Spend] )", X2, K, "Return on ad spend = Revenue / Spend. Blank for Organic (no spend). Revenue, not profit.")
add("CPA", "DIVIDE ( [Spend], [Orders] )", TRY + ".00", K, "Cost per order = Spend / Orders, TRY.")
add("CAC", "DIVIDE ( [Spend], [New Customers] )", TRY + ".00", K, "Cost per new customer = Spend / New Customers, TRY. Equals CPA where the source sets new customers = orders.")
add("Conversion Rate", "DIVIDE ( [Orders], [Clicks] )", "0.00%", K, "Orders / Clicks. Clicks are generated from orders, so this is a generator setting.")
add("CTR", "DIVIDE ( [Clicks], [Impressions] )", "0.00%", K, "Click-through rate = Clicks / Impressions.")
add("Orders per New Customer", "DIVIDE ( [Orders], [New Customers] )", X2, K, "Orders / New Customers = CAC / CPA; exactly 1 for 7 of 13 campaigns by construction.")
add("Repeat Credit", 'IF ( [New Customers] = 0, "no new customers", IF ( [Orders] = [New Customers], "none (CPA = CAC)", ' + fm("[Orders per New Customer]", "0.00") + ' & "×" ) )',
    None, K, "Table text: whether the campaign is credited with repeat orders.")

# ---- 3 Paid (Google, Meta, TikTok) and shares within the selected paid channels
P = "3 Paid"
PAID = f"{DC}[Is Paid] = TRUE ()"
add("Paid Spend", f"CALCULATE ( [Spend], {PAID} )", TRY, P, "Spend of the paid channels (Google, Meta, TikTok) in the selection.")
add("Paid Revenue", f"CALCULATE ( [Revenue], {PAID} )", TRY, P, "Revenue of the paid channels in the selection.")
add("Paid ROAS", "DIVIDE ( [Paid Revenue], [Paid Spend] )", X2, P, "Blended paid ROAS = paid revenue / paid spend (Email and Organic excluded).")
for m in ("Spend", "Revenue"):
    add(f"{m} Share", f"DIVIDE ( CALCULATE ( [{m}], KEEPFILTERS ( {PAID} ) ), CALCULATE ( [{m}], ALLSELECTED ( {DC} ), {PAID} ) )", PCT, P,
        f"Share of paid {m.lower()} within the selected paid channels; blank for Email and Organic.")
add("Share Gap pp", "IF ( ISBLANK ( [Spend Share] ), BLANK (), ( [Revenue Share] - [Spend Share] ) * 100 )", PP, P,
    "Revenue share minus spend share, percentage points: positive = earns more than its share of budget.")

# ---- 4 Comparison: the previous period of equal length (Overview slicer defaults to Jul-Dec 2025, so the prior period is Jan-Jun)
C = "4 Comparison"
# whole months in the range (Jul 1-Dec 31) step back the same number of months (Jan 1-Jun 30); any other range steps back the same number of days
HEAD = (f"VAR mn = MIN ( {DD}[Date] ) VAR mx = MAX ( {DD}[Date] ) "
        f"VAR whole = DAY ( mn ) = 1 && mx = EOMONTH ( mx, 0 ) "
        f"VAR ps = IF ( whole, EDATE ( mn, - ( DATEDIFF ( mn, mx, MONTH ) + 1 ) ), mn - ( INT ( mx - mn ) + 1 ) ) "
        f"VAR ok = ps >= CALCULATE ( MIN ( {DD}[Date] ), ALL ( {DD} ) ) ")
prior = lambda x: f"CALCULATE ( {x}, DATESBETWEEN ( {DD}[Date], ps, mn - 1 ) )"
add("Prior Period Label", HEAD + f'RETURN IF ( ok, {fm("ps", "mmm d")} & "–" & {fm("mn - 1", "mmm d")}, BLANK () )', None, C,
    "Dates of the comparison period, e.g. Jan 1–Jun 30.")
for m in ("Paid Spend", "Paid Revenue", "Paid ROAS"):
    add(f"Prior {m}", HEAD + f"RETURN IF ( ok, {prior(f'[{m}]')} )", TRY if m != "Paid ROAS" else X2, C, f"{m} in the previous period of equal length; blank when it is not fully inside the data.")
    add(f"{m} Change %", f"DIVIDE ( [{m}] - [Prior {m}], [Prior {m}] )", "+0.0%;-0.0%;0.0%", C, f"{m} vs the previous period of equal length.")
for m, good in (("Paid ROAS", True), ("Paid Revenue", True), ("Paid Spend", None)):
    ch = f"[{m} Change %]"
    add(f"Δ {m}", f'IF ( ISBLANK ( {ch} ), "No comparable period", IF ( ABS ( {ch} ) < 0.0005, "{FLAT}", IF ( {ch} > 0, "{UP}", "{DOWN}" ) ) & '
        f'{fm(f"ABS ( {ch} )", "0.0%")} & " vs " & [Prior Period Label] )', None, C, f"Card change line for {m} vs the previous period of equal length.")
    col = (f'IF ( ISBLANK ( {ch} ) || ABS ( {ch} ) < 0.0005, "{NEUTRAL}", IF ( {ch} > 0, "{GOOD}", "{BAD}" ) )' if good else f'"{NEUTRAL}"')
    add(f"Δ {m} Color", col, None, C, f"Colour of the {m} change line" + (": blue up, red down, grey when not comparable." if good else ": grey (more spend is neither good nor bad)."))

# ---- 5 Cards
D = "5 Cards"
add("Card Paid ROAS", f'{fm("[Paid ROAS]", "0.00")} & "×"', None, D, "Paid ROAS for the card.")
add("Card Paid Spend", f"VAR v = [Paid Spend] RETURN {tr('v')}", None, D, "Paid spend for the card.")
add("Card Paid Revenue", f"VAR v = [Paid Revenue] RETURN {tr('v')}", None, D, "Paid revenue for the card.")

# ---- 6 Budget shift (illustrative, constant returns unless Return Sensitivity is moved)
S = "6 Budget Shift"
add("Selected Donor", "SELECTEDVALUE ( 'Donor Channel'[Donor], \"TikTok\" )", None, S, "Donor channel picked on the Budget shift page (default TikTok).")
add("Selected Recipient", "SELECTEDVALUE ( 'Recipient Channel'[Recipient], \"Google\" )", None, S, "Recipient channel picked on the Budget shift page (default Google).")
add("Shift Value", "SELECTEDVALUE ( 'Shift Amount'[Shift Amount], 50000 )", TRY, S, "TRY moved from donor to recipient (what-if, default 50,000).")
add("Sensitivity Value", "SELECTEDVALUE ( 'Return Sensitivity'[Return Sensitivity], 0 )", "+0%;-0%;0%", S,
    "Change to the recipient's ROAS on the shifted spend (what-if, default 0 = constant returns).")
for who in ("Donor", "Recipient"):
    add(f"{who} ROAS", f"VAR c = [Selected {who}] RETURN CALCULATE ( [ROAS], REMOVEFILTERS ( {DC} ), {DC}[Channel] = c )", X2, S,
        f"Full-period ROAS of the {who.lower()} channel (date filters apply, campaign filters do not).")
SAME = "[Selected Donor] = [Selected Recipient]"
add("Revenue Forgone", f"IF ( {SAME}, BLANK (), [Shift Value] * [Donor ROAS] )", TRY, S, "Revenue the donor no longer earns on the shifted spend, at its current ROAS.")
add("Revenue Gained", f"IF ( {SAME}, BLANK (), [Shift Value] * [Recipient ROAS] * ( 1 + [Sensitivity Value] ) )", TRY, S,
    "Revenue the recipient earns on the shifted spend at its current ROAS, adjusted by the sensitivity.")
add("Net Revenue Change", "[Revenue Gained] - [Revenue Forgone]", "+#,##0;-#,##0;0", S, "Revenue gained minus revenue forgone (illustrative; returns are constant in this data).")
add("Break-even Sensitivity", f"IF ( {SAME}, BLANK (), DIVIDE ( [Donor ROAS], [Recipient ROAS] ) - 1 )", "+0.0%;-0.0%;0.0%", S,
    "How far the recipient's return on the extra spend can fall before the shift gains nothing (recipient return = donor ROAS).")
add("Zero Line", "0", TRY, S, "Constant 0 for the break-even reference on the sensitivity chart.")
for n, v in (("Revenue Forgone", "[Revenue Forgone]"), ("Revenue Gained", "[Revenue Gained]")):
    add(f"Card {n}", f"VAR v = {v} RETURN IF ( ISBLANK ( v ), \"Pick two channels\", {tr('v')} )", None, D, f"{n} for the card.")
add("Card Net Revenue Change", f'VAR v = [Net Revenue Change] RETURN IF ( {SAME}, "Pick two channels", IF ( v >= 0, "+", "-" ) & {tr("ABS ( v )")} )', None, D,
    "Net revenue change for the card, with its sign.")
add("Card Break-even", f'IF ( {SAME}, "Pick two channels", {fm("[Break-even Sensitivity]", "+0%;-0%;0%")} )', None, D, "Break-even sensitivity for the card.")

# ---- 7 Titles (slicer-aware page headlines)
T = "7 Titles"
PAIDCH = f"CALCULATETABLE ( VALUES ( {DC}[Channel] ), {DC}[Is Paid] = TRUE () )"
capped("Title Overview",
       f'"Paid ROAS " & {fm("[Paid ROAS]", "0.00")} & "× on " & {tr("[Paid Spend]")} & " spend" & IF ( ISBLANK ( [Paid ROAS Change %] ), "", ", " & '
       f'IF ( [Paid ROAS Change %] >= 0, "up ", "down " ) & {fm("ABS ( [Paid ROAS Change %] )", "0.0%")} & " on " & [Prior Period Label] )',
       f'"Paid ROAS " & {fm("[Paid ROAS]", "0.00")} & "× on " & {tr("[Paid Spend]")} & " spend"', 75, T,
       "Overview headline: blended paid ROAS and spend, and its change on the previous period when there is one.")
capped("Title Channels",
       f"VAR ch = {PAIDCH} VAR hi = TOPN ( 1, ch, [ROAS], DESC ) VAR lo = TOPN ( 1, ch, [ROAS], ASC ) "
       f'RETURN IF ( COUNTROWS ( ch ) = 0, "No paid channel in this selection", IF ( COUNTROWS ( ch ) = 1, MAXX ( hi, {DC}[Channel] ) & " returns " & {fm("[Paid ROAS]", "0.00")} & "× per TRY spent", '
       f'MAXX ( hi, {DC}[Channel] ) & " returns " & {fm(f"MAXX ( hi, [ROAS] )", "0.00")} & "× per TRY spent, " & MAXX ( lo, {DC}[Channel] ) & " " & {fm(f"MAXX ( lo, [ROAS] )", "0.00")} & "×" ) )',
       '"Paid ROAS by channel"', 75, T, "Channels headline: the best and worst paid ROAS in the selection.")
capped("Title Campaigns",
       f"VAR ch = {PAIDCH} VAR a = TOPN ( 1, ch, [CPA], ASC ) VAR b = TOPN ( 1, ch, [CAC], DESC ) "
       f'VAR na = MAXX ( a, {DC}[Channel] ) VAR nb = MAXX ( b, {DC}[Channel] ) '
       f'VAR ca = "cheapest paid orders (" & {fm("MAXX ( a, [CPA] )", "#,##0")} & " TRY)" VAR cb = "dearest new customers (" & {fm("MAXX ( b, [CAC] )", "#,##0")} & " TRY)" '
       f'RETURN IF ( COUNTROWS ( ch ) < 2, "Cost per order and per new customer by campaign", IF ( na = nb, na & ": " & ca & ", " & cb, na & " has the " & ca & ", " & nb & " the " & cb ) )',
       '"Cost per order and per new customer by campaign"', 75, T, "Campaigns headline: lowest paid CPA channel and highest paid CAC channel in the selection.")
capped("Title Budget Shift",
       f'IF ( {SAME}, "Pick a donor and a different recipient channel", "Moving " & {tr("[Shift Value]")} & " from " & [Selected Donor] & " to " & [Selected Recipient] & ": " & '
       f'IF ( [Net Revenue Change] >= 0, "+", "-" ) & {tr("ABS ( [Net Revenue Change] )")} & " revenue (illustrative)" )',
       f'"Budget shift: " & IF ( [Net Revenue Change] >= 0, "+", "-" ) & {tr("ABS ( [Net Revenue Change] )")} & " revenue (illustrative)"', 85, T,
       "Budget shift headline: the net revenue change of the shift at the chosen sensitivity.")

# ---- 8 So What (P09: one sentence under each chart: comparison, size, next action)
W_ = "8 So What"
capped("So What Trend",
       f'IF ( ISBLANK ( [Paid Revenue Change %] ), "No comparable period: start the date range after the first day to compare it with the period before.", '
       f'"Paid revenue " & IF ( [Paid Revenue Change %] >= 0, "rose ", "fell " ) & {fm("ABS ( [Paid Revenue Change %] )", "0%")} & " while spend changed " & '
       f'{fm("[Paid Spend Change %]", "+0%;-0%;0%")} & " vs " & [Prior Period Label] & ". Next: see which channel drove it on Channels." )',
       '"Compare paid revenue and spend by month; Channels shows which channel drove the change."', 150, W_,
       "P09 sentence under the Overview trend: paid revenue change against the spend change, and where to look next.")
capped("So What ROAS",
       f"VAR ch = {PAIDCH} VAR hi = TOPN ( 1, ch, [ROAS], DESC ) VAR lo = TOPN ( 1, ch, [ROAS], ASC ) "
       f'RETURN IF ( COUNTROWS ( ch ) < 2, "Select two or more paid channels to compare their return per TRY.", '
       f'"Each TRY in " & MAXX ( hi, {DC}[Channel] ) & " returns " & {fm("MAXX ( hi, [ROAS] ) - MAXX ( lo, [ROAS] )", "0.00")} & "× more than in " & MAXX ( lo, {DC}[Channel] ) & '
       f'". Next: size a shift from " & MAXX ( lo, {DC}[Channel] ) & " to " & MAXX ( hi, {DC}[Channel] ) & " on Budget shift." )',
       '"Paid channels differ in return per TRY; size a shift on the Budget shift page."', 150, W_,
       "P09 sentence under the ROAS bar: the ROAS gap between best and worst paid channel and the next step.")
capped("So What Shares",
       f"VAR ts = [Paid Spend] VAR trv = [Paid Revenue] "
       f"VAR ch = ADDCOLUMNS ( {PAIDCH}, \"@g\", ( DIVIDE ( [Revenue], trv ) - DIVIDE ( [Spend], ts ) ) * 100 ) "
       f"VAR hi = TOPN ( 1, ch, [@g], DESC ) VAR lo = TOPN ( 1, ch, [@g], ASC ) "
       f'RETURN IF ( COUNTROWS ( ch ) < 2, "Shares need two or more paid channels in the selection.", '
       f'MAXX ( hi, {DC}[Channel] ) & " earns " & {fm("MAXX ( hi, [@g] )", "+0.0;-0.0")} & " pp more revenue share than spend share; " & '
       f'MAXX ( lo, {DC}[Channel] ) & " " & {fm("MAXX ( lo, [@g] )", "+0.0;-0.0")} & " pp. Next: test the shift before moving budget." )',
       '"Revenue share vs spend share among the selected paid channels."', 150, W_,
       "P09 sentence under the share chart: the largest positive and negative gap between revenue and spend share.")
capped("So What Campaigns",
       f"VAR c = CALCULATETABLE ( VALUES ( {DC}[Campaign Id] ), {DC}[Is Paid] = TRUE () ) "
       f"VAR eq = COUNTROWS ( FILTER ( c, [Orders] > 0 && [Orders] = [New Customers] ) ) "
       f'RETURN {fm("eq", "0")} & " of " & {fm("COUNTROWS ( c )", "0")} & " paid campaigns: CPA = CAC by construction. Next: '
       f'compare channels on CPA."',
       '"CPA = CAC for most campaigns by construction; compare channels on CPA."', 90, W_,
       "P09 sentence under the CPA vs CAC scatter: how many selected paid campaigns have CPA = CAC by construction.")
capped("So What Shift",
       f'IF ( {SAME}, "Pick two different channels to size a shift.", "Break-even: the shift gains nothing if " & [Selected Recipient] & "\'s return on the extra spend falls " & '
       f'{fm("ABS ( [Break-even Sensitivity] )", "0%")} & " to " & {fm("[Donor ROAS]", "0.00")} & "×. Next: test it with a geo pilot before moving budget." )',
       '"Shift sized at constant returns; test with a geo pilot before moving budget."', 160, W_,
       "P09 sentence under the sensitivity chart: how far the recipient's return can fall before the shift breaks even, and the next action.")

# ---- 9 Report
R = "9 Report"
add("Footer Text",
    f'"elfakb campaigns_daily (synthetic, MIT) · 2025 · TRY · ratios are generator settings, not market response · refreshed " & '
    f'{fm("MAX ( \'Refresh Info\'[Refreshed] )", "d mmm yyyy")}', None, R, "Footer: source, period, currency, the synthetic-data caveat and the refresh date.")
add("Δ Neutral Color", f'"{NEUTRAL}"', None, R, "Grey for card lines that carry context, not a change.")
