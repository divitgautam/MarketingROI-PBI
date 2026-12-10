"""The single clean-data path: data/raw/campaigns_daily.csv -> data/clean/{fact_campaign_day,dim_campaign}.csv.
No row is dropped or changed (docs/audit.md); the model and the notebooks read only data/clean/.
Run: .venv\\Scripts\\python _build/prepare.py"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN = ROOT / "data" / "raw" / "campaigns_daily.csv", ROOT / "data" / "clean"
PAID = ["Google", "Meta", "TikTok"]
CH_SORT = {"Google": 1, "Meta": 2, "TikTok": 3, "Email": 4, "Organic": 5}
NUM = ["spend", "impressions", "clicks", "leads", "conversions", "new_customers", "revenue", "cogs"]

d = pd.read_csv(RAW, parse_dates=["date"])
CLEAN.mkdir(parents=True, exist_ok=True)
dim = d.drop_duplicates("campaign_id")[["campaign_id", "campaign_name", "channel", "objective"]].copy()
dim["is_paid"] = dim.channel.isin(PAID)
dim["channel_sort"] = dim.channel.map(CH_SORT)
assert dim.channel_sort.notna().all() and dim.campaign_id.is_unique and len(dim) == 13
fact = d[["date", "campaign_id", *NUM]]
assert len(fact) == len(d) == 4745
fact.to_csv(CLEAN / "fact_campaign_day.csv", index=False, date_format="%Y-%m-%d")
dim.sort_values(["channel_sort", "campaign_id"]).to_csv(CLEAN / "dim_campaign.csv", index=False)
print("clean:", len(fact), "fact rows,", len(dim), "campaigns ->", CLEAN.relative_to(ROOT))
