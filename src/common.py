"""Shared paths and a bounded local DuckDB connection. Run from the project root."""
import csv
from pathlib import Path
import duckdb
import yaml

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "outputs/tables"
DATA = ROOT / "processed"
CACHE = ROOT / ".cache/profiles"
for folder in [TABLES, DATA, CACHE]:
    folder.mkdir(exist_ok=True, parents=True)

settings = yaml.safe_load((ROOT / "config/data_paths.local.yaml").read_text(encoding="utf-8-sig"))
external = Path(settings["data_root"])
paths = {k: external / v for k, v in settings["datasets"].items()}
with (ROOT / "metadata/data_catalog.csv").open(encoding="utf8") as f:
    catalog = {int(x["file_id"][1:]): external / x["relative_path"] for x in csv.DictReader(f)}


def literal(path):
    return "'" + str(path).replace("'", "''") + "'"


def connect():
    db = duckdb.connect()
    db.execute("SET threads=3; SET memory_limit='1500MB'")
    db.execute("SET temp_directory=" + literal(ROOT / ".cache/spill"))
    return db


def export(db, name, query):
    db.execute(f"COPY ({query}) TO {literal(TABLES / (name+'.csv'))} (HEADER)")
