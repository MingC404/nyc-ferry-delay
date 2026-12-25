"""Departure-first summaries from the existing private panel. No raw reads."""
from src.common import DATA, connect, export, literal
from src.eda import cutoffs, minimum


def main():
    db = connect()
    low, high = cutoffs
    # Window first, filter second. Missing visits must never be bridged.
    db.execute(f"""create view panel as from {literal(DATA/'panel.parquet')};
        create table departures as
        with ordered as (
            select trip_key, route, dir, seq, landing_name, day_type, season,
              terminal, hour(sd) as hr, strftime(day,'%Y-%m') as month,
              epoch(ad-sd)/60 as d, lag(epoch(ad-sd)/60) over w as previous,
              lag(seq) over w as before_seq, lag(landing_name) over w as upstream,
              epoch(aa-lag(ad) over w)/60 - epoch(sa-lag(sd) over w)/60 as sail,
              epoch(ad-aa)/60 - epoch(sd-sa)/60 as dwell,
              prev_stop_load_factor as load_ratio, env_wind_speed_mps as wind,
              prev_stop_hourly_vessel_count_all as traffic
            from panel window w as (partition by trip_key order by seq)
        )
        select *,case when seq=before_seq+1 then d-previous end as change_min
        from ordered where not terminal""")
    export(db, "dep_checks", """with checks as (
        select *,change_min-sail-dwell as err from departures)
        select count(*) scheduled,count(d) observed,countif(seq=0) origins,
        countif(seq>0) possible_pairs,count(change_min) paired,count(err) decomposed,
        countif(seq>0 and d is null) missing_current,
        countif(seq>0 and d is not null and previous is null) missing_previous,
        countif(change_min is not null and err is null) missing_arrival,
        countif(abs(err)>1e-6) failed,median(abs(err)) median_abs,
        quantile_cont(abs(err),0.95) p95_abs,max(abs(err)) max_abs,
        countif(abs(d)>60) extreme_departures from checks""")
    export(db, "dep_extremes", """select case when seq=0 then 'origin' when terminal
        then 'terminal' else 'interior' end as position,
        countif(abs(delay)>60) old_extreme,
        countif(abs(delay)>60 and not terminal and dep is not null) same_visit_in_primary,
        countif(abs(dep)>60 and not terminal) primary_extreme,
        countif(abs(delay)>60 and pair_state='usable') old_extreme_in_link
        from panel group by 1""")
    for name, keys in {
        "network":"'All' as network", "route":"route", "service":"route,dir",
        "hour":"hr", "calendar":"day_type", "month":"month", "season":"season",
        "sequence":"route,dir,seq,hr", "route_hour":"route,hr",
        "stop":"route,dir,landing_name,seq", "position":"seq=0 as origin"
    }.items():
        export(db, "dep_"+name, f"""select {keys},count(*) scheduled,count(d) n,
            avg(d) mean_min, median(d) median_min,
            countif(d>{low}) late,countif(d>{high}) severe,
            countif(d<0) early from departures group by all order by 1""")
    export(db, "dep_distribution", """select floor(d)::integer as bin,count(*) n
        from departures where d is not null group by 1 order by 1""")
    # Both departure clocks suffice for a crossing. Splitting change also requires arrival.
    for tag, threshold in zip(["low","high"], cutoffs):
        export(db, "dep_events_"+tag, f"""select route,dir,upstream,landing_name,count(*) n,
            countif(previous<={threshold}) at_risk,
            countif(previous<={threshold} and d>{threshold}) starts,
            countif(previous>{threshold}) already_late,
            countif(previous>{threshold} and d>{threshold}) persists,
            countif(previous>{threshold} and d<={threshold}) recovers,
            countif(previous>{threshold} and d>previous) worsens,
            countif(change_min>0) increases, countif(change_min<0) decreases,
            avg(greatest(change_min,0)) gain,avg(least(change_min,0)) recovery,
            avg(change_min) mean_change from departures where change_min is not null group by all""")
    for name,keys in {"network":"'All' as network","route":"route","hour":"hr",
                      "segment":"route,dir,upstream,landing_name"}.items():
        export(db,"dep_split_"+name,f"""select {keys},count(*) n,avg(dwell) dwell,
            avg(sail) sail,avg(change_min) mean_change,
            avg(previous) prior_min,avg(d) current_min from departures
            where change_min is not null and sail is not null and dwell is not null group by all""")
    # Same ER southbound itinerary length as Phase 1, now end at the last departure.
    export(db,"dep_examples",f"""with paths as (
        select trip_key,first(d order by seq) initial,last(d order by seq) last_dep
        from departures where route='ER' and dir='SB' group by trip_key
        having count(d)=6 and max(seq)=5 and count(*)=6
        ), cohorts as (
        select trip_key,case when initial>{low} and last_dep<={low} then 'Recovery'
            when initial<={low} and last_dep>{low} then 'New delay'
            when initial>{low} and last_dep>initial then 'Accumulation' end as pattern from paths)
        select pattern,seq,count(*) n,avg(d) delay from cohorts join departures using(trip_key)
        where pattern is not null group by all having count(*)>={minimum} order by 1,2""")
    parts = []
    for col,width in [("load_ratio",0.25),("wind",3),("traffic",10)]:
        parts.append(f"""select '{col}' as factor,floor({col}/{width})*{width} as band,
            count(*) n,avg(change_min) mean_change, countif(d>{low}) late
            from departures where change_min is not null and isfinite({col}) group by all""")
    export(db,"dep_factors"," union all ".join(parts))


if __name__ == "__main__":
    main()
