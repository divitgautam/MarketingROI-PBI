# EGM review of docs/PLAN.md: consolidated findings and decisions (2026-12-10)

Run: `/egm:egm-review docs/PLAN.md`, consolidated mode (Stages 5 → 9 without checkpoints; Divit asked Claude to resolve
the findings). Split: FeatureRange lines 1-13 (§0), DetailedRange lines 14-83 (phases). 11 reviewers, each in a fresh context.
Stage reports are in `docs/review/egm/`:
- `zoom_out_report.md` (Z, C)
- `comprehension_report.md` (K)
- `critic_report.md` (D, S, Y)
- `intermediate_zoom_out_report.md` (A, merge plan)
- `implementation_readiness_report.md` (R, C-*, T)

Two findings were checked against sources before deciding. First, the generator (`src/generate_data.py` at commit
ad40547, read only):
- Currency is TRY.
- Spend is derived from conversions × a fixed cost per conversion, so returns per unit of spend are constant.
- Repeat orders are credited only to GG01, MT03, EM02, EM03, OR01 and OR02.

Second, the CSV: new_customers = conversions on every row for 7 of the 13 campaigns, TikTok's two included.

Every Blocker and Major is listed below with a decision. Nits are grouped at the end.

## Blockers
| ID | Finding (citation) | Decision |
|---|---|---|
| S1 | No "Alternatives considered" or "Risks and mitigations" (§0, plan outline) | **Fixed in part.** §10 "Why this dataset" (two lines) and §9 "Risks and not claimed" added. A full Alternatives section was **declined**: the feature-spec standard targets feature designs; the dataset choice is already made and recorded (Stage 8 merge 2). |
| C-B1 | Copied `make_semantic_model.py` / `build_report.py` are the Airline build; `measures_spec.py` exists in Blinkit | **Fixed.** Phase 0 now copies Blinkit's `make_semantic_model.py`, `tables_spec.py`, `measures_spec.py`, `build_report.py`, `check_measures.py`, `make_project_guide.py` and the theme (as `marketing_theme.py`) as templates; Phase 4 rewrites them. Blinkit's `Category Share` and `Title Marketing` are named as patterns (§6). |
| C-B2 | Preflight needs `row_hints.json` and `title_chars` (§5 "Preflight") | **Fixed.** §6 gives the command, requires `hint()` calls, and feeds the longest P09 strings from `check_text_lengths.py` into `_build/check_config.json`. |
| C-B3 | Template notebooks cannot run on this grain (§1.3, §2-§6) | **Fixed.** §5 sets the `config.json` mapping and the composite key, rewrites `headline_numbers()`, says edits go in `analysis/_cells/*.py` and are built by `_make_notebooks.py`, and makes 05c a section of 05_deep_dives. |

