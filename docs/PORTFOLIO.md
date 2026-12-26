# Portfolio copy

## Project description

NYC Ferry: Understanding Delay Propagation is my independent extension of a four-person Penn practicum. I followed ferries from pier to pier to distinguish delays that persisted from time lost along the way. I then tested how well timetable information could flag severe trips two days ahead and built an interactive simulator to explore the cost of assigning extra seats under uncertain demand.

## Resume bullets

- Reconstructed 600,924 observed NYC Ferry departures with Python and DuckDB and traced 461,876 adjacent pairs to distinguish delay initiation, persistence and recovery across 25 landings.
- Compared logistic regression and gradient boosting on chronological splits, achieving 0.749 ROC-AUC and 0.156 average precision against a 0.071 baseline on 24,669 held-out trips using timetable and calendar inputs.
- Built an interactive allocation simulator comparing 150- and 300-seat options. A validation-selected cutoff flagged 589 of 726 historical high-load events at 19.0% precision under illustrative costs.

## V2 priorities

1. Archive schedule versions, planned assignments and weather forecasts at the 48-hour decision time. Add rolling seasonal validation and route-specific calibration.
2. Collect denied boardings, independent dwell allowances and actual charter costs. Test the effect of extra seats before optimizing constrained vessel rotations.
3. Audit vessel identity conflicts and reconstruct turnarounds on selected routes. Validate route transfer and use targeted AIS or GPS samples to distinguish sailing and berth delays.
