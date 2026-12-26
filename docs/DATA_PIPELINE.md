# How the practicum tables were built

## Portfolio V1 · current extension

See the [derived catalog, modeling decisions and limitations](MODELS.md) and [standalone report](../public/index.html). V1 reuses the panel and summaries, adds F149/F151 reference geography, chronological backtests and a hypothetical capacity simulator. As-issued inputs remain unverified. Earlier phase boundaries below describe the historical workflow.

## Focused EDA inputs and outputs

Run `python -m src.focused` after the departure summaries. It reads the private panel and F050/051, without opening raw telemetry. The source audit, WAKE validation and per-trip accumulations are local DuckDB tables. Only grouped results are exported to outputs/tables. See [definitions and validation](PHASE1_NOTES.md).

- schedule_source, schedule_dwell, load_validation and er_clocks audit raw clocks, allocations and occupancy.
- transition_matrix, load_pairs and path_checks reconcile valid adjacent departures and complete paths. er_progress and er_outcomes use the same six-event itinerary.
- sv_summary and sv_detail contain link totals and stratified descriptive comparisons. rw_coverage and rw_severe separate incomplete observations from complete severe trips.
- The report takes raw counts from raw_sources and sample intervals from raw_files. The two earlier dwell split plots remain available in code but are withheld from the narrative. Reuse the original technical outputs for validation only.

## Departure-first report · 2026-12-24

Run `python -m src.departures` on the existing private panel. No external raw files are read. Separate `outputs/tables/dep_*.csv` files preserve the older arrival outputs. The report reads these aggregates, cached source totals, reference file metadata and earlier checks. Plot styles live in `src/graphics.py` and `reports/editorial.css`.

Use event-specific scheduled times. Sort within trip by sequence before taking lags. Never fill missing events or skip over missing visits. Current departure minus previous departure, each relative to its own schedule, equals actual minus planned sailing plus actual minus planned dwell at the current stop. Pair and component denominators differ. See [validation and open questions](PHASE1_NOTES.md).

|Outputs with dep_ prefix|Unit and purpose|
|---|---|
|network, position, route, service, hour, month, season, calendar, stop, sequence, route_hour, distribution|Origin and interior departures. Hour uses each scheduled departure. Negative values are early.|
|events_low, events_high|Adjacent observed departures grouped by route, direction and landing pair. Counts include repeated transitions.|
|split_network, split_route, split_hour, split_segment|Complete departure intervals with current arrival and scheduled clocks.|
|examples, factors|Six-event ER departure paths and adjacent pairs grouped by existing factor bands.|
|checks, extremes|Clock completeness, decomposition errors and treatment of extreme values.|

The diagram and older tables below document the legacy arrival branch. The departure summaries do not reuse its arrival components.

## Phase 1 extension · 2026-12-22

See [measurement notes](PHASE1_NOTES.md) and [run guide](../README.md). All derived paths below are relative to this repository. External IDs remain in the [catalog](../metadata/data_catalog.csv). Keep the local products separate from external aliases.

|Private product|Inputs and transformation|Grain and key|
|---|---|---|
|outputs/tables/raw_files.csv and raw_sources.csv|F001–018, F025–027, F030–047, F050–058, F170–171 through src/profile.py|50 file IDs, 11 source groups|
|processed/panel.parquet|F050–053 trimmed and matched to F114/F118 and F139 through src/prepare.py and src/measures.py|753,489 visits by trip_key and seq. Origin rows lack legacy row_id|
|processed/runs.parquet|Ordered endpoint and path summaries from panel|140,418 trips by trip_key|
|outputs/tables/trip_*, links_*, events_*, factors, stop, examples and sequence_hour|src/eda.py groups visits, links and trips. Cutoffs in config/analysis.toml|See each CSV header for groups and denominators|
|reports/phase1_eda.html|Quarto runs Python on small aggregate tables only|Offline research report|

The schedule identity starts with origin departure and then uses actual minus scheduled arrival. It adds previous excess dwell and excess sailing. The expected identity sums inherited, carried, wait, landside and waterside. Wait is indispensable. A tolerance of 1e-6 minutes handles floating point. Both identities have 595,357 testable links. The remaining 17,714 are documented in pair_checks and residual_checks.

## Original practicum reconstruction


