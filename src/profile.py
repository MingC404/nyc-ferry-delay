"""Stream selected columns once per file. Keep private distinct IDs for exact unions."""
import json
from collections import defaultdict
from src.common import CACHE, catalog, literal, connect, export

# Catalog IDs refer only to the compiled series. Do not combine with pennShare.
sources = [
    ("AIS", range(1, 19), "BaseDateTime MMSI - LAT LON"),
    ("Swiftly", range(30, 48), "data.data.time data.data.vehicleId data.data.tripId data.data.lat data.data.lon"),
    ("Trips", [52, 53], "trip_date vehicle_id trip_no - -"),
    ("Stops", [50, 51], "trip_date vehicle_id trip_no - -"),
    ("Ridership", [25, 26, 27], "Date1 Vessel_Id Trip_ID - -"),
    ("LGA", [170, 171], "DATE STATION - LATITUDE LONGITUDE"),
    ("Water OFS", [54], "datetime_utc station_id - - -"),
    ("Tide prediction", [55], "datetime_utc station_id - - -"),
    ("Water observed", [56], "datetime_utc station_id - - -"),
    ("Current observed", [57], "datetime_utc station_id - - -"),
    ("Current prediction", [58], "cp_Time station_id - - -"),
]


def scan(db, source, number, fields):
    path = catalog[number]
    if 13 <= number <= 18:
        fields = 'base_date_time mmsi - latitude longitude'
    signature = [path.stat().st_size, path.stat().st_mtime_ns, fields, 1]
    cache = CACHE / f"{number}.json"
    if cache.exists():
        old = json.loads(cache.read_text())
        if old["signature"] == signature:
            return old

    def field(name):
        if name == "-":
            return "NULL::VARCHAR"
        return f"""nullif(trim("{name}"), '')"""

    time, vessel, trip, lat, lon = map(field, fields.split())
    stamp = f"try_cast({time} as timestamp)"
    if time in [field("trip_date"), field("Date1")]:
        stamp = f"try_strptime({time}, '%m/%d/%Y')"
    # A temporary projection is discarded after each file.
    db.execute(f"""create or replace temp table pings as select
        {stamp} as ts, {vessel} as ident, {trip} as tid,
        try_cast({lat} as double) as lat, try_cast({lon} as double) as lon
        from read_csv({literal(path)}, header=true, all_varchar=true, delim=',',
                      quote='"', escape='"', nullstr=['','NA','NULL','null'])""")
    result = db.execute("""select count(*) records, min(ts) first_time, max(ts) last_time,
        count(*)-count(ts) bad_time, count(*)-count(ident) missing_id,
        count(*)-count(tid) missing_trip, count(*)-count(lat) bad_lat,
        count(*)-count(lon) bad_lon, countif(abs(lat)>90 or abs(lon)>180) outside_bounds
        from pings""")
    row = dict(zip([c[0] for c in result.description], result.fetchone()))
    row.update(source=source, file_id=f"F{number:03}", file_name=path.name, size_bytes=signature[0])
    if trip.startswith("NULL"):
        row["missing_trip"] = None
    if lat.startswith("NULL"):
        for col in ["bad_lat", "bad_lon", "outside_bounds"]:
            row[col] = None
    sets = {}
    for col in ["ident", "tid"]:
        sets[col] = [x[0] for x in db.execute(f"select distinct {col} from pings where {col} is not null").fetchall()]
        row["unique_"+col] = len(sets[col]) if sets[col] else None

    if source in ["AIS", "Swiftly"]:
        # A bounded prefix, ordered within ID only for this diagnostic.
        stats = db.execute("""with sample_rows as (
            select * from pings limit 100000
        ), gaps as (
            select epoch(ts-lag(ts) over(partition by ident order by ts)) as seconds
            from sample_rows where ident is not null and ts is not null
        ) select count(seconds), median(seconds), countif(seconds=0),
                 countif(seconds>600) from gaps""").fetchone()
        row.update(zip(["sample_pairs","sample_median_s","sample_ties","sample_gaps_gt600s"], stats))
    data = dict(signature=signature, row=row, sets=sets)
    cache.write_text(json.dumps(data, default=str))
    print(source, number, row["records"], flush=True)
    return data


def main():
    db = connect()
    files, totals = [], []
    for source, numbers, fields in sources:
        ids = defaultdict(set)
        for number in numbers:
            data = scan(db, source, number, fields)
            files.append(data["row"])
            for name, values in data["sets"].items():
                ids[name].update(values)
        totals.append(dict(source=source, unique_ids=len(ids["ident"]), unique_trip_tokens=len(ids["tid"]) or None))
    for name, rows in [("files", files), ("unions", totals)]:
        temp = CACHE / (name+".json")
        temp.write_text(json.dumps(rows, default=str))
        db.execute(f"create view {name} as from read_json_auto({literal(temp)})")
    export(db, "raw_files", "from files")
    export(db, "raw_sources", """select source, count(*) files, sum(size_bytes) bytes_total,
        sum(records) records, min(first_time) first_time, max(last_time) last_time,
        unique_ids, unique_trip_tokens, sum(bad_time) bad_time, sum(missing_id) missing_id,
        sum(missing_trip) missing_trip, sum(bad_lat) bad_lat, sum(bad_lon) bad_lon,
        sum(outside_bounds) outside_bounds from files join unions using(source) group by all order by records desc""")


if __name__ == "__main__":
    main()

