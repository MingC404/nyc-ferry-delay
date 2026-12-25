# Phase 1 audit notes · 2026-12-22

## Departure-first revision · 2026-12-24

The analytical report uses **departure schedule delay** as a provisional measure. An observation is one origin or intermediate stop with both departure clocks. Delay is actual departure less scheduled departure. The late shares use strict >5 and >10 minutes. Early events retain their sign. The complement of the late share includes early departures and should not be presented as an agreed operator OTP. A route with more calls gets more observations per trip. Hour means scheduled local departure hour at the measured stop. Tables from the previous version still group by origin hour.

### Why this remains a research definition

All sources below are in the external practicum tree.

- `from drive/NYC Ferry Scope - 2026.docx` names ArrivalTimeVariance for stop-level performance and an arrival variance forecast. `Client Meeting Notes.docx` indicates concern around ten and twenty minutes, with under five acceptable. Neither establishes a single signed departure OTP rule, early limit, missing-event policy and denominator for this report. The kickoff agenda supplies no such formula.
- `musa-8010-nycedc/nyc_ferry_technical_report/technical-report.qmd` lines 46–55 use actual minus scheduled arrival, >5 delayed and >10 excessive. Lines 231–239 separately flag departures earlier than −1 minute. The Swiftly section around 1805 uses schedule adherence, distinguishing early, late and excessively late. These populations are distinct.
- The practicum README line 11 calls the forecast a departure classifier. The direct builder line 541 instead uses actual **arrival** less a departure-first reference time. The grouped associative script line 46 uses that outcome. The final RF script lines 107–111 thresholds it at >10 and maps missing to no. Do not reuse either label as departure delay. F172 describes a trip departure flag without an operational formula. Final OTP selection awaits owner confirmation.

### Record reconciliation and unresolved issues

|Dataset|Raw|Retained|Retention|
|---|---:|---:|---:|
|Trip records|140,506|140,436|99.95%|
|Stop visits|753,951|753,489|99.94%|

The old selection removes 11 trip records and 96 visits with negative trip numbers. Their business meaning remains unresolved. Another 59 trip records and 366 visits on South Brooklyn on 2024-04-25 were excluded for a known schedule mismatch according to technical report line 82. The underlying cause is undocumented. Eighteen remaining trip records have no matching stops. Their disposition and the 383 trip-level vessel conflicts are unresolved. The panel contains 140,418 distinct matched trips, including one origin row each. The 2026–27 GTFS feed cannot validate 2024–25 patterns. The overview counts F155–164 plus F136, F150 and F152 as heterogeneous rows and features. GIS vintage is unconfirmed.

|Position|Visits|Missing scheduled arrival|Missing scheduled departure|Missing displayed arrival|Missing displayed departure|Arrival mismatches|Departure mismatches|
|---|---:|---:|---:|---:|---:|---:|---:|
|Origin|140,418|140,418|0|140,418|3,469|N/A|N/A|
|Interior|472,653|0|0|10,582|8,678|0|0|
|Terminal|140,418|34|0|2,898|12,437|0|0|

New York wall clocks use event-specific scheduled references. Apply the absolute variance in both directions, match the displayed minute, then choose the nearer candidate with a positive tie break. Use signed variance when no displayed time exists and the displayed event when variance is unavailable. This refines 90,089 origin departures. The legacy direct export has no origin events for comparison. Terminal departures precede arrival in 102,525 rows. Their business meaning remains unresolved. All terminal departure timestamps stay in the audit panel and are excluded from departure and dwell measures.

The builder marks 6,943 trips incomplete if any non-origin arrival or non-terminal departure is missing. The first such visit and all later visits are flagged. The EDA uses observable events and valid adjacent pairs without dropping entire flagged trips. Missing stops are never bridged. The older path summaries require every link. The ER illustrations require all six departure events and make no claim of complete arrival histories.

The original 11 absolute deviations over 60 minutes comprise six origin departures and five intermediate arrivals. The six remain in departure EDA. The five enter the original arrival-link checks. Four of those visits also have an observed departure, measured separately. There are 13 departures over an hour in absolute value across the revised sample. No outlier filter was added. Their causes remain unresolved.

### Paired clocks and exclusions

- Departure change equals excess sailing into the current stop plus **current** excess dwell. Of 472,653 possible pairs, 8,678 lack the current departure and 2,099 more lack the previous one. The 461,876 pairs with both endpoints support transition rates. Another 1,629 lack the intermediate arrival needed to split time. Across 460,247 complete decompositions, median, 95th percentile and maximum absolute errors are 4.44e−16, 1.33e−15 and 7.11e−15 minutes. No error exceeds 1e−6 minutes.
- Arrival change uses **previous** excess dwell plus sailing. The first sailing starts at origin departure with zero preceding dwell. The independent historical residual identity is inherited + carried + wait + landside + waterside. Both checks pass on 595,357 links. The residual components retain the legacy definitions in [lineage](DATA_PIPELINE.md). Neither split is a causal attribution.
- The predecessor denominator for a new crossing is delay ≤ cutoff. Persistence and recovery condition on a preceding value > cutoff. One trip can cross the threshold several times. Paths and occupancy groups describe observed outcomes, with no prediction cohort. Previous occupancy is estimated from WAKE flows and class capacity. The report shows bands below 100% with at least 500 pairs. The technical table keeps finite higher ratios. All report charts receive aggregates only.

