# EGM Stage 5: Initial Zoom Out Review of docs/PLAN.md (2026-12-10)

Reviewers: egm-zoom-out (zoom-out-standard), egm-inventive-catalyst (Mode: REVIEW). Goldfish context: docs/brief.md,
docs/kickoff.md, docs/dataset_shortlist.md, data/SOURCE.md, powerbi-modelling-mcp/docs/ANALYSIS.md.

## Zoom Out (verdict: not yet; 5 Major, 5 Nit)
- Z1 Major: §5 P09 cases "Tested by `check_measures.py`". That script only checks TMDL statically and never runs DAX under a filter context; preflight checks layout, not runtime text. Fix: run the cases as live DAX queries against Desktop and compare them with pandas; replace "≤ 2 lines at width" with a character cap asserted on the returned strings.
- Z2 Major: the status says "waiting for Divit's dataset pick", but the file was downloaded (data/SOURCE.md). §9 is dead and Phase 0 step 2 is done. The TikTok new_customers = conversions artefact is missing from the audit and from Q3. Fix: update the status, delete §9 and add the artefact.
- Z3 Major: there is no single path for clean data into the model; notebook and prepare.py could both clean. Fix: one sentence naming one writer of data/clean/ and one reader.
- Z4 Major: Dim Campaign + Dim Channel duplicates channel; `ALLSELECTED` over Dim Channel gives a campaign row a 100% share. Fix: one Dim Campaign with channel, paid flag and sort order; set the share denominator per peer level.
- Z5 Major: Budget shift "field parameters or what-if" is undecided, and field parameters are the wrong tool. Fix: two disconnected channel tables (Donor, Recipient) with SELECTEDVALUE, plus a numeric what-if.
- Z6 Nit: phase numbers differ from ANALYSIS.md; say once that reconcile runs before EDA.
- Z7 Nit: "pattern library" is too abstract; use one measure per chart in measures_spec.py with shared helper measures.
- Z8 Nit: forecast and log fit on synthetic data may only recover the generator; keep the template minimum and check whether returns are constant by design.
- Z9 Nit: "copy `_build` kit from BlinkitSales" would carry Blinkit-specific files; list the generic files.
- Z10 Nit: "3–4 sessions" looks optimistic; name what gets cut or raise it.

## Inventive Catalyst (6 Major, 4 Nit)
- C1 Major: "comparison on every KPI card" vs a single year of data: the default view shows "No comparable period". Fix: an explicit comparison choice (H2 vs H1 by default, as in the revenue bridge) in a disconnected table.
- C2 Major: Budget shift picker method and phase order: the break-even line needs the marginal return from §6, which runs after the report. Fix: compute per-channel return parameters in a notebook first and load them as a small reconciled table; disconnected donor/recipient tables; what-if for sensitivity.
- C3 Major: "per-arm n stated as 'needs market-level variance'" drops the kickoff's sample-size deliverable. Fix: per-arm n as a function of the market-level CV and MDE (alpha 0.05, power 0.8), labelled illustrative.
- C4 Major: share denominators include Organic (zero spend), which widens the revenue-vs-spend share gaps. Fix: the paid-peer denominator (paid flag) and Email/Organic shown separately; a test case with Organic selected.
- C5 Major: TikTok CPA = CAC by construction undermines Q3 and the LinkedIn hook. Fix: an audit decision, Q3 marks TikTok, and the hook is checked against reconciled numbers.
- C6 Major: dynamic commentary length cannot be checked by preflight. Fix: a character budget at build time and a shorter fallback, asserted per case including the longest campaign name.
- C7 Nit: "tolerance 0" on float sums is fragile; round to 2 dp (source precision) before comparing.
- C8 Nit: Antigravity QA after the scorecard costs an export round; run the notebook/README checks before export.
- C9 Nit: present the forecast as a backtest diagnostic of the simulation, not a forecast.
- C10 Nit: the status is out of date; make `data/LICENSE_source.txt` an explicit Phase 0 check.

No false compromise detected beyond the items above.
