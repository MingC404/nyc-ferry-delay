# NYC Ferry · Understanding Delay Propagation

Phase 1 covers preparation and descriptive analysis. Start with the local [offline report](reports/phase1_eda.html) or [Quarto source](reports/phase1_eda.qmd). Double-click the HTML to view it without a server. Use the code menu or expand individual Python cells. The HTML, data and output tables are local only.

For the revised departure report, reuse the existing panel and aggregates. Run `python -m src.departures` and `python -m src.focused`, then render and verify after environment setup. The focused step uses the panel and raw stop exports only. For a layout change alone, render directly from the cached summaries. This avoids rescanning the telemetry files. See [the metric decision log](docs/PHASE1_NOTES.md) before interpreting the rates. The older arrival analysis remains available.

## Run from the repository root

Python 3.12 and Quarto CLI 1.7.34 were used. On another machine, create a virtual environment with `python -m venv .venv`, install `requirements.txt` and Quarto, then copy the example YAML to `config/data_paths.local.yaml` and set the external root. Preserve the relative catalog layout. The external practicum files remain read-only.

The following PowerShell commands use this machine's existing virtual environment and portable Quarto. The cache settings keep tool state local. The dependency install is only needed on a fresh environment.

```powershell
$env:QUARTO_PYTHON = (Resolve-Path .venv/Scripts/python.exe).Path
$env:PATH = "$PWD\.venv\Scripts;$PWD\.cache\quarto\bin;$env:PATH"
$env:JUPYTER_CONFIG_DIR = "$PWD\.cache\jupyter"
$env:JUPYTER_RUNTIME_DIR = "$PWD\.cache\runtime"
$env:IPYTHONDIR = "$PWD\.cache\ipython"
# python -m pip install -r requirements.txt
python -m src.profile
python -m src.prepare
python -m src.eda
python -m src.departures
python -m src.focused
quarto render reports/phase1_eda.qmd --no-execute-daemon
python -m src.verify
Start-Process reports/phase1_eda.html
```

For a live local preview after setup use `quarto preview reports/phase1_eda.qmd`. Rendering needs the aggregates. Opening the standalone HTML needs only a browser.

## Suggested reading order

1. [Configuration](src/common.py) resolves YAML aliases and catalog IDs. The connection bounds DuckDB memory and threads.
2. [Profile](src/profile.py) projects required CSV columns, one file at a time. It writes raw_files and raw_sources under `outputs/tables/`. Reuse private per-file caches keyed by file size, modification time, field list and version. Bump the version if parsing changes. Cached identifier sets are confidential. Full scans are necessary only when a cache is absent or stale.
3. [Prepare](src/prepare.py) standardizes local clocks and keys, checks exclusions and rejoins the direct tables. [Measures](src/measures.py) runs inside preparation, uses ordered SQL windows and writes `processed/panel.parquet` and `processed/runs.parquet`. See [lineage](docs/DATA_PIPELINE.md) for clock and denominator rules.
4. [Explore](src/eda.py) builds summary tables by trip, landing, directed link, exposure and factor. Edit [thresholds](config/analysis.toml) and rerun from this step to change cutoffs. Review the report narrative after any change. It describes the default 5 and 10 minutes.
5. [Departure summaries](src/departures.py) use event-specific departure clocks and separate paired departures from complete time splits. [Plot helpers](src/graphics.py) and [CSS](reports/editorial.css) centralize the editorial style. The report checks the narrative against the default thresholds. Update the prose and snapshot checks if changing them.
6. [Focused EDA](src/focused.py) verifies schedules and load, computes within-trip accumulation, and summarizes the three cases. See [focused notes](docs/PHASE1_NOTES.md) for sample definitions.
7. [Report](reports/phase1_eda.qmd) uses aggregate Python calculations and embedded Plotly. [Verify](src/verify.py) checks the audited snapshot and scans HTML resources and identifiers. It is a regression check, not publication clearance.

Outputs are replaceable local derivatives. Preserve the reviewed snapshot before rerunning on different sources. Consult [context](docs/PROJECT_CONTEXT.md), [inventory](docs/DATA_INVENTORY.md) and [readiness](docs/DATA_READINESS.md) for scope and limitations. No training, operational optimization or website work is included.
