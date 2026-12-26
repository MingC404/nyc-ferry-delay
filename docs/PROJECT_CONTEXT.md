# NYC Ferry research handoff

## Portfolio V1 · current extension

See the [derived catalog, modeling decisions and limitations](MODELS.md) and [standalone report](../public/index.html). V1 reuses the panel and summaries, adds F149/F151 reference geography, chronological backtests and a hypothetical capacity simulator. As-issued inputs remain unverified. Earlier phase boundaries below describe the historical workflow.

## Current Phase 1 focus

See [focused EDA](PHASE1_NOTES.md) and [report](../reports/phase1_eda.qmd). Reuse existing summaries and `src/focused.py`. The headline grid reports source volume. Departure-delay comparisons use 600,924 observed departures and transition rates use 461,876 adjacent pairs. There are 135,565 complete departure paths. These criteria differ from the 133,475 complete mixed-event paths in the older report.

No independent scheduled dwell allowance could be verified. At Stuyvesant Cove both proximity to the five-minute threshold and large increments merit attention. On RW, most severe complete trips started severe. All three cases are descriptive. Route, stop and time fixed effects are potential future tools. No model, operational recommendation or publication is authorized by this revision.

## Current report · 2026-12-24

Use the [revised report](../reports/phase1_eda.qmd) and [metric decision log](PHASE1_NOTES.md). Departure schedule delay is provisional pending confirmation. The original client scope emphasizes arrival variance. Treat the older terminal ranking below as a secondary comparison. This revision stops at descriptive EDA.

Of 600,924 timed departures, 111,953 exceeded five minutes and 26,977 exceeded ten. ER and SV lead at five minutes. RW leads at ten. ER southbound at East 34th Street, subsequent recovery near North Williamsburg and SV northbound to Stuyvesant Cove merit scrutiny. The departure decomposition closes on 460,247 links. Zero scheduled dwell prevents causal attribution.

## Earlier terminal-focused baseline

**Phase 1 complete · 2026-12-22.** Read the [Phase 1 notes](PHASE1_NOTES.md), [run guide](../README.md) and [report source](../reports/phase1_eda.qmd). The standalone HTML is local. The project stages are data preparation, EDA, associative modeling, predictive modeling and operational decision support. Only the first two have been authorized. Pause here pending the next research decision.

The private panel restores 140,418 origin departures as rows, including missing clocks. Of 137,520 observed finishes, 16.79% exceed five minutes and 4.12% exceed ten. Across 133,475 complete paths, mean positive changes of 4.71 minutes and recovery of −5.21 yield −0.50 net. Both identities pass on 595,357 links. Do not omit wait. Historical exposure correlates with late finishes but its realized contribution is unresolved.

The recommended follow-up is RW afternoon departures through Sunset Park/BAT. Compare ER southbound and check whether zero scheduled dwell and terminal timestamp conventions drive the apparent changes. No historical geometry has been verified. No models, trajectories or publication were authorized.

## Phase 0 archive


**Phase 0 complete · 2026-12-15**. The Penn practicum for NYC Ferry / NYCEDC studied service reliability through historical associations, advance delay classification and an app. The new research question is where delays originate, grow, pass between vessel trips and recover. A public research site is a future goal. This phase only inspected existing material and documented it.

## Resume here

1. Read [inventory](DATA_INVENTORY.md) and use the ignored local YAML. Start with `decomposition` (F118), then `baseline` (F114) for context, passengers, eligibility and conditions. Both cover 2024-01-01 through 2025-06-30. Use the verified one-to-one row ID and check trip and sequence. The direct bundle keeps both tables and the offset lookup together.
2. Read [pipeline](DATA_PIPELINE.md) before choosing a delay measure. The arrival residual and original-clock lateness have different reference times. The published project narrative also uses a departure description. Keep those questions separate.
3. Review [readiness](DATA_READINESS.md) before expanding the scope. F050–053 restore origin and vessel evidence. F139 preserves holiday labels. F133 is the predictive handoff source. Historical coefficients and RF/XGB scores are references.

## Decisions for the next phase

After authorization, first choose the time reference, missing-event policy and prediction horizon. Reconcile vessel assignments, sequence zero and trip links before attributing inherited delay. Validate historical geography and feature availability before mapping or forecasting. Seek historical feed snapshots, dispatch records and archived forecasts where needed. Confirm data-release rights and disclosure controls before any public output.

No new features, statistical results, fitted models or site were produced. No external data were relocated. The audit requires no approval to close. Reproducing the old model exactly would require the missing lag construction and model artifacts described in the pipeline.

