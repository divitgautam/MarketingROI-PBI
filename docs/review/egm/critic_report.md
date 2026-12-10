# EGM Stage 7: Critic Review of docs/PLAN.md lines 1-13 (2026-12-10)

Reviewers: egm-design and egm-structural (feature-spec-standard), egm-style. Context: brief, kickoff, shortlist, SOURCE.md, ANALYSIS.md.

## Design (3 Major, 5 Nit)
- D1 Major: the status header is out of date (the dataset was downloaded per SOURCE.md); there is no data-file hash or pinned commit; §9 is dead weight.
- D2 Major: "ANALYSIS.md phases 1–9" cannot be met literally. Phase 5 forecast conflicts with "not claimed: future returns"; for Phase 8 sample size, the brief (no n without market data) and the kickoff (test with sample size) disagree; Phase 7 cohorts/RFM need customer rows. Fix: state per phase how it applies, and which input wins.
- D3 Major: "Not claimed" misses the TikTok CPA = CAC artefact and the brief's "clicks generated from orders" (conversion rate is simulated). Fix: add both, plus a success check that Q3 and the hook survive the artefact.
- D4 Nit: success measures process only; add "each brief question answered with a 95% interval and a named donor/recipient pair, or 'no clear winner'".
- D5 Nit: define R1 as pandas on the raw CSV (before any filter) = DAX, per channel × month.
- D6 Nit: define R1, BPA and the scorecard in place; say who scores.
- D7 Nit: label the decision illustrative (synthetic data; a proposed pilot).
- D8 Nit: add the 3-export-round limit as a stop condition.

## Structure (1 Blocker, 3 Major, 4 Nit)
- S1 Blocker: no "Alternatives considered" and no "Risks and mitigations" sections (required by the feature-spec standard). Fix: add both. Alternatives: shortlist #2 and #3 with trade-offs. Risks: synthetic data, the TikTok artefact, no currency, the export-round budget.
- S2 Major: the status is out of date (as D1).
- S3 Major: phase numbering mismatches ANALYSIS.md, and the reconcile-before-EDA reorder is unstated.
- S4 Major: input paths are not locatable (GATES/WORKFLOW/LESSONS without paths, truncated hashes, mixed path styles).
- S5 Nit: expand R1, BPA, P02 and P09 at first use.
- S6 Nit: publishing is counted twice (phase 9 and the explicit list).
- S7 Nit: add "conversion-rate behaviour (clicks generated from orders)" to Not claimed.
- S8 Nit: turn the header into labelled bullets; "which paid channel funds it".

## Style (4 Major, 5 Nit)
- Y1 Major: the status is out of date. (The reviewer's commit-log evidence came from another repo; data/SOURCE.md is the real evidence.)
- Y2 Major: "reconciled (R1) against pandas": undefined, with no tolerance; it omits "full dataset before filtering".
- Y3 Major: "BPA clean": unexpanded, with no severity bar.
- Y4 Major: success never refers back to the decision (pages name the recipient/donor, break-even, P09 under every chart).
- Y5 Nit: "P02 + P09" codes are opaque.
- Y6 Nit: truncated hashes.
- Y7 Nit: mixed path forms.
- Y8 Nit: "scorecard ≥ 9.5/10".
- Y9 Nit: "which channel's budget funds it (fixed total)".
