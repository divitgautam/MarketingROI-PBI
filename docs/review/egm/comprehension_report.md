# EGM Stage 6: Comprehension Test of docs/PLAN.md (2026-12-10)

Reviewer: egm-comprehension, target only (no context, no standard). FeatureRange 1-13, DetailedRange 14-83.

## Paraphrase of FeatureRange
A build plan for the MarketingROI-PBI portfolio project, covering items P02 and P09. It reuses BlinkitSales-PBI.
The plan says it is blocked on Divit's dataset pick and assumes shortlist #1 (the synthetic elfakb daily campaign CSV, MIT licence).
The decision it supports: which paid channel (Google, Meta or TikTok) gets a controlled budget increase next quarter, and which channel funds it.
Success means all of the following:
- every KPI is reconciled against pandas;
- the scorecard reaches 9.5 or more;
- BPA is clean;
- ANALYSIS.md phases 1-9 are done;
- the project is published and a retro is written.
Not claimed: causal lift, attribution, profit ROI or future returns.

## Paraphrase of DetailedRange
- **Setup:** feature check, download, copy the toolkit, venv, licence.
- **Audit:** grain, types, funnel logic, synthetic diagnostics, currency.
- **Reconciliation:** raw totals before filtering; clean tables must match exactly; headline KPIs computed in pandas as the samples for DAX.
- **EDA.**
- **Model:** star schema.
- **Pages:** four, each with a DAX title.
- **P09:** filter-aware "so what" text.
- **Budget shift simulator.**
- **Review loop:** preflight, export, score.
- **Analysis notebooks:** forecast, statistics with bootstrap CIs, deep dives, a geo-test proposal.
- **Publish.**
- **Roles and gates.**
- **3-4 sessions.**
- **§9:** what changes for the other datasets.

## Findings
- K1 Major: P02 is never explained; P09 only by inference. Fix: one line per item in the header.
- K2 Major: four numbering schemes collide (sections, plan phases, ANALYSIS phases, WORKFLOW phases). Fix: a mapping table.
- K3 Major: the brief is cited for the decision rule, questions 1-5, the KPI contract and the hook, none of which the plan restates. Fix: state the decision rule and list Q1-Q5 inline.
- K4 Major: "R1" is undefined, and there is no tolerance for DAX-vs-pandas KPI matches. Fix: define R1 and give the tolerance.
- K5 Major: "break-even return" and "marginal-return assumption" are undefined; the picker method is undecided. Fix: give the formula and the chosen method.
- K6 Major: preflight, BPA and EGM are used as gates but not defined. Fix: a one-line glossary with paths.
- K7 Major: "revenue > 0 where conversions = 0" sits in a list of invariants but is an anomaly. Fix: split "must hold" from "flag if present".
- K8 Nit: give KPI formulas (CPA, signup CAC, blended paid ROAS: is Organic excluded?).
- K9 Nit: profit ROI is ruled out though cogs exists; give the reason.
- K10 Nit: list the channels and the paid-flag rule (Organic, Email).
- K11 Nit: define "honesty rule", "matched weeks" and "partial weeks".
- K12 Nit: geo pilot: name the metric; say there is no geo column.
- K13 Nit: Antigravity, toolkit location and STATE.md; is "3 export rounds" a cap?
- K14 Nit: §9 jargon (post-flight revenue, which months are complete).
- K15 Nit: give the reason for the feature check and the GA-only rule.