The original notes below describe the arrival-focused baseline retained for comparison.

## Sources and coverage

The 50 selected files contain 170,622,809 rows across different units. This is an inventory count. It does not represent independent events. See `outputs/tables/raw_sources.csv` for totals and `raw_files.csv` for per-file counts, observed time bounds, missingness and sampled gaps. The private profile cache contains identifier sets solely for computing distinct unions.

- F001–018 use MMSI strings and BaseDateTime in 2024, then mmsi and base_date_time in 2025. Latitude and longitude change names and positions. F030–047 use nested Swiftly column names. Numeric parsing, global bounds and timestamp availability were checked. No timezone conversion or identity matching is implied. The 100,000-row prefix checks same-ID time ties, not exact full-row duplicates. Sample intervals cannot describe a continuous trajectory.
- F050–053 use US date strings, integer trip numbers, route/direction, vehicle and block strings. Trip IDs in raw_sources count distinct number tokens, including invalid negatives. Distinct full keys are in selection.csv. F025–027 have 917 missing vessel IDs. Passenger records and stop records do not have a verified one-to-one relationship.
- F170–171 are station reports, including observations after the study end. F054–058 separate Battery and Narrows observations from predictions. No new time alignment was fitted. Factor summaries use existing F114 fields. The source dictionary F172 explicitly discourages the trip-level weather columns.
- F139 supplies project schedule season and service day for analysis. Its HOLIDAY category is a project convention. It need not equal the federal calendar. The precomputed expected offsets still use the old grouped rules.

## Measurement conventions

Times in the private panel are New York wall clocks. The script converts typed legacy timestamps and compares reconstructed stop clocks. Sequence zero uses raw departure plus the variance sign rule. Both vessel fields and block fields are retained. The short key is unique at trip grain for these data only. The 383 vessel disagreement trips need review before vessel research. No new chain was built.

- `sa, sd, aa, ad` are scheduled and actual arrivals and departures. `ea, ed` are expected times. `arr, dep` use their respective schedules. `delay` is departure deviation at sequence zero, arrival deviation elsewhere. Terminal departure is stored solely for audit. A blank origin arrival is structural.
- `increment` uses adjacent events on that clock. A first leg starts at origin departure. Subsequent links include the previous dwell and sailing. Pair counts use the first applicable exclusion. Complete sequences require every pair. The 34 missing scheduled arrivals also lack actual arrival. No schedule substitution was applied.
- `residual` uses expected arrival. Inherited exposure is the existing proxy. The script checks constancy, nonnegativity, gap and chain-index consistency, without recreating predecessors. Wait must enter the identity with positive sign. Carry, land and water are additionally checked where predecessor residuals exist. The first departure expectation cannot be independently verified from F118.
- All 595,357 testable pairs satisfy both identities to 1e-6 minutes. Residual and schedule omissions have different reason hierarchies. See errors.csv, residual_checks.csv and pair_checks.csv. Clock ordering, extremes and nonfinite weather are recorded in integrity.csv. No missing arrival was labeled on time.
- Trip summaries use observed endpoints for OTP, pairs for net change and complete paths for peak, positive accumulation and negative recovery. Peak is signed. Hour means scheduled origin hour. Lower/upper thresholds use strict exceedance. Events use transitions, allowing re-entry. Absence of an upstream event is excluded from the risk set.
- New late finish and recovery examples select outcomes for descriptive illustrations. No predictive cohort was created. No report figure contains raw passenger, vessel or trip rows. Cells with limited data remain in private tables. Chart-specific aggregation and cutoffs are documented in the report.

## Factors and next decisions

The dictionary describes trip class as potentially changing with operation or staffing. F114 derives capacity from class. WAKE flows and cumulative onboard are inherited from the old builder, including zero fills. Occupancy is prior onboard divided by positive class capacity. There are 199 non-origin records above one. Treat high ratios as review signals. Left_Behind and lbr exist in distinct files. Their equivalence, counting method and relation to demand have not been established. No queue, denied-boarding rate or new pressure feature was created.

The leading follow-up is the timetable allocation and role of Sunset Park/BAT on RW, then ER southbound. Test whether the route pattern persists with historical geometry, actual vessel assignment and separate dwell allowance. Preserve negative values and avoid attributing exposure directly to a predecessor. Further analysis requires a new instruction.
