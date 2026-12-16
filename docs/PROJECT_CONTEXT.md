# NYC Ferry research handoff

**Phase 0 complete · 2026-12-15**. The Penn practicum for NYC Ferry / NYCEDC studied service reliability through historical associations, advance delay classification and an app. The new research question is where delays originate, grow, pass between vessel trips and recover. A public research site is a future goal. This phase only inspected existing material and documented it.

## Resume here

1. Read [inventory](DATA_INVENTORY.md) and use the ignored local YAML. Start with `decomposition` (F118), then `baseline` (F114) for context, passengers, eligibility and conditions. Both cover 2024-01-01 through 2025-06-30. Use the verified one-to-one row ID and check trip and sequence. The direct bundle keeps both tables and the offset lookup together.
2. Read [pipeline](DATA_PIPELINE.md) before choosing a delay measure. The arrival residual and original-clock lateness have different reference times. The published project narrative also uses a departure description. Keep those questions separate.
3. Review [readiness](DATA_READINESS.md) before expanding the scope. F050–053 restore origin and vessel evidence. F139 preserves holiday labels. F133 is the predictive handoff source. Historical coefficients and RF/XGB scores are references.

## Decisions for the next phase

After authorization, first choose the time reference, missing-event policy and prediction horizon. Reconcile vessel assignments, sequence zero and trip links before attributing inherited delay. Validate historical geography and feature availability before mapping or forecasting. Seek historical feed snapshots, dispatch records and archived forecasts where needed. Confirm data-release rights and disclosure controls before any public output.

No new features, statistical results, fitted models or site were produced. No external data were relocated. The audit requires no approval to close. Reproducing the old model exactly would require the missing lag construction and model artifacts described in the pipeline.
