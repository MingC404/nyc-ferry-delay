"""Descriptive summaries. All time-of-day groups use scheduled origin hour."""
import tomllib
from src.common import paths, ROOT, DATA, connect, literal, export

config = tomllib.loads((ROOT/"config/analysis.toml").read_text())
cutoffs = config["thresholds"]
minimum = config["minimum_cell"]
assert len(cutoffs) == 2 and 0 < cutoffs[0] < cutoffs[1] and minimum >= 2


def summaries(db):
    # Endpoint, paired-endpoint and complete-path denominators can differ.
    db.execute("""create view trips as select *,strftime(day,'%Y-%m') as month,
        concat(route,' ',dir) as service from runs""")
    for name, groups in {
        "network": "'All'::varchar as network", "route": "route", "direction": "dir",
        "service": "service", "hour": "origin_hour", "month": "month", "season": "season",
        "calendar": "day_type", "route_hour": "route,origin_hour",
        "length": "legs", "exposure": "inherited_exposure>0 as exposed"
    }.items():
        export(db, "trip_"+name, f"""select {groups},count(*) n, count(initial) starts,
            count(final_delay) terminals,count(net) paired,countif(complete) paths,
            avg(initial) initial,avg(final_delay) terminal,avg(net) net,avg(peak) peak,
            avg(cumulative_added) added,avg(recovery) recovery,
            avg(net) filter(complete) path_net, countif(incomplete) incomplete,
            countif(final_delay>{cutoffs[0]}) late_low,countif(final_delay>{cutoffs[1]}) late_high,
            100*avg((final_delay<={cutoffs[0]})::int) otp_low,
            100*avg((final_delay<={cutoffs[1]})::int) otp_high
            from trips group by all order by 1""")
    export(db,"distribution","""select floor(final_delay) as minute_bin,count(*) n from trips
        where final_delay is not null group by 1 order by 1""")
    export(db,"trip_transitions",f"""select initial>{cutoffs[0]} as late_start,
        final_delay>{cutoffs[0]} as late_finish,count(*) n from trips where net is not null group by all""")
    export(db,"stop", """select route,dir,landing,landing_name,seq,count(*) n,
        count(arr) arrivals,avg(arr) arrival, count(dep) filter(not terminal) departures,
        avg(dep) filter(not terminal) departure,avg(dwell) dwell,avg(excess_dwell) excess_dwell
        from panel group by all""")
    export(db,"sequence_hour","""select route,dir,seq,origin_hour,count(arr) n,avg(arr) arrival
        from panel where seq>0 group by all""")
    db.execute("""create view links as select * from panel where pair_state='usable'""")
    for name, groups in {"route":"route","hour":"origin_hour","sequence":"seq",
                         "all":"'All'::varchar as network",
                         "segment":"route,dir,prev_id,prev_name,landing,landing_name"}.items():
        export(db,"links_"+name,f"""select {groups},count(*) n, countif(ineligible) flagged,
            avg(increment) as increment,avg(greatest(0,increment)) gain,avg(least(0,increment)) recovery,
            avg(dwell_term) dwell,avg(excess_sailing) sailing,avg(residual) residual,
            avg(inherited) inherited, avg(carried) carried,avg(wait_min) wait_min,
            avg(land) land,avg(water) water,avg(arr) arrival,
            avg(greatest(land,0)) positive_land,avg(greatest(water,0)) positive_water
            from links group by all""")
    for label, limit in zip(["low","high"], cutoffs):
        export(db,"events_"+label,f"""select route,dir,prev_name,landing_name,count(*) n,
            countif(prior<={limit}) at_risk,countif(prior<={limit} and delay>{limit}) starts,
            countif(prior>{limit}) already_late,countif(prior>{limit} and delay<={limit}) recoveries,
            countif(prior>{limit} and delay>prior) worsening,
            countif(prior>{limit} and delay>{limit}) persisting
            from links group by all""")
    export(db,"sensitivity",f"""select count(*) n,countif(initial>{cutoffs[0]}) late_initial,
         countif(final_delay>{cutoffs[0]}) late_terminal,avg(net) mean_change,
         countif(peak>{cutoffs[0]}) ever_late, countif(inherited_exposure>0) exposed,
         countif(peak>60) peaks_over_hour from runs where complete""")
    export(db,"integrity","""select countif(terminal and ad<aa) terminal_reversals,
        countif(not terminal and ad<aa) interior_reversals,
        countif(abs(delay)>60) extreme_events,countif(prev_stop_load_factor>1) overload_rows,
        countif(seq>0 and isnan(env_wind_speed_mps)) wind_nan,
        count(distinct trip_key) filter(vessel<>trip_vessel) vessel_conflict_trips,
        count(distinct trip_key) filter(seq>0 and inherited>0) exposed_trips
        from panel""")
    # Use complete observed paths for anonymized examples only, never for a forecasting cohort.
    export(db,"examples",f"""with cohorts as (
        select trip_key,case when initial>{cutoffs[0]} and final_delay<={cutoffs[0]} then 'Recovery'
            when initial<={cutoffs[0]} and final_delay>{cutoffs[0]} then 'New late finish'
            when initial>{cutoffs[0]} and final_delay>initial then 'Further accumulation' end as pattern
        from trips where complete and route='ER' and dir='SB' and legs=6)
        select pattern,seq,count(*) n,avg(delay) delay from panel join cohorts using(trip_key)
        where pattern is not null group by all having count(*)>={minimum} order by pattern,seq""")


def factors(db):
    # Continuous bands retain missing observations as a separate audit group.
    fields = {"prev_stop_boardings":25, "prev_stop_alightings":25, "prev_stop_onboard":50,
              "prev_stop_load_factor":0.25, "vessel_capacity":1,"env_wind_speed_mps":3,
              "prev_stop_hourly_vessel_count_all":10}
    parts = []
    for col, width in fields.items():
        parts.append(f"""select '{col}' as factor,
          case when isfinite({col}) then floor({col}/{width})*{width} end as lower_bound,
          {width} as width,count(*) n,avg(increment) as increment,avg(land) land,avg(water) water
          from links group by all""")
    export(db,"factors"," union all ".join(parts))


def main():
    db = connect()
    for name in ["panel","runs"]:
        db.execute(f"create view {name} as from {literal(DATA/(name+'.parquet'))}")
    export(db, "exposure_check", f"""with constancy as (
         select trip_key from panel where seq>0 group by 1
         having min(inherited)<>max(inherited) or min(inherited)<0)
         select (select count(*) from constancy) inconsistent_trips,
             countif(inherited_prev_trip_delay>0 and
                 (planned_turnaround_gap_min not between 0 and 30 or vessel_trip_seq_in_chain<=1))
                 invalid_exposure_rows, countif(inherited_prev_trip_delay is null) unobserved
         from read_parquet({literal(paths['baseline'])})""")
    summaries(db)
    factors(db)
    export(db,"parameters",f"select {cutoffs[0]} as low_cut,{cutoffs[1]} as high_cut,{minimum} as minimum_cell")


if __name__ == "__main__":
    main()
