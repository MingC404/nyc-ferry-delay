# NYC Ferry · Understanding Delay Propagation

[Open the standalone report](public/index.html) · [Portfolio preview](public/portfolio.html) · [Quarto source](reports/nyc_ferry.qmd) · [Methods and results](docs/MODELS.md) · [Portfolio copy and roadmap](docs/PORTFOLIO.md)

Ming Cao’s individual extension of a four-person Penn practicum follows delays across 461,876 adjacent departure pairs and tests what a planner can infer two days ahead from a timetable. Persistence alone reaches 0.794 test R². The full association model explains just 15.9% of the variation in within-leg change. A separate severe-trip classifier reaches 0.749 ROC-AUC on spring 2025 services under a frozen-schedule assumption.

Open **public/index.html** in a browser, locally or via Pages. GitHub’s source viewer displays HTML as code. All charts, the map and the simulator work offline. Use the top Code menu or expand a Python cell.

## Reproduce V1 from the cached panel

Only authorized users with the original inputs can regenerate the analysis. Set up Python, Quarto and local paths as below. From the repository root with the virtual environment active, reuse the private panel and the existing Phase 1 summaries. Skip the first three commands for a text-only revision.

```powershell
python -m src.geography
python -m src.association
python -m src.risk
quarto render reports/nyc_ferry.qmd --no-execute-daemon
python -m src.release
```

Wait for Quarto to finish embedding assets before running release. It validates the reviewed snapshot and copies only the HTML to public/. Start with the reading order below, then follow [the V1 script catalog](docs/MODELS.md). Keep the original project, operational records, models, config overrides, caches and local exports private.

## Publish after review only

Review aggregate disclosure, project attribution and permissions for the GIS derivatives and all reported numbers with the data owner. After clearance, copy **only the contents of public/** to the root of a dedicated GitHub Pages publishing branch or repository. Select that branch and root in Pages settings. The site root serves index.html directly. The optional portfolio.html preview has a working relative Report button. On a separate portfolio site set the button href to the resulting Pages URL ending in /index.html. Test from a signed-out browser. No deployment or automatic push is configured.

## Original Phase 1 workflow for a fresh machine

### Run from the repository root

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

Outputs are replaceable local derivatives. Preserve the reviewed snapshot before rerunning on different sources. Consult [context](docs/PROJECT_CONTEXT.md), [inventory](docs/DATA_INVENTORY.md) and [readiness](docs/DATA_READINESS.md) for scope and limitations. After this workflow run the V1 commands above.

