# Data science review: <Project>

Charts and numbers come from `analysis/04_data_science.ipynb` and `analysis/05_deep_dives.ipynb` (regenerate with `python analysis/_make_notebooks.py`).
Data: `data/clean/*` (no personal fields read). Tools: Python, pandas, scipy, statsmodels, scikit-learn. Amounts in <currency>, illustrative where stated.

## 0. Read this first: what the diagnostics say about the data

TODO: a table of diagnostics (orders per customer variance vs mean, Gini vs the fair null, retention decay, hour and weekday uniformity, stored vs recomputed totals,
ID uniqueness, dates before registration) with "what real data looks like" beside each. If most relationships a real business has are absent, say so here and
frame every recommendation below as a hypothesis to test, not a finding to act on.

| Diagnostic | Result | What real data looks like |
|---|---|---|
| TODO | TODO | TODO |

## 1. Questions, methods, results

One block per question, same four parts. Keep each to five lines.

### A. <Theme>

**A1. <Question as a sentence>?** Method: <test, interval type, why>. Result: <estimate, 95% CI, p, effect size, n>. So what: <action, or "do not act">.

### B. <Theme>

TODO: customers (segments, repeat, cohorts, RFM), basket and price, delivery or operations, experience, marketing, inventory, forecasting, as the data allows.

## 2. What the nulls mean

TODO: for each null, the smallest effect the interval still allows and whether the data could have detected a useful effect. A null with a wide interval is not proof of no effect.

## 3. Recommendations (illustrative sizing)

Basis: <revenue last 12 full months, volumes, spend>. Scores 1 to 5 (5 = best; effort 5 = cheapest); priority = impact x confidence x effort. Values are illustrative.

| # | Recommendation | Evidence | Annual size (illustrative) | Impact | Conf. | Effort | Priority |
|---|---|---|---|---|---|---|---|
| 1 | TODO (fix data capture first when nothing else can be tested without it) | TODO | TODO | | | | |

## 4. Experiment design for the top tests

All sample sizes: two-sided alpha 0.05, power 0.8, equal arms, observed variance (`viz_style.n_prop`, `n_mean`).

**Experiment 1: <name>.** Hypothesis. Unit (randomise at customer or geo level, not row). Primary metric and baseline; guardrails. MDE and per-arm n (table). Duration at observed traffic.
Feasibility on this customer base. Analysis (two-proportion z-test, Cox PH for time to event, pre-registered). Decision rule.

## 5. Data we would need

TODO: numbered list of fields or tables whose absence blocked an analysis (item lines, repeating IDs, cost, attribution keys, timestamps, tenure, stock-outs, longer history).

## 6. Reproduce

```
pip install -r analysis/requirements.txt
python analysis/_make_notebooks.py          # builds and executes the notebooks, writes docs/eda and docs/ds
```

## 7. Deep dives (notebook `analysis/05_deep_dives.ipynb`)

### 7.1 Root cause: <outcome>
Method, result with uncertainty (chi-square p per driver, logistic LR p, CV AUC), so what.

### 7.2 Poor-outcome decomposition
Exclusive groups, independence test, value at risk per group.

### 7.3 Revenue variance: volume, mix and price
Bridge with 95% intervals; the three effects add to the change.

### 7.4 Cohorts and time to second order
Retention by month, Kaplan-Meier median; censoring explained.

### 7.5 RFM segmentation and Pareto
Segments vs the fair random-assignment range (every customer keeps at least one order); Gini with bootstrap CI.

### 7.6 Marketing funnel, inventory, basket and price
Include only what the data supports.

### 7.7 Considered and rejected
What was tried and why it is not shown.
