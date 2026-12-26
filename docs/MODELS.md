# V1 · Methods, results and derived data catalog

The four-person Penn practicum supplied the integrated data, historical timing benchmarks, earlier models and prototype. This independent extension uses the private reconstructed departure panel and published-in-report aggregates. Use the [README](../README.md) for commands and [Phase 1 notes](PHASE1_NOTES.md) for clock reconciliation and passenger checks.

## Learning and reproduction order

Read common → prepare → measures → departures → focused, then follow the table. Run each Python module from the repository root with `python -m src.NAME`. The geography and modeling steps are independent after panel preparation. The model settings are in [models.toml](../config/models.toml). Summary filenames below resolve under outputs/tables. Trained model tuples contain the fitted estimator, category dtypes and settings. Keep them in processed/ and only load trusted local files.

| Module | Input | Derived products |
|---|---|---|
| geography | dep_stop.csv, F149 boroughs and F151 processed landings | harbor.csv and shore.csv, 25 exact name matches and rounded outlines |
| association | processed/panel.parquet, masks from risk | associations.csv, correlations.csv, missing.csv |
| risk | same panel, one row per trip after grouping | cohorts.csv, severe and pressure files with suffixes _selection, _scores, _calibration, _slices and _policy (.csv), plus two private .joblib models |
| graphics and scenario | aggregate frames supplied by nyc_ferry.qmd | rendered Plotly, tables, markup and inline JavaScript during Quarto rendering |
| release | aggregate snapshots and rendered report | checks, then a byte-identical public/index.html |
| browser_check | public/portfolio.html and linked report | offline browser assertions and local screenshots in .cache |

The browser test is optional for analysis. Use Playwright 1.66.0 in a testing environment with Chromium installed or set CHROME_BIN to a local Chrome executable. Run `python -m src.browser_check`. It checks the button, TOC targets, folding, chart count, map hover, all selector states, default and zero-effect scenarios, desktop and phone layout. The original src.verify targets the Phase 1 snapshot.

## Retrospective analysis

Order the full panel within each trip before taking a lag. Keep observed adjacent departures up to the last nonterminal stop. Test on April–June 2025 after fitting through December 29, 2024. The model uses 306,366 training pairs and 83,338 test pairs. Intermediate dates do not contribute to fitting. The persistence benchmark predicts the previous departure delay directly. The historical offset is a training-only median departure delay by route, direction, landing, scheduled hour and day type with a global median fallback. It differs from the legacy pooled operational offset, which can include future dates.

Fit ridge regressions with a common penalty of 1 and one-hot route, direction, landing, sequence, scheduled hour and day type effects. These are regularized categorical controls. Standardize numeric inputs and replace nonfinite values with training medians. Across all pairs wind, rain and traffic have 861, 288 and 79 missing observations. Prior passenger counts include recorded boardings, alightings and reconstructed onboard balance. Capacity reflects observed service. The traffic measure is a precomputed nearby vessel index. This model can use retrospective context. No current actual dwell, sailing duration, same-stop arrival or outcome-derived decomposition enters the design.

The previous and current delays correlate at 0.893 in training. Their difference is the signed change. Subtracting the lag from observed and predicted levels preserves residuals, so change R² rescales the same squared errors by variation in changes. This is a diagnostic of persistence, not independent evidence for a second mechanism. The full model has 1.051 minutes MAE, slightly worse than 1.049 with fixed effects and the previous delay alone. Group gains depend on order and correlated predictors. Scores are descriptive holdouts without causal identification or independent-trip uncertainty estimates.

## Information available two days ahead

A trip is the unit of splitting and scoring. All observed services are candidates. Complete timing is required to label any nonterminal departure over ten minutes. This excludes 4,853 incomplete paths and could underrepresent disruptions. The second label uses the maximum of prior-stop onboard counts across visits including the terminal, which captures the load on every preceding leg. Exclude 124 above-capacity balances. Small ferries cannot reveal latent loads above 150 under that rule. The source reconstruction sets missing flow counts to zero and clips negative balances. No denominator adjustment can recover passengers who could not board.

| Inputs | Decision-time status |
|---|---|
| Day of week and month | Known from the proposed date |
| Route, direction, number of scheduled departures and scheduled origin hour | Assumed fixed. Stop count comes from recorded itinerary rows. As-issued versions and cancellations are missing |
| Vessel, capacity, previous delay, boarding counts, weather observations, traffic, legacy offsets, trip IDs, outcome completeness | Excluded from all classifier features |

Calendar splits use service dates. Training ends December 29, 2024. Validation runs January 1–March 28, 2025. Testing runs April 1–June 30, 2025. Gaps allow two full days or more between partitions. Reporting latency remains unverified. No refitting uses validation labels. Severity counts are 90,061 / 19,722 / 24,669. Pressure counts are 93,661 / 20,340 / 25,174. These counts exclude gap dates.

Compare constant training prevalence, one-hot logistic regression and categorical histogram gradient boosting with 7, 15 or 31 maximum leaves. Fit 110 rounds at learning rate 0.08 with minimum leaf size 100 and early stopping disabled. Fit levels only in training. Unknown levels become missing for boosting or are ignored by the encoder. Select full-feature models by validation average precision. AP is the recall-weighted sum of precision along the precision–recall curve. Brier is mean squared probability error. Refit reduced versions of the selected tree size omitting each block separately. Reduced models diagnose dependence and never enter model selection. Report route and monthly slices as temporal checks on familiar services. AUC is undefined with one class.

| Target | Selected | Validation AP | Test ROC-AUC | Test AP | Test Brier |
|---|---|---:|---:|---:|---:|
| Severe | 7 leaves | .0438 | .7490 | .1562 | .0629 |
| Pressure | 31 leaves | .5336 | .9452 | .3840 | .0224 |

Validation F1 peaks at an 11% severe cutoff. Spring TP / FP / FN / TN are 1,059 / 5,873 / 687 / 17,050. Both tasks overestimate risk in the highest spring decile. Do not read model scores as calibrated client forecasts. One holdout quarter cannot establish transfer to new routes.

## Policy accounting

Compare the estimated loss from always assigning 150 seats with upgrading flagged trips. With cost C, missed loss L and avoided fraction e, expected incremental benefit equals TP × L × e − (TP + FP) × C. A missed event loses L under both strategies. A true positive still incurs (1 − e) × L. Benefit depends on recorded historical outcomes under actual assignments, including 299- and 350-seat vessels. The simulation assumes no fleet constraints and leaves partial relief to the effect slider.

For each setting maximize winter net units over cutoffs 0 to 100% by 1 point plus a no-action choice. Break ties toward higher thresholds. Apply the chosen cutoff once to the spring counts. At C = 5, L = 100 and e = 50%, the validation choice is 6%. Spring benefit is 589 × 50 − 3,093 × 5 = 13,985 assumed units. No charter quotes, causal delay effects or realized savings are observed. Do not select new settings from spring results and call that independent validation.

## Release boundary

The raw catalog retains its file IDs. The derived registry above documents V1 without adding external source aliases. The report embeds summary traces, a simplified reference map, grouped policy counts and QMD code. The browser needs no telemetry, model file, live map tiles or external service. Automated checks cannot grant distribution rights. Review low counts, client restrictions and GIS licensing before publication.
