"""Phase 1 focused checks. Read the private stop panel and the two raw stop exports only."""
from src.common import DATA, connect, export, literal, paths
from src.eda import cutoffs

LOW, HIGH = cutoffs


def schedules(db):
    # Compare the original stop clocks independently of the reconstructed panel.
    files = ",".join(literal(paths[key]) for key in ("stops_2024","stops_2025_h1"))
    db.execute(f"""create temp table raw as
        with source as (select strptime(trip_date,'%m/%d/%Y')::date as day,
            trip_no::integer as number, trim(route_no) as route,trim(route_direction) as dir,
            "Stop Sequence"::integer as seq, scheduled_arrival_dt as raw_a, scheduled_departure_dt as raw_d,
            try_cast(boarding_wake as double) as board,try_cast(alightings_wake as double) as offload
            from read_csv([{files}],all_varchar=true,union_by_name=true))
        select *, max(seq) over(partition by day,number,route,dir) as last_seq,
            case when number<0 then 'negative' when day='2024-04-25' and route='SB' then 'SB exclusion'
            else 'retained' end as selection from source""")
    export(db,"schedule_source","""select selection,count(*) n,
        countif(raw_a=raw_d) identical,countif(raw_a<>raw_d) differing,
        countif(raw_a is null or raw_d is null) missing
        from raw where seq>0 and seq<last_seq group by 1""")
    export(db,"schedule_dwell","""select route,dir,landing_name,season,count(*) n,
        countif(sa=sd) zero_dwell,countif(sd>sa) positive,countif(sd<sa) negative,
        countif(sa is null or sd is null) missing,
        avg(dwell) observed_mean, count(dwell) observed_n
        from p where seq>0 and not terminal
        group by grouping sets ((),(route),(dir),(landing_name),(season),(route,dir,landing_name,season))""")
    # Rebuild WAKE balances on the source order to check the lagged load numerically.
    export(db,"load_validation","""with balances as (
        select *,sum(coalesce(board,0)-coalesce(offload,0)) over
            (partition by day,number,route,dir order by seq) as balance
        from raw where selection='retained'
    ), previous as (
        select *,lag(balance) over(partition by day,number,route,dir order by seq) as before_load
        from balances)
    select count(*) visits,countif(board is null) missing_board,countif(offload is null) missing_alight,
        countif(balance<0) negative_balances,
        countif(seq>0 and greatest(before_load,0) is distinct from prev_stop_onboard) onboard_errors,
        countif(seq>0 and (vessel_capacity is null or vessel_capacity<=0)) bad_capacity,
        countif(seq>0 and abs(prev_stop_onboard/vessel_capacity-prev_stop_load_factor)>1e-8) ratio_errors,
        countif(seq>0 and prev_stop_load_factor=1) full_load,
        countif(seq>0 and prev_stop_load_factor>1) above_full
        from previous join p using(day,number,route,dir,seq)""")
    db.execute("drop table raw")


def departures(db):
    # Use every visit for lagging. A pair requires two timed, consecutive nonterminal stops.
    db.execute("""create temp table events as
        with ordered as (
          select trip_key,route,dir,seq,landing_name,terminal,day_type,hour(sd) as hr,
              dep, lag(dep) over w as prior_dep, lag(seq) over w as last_seq,
              lag(landing_name) over w as upstream, lead(landing_name) over w as downstream,
              lead(dep) over w as next_dep, lead(terminal) over w as next_terminal,
              arr,dwell,planned_dwell,sailing,planned_sailing,prev_stop_load_factor as occupancy,
              prev_stop_boardings as boarded,prev_stop_alightings as alighted,
              env_wind_speed_mps as wind,env_precipitation_mm as rain,
              prev_stop_hourly_vessel_count_all as traffic
          from p window w as (partition by trip_key order by seq))
        select *,case when seq=last_seq+1 then dep-prior_dep end as delta
        from ordered where not terminal""")
    db.execute(f"""create view pairs as select *,prior_dep<={LOW} as at_risk,
        dep>{LOW} as late, case when occupancy<0 or not isfinite(occupancy) or occupancy is null
        then 'missing' when occupancy<.25 then '0-25' when occupancy<.5 then '25-50'
        when occupancy<.75 then '50-75' when occupancy<1 then '75-100'
        when occupancy=1 then '100' else 'above 100' end as load_band
        from events where delta is not null""")
    export(db,"transition_matrix","""select at_risk,late,count(*) n
        from pairs group by all order by 1 desc,2""")
    export(db,"load_pairs","""select load_band,count(*) n,countif(late) next_late,
        countif(at_risk) eligible,countif(at_risk and late) initiations,
        avg(delta) mean_change,avg(delta) filter(at_risk) normal_change,
        avg(delta) filter(not at_risk) late_change from pairs group by 1""")
    export(db,"er_clocks","""select upstream,landing_name,downstream,count(*) n,
        avg(prior_dep) prior_departure,avg(arr) arrival,avg(dep) departure,
        avg(next_dep) following_departure,avg(dwell) actual_dwell,avg(planned_dwell) scheduled_dwell,
        avg(sailing) actual_sail,avg(planned_sailing) scheduled_sail
        from pairs where route='ER' and dir='SB' and landing_name in ('East 34th Street','North Williamsburg')
        and not next_terminal and next_dep is not null and arr is not null
        and dwell is not null and sailing is not null group by all""")


