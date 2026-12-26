# Readiness for delay propagation research

## Portfolio V1 · current extension

See the [derived catalog, modeling decisions and limitations](MODELS.md) and [standalone report](../public/index.html). V1 reuses the panel and summaries, adds F149/F151 reference geography, chronological backtests and a hypothetical capacity simulator. As-issued inputs remain unverified. Earlier phase boundaries below describe the historical workflow.

## Focused Phase 1 evidence

Completed per-trip departure accumulation, ER timing comparison, Stuyvesant Cove initiation, grouped occupancy and Rockaway severe-trip summaries. The evidence supports signed departure changes, but separating avoidable dwell and sailing losses still needs independent timetable information. See [limitations](PHASE1_NOTES.md). Establish independent as-of-time inputs before any forecast. Future association work may consider fixed effects. The present analysis makes no causal estimates.

## Revised report · 2026-12-24

Departure comparisons and adjacent transitions are available from the local panel. Confirm the intended operational OTP event, tolerance and early-departure policy before using this report as an operator scorecard. A prior late departure is an observed state within a trip. It is distinct from the legacy between-trip exposure. See [open issues](PHASE1_NOTES.md). Historical geometry, genuine dwell allowances and assignment verification are still outstanding. No additional phase is authorized.

## Phase 1 update · 2026-12-22

**Completed** · Raw profiling, clock comparisons, origin recovery, calendar labels, endpoint and full-path summaries, directed link transitions, signed component checks, interactive heatmaps and limited factor bands. See [Phase 1 notes](PHASE1_NOTES.md).

**Still unresolved** · Historical landing and route geometry, independent dwell allowances, terminal departure semantics, 383 vessel assignment conflicts, left-behind definitions, missing event mechanisms and actual transmission between trips. The 2026–27 feed was excluded from historical calculations. No geographic attribution or causal mechanism is established. Future prediction would require information cutoffs and rebuilding pooled offsets without future observations.

## Phase 0 assessment retained for reference


This matrix evaluates existing inputs. **Ready** means the fields exist for descriptive work after ordinary quality checks. **Process** requires new joins, definitions or transformations. **External** identifies evidence missing for the stated claim. No proposed variables have been created. See the [inventory](DATA_INVENTORY.md) for file IDs and [pipeline](DATA_PIPELINE.md) for time definitions.

|Question and status|Available evidence and grain|Next processing or additional data|Limit on interpretation|
|---|---|---|---|
|A · Route, direction, landing, time, severity and variability · Ready|F118 visit dates, stop IDs, sequence, actual and expected events, both arrival measures. F114 previous scheduled hour and flags|Choose reference, denominator and missingness policy. Summarize by service date or event hour later. No new source needed.|Previous scheduled hour belongs to the upstream stop. No sequence zero.|
|A · Weekends, season, holidays · Ready for regime, Process for holidays|F118 date and season, F139 daily holiday labels|Join by date and distinguish calendar weekday from operating regime. Verify special schedules for exceptions.|WEEKEND pools modified service and holidays. Only one full calendar year.|
|A · Demand and delay · Ready for lagged load, Process for detail|F114 previous boardings, alightings, onboard, capacity and load factor. F025–027 stop detail|Cross-check F050–053 and reconcile passenger measures, left-behind counts and capacity changes.|Missing counts can be zeros. Demand and dwell can influence each other.|
|A · Weather, wind, tide and currents · Ready for hourly context, Process for direction|F114 scalar observations and residuals. F049/F063 wind direction and components. F054–058 station products|Validate midnight, DST, station units and observation bins. Use scheduled UTC hour for comparable joins. Local flow estimates may require more stations.|Regional conditions cannot establish segment-specific exposure. Realized values are unavailable in advance.|
|B · Stop maps, linked heatmaps and route segments · Process|F118 stops and clocks, F114 directed endpoints, F150/152 points and lines, F136 segments|Create a validated ID and direction crosswalk, check CRS, match rates and route changes. Aggregate by stop, segment and time using consistent denominators.|GTFS F155–164 is later. Obtain historical GTFS or contemporary geometry for period-accurate service claims. Avoid app placeholder scores.|
|B/C · Initiation, accumulation and recovery maps · Process|F118 ordered visits and components, F050–051 origins, same geography as above|Define threshold crossings, first observed delay, incremental gain, cumulative positive increments and recovery before spatial aggregation.|Incomplete histories can hide onset. Displaying the arrival location alone cannot identify the generating segment.|
|C · Within-trip progression · Ready for recorded components, Process for differences|F118 arrival residual, upstream wait, land/water components and carried delay. F114 flags and headway|Use ordered visits to derive previous-stop residual and signed changes. Check gaps, skipped calls and terminal rules. Restore origin departure from stop clocks using B rules.|Carried delay subtracts inheritance. It is not a raw previous-stop lag. Consecutive retained rows may span missing events.|
|C · Between-trip inheritance and turnaround · Ready for proxy, Process for pairs|F114 chain index and planned gap, F118 inherited amount, F050–053 vehicle, block, terminal and origin events. Swiftly for checks|Reconstruct predecessor IDs and actual gaps, check landing continuity, swaps, cancelled trips, ties and overnight service. Obtain dispatch or deadhead logs if ambiguous.|Zero includes missing and ineligible links. Gap 31 is a sentinel. A scheduled pair alone cannot establish actual transfer or causality.|
|D · Stop and route effects, structure and calendar · Process|F114 endpoints, direction, terminal/shared flags, sequence, expected sailing time, headway, capacity. F139 calendar|Specify effects and unseen-level handling. Verify plans and assignments as of issuance. Obtain historical schedules if needed.|Full-day shared flags, pooled offsets and actual vessel chains may reveal later events.|
|D · Demand, traffic, environment, lags and differences · Process / External for advance forecasts|F133 weekly lags and match metadata, F048/124 hourly traffic, F054–058 station products, F118 earlier events, F135 benchmark|Recover lag builder, check source dates and cutoffs, distinguish nowcasting from advance forecasting. Obtain archived issue-time weather forecasts, assignment snapshots and observation latency where needed.|The two segment counts disagree. Full-hour traffic, actual passenger counts, residuals and contemporaneous delay terms can leak outcomes. Harmonic predictions need vintage checks.|

## Before any future model comparison

1. Choose the event and clock. Distinguish arrival versus departure, scheduled versus median-adjusted time, and advance versus en-route predictions. Explicitly handle the 13,480 absent arrival labels.
2. Split chronologically before estimating offsets, imputations or pooled traffic profiles. Check vessel-chain overlap and feature timestamps against each forecast origin. Centered historical imputation uses future dates.
3. Preserve incomplete and cancelled service indicators for audit. A downstream eligibility flag may reveal future failures. Use realized components only for retrospective attribution or once observed.
4. Record any changes to the legacy target and cohort before comparing against F135. For public release, review aggregation, small cells, operator permissions and free-text exposure separately.