Evidence comes from local code and inspected files. The diagram shows documented transformations. It does not certify that a particular historical run produced every local byte. File IDs resolve through the [catalog](../metadata/data_catalog.csv). Below, M denotes `musa-8010-nycedc/exploratory_code/modeling/`, B denotes `M/associative/build_final_tables_direct.Rmd` and R denotes `musa-8010-nycedc/nyc_ferry_technical_report/technical-report.qmd`. Older scripts refer to other machines. Resolve inputs by alias, never by replaying their hardcoded paths.

```mermaid
flowchart TD
  S["F050-051 stops"] --> J["Full trip key join and clock repair"]
  T["F052-053 trips"] --> J
  J --> L["F116 grouped offsets"]
  J --> D["Expected times, vessel chains and stop lags"]
  L --> D
  A["Monthly AIS and grid"] --> H["F048 hourly landing traffic"]
  A --> G["F124 hourly segment traffic"]
  W["LGA and supplementary weather"] --> U["F063 hourly UTC weather"]
  U --> E["F049 hourly environment"]
  C["F054-058 water and current products"] --> E
  D --> X["Attach scheduled-hour context and retain sequence above zero"]
  H --> X
  E --> X
  X --> P["F118 decomposition"]
  X --> Q["F114 baseline"]
  Q --> Y["Grouped associations via equivalent F128"]
  V["F133 predictive v2"] --> F["Handoff export specified in code"]
  F --> Z["Final RF training script"]
```

F133 is shown separately because the code creating its extra fields was not located. Matching all F114 fields establishes content overlap. It cannot prove which physical copy was used.

## Direct branch

1. **Keys and selection** (B 108–123, 321–440). Stack the two periods separately for stops and trips, normalize headers, dates, nonnegative trip numbers and uppercase route and direction. Collapse trip metadata to modes by date, trip number, route and direction. Left join stops on those four components. Prefer stop vehicle ID with trip fallback. Capacity is numeric text extracted from operating class. The shorter trip_key concatenates YYYYMMDD and integer trip number. Exclude invalid keys and SB on 2024-04-25. Modified service, holidays and weekend dates can all map to WEEKEND. Summer splits after June.
2. **Clocks** (B 224–294, 443–544). Interpret local clocks in America/New_York. For each event, compare scheduled time plus or minus parsed variance seconds with the displayed actual minute. Use matching or nearest truncation, signed variance if the display is absent, then displayed actual as fallback. Keep the distinction between reconstructed and observed precision. The common reference S is scheduled departure when present, otherwise scheduled arrival.
3. **Offsets** (B 480–550). Group by route, direction, season, day type, origin departure band and stop after lookup grouping rules. F116 stores counts and median actual-minus-S offsets separately for arrivals and departures. Add each median to S to get expected times. No training cutoff is evident. These are historical norms.
4. **Vessel links** (B 556–590). Take modal vessel per trip, min/max reference time and terminal arrival residual. Order by scheduled start then trip key within vessel. A known vessel and previous trip with scheduled gap 0–30 minutes inclusive qualify. Carry the positive part of the preceding terminal residual, replacing missing or ineligible values with zero. Increment the chain index only on eligible links. No explicit same-landing or same-day condition is visible. A zero conflates multiple states.
5. **Visit order** (B 590–668). Lag IDs, event times, residuals and passenger fields within trip in sequence order. Onboard is cumulative WAKE boardings less alightings with missing counts treated as zero and negative loads floored at zero. Divide previous onboard by positive capacity. A required arrival missing away from origin or departure missing away from terminal flags the trip and marks that visit onward ineligible. Flags remain in F114.
6. **Context and export** (B 670–784). Shared means multiple routes that day at a stop. Headway uses consecutive previous-stop scheduled times by service day, route, direction and from-stop. Missing or excessive gaps become 31 minutes for turnaround and 91 for headway. Segment IDs concatenate two three-digit stop codes with an underscore. Both AIS endpoints and environment use the previous scheduled stop hour floored in UTC. Display hours return to New York time. Concatenate trip_key and integer sequence for row_id and keep sequence > 0. Recheck uniqueness on any new export.

### Measures already present

