"""Table and column declarations for the MarketingROI-PBI semantic model (clean CSVs in data/clean, written by _build/prepare.py)."""
TRY = "#,##0.00"
H = True
F, DC = "Fact Campaign Day", "Dim Campaign"
# table -> (csv name, description, [(source column, name, dataType, formatString, hidden, description)])
SPEC = {
    F: ("fact_campaign_day", "One row per campaign and day (13 campaigns x 365 days of 2025 = 4,745 rows). Amounts in TRY. "
        "Synthetic: the generator backs spend out of orders, so ROAS, CPA and CAC are its settings. Source: data/clean/fact_campaign_day.csv.", [
        ("date", "Date", "dateTime", "dd-mmm-yyyy", H, "Calendar date. Foreign key to Dim Date."),
        ("campaign_id", "Campaign Id", "string", None, H, "Foreign key to Dim Campaign."),
        ("spend", "Spend", "decimal", TRY, H, "Media spend in TRY (0 for Organic). Source of Spend."),
        ("impressions", "Impressions", "int64", "#,##0", H, "Impressions served. Source of Impressions."),
        ("clicks", "Clicks", "int64", "#,##0", H, "Clicks (generated from orders). Source of Clicks."),
        ("leads", "Leads", "int64", "#,##0", H, "Leads. Source of Leads."),
        ("conversions", "Orders", "int64", "#,##0", H, "Orders (the source calls them conversions). Source of Orders."),
        ("new_customers", "New Customers", "int64", "#,##0", H, "First-time customers. Equals Orders on every row for 7 of 13 campaigns (generator artefact)."),
        ("revenue", "Revenue", "decimal", TRY, H, "Revenue in TRY after returns. Source of Revenue."),
    ]),
    DC: ("dim_campaign", "One row per campaign (13). Channel, objective and the paid flag live here; every channel field in the report comes from this table. "
         "Source: data/clean/dim_campaign.csv.", [
        ("campaign_id", "Campaign Id", "string", None, False, "Campaign key, e.g. MT03."),
        ("campaign_name", "Campaign Name", "string", None, False, "Campaign name, e.g. Search - Brand."),
        ("channel", "Channel", "string", None, False, "Google, Meta, TikTok (paid), Email (owned, has spend) or Organic (no spend)."),
        ("objective", "Objective", "string", None, False, "Acquisition, Retargeting, Retention or Organic."),
        ("is_paid", "Is Paid", "boolean", None, False, "TRUE for Google, Meta and TikTok: the peer set for shares and blended ROAS."),
        ("channel_sort", "Channel Sort", "int64", "0", H, "Sort order for Channel (Google, Meta, TikTok, Email, Organic)."),
    ]),
}
KEYS = {(DC, "Campaign Id")}
CATEGORY = {}
RELS = [("Fact_Date", f"'{F}'.Date", "'Dim Date'.Date"),
        ("Fact_Campaign", f"'{F}'.'Campaign Id'", f"'{DC}'.'Campaign Id'")]
SORT_BY = {(DC, "Channel"): "Channel Sort"}
CALC = {}

# disconnected calculated tables for the Budget shift page: (name, description, DAX, [(column, dataType, format, sortBy, description)])
PAID_ROWS = '{ { "Google", 1 }, { "Meta", 2 }, { "TikTok", 3 } }'   # DATATABLE rows use braces
DISCONNECTED = [
    ("Donor Channel", "Paid channel that gives up budget in the illustrative shift (disconnected: a slicer, not a filter).",
     f'DATATABLE ( "Donor", STRING, "Donor Sort", INTEGER, {PAID_ROWS} )',
     [("Donor", "string", None, "Donor Sort", "Paid channel that gives up budget."), ("Donor Sort", "int64", "0", None, "Sort order for Donor.")]),
    ("Recipient Channel", "Paid channel that receives budget in the illustrative shift (disconnected).",
     f'DATATABLE ( "Recipient", STRING, "Recipient Sort", INTEGER, {PAID_ROWS} )',
     [("Recipient", "string", None, "Recipient Sort", "Paid channel that receives budget."), ("Recipient Sort", "int64", "0", None, "Sort order for Recipient.")]),
    ("Shift Amount", "What-if parameter: TRY moved from donor to recipient, 0 to 200,000 in steps of 10,000.",
     'SELECTCOLUMNS ( GENERATESERIES ( 0, 200000, 10000 ), "Shift Amount", [Value] )',
     [("Shift Amount", "int64", "#,##0", None, "TRY moved from donor to recipient.")]),
    ("Return Sensitivity", "What-if parameter: change to the recipient's return on the extra spend, -30% to +30% in 5-point steps (0 = constant returns).",
     'SELECTCOLUMNS ( GENERATESERIES ( -30, 30, 5 ), "Return Change %", [Value] )',
     [("Return Change %", "int64", '+0"%";-0"%";0"%"', None, "Change to the recipient's ROAS on the shifted spend, in percent.")]),
]
