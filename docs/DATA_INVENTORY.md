# Inventory of practicum data

## Portfolio V1 · current extension

See the [derived catalog, modeling decisions and limitations](MODELS.md) and [standalone report](../public/index.html). V1 reuses the panel and summaries, adds F149/F151 reference geography, chronological backtests and a hypothetical capacity simulator. As-issued inputs remain unverified. Earlier phase boundaries below describe the historical workflow.

## Phase 1 supplement · 2026-12-22

The 36 primary telemetry files now have parsed row counts and observed timestamp bounds in the catalog. Only cadence diagnostics use prefix samples. The shorter pennShare copies were not reprofiled. The 50 selected raw files total 29,367,213,884 bytes. See [Phase 1 notes](PHASE1_NOTES.md) for coverage and [lineage](DATA_PIPELINE.md) for the private derived products.

## Phase 0 inventory


**Start with F118 for timestamps and delay components, then F114 for operational context.** Both have 613,071 nonzero-sequence visits across 140,418 trip keys from 2024-01-01 through 2025-06-30. Observed route codes are AS, ER, GI, RR, RW, SB, SG and SV. Code coverage alone does not establish continuous service.

## Locating files

[Catalog](../metadata/data_catalog.csv) lists 172 files with exact byte sizes, schemas, coverage, candidate keys, inspection method, limitations and rationale. Join each relative path to `data_root` from `config/data_paths.local.yaml`. The ignored `metadata/data_catalog.local.csv` also gives every absolute path on the audited machine. Regenerate absolute paths if the root changes. [Example YAML](../config/data_paths.example.yaml) contains the same 27 aliases. Paths below are relative to that external root.

|Priority and alias|Path|Rows × columns|Bytes|
|---|---|---:|---:|
|P1 decomposition F118|`direct_pipeline_final_20260327/stop_level_arrival_decomposition_table_final_direct.parquet`|613,071 × 27|34,838,023|
|P1 baseline F114|`direct_pipeline_final_20260327/baseline_modeling_table_final_direct.parquet`|613,071 × 42|16,089,650|
|P2 expected_offsets F116|`direct_pipeline_final_20260327/lookup.parquet`|3,062 × 10|19,996|
|P2 prediction_v2 F133|`musa-8010-nycedc/exploratory_code/modeling/baseline_prediction_table_stop_level_v2.parquet`|613,071 × 57|20,930,084|

**Verified version comparison.** F128, F129 and F131 under `musa-8010-nycedc/exploratory_code/modeling/associative/` have different SHA-256 hashes from F114, F116 and F118 respectively. Full null-aware comparisons by row ID or six lookup dimensions found identical values and matching schemas. Retain the report copies as P3 provenance. The parallel CSVs F113/115/117 have matching dimensions by physical lines and headers. Prefer Parquet for typed IDs, dates and time zones. CSV value equality was not tested.

F114 and F118 agree on every shared field. Both `row_id` and the pair (`trip_key`, `stop_sequence`) are unique in each, with complete overlap. F133 also has unique keys and matches F114 on all 42 shared fields by row ID, with some type differences such as integer scheduled hour versus double. Its 15 additions support prediction review. It lacks the detailed clocks in F118. F116 has one row per route, direction, grouped season, day type, departure band and stop.

**Quality checks.** F118 has 599,591 observed arrival timestamps and 591,956 non-null departure delays. There are 13,480 missing arrival outcomes. F114 flags 25,855 rows as ineligible from an incomplete trip, including downstream visits. Temperature is missing on 373 rows and upstream AIS count on 107. Keep structural terminal missingness distinct from failures. Neither P1 table preserves vessel ID, the previous trip key or sequence zero.

## Supporting and reference sources

P2 supports extensions or validation. P3 supplies provenance, reconstruction inputs or historical benchmarks. P4 preserves alternate exports, incomplete series and earlier experiments. File IDs below index the catalog.