|Field|Definition in minutes|
|---|---|
|lateness_vs_original_schedule_min|Actual arrival minus S. S can be a scheduled departure.|
|arrival_delay_min, departure_delay_min|Corresponding actual event minus its median-adjusted expected time.|
|inherited_prev_trip_delay|Eligible positive previous terminal arrival residual, repeated throughout the trip.|
|carried_within_trip_delay|Zero at second visit, then previous arrival residual less inherited delay.|
|upstream_wait|Positive part of previous expected minus actual arrival, zero at second visit.|
|upstream_landside_delay|Previous actual departure minus the later of previous actual and expected arrival, less expected dwell. At second visit use origin departure residual less inherited delay.|
|upstream_waterside_delay|Actual sailing time since previous departure less the corresponding expected interval.|

These terms overlap with the event being explained. Do not assume an additive identity across incomplete visits or interpret a component as a causal effect.

## Auxiliary sources and earlier branches

- `NYC Ferry/weather_data.qmd` 100–125 writes F023/024 from a separate stop left join on date, trip number, vehicle and route. Its weather sections parse LGA observations, aggregate UTC hours and integrate RIEM reports. Lines 373–480 aggregate station products, join by observation hour and compute observed Battery level minus harmonic tide and observed Narrows current minus predicted current. B 162–197 coalesces hour fields, restores missing midnight only between 23 and 01 two hours apart, replaces numeric sentinel codes and groups by UTC hour. F049 includes direction and wind components. F114 retains speed, temperature, visibility, precipitation, observed water/current and anomaly/residual.
- `musa-8010-nycedc/exploratory_code/ais-eda/ais-feature-engineering.qmd` 58–235 uses moving pings (SOG > 0.5), 100 m grid cells and 500 m landing buffers. Distinct MMSI counts per cell-hour are summed across cells and the completed grid fills absent counts with zero. One vessel can occur in multiple cells. The companion `ais-feature-engineering-2.qmd` 109–250 uses 250 m corridors excluding landing buffers. B 142–160 treats landing date/hour as UTC. Segment traffic is absent from F114. Swiftly exploration and the Python CSV preview do not establish a Swiftly join in B.
- R 94–145 and 254–274 use ridership detail for capacity by date, pattern, trip number and stop name. B uses class-derived capacity and stop WAKE counts. R 718–721 and 861 onward reference an absent `stop_level_arrival_decomposition_table_corrected_second_stop.csv` with additional eligibility fields. Historical recovery charts cannot be reproduced by simply renaming F118.
- `musa-8010-nycedc/process_geojson.R` writes simplified app assets and sets landing delay_prob to zero. Raw geometries and route segmentation are better starting points for validation.

## Model lineage and unresolved provenance

**Association.** R 2294–2325 explicitly reads F128. The grouped notebook under M/associative fits linear models for original-clock arrival lateness using five predictor domains and their combination. It fills missing environmental fields within a centered seven-day window by local hour then hour group and drops incomplete model fields. The April comparison F110 contains those six specifications. March F106 contains linear and logistic models with and without prior delay. Simplified, trimmed, reduced and grouped scripts share input names and some output locations. Exact authorship of each coefficient file is uncertain. Treat these as historical fits, including in-sample metrics.

**Prediction.** R 3115–3151 and M/build_prediction_feature_table.Rmd check F133 and export the table unchanged as `final_predictive_feature_table.parquet`. The report chunk disables evaluation. The standalone script also checks for a companion CSV. Neither that source CSV nor the final export was located. F133 contains trip_date, four seven-day passenger/landing traffic lags with match type and source hour, and two segment counts. Matching and fallback logic for those lags remains unverified.

M/train_final_rf_model_clean.Rmd 28–182 reads the final export, selects 25 predictors and labels original-clock arrival lateness >10 minutes, coding missing outcomes as no. This differs from the README departure description. The split uses the maximum date minus 30 days inclusive for test, preceding 30 days for validation and earlier dates for training. The script fits a ranger probability forest on training rows. R 3158–3301 and M/model_selection_report.Rmd use family comparisons, RF/XGB probabilities and feature importance to explain RF selection. The app precomputation script under `musa-8010-nycedc/nyc_ferry_app/src/Rcode/` expects `final_rf_model_workflow.rds`, absent here. F167 is a scenario lookup. No exact fitted-run identity was verified.

**Critical discrepancy.** The report calls segment_hourly_vessel_count_all a seven-day lag. The training list selects that field while F133 separately contains segment_hourly_vessel_count_all_lag_7d. They differ on 494,030 rows including null mismatches. Neither the label nor the suffix establishes availability at forecast time. Recover the builder or verify dated provenance before reuse.

