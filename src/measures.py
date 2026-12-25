"""Two independent clocks. Never replace an absent scheduled arrival with departure."""
from src.common import DATA, literal, export


def build(db):
    db.execute("""create table panel as
    with events as (
      select *, hour(first_value(sd) over w) as origin_hour,
        minutes(aa-sa) as arr, minutes(ad-sd) as dep,
        case when seq=0 then minutes(ad-sd) else minutes(aa-sa) end as delay,
        case when seq>0 and not terminal then minutes(ad-aa) end as dwell,
        case when seq>0 and not terminal then minutes(sd-sa) end as planned_dwell
      from visits window w as (partition by trip_key order by seq)
    ), pairs as (
      select *, lag(seq) over w as prev_seq, lag(landing_name) over w as prev_name,
        lag(landing) over w as prev_id, lag(delay) over w as prior,
        lag(residual) over w as prior_residual,
        lag(dwell-planned_dwell) over w as prior_excess_dwell,
        minutes(aa-lag(ad) over w) as sailing, minutes(sa-lag(sd) over w) as planned_sailing,
        minutes(ea-lag(ed) over w) as expected_sailing,
        lag(dep_residual) over w as prior_dep_residual,
        lag(dwell) over w as prior_dwell
      from events window w as (partition by trip_key order by seq)
    ), deltas as (
      select *, dwell-planned_dwell as excess_dwell, sailing-planned_sailing as excess_sailing,
        case when seq=prev_seq+1 then delay-prior end as increment,
        case when seq=1 then 0 else prior_excess_dwell end as dwell_term,
        residual-(inherited+carried+wait_min+land+water) as residual_error,
        residual-(inherited+carried+land+water) as without_wait,
        case when seq=1 then carried else prior_residual-inherited-carried end as carry_error,
        case when seq>1 then prior_dep_residual-prior_residual-wait_min-land end as land_error,
        case when seq>1 then sailing-expected_sailing-water end as water_error
      from pairs
    )
    select *, increment-dwell_term-excess_sailing as schedule_error,
      case when seq=0 then 'origin'
           when seq<>prev_seq+1 then 'sequence gap'
           when sa is null then 'no scheduled arrival'
           when aa is null then 'no actual arrival'
           when prior is null then 'no prior event'
           when sailing is null then 'no prior departure'
           when dwell_term is null or planned_sailing is null then 'other missing'
           when sailing<0 or prior_dwell<0 or planned_sailing<0 then 'clock reversal'
           else 'usable' end as pair_state
    from deltas""")
    db.execute("drop table visits; drop table stops; drop table trips")
    export(db, "pair_checks", """select pair_state,count(*) n,count(schedule_error) evaluable,
        countif(sailing<0) negative_sail,countif(prior_dwell<0) negative_dwell,
        countif(planned_sailing<0) negative_plan,
        countif(abs(schedule_error)>1e-6) failed from panel group by 1 order by n desc""")
    export(db, "residual_checks", """select case when residual is null then 'no arrival residual'
        when carried is null then 'missing carry' when land is null then 'missing landside'
        when water is null then 'missing waterside' when residual_error is null then 'other missing'
        else 'evaluable' end as reason,count(*) n,
        countif(abs(residual_error)>1e-6) failed from panel where seq>0 group by 1""")
    export(db, "errors", """with checks as (select seq, schedule_error,residual_error,without_wait,
        carry_error,land_error,water_error,original_lateness-minutes(aa-reference) original_error,
        residual-minutes(aa-ea) arrival_error,dep_residual-minutes(ad-ed) departure_error
        from panel where seq>0)
        select test,count(err) n,median(abs(err)) median_abs,quantile_cont(abs(err),0.95) p95_abs,
        max(abs(err)) max_abs,countif(abs(err)>1e-6) failed from checks unpivot
        (err for test in (schedule_error,residual_error,without_wait,carry_error,land_error,
        water_error,original_error,arrival_error,departure_error)) group by 1""")
    export(db, "increments", """select case when seq=1 then 'first sailing'
         else 'later' end as leg,count(*) n,countif(increment>0) positive,countif(increment<0) negative,
         sum(greatest(increment,0)) added,sum(least(increment,0)) recovery,
         avg(dwell_term) dwell,avg(excess_sailing) sail,avg(increment) net
         from panel where pair_state='usable' group by 1""")
    # Keep partial trips for endpoint denominators. Path summaries require every link.
    db.execute("""create table runs as
        with stats as (select trip_key,route,dir,day,origin_hour,season,day_type,
          max(seq) as legs, bool_or(trip_incomplete) incomplete,
          bool_and(pair_state in ('origin','usable')) as complete,
          max(delay) filter(seq=0) as initial,max(delay) filter(terminal) as final_delay,
          max(delay) as observed_peak,sum(greatest(increment,0)) as added,
          sum(least(increment,0)) as recovered,max(inherited) inherited_exposure
          from panel group by all)
        select * exclude(observed_peak,added,recovered),final_delay-initial as net,
          case when complete then observed_peak end as peak,
          case when complete then added end as cumulative_added,
          case when complete then recovered end as recovery
        from stats""")
    assert db.execute("""select count(*)=count(distinct trip_key)
        and countif(complete and abs(net-cumulative_added-recovery)>1e-6)=0 from runs""").fetchone()[0]
    for table in ["runs","panel"]:
        db.execute(f"copy {table} to {literal(DATA/(table+'.parquet'))} (format parquet, compression zstd)")