def paths_by_trip(db):
    # Demand complete departures, including sequence zero. Never assign zero to a missing step.
    db.execute("""create temp table complete as
        with eligible as (
          select trip_key from events group by trip_key
          having count(dep)=count(*) and min(seq)=0 and max(seq)+1=count(*)
            and count(distinct seq)=count(*) and count(delta)=count(*)-1
        ), steps as (
          select e.*,case when seq>0 then greatest(delta,0) end as added,
              case when seq>0 then greatest(-delta,0) end as recovered
          from events e semi join eligible using(trip_key))
        select *,first_value(dep) over w as initial,first_value(landing_name) over w as origin,
            case when seq=0 then 0 else sum(added) over w end as cum_added,
            case when seq=0 then 0 else sum(recovered) over w end as cum_recovered
        from steps window w as (partition by trip_key order by seq rows unbounded preceding)""")
    export(db,"path_checks","""select count(distinct trip_key) paths,count(*) visits,
        countif(seq=0 and (delta is not null or added is not null or recovered is not null)) bad_origins,
        max(abs(dep-initial-cum_added+cum_recovered)) max_error,
        countif(abs(dep-initial-cum_added+cum_recovered)>1e-6) failed from complete""")
    db.execute("""create view er as select * from complete where route='ER' and dir='SB'
        and origin='Hunters Point South'""")
    export(db,"er_progress","""select seq,landing_name,count(*) n,avg(dep) current_min,
        avg(initial) initial,avg(cum_added) added,avg(cum_recovered) recovered
        from er group by all order by seq""")
    export(db,"er_outcomes",f"""with endings as (
        select trip_key,case when initial>{LOW} and dep>initial then 'Late to later'
            when initial<={LOW} and dep>{LOW} then 'Normal to late'
            when initial>{LOW} and dep<={LOW} then 'Late to normal' end as outcome
        from er where next_terminal)
        select outcome,seq,landing_name,count(*) n,avg(dep) mean_min
        from er join endings using(trip_key) where outcome is not null group by all order by 1,2""")
    # Separate incomplete Rockaway trips from those with no observed severe departure.
    export(db,"rw_coverage",f"""with coverage as (select trip_key,count(*) calls,count(dep) timed,
        max(dep) peak from events where route='RW' group by 1)
        select calls,timed,count(*) n,countif(peak>{HIGH}) observed_severe from coverage group by all""")
    export(db,"rw_severe",f"""with by_trip as (
        select trip_key,max(initial) start_min,max(dep) peak,last(dep order by seq) last_dep,
          max(cum_added) added,max(cum_recovered) recovered
        from complete where route='RW' group by 1 having max(dep)>{HIGH})
        select start_min>{HIGH} severe_start,count(*) n,avg(start_min) initial,avg(peak) maximum,
            avg(last_dep) last_departure,countif(last_dep>{HIGH}) severe_last,
            avg(added) added,avg(recovered) recovered,count(arr) arrivals,
            avg(arr) terminal_arrival,countif(arr>{HIGH}) severe_arrivals
        from by_trip join (select trip_key,arr from p where terminal and route='RW') using(trip_key)
        group by 1 order by 1 desc""")


def stuyvesant(db):
    # Compare threshold proximity and actual changes on the same link.
    db.execute("""create view sv as select *,
        case when prior_dep<0 then 'early' when prior_dep<=2 then '0-2'
             when prior_dep<=4 then '2-4' when at_risk then '4-5' else 'already late' end as start_band,
        case when hr<10 then '05-09' when hr<15 then '10-14'
             when hr<19 then '15-18' else '19-22' end as period,
        case when isfinite(wind) then floor(wind/3)*3 end as wind_band,
        case when isfinite(traffic) then floor(traffic/25)*25 end as traffic_band,
        case when isfinite(rain) then rain>0 end as wet
        from pairs where route='SV' and dir='NB' and upstream='Wall St/Pier 11'
          and landing_name='Stuyvesant Cove'""")
    groups = ["period","hr","day_type","start_band","load_band","wet","wind_band","traffic_band"]
    queries = []
    for col in groups:
        queries.append(f"""select '{col}' as dimension,{col}::varchar as category,count(*) n,
            median(prior_dep) prior_median,countif(at_risk) eligible,countif(at_risk and late) initiations,
            avg(delta) filter(at_risk) mean_change,median(delta) filter(at_risk and late) event_change,
            countif(at_risk and late and delta<=1) small_events,
            countif(at_risk and late and delta>3) large_events,
            avg(boarded) filter(at_risk) mean_boardings,avg(occupancy) filter(at_risk) mean_load
            from sv group by 2""")
    export(db,"sv_detail"," union all ".join(queries))
    export(db,"sv_summary","""select count(*) n, countif(at_risk) eligible,
        countif(at_risk and late) initiations,median(prior_dep) median_prior,
        quantile_cont(prior_dep,.25) lower_prior,quantile_cont(prior_dep,.75) upper_prior,
        countif(at_risk and late and delta<=1) small_events,
        countif(at_risk and late and delta>3) large_events from sv""")


def main():
    db = connect()
    db.execute(f"create view p as from {literal(DATA/'panel.parquet')}")
    schedules(db)
    departures(db)
    paths_by_trip(db)
    stuyvesant(db)


if __name__ == "__main__":
    main()