|Files|Grain and scope|Decision and evidence|
|---|---|---|
|F048–053 under `data-selected/NYCF_data_compiled/trip_data/`|Direct inputs, including stop visits (505,528 + 248,423 rows, 27 columns) and trips (94,380 × 36 and 46,126 × 37) for 2024 and Jan–Jun 2025|P2. Both stop files span sequence 0–7. Retain actual and scheduled arrival/departure, variance, WAKE counts, vehicle, block, status and class. Stop headers have an unnamed field. Trip headers repeat Op Class match and 2025 adds a blank field. Restrict notes.|
|F025–027, F172|Three half-years of ridership detail, 312,025 / 326,208 / 323,657 rows × 15. Workbook dictionary covers A1:E37|P2 passengers, P3 definitions. Reconcile Date1, Trip_ID, Route, Direction and Stop_Sequence with visits before using Original_ON/OFF, capacity or Left_Behind.|
|F001–018, F030–047|18 monthly AIS and 18 Swiftly GPS files by filename. MMSI/time/coordinates and vehicle/time/assignment respectively|P3 raw verification. Moving traffic and assignment evidence serve different purposes. No verified MMSI to fleet crosswalk.|
|F048, F119–124, F126, F136|485,736 landing-hours × 5 and 1,339,056 segment-hours × 4 across the study dates. Grid, 124 segment geometries, two June samples and pooled profiles|P2 F048/124/136 for joins. F122 matches F048 byte for byte. Keep other profiles/samples as P3. Check segment encoding and repeated vessel counts.|
|F049, F054–060, F063, F170–171|13,124 hourly environment rows × 24 and weather rows × 14. LGA reports through 2025-08-27. Battery levels and Narrows currents at nominal six-minute grain|P2 hourly and station series, P3 reports and NOAA metadata. F049 matches F021 by hash. Both time fields are missing together on 547 rows. F063 has parseable UTC dates. OFS starts Jan 2, 2024. Current observations have fewer rows than predictions. Check datum, units, gaps and time conventions.|
|F139, F125|547 distinct service dates each, same three columns and identical parsed records|P2. Prefer the shared calendar F139. Both distinguish HOLIDAY, WEEKEND and WEEKDAY. Validate against historical exceptions.|
|F140–146, F149–153, F155–164|Landing points, route lines, contextual polygons and GTFS trips, shapes, stops, stop times, routes and calendar|P2 network layers, P3 context. Raw 50 landings and 23 routes become 25 and 19 processed features. Processed delay_prob is a placeholder. GTFS declares 2026-03-16 through 2027-12-31 with no calendar_dates records. Historical applicability unverified.|
|F102–112, F130, F132, F134–135, F154, F167|Model summaries, coefficients, imputation logs, associations, family comparison, importance, 38,672 test scores × 9 (2025-05-31 through 2025-06-30), app loads and scenario scores|P3 benchmarks except earlier March screens P4. Test scores lack row_id. App scenario scores are distinct from observed test predictions.|

## Lower-priority branches and scope

- F065–101 in `data-selected/pennShare` end in March 2025 by parsed dates or monthly names. Hashes confirm matching 2024 passenger, trip and stop files where recorded. F028–029 also duplicate F050–051. Large telemetry duplicates were not assumed byte-identical.
- F019–020, F023–024, F061–062 and F148 are earlier local-time or merged alternatives. F019 repeats hour_ny three times. F023 has about 854,875 data lines × 60 and a suspect date sample. Check join expansion before reuse. F137 has about 753,566 lines × 17 without the direct timing detail. Preserve parallel RDS files and ZIPs as references. F165–166 and F168–169 match the four GeoJSON source copies by hash.
- `NYC Ferry/` holds weather work and presentations. The top-level `data_raw/` weather directories contained no files. `from drive/` holds scope, meetings and stop EDA. `musa-8010-nycedc/` contains the report, exploratory code, spatial files and app. The root also includes the dictionary and presentation. Course exports and certificates are outside the operational pipeline.

## Inspection limits

Recursive file discovery excluded the new repository from source data. The registry omits Git and editor internals, rendered pages, package files, shapefile sidecars and non-data documents. No Jupyter notebooks were located. R Markdown, Quarto, R and Python sources were read selectively. No old pipeline was executed.

Parquet types are DuckDB logical types. CSV and GTFS headers are literal with sampled type hints from up to 128 records. A question mark means no usable sample. Preserve identifiers as strings regardless of inferred type. Parsed counts and date extrema use streamed columns. Physical line counts exclude the header and may include embedded newlines. The original monthly telemetry assessment used samples and filenames. See the Phase 1 supplement for the revised coverage. Blank counts are unknown. GeoJSON uses feature lines and first-feature properties, shapefiles use DBF headers, JSON uses prefixes and RDS files were not deserialized. Hashes are selective. Spatial scope is inferred unless directly verified. See [pipeline](DATA_PIPELINE.md) and [readiness](DATA_READINESS.md).