## Majors
| ID | Finding (citation) | Decision |
|---|---|---|
| Z2 C10 D1 S2 Y1 | Status out of date; §9 alternative datasets are dead (header, §9) | **Fixed.** Status = dataset #1 downloaded (data/SOURCE.md); §9 replaced; Phase 0 step 2 marked done. |
| Z1 C6 A2 | P09 tests: `check_measures.py` is static; preflight cannot see runtime text (§5 P09) | **Fixed.** Live DAX checks: `_build/check_text_lengths.py` (copied from RetailPulse) for string length per slicer case, and a LookerMigration-style `reconcile_dax.py` for KPI values vs `reference_kpis.json`. A character cap is built into each commentary pattern. |
| Z3 | No single clean-data path (§3, §5) | **Fixed and built.** `_build/prepare.py` is the only writer of `data/clean/`; the model, notebooks and reconcile read only that. |
| Z4 C4 C-M5 | Duplicated channel attribute; share denominator breaks at campaign level; Organic in denominators (§5 Model) | **Fixed.** One Dim Campaign carries channel, is_paid and channel_sort; all channel fields come from it. Shares = row ÷ the selected paid peers at the visual's level (`ALLSELECTED` on Dim Campaign, `is_paid = TRUE`). Email and Organic are shown separately. A test case has Organic selected. |
| Z5 C2 K5 | Budget shift picker undecided; break-even depends on a later phase (§5) | **Fixed.** Disconnected Donor and Recipient tables (paid channels, SELECTEDVALUE) and a numeric what-if (shift amount). The generator makes returns constant, so marginal return = observed ROAS, stated as an assumption. Break-even: the recipient must earn the donor's ROAS. Sensitivity what-if ±30%. C2's parameter table and the log fit are **declined**: there is no response curve to fit (audit §4). |
| C1 | "comparison on every KPI card" vs one year of data (§5) | **Fixed differently.** Comparison = the previous period of equal length. The Overview date slicer defaults to Jul–Dec 2025, so the prior period is Jan–Jun. A disconnected comparison-choice table is **declined** (extra table, same result). "No comparable period" remains for a January start. |
| C3 D2 | Sample size: kickoff wants n, brief forbids quoting n without market data (§6 tests) | **Fixed.** Per-arm n as a table over assumed market-level CV (0.1-0.5) and MDE (5-20%), α 0.05, power 0.8, labelled illustrative; no single n. |
| D2 Z8 C9 C-M7 | ANALYSIS phases 5, 7, 8 vs the data; forecast design impossible as written (§0, §6) | **Fixed.** Per-phase applicability in §1. Forecast: weekly paid revenue, complete ISO weeks, naive / drift / ETS (statsmodels ExponentialSmoothing, additive trend), H = 4, START = 26, presented as a backtest diagnostic of the simulation. Phase 7 cohorts/RFM rejected (no customer grain). |
| C5 D3 R7 | TikTok CPA = CAC artefact missing (§0, §2, Q3, hook) | **Fixed and audited.** docs/audit.md §3: 7 of 13 campaigns have new_customers = conversions; Q3 and the hook carry the label. The hook holds in the data (Meta: lowest paid CPA 141.86 and highest CAC 268.70 TRY), but it comes from MT03's repeat crediting, and the post must say so. |
| K1 K4 K6 D5 D6 S5 Y2 Y3 Y5 S4 | Undefined P02/P09, R1, BPA, preflight, EGM; paths; tolerances (§0) | **Fixed.** Glossary block with paths and tolerances. |
| K2 S3 Z6 | Phase numbering collides (headings) | **Fixed.** Headings use ANALYSIS.md phase names; one sentence on reconcile-before-EDA. The mapping table (K2) is **declined**. |
| K7 R9 C-M6 T1 | Must-hold vs flag checks mixed; reverse flag missing; `>` renders as a quote (§2) | **Fixed and audited.** Split into must-hold and flags; added "conversions > 0, revenue = 0" (81 rows, all orders returned) and Organic as both channel and objective. |
| D4 Y4 D7 | Success never ties back to the decision (§0) | **Fixed.** Success line: each brief question answered with a 95% interval and a named donor/recipient pair or "no clear winner"; decision labelled illustrative. |
| D3 S7 | "Clicks generated from orders" limit missing (§0) | **Fixed.** In §9 Risks and not claimed. |
| A1 | Kit split keep / rewrite / new (§1.3) | **Fixed.** Listed in Phase 0, with the C-B1 correction (measures_spec exists in Blinkit). |
| R1 | No write allowlist | **Fixed.** §11 Files. |
| R2 | `config.json` mapping | **Fixed** (see C-B3). |
| R3 | Channel sets undefined | **Fixed.** Channel table in §1. |
| R4 R5 | Measure names and visual list | **Fixed.** Name patterns (`Title <Page>`, `So What <Visual>`) and a visual list per page (§6). The full measure table is **declined** in the plan: `measures_spec.py` is the source of truth. |
| R6 | Weeks, matched weeks, comparable objectives, bootstrap settings | **Fixed.** ISO weeks from Monday; complete = 7 days (2025-01-06 to 2025-12-28, 51 weeks); matched weeks = the same week resampled for both channels; comparable objectives = objectives present in every paid channel; bootstrap 2,000 draws, seed 42. |
| R8 | Bridge formula | **Fixed.** Daily averages H1 → H2: volume = Δ spend/day × H1 ROAS; mix = Σ Δ channel share × H1 channel ROAS × H2 spend/day; rate = remainder; adapted from `_cells/05a_rca.py` A3. |
| C-M4 | Tolerance 0 vs 0.5% | **Fixed and built.** Totals equal at 2 dp (`_build/reconcile.py`); KPIs agree to 1e-9 relative. The template's 0.5% check is replaced by `reference_kpis.json`. |
| C-M8 | Deleting 05b breaks `_make_notebooks.py` | **Fixed.** Phase 3 edits `BOOKS` in the same step. |
| T2 T3 T4 T5 | Feature-check wording, open deep dives, overloaded publish line, round cap (§1, §6, §7, §8) | **Fixed.** Rewritten; after export round 3 below 9.5, stop and report to Divit. |
| C8 | QA after the scorecard costs a round (§8) | **Fixed.** Antigravity reruns the notebooks and README numbers before the first export; PDF check after. |

## Nits
- Fixed: C7 (2 dp), Y6/S4 (point to SOURCE.md for hashes), Y8 (9.5/10), Y9/S8 (paid channel funds it), D8 (round cap), A3 (delete 05b), R10 (named test: chi-square on weekday conversion counts), R12 (round-3 rule), R13 (fact columns incl. cogs for the audit only), R14 (licence from the repo LICENSE at the pinned commit; fetch needs Divit's OK), T6 to T8, C-N9 (adapt 05a A3, Wilson CIs on the funnel), C-N10 (BPA through preflight), K13 (Antigravity = QA agent; 3 rounds = cap).
- Declined: K3, K8, K10 (restating the brief; PLAN points to docs/brief.md instead; the channel table covers K10), K9, K11, K12, K14, K15, S6, Y7 (cosmetic or moot after §9 went), Z7 ("pattern library" kept as shared helper measures inside measures_spec.py), Z10 (the estimate is Divit's call; plan names what is cut first).

## Re-review
None run. The skill allows one re-audit per stage. The fixes are edits the reviewers proposed, and the stage reports above are the audit trail.
