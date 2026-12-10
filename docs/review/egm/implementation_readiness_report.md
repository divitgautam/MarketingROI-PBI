# EGM Stage 9: Implementation Readiness of docs/PLAN.md lines 14-83 (2026-12-10)

Reviewers: egm-implementation-readiness and egm-codebase-details (implementation-readiness-standard), egm-style.
Findings already merged in Stage 8 are left out.

## Implementation readiness (8 Major, 6 Nit)
- R1 Major: no write allowlist; notebooks are generated from `analysis/_cells/*.py`.
- R2 Major: `analysis/config.json` mapping is unspecified (no customer or hour column).
- R3 Major: channel sets are undefined (is Email paid? what is "blended")
- R4 Major: `measures_spec.py` contents are undefined; title and commentary measure names are needed by the checks.
- R5 Major: there is no per-page visual list, so the number of P09 measures is unknown.
- R6 Major: "complete weeks", "matched weeks" and "comparable objectives" are undefined; no bootstrap count or seed.
- R7 Major: the TikTok new_customers = conversions audit item is missing.
- R8 Major: the revenue bridge formula is undefined (181 vs 184 days).
- R9-R14 Nits: count rather than assert revenue > 0 at conversions = 0; name the flatness test; the log fit contradicts the observed-ROAS default; round 3 below 9.5 needs a rule; fact columns (cogs); licence source.

## Codebase details (3 Blocker, 5 Major, 2 Nit)
- C-B1 Blocker: the copied `make_semantic_model.py` and `build_report.py` are the Airline build (`airline_theme` import fails). `measures_spec.py` and `tables_spec.py` exist in BlinkitSales-PBI (Stage 8 A1 was wrong). Fix: copy Blinkit's model, specs and theme as templates. Use Blinkit's `Category Share` (ALLSELECTED) and `Title Marketing` measures as patterns.
- C-B2 Blocker: preflight (`powerbi-modelling-mcp/toolkit/preflight.py .`) fails bars and matrices without `row_hints.json` entries (`hint()` in build_report.py), and checks dynamic titles at 70 characters unless `_build/check_config.json` sets `title_chars`.
- C-B3 Blocker: the template cannot run as is: `config.json` is a placeholder; `data_io.facts()` needs one id column (grain is date × campaign); `headline_numbers()` reads `customer`. Fix: config mapping, rewrite `headline_numbers()`, edit `_cells` and build with `_make_notebooks.py`; 05c is a section of 05_deep_dives.
- C-M4 Major: tolerance 0 vs the template's 0.5%; compare at 2 dp.
- C-M5 Major: relationship path for shares is unstated; ALLSELECTED on Dim Channel would not clear a Dim Campaign[channel] filter.
- C-M6 Major: the reverse flag is missing (conversions > 0, revenue = 0; e.g. TT02 2025-01-01); "Organic" is both channel and objective.
- C-M7 Major: the template forecast is monthly with no ETS; 12 months fails its assert; weekly seasonal-naive needs 52 lags. Fix: weekly, H = 4, START = 26, statsmodels ExponentialSmoothing.
- C-M8 Major: deleting 05b requires editing `BOOKS` in `_make_notebooks.py`.
- C-N9 Nit: 05a A3 already has the bridge with additivity assert and bootstrap; the funnel uses Wilson CIs.
- C-N10 Nit: preflight runs the toolkit's bpa_check, not the project copy.

## Style (5 Major, 3 Nit)
- T1 Major: a line starting `> 0` renders as a block quote.
- T2 Major: the feature check names no action or output; "GA features only" is ambiguous.
- T3 Major: "Deep dives as the data allows" is open-ended.
- T4 Major: the publish sentence is overloaded; the go-public gate is buried.
- T5 Major: "3 export rounds" vs "re-score to ≥ 9.5": what after round 3?
- T6-T8 Nits: where is "up front"; "samples" → "expected values"; who records the download and where.
