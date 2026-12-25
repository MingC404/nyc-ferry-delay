# Phase 1 audit notes · 2026-12-22

## Focused Phase 1 review

The portfolio report now draws on `src/focused.py`. The main screen uses original scheduled departure delay, with scheduled arrivals as a secondary measure. Expected-time residuals remain available for sensitivity checks and anomaly detection. A future association study could estimate route, stop and time-group fixed effects to adjust comparisons. This would model differences in groups, whereas offset subtraction changes the reference for an event. No effects were estimated. Forecast baselines would require training-only history available before each forecast.

### What the overview counts

The four headline metrics use Trips, Stops and Ridership in raw_sources.csv and the inclusive count of months from the stop series. Counts round down to the nearest 10,000. No round-down is used for analysis denominators. The source table carries exact counts, decimal file sizes and reference-layer metadata. Monthly telemetry profiles use valid time and ID pairs within a file, taking the first 100,000 projected rows and sorting by time separately within ID. The range is across 18 monthly medians. AIS spans 70 to 93 seconds and Swiftly spans 5 to 30 seconds. Repeated timestamps, sampling boundaries, long gaps and distinct logging regimes prevent interpreting these as fixed reporting intervals. No telemetry was rescanned. The report uses existing hourly landing counts. No raw tracks were fitted to a model.

### Schedule allocation and East River

The two raw F050–051 stop exports were checked against the existing sample rules. For every one of 472,653 retained intermediate stops the two scheduled strings match. The panel independently yields 100% zero minutes, 0% positive, 0% negative and 0% missing across all route, direction, landing and season groups. See schedule_source.csv and schedule_dwell.csv. The excluded April SB series contains differing clocks, so this finding applies only to retained observations.

F172 defines separate scheduled trip start and end fields. It does not establish separate stop dwell allowances. Neither the local scope nor the meeting notes confirms one. The original R builder prefers scheduled departure for the shared reference. That implementation choice cannot establish the operator's intended meaning of the shared minute. No later GTFS reference was used as historical proof. The 102,525 terminal clock reversals remain unresolved. Terminal departures are excluded. The archived dwell/sailing formulas and summaries remain available for algebra checks only.

er_clocks.csv compares southbound ER using actual and scheduled arrivals and departures. Means require a previous departure, focal arrival and departure and following departure. Arrival and departure columns are deviations. Dwell and sailing columns are elapsed minutes. The Hunters Point South to East 34th Street sample has 15,875 observations, with mean recorded sailing of 3.13 minutes against a 7.94 minute scheduled interval and 5.65 minutes of actual dwell. For Greenpoint to North Williamsburg (16,073 observations), corresponding means are 3.27, 8.46 and 4.04. These are not independent time budgets. The alternate Long Island City origin is separated. Pairwise and full-path denominators differ.

### Departure pairs and complete paths

Window order is by stop sequence within trip. Before taking differences, keep the missing rows in that order. Only adjacent timed departures qualify. At >5 minutes the two row denominators are 375,608 normal starts and 86,268 delayed starts. Stability, initiation, recovery and persistence count 348,544, 27,064, 20,681 and 65,587 pairs respectively. Each valid pair has one state transition. An initiation can recur within a trip.

For the cumulative summaries require one valid departure at every nonterminal sequence from zero through the last departure with no gaps or duplicates. There are 135,565 eligible paths, 591,777 departure observations. At origin only the initial delay exists, with zero cumulative additions and recovery. On each later leg the signed change is current minus prior departure delay. Accumulate its positive part and the positive part of its negative separately before averaging. Initial plus cumulative additions less cumulative recovery reconstructs every current delay within 7.11e−15 minutes. An increase from an early departure toward zero still counts as a positive change. Recovery need not imply a return within tolerance.

For ER southbound the revised profile requires a Hunters Point South origin and the same six departures ending at Dumbo. The full cohort numbers 15,840. The three illustrative groups are late at origin and even later at last departure (767), normal then late (846), and late then normal (2,377). Other outcomes are retained for cumulative means. The old dep_examples table includes a second origin and is superseded for these figures.

### Previous load and Stuyvesant Cove

F114 uses lagged estimated onboard after the previous stop, calculated from cumulative WAKE boardings less alightings. Thirteen missing boarding values and 15 missing alighting values become zero. Negative cumulative balances at 96 visits are floored at zero after summation. The raw reconstruction matches all lagged values. Capacity comes from the numeric part of modal operating class. Nonpositive or missing capacity would make occupancy undefined. None was found among retained non-origin rows. This proxy is not a direct sensor reading. Across 461,876 departure pairs there are 5,331 ratios exactly one and 169 over one. They remain separate in load_pairs.csv. Above-capacity values need validation. The chart restricts its comparison to ratios at or below one. Band endpoints use an inclusive lower limit and exclusive upper limit. Conditional means and denominators are available separately by prior state.

sv_detail.csv covers 9,471 adjacent northbound Wall Street to Stuyvesant Cove pairs. Median prior delay is 2.23 minutes with quartiles 1.73 and 3.25. Among 8,366 normal starts, 2,020 became delayed. The 4–5 group excludes four and includes five. Nine early starts remain in totals. Among new delays, 63 increased by at most one minute and 1,305 by more than three. Periods use the second scheduled departure hour. The passenger and weather summaries use the previous stop. Rain-positive pairs had 160 initiations in 733 at risk versus 1,859 in 7,629 dry pairs. The 0–3 and 3–6 m/s wind bands had rates of 25.0% and 25.4%. The prior landing traffic index bands of 50–<75, 75–<100 and 100–<125 had rates of 18.1%, 22.6% and 32.3%. These are descriptive, unadjusted hourly proxies with incomplete coverage. The index sums grid counts and may count a vessel more than once. Small groups stay private.

### Rockaway

Severe means at least one departure strictly over ten minutes. Of 16,532 trips, 15,808 have both departures, 232 have one and 492 have none. Fifty-eight trips with one observation have an observed severe departure but cannot support an origin-to-last comparison. Of 1,225 severe complete paths, 987 started severe and 238 first exceeded ten at Sunset Park. In the first group, 836 remained severe at the second departure. Terminal arrivals are separate, observed for 948 and 233 respectively. Origin delay alone cannot measure inherited delay. No vessel linkage was inferred.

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
