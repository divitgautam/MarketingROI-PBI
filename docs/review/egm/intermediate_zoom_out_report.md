# EGM Stage 8: Intermediate Zoom Out of docs/PLAN.md (2026-12-10)

Reviewer: egm-zoom-out (zoom-out-standard), with Stages 5-7 reports as input. Verdict: not ready yet; merge the earlier
findings into about 13 edits and keep the plan near 110 lines.

## New findings
- A1 Major: the copied `_build` kit mixes generic files with Blinkit-specific ones. check_measures.py and reconcile.py point at Blinkit; measures_spec.py exists nowhere; make_project_guide.py was not copied. Fix: one line splitting keep / rewrite / new / still-to-copy; supersedes Z9.
- A2 Major: P09 text-length and KPI tests already exist: `RetailPulse-PBI/_build/check_text_lengths.py` (live `pbi dax execute`, longest string per slicer case vs a character cap) and `LookerMigration-PBI/_build/reconcile.py` (expected numbers vs one DAX query). Fix: cite and adapt them; replaces Z1 and C6 and answers K4.
- A3 Nit: delete template cell 05b_cohort_rfm.py (cohorts/RFM rejected).

## Merge plan for earlier findings
- Take: stale status (Z2, C10, D1, S2, Y1).
- Take: §9 → two lines of why #1 won (replaces S1's Alternatives Blocker; the feature-spec standard fits feature designs, not build plans).
- Take: one Risks / Not claimed list (C5, D3, S7, S1 risks).
- Take: glossary ≤ 5 lines with paths (K1, K4, K6, D5, D6, S5, Y2, Y3, Y5, S4; covers C7).
- Take: one sentence on phase numbering (Z6, S3).
- Take: one clean-data path (Z3).
- Take: share denominator rule (Z4, C4).
- Take: Budget shift: disconnected Donor/Recipient + what-if; donor marginal return defaults to observed ROAS (Z5, C2, K5).
- Take: a fixed comparison period instead of a comparison-choice table (C1).
- Take: per-arm n table over assumed CVs (C3, D2).
- Take: forecast as backtest diagnostic (Z8, C9, D2).
- Take: a success line tied to the decision (D4, Y4, D7).
- Take: split the must-hold and flag checks; run QA before export (K7, C8).
- Drop: K3, K8, K10 (restate the brief), K9, K11, K12, K14, K15, S6, S8, Y7, Y8, Y9 (cosmetic or moot), Z7, Z10 (estimate is Divit's call).
