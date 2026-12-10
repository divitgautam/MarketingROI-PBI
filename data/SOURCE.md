# Data source (the CSV itself stays out of git)

- File: `data/raw/campaigns_daily.csv`, downloaded 2026-12-10 with Divit's OK.
- URL (pinned commit): https://raw.githubusercontent.com/elfakb/marketing-analytics-ltv-cac/ad4054752862f0e109ca2d89286993efc0fa6a6c/data/raw/campaigns_daily.csv
- Bytes 385,143 · SHA-256 `5a05b838d5aa43744b3a7c21e20d1ae0d596f5a0ea8c3bd0e46fea8982c50813`
- 4,745 rows = 13 campaigns × 365 days (2025-01-01..2025-12-31); 0 nulls; 0 negatives.
- Synthetic (generator `src/generate_data.py` at the same commit); MIT licence, copied verbatim to `data/LICENSE_source.txt` (fetched 2026-12-10 from the same commit,
  1,068 bytes). Its copyright line is the template placeholder `<Your Name>`, so credit the repo owner elfakb
  in README and report.
- First look: TikTok new_customers = conversions (1,931 = 1,931), a generator artefact to note in the audit.
