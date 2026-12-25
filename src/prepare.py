"""Validate keys and clocks before building private stop and trip panels."""
from src.common import DATA, connect, export, paths, literal


def load_raw(db):
    # Read strings first so identifiers and ambiguous US dates are not coerced.
    for kind in ["trips", "stops"]:
        files = ", ".join(literal(paths[kind+"_"+period]) for period in ["2024", "2025_h1"])
        block = '"Block Id"' if kind == "stops" else "block_id"
        detail = "" if kind == "trips" else """,
            cast("Stop Sequence" as integer) as seq, try_cast(stop_id as integer) as landing,
            trim(stop_name) as landing_name, ArrivalTimeVariance as av, DepartureTimeVariance as dv"""
        db.execute(f"""create table {kind} as
            with raw as (select strptime(trip_date,'%m/%d/%Y')::date as day,
              trip_no::integer as number, upper(trim(route_no)) as route,
              upper(trim(route_direction)) as dir, trim(vehicle_id) as vessel,
              trim({block}) as block, clock(scheduled_arrival_dt) as sa,
              clock(scheduled_departure_dt) as sd, clock(actual_arrival_dt) as displayed_a,
              clock(actual_departure_dt) as displayed_d {detail}
              from read_csv([{files}],all_varchar=true,union_by_name=true))
            select *, strftime(day,'%Y%m%d')||number as trip_key,
              concat_ws('|',day,number,route,dir) as full_key,
              case when number<0 then 'negative trip'
                   when day=date '2024-04-25' and route='SB' then 'SB exclusion'
                   else 'retained' end as selection
            from raw""")
    export(db, "selection", """select 'stops' as src,selection,count(*) as n,
        count(distinct full_key) trips,countif(seq=0) origins,count(distinct(full_key,seq)) distinct_rows,
        count(sa) scheduled_arrivals,count(sd) scheduled_departures,count(displayed_a) actual_arrivals,
        count(displayed_d) actual_departures from stops group by selection union all
        select 'trips',selection,count(*),count(distinct full_key),null,count(distinct full_key),
        count(sa),count(sd),count(displayed_a),count(displayed_d) from trips group by selection""")
    export(db, "keys", """with s as (select distinct full_key from stops where selection='retained'),
        t as (select distinct full_key from trips where selection='retained')
        select countif(s.full_key is null) trips_without_stops,
        countif(t.full_key is null) stop_trips_without_metadata, countif(s.full_key=t.full_key) matched_keys
        from s full join t using(full_key)""")
    export(db, "identifiers", """select count(distinct trip_key) short_keys,count(distinct full_key) full_keys,
        count(distinct (trip_key,seq)) unique_visits, count(*) visits,
        countif(seq=0) origins, countif(seq=0 and sa is null) structural_arrivals,
        countif(seq=0 and displayed_a is not null) recorded_origin_arrivals,
        countif(sa<>sd) differing_schedule_clocks from stops where selection='retained'""")


def join_sources(db):
    for alias in ["decomposition", "baseline", "calendar"]:
        db.execute(f"create view {alias} as from {literal(paths[alias])}")
    # Check both compact keys before joining. Full key retains route and direction.
    for name in ["decomposition", "baseline"]:
        assert db.execute(f"""select count(*)=count(distinct row_id)
            and count(*)=count(distinct (trip_key,stop_sequence)) from {name}""").fetchone()[0]
    assert db.execute("""select count(*) from decomposition full join baseline
        using(row_id,trip_key,stop_sequence,route_id,direction)
        where decomposition.row_id is null or baseline.row_id is null""").fetchone()[0] == 0
    db.execute("""create table visits as
        with meta as (select full_key, mode(vessel) trip_vessel,mode(block) trip_block,
                        count(*) metadata_rows from trips where selection='retained' group by full_key)
        select s.*, m.trip_vessel,m.trip_block,m.metadata_rows, c.schedule_daytype day_type,
          c.schedule_season season, d.row_id, d.stop_id, d.service_date,
          d.scheduled_time_original::timestamp as reference,
          d.actual_arrival_time::timestamp as aa,
          case when s.seq=0 then refine(sd,displayed_d,variance_s(dv))
               else d.actual_departure_time::timestamp end as ad,
          d.expected_arrival_time::timestamp as ea,d.expected_departure_time::timestamp as ed,
          d.arrival_delay_min as residual,d.departure_delay_min as dep_residual,
          d.lateness_vs_original_schedule_min as original_lateness,
          d.inherited_prev_trip_delay as inherited, d.carried_within_trip_delay as carried,
          d.upstream_wait as wait_min,d.upstream_landside_delay as land,
          d.upstream_waterside_delay as water,
          coalesce(b.is_terminal_stop,false) as terminal,b.trip_incomplete,
          b.model_ineligible_from_incomplete as ineligible,b.prev_stop_boardings,
          b.prev_stop_alightings,b.prev_stop_onboard,b.prev_stop_load_factor,b.vessel_capacity,
          b.env_wind_speed_mps,b.env_precipitation_mm,b.prev_stop_hourly_vessel_count_all
        from stops s left join meta m using(full_key)
        left join decomposition d on s.trip_key=d.trip_key and s.seq=d.stop_sequence
            and s.route=d.route_id and s.dir=d.direction
        left join baseline b on d.row_id=b.row_id
        left join calendar c on s.day=c.date where s.selection='retained'""")
    export(db, "joins", """select count(*) n,count(distinct(trip_key,seq)) distinct_keys,
        count(row_id) linked,countif(seq>0 and row_id is null) missing_direct,
        countif(day<>service_date or landing<>stop_id) inconsistent,
        countif(day_type is null) unclassified,countif(vessel<>trip_vessel) vessel_conflicts,
        countif(block<>trip_block) block_conflicts,countif(metadata_rows>1) many_metadata,
        countif(trip_vessel is null) no_trip_vessel from visits""")
    assert db.execute("""select count(*)=count(distinct(trip_key,seq))
        and count(row_id)=(select count(*) from decomposition)
        and countif(seq>0 and row_id is null)=0 and countif(day_type is null)=0 from visits""").fetchone()[0]
    export(db, "clocks", """select case when seq=0 then 'origin' when terminal then 'terminal'
          else 'interior' end as position,count(*) as n,
        count(*)-count(sa) missing_sa,count(*)-count(sd) missing_sd,
        count(*)-count(displayed_a) missing_raw_arr,count(*)-count(displayed_d) missing_raw_dep,
        count(*)-count(aa) missing_arr,count(*)-count(ad) missing_dep,
        countif(seq>0 and reference is distinct from coalesce(sd,sa)) ref_mismatch,
        countif(seq>0 and aa is distinct from refine(sa,displayed_a,variance_s(av))) arr_mismatch,
        countif(seq>0 and ad is distinct from refine(sd,displayed_d,variance_s(dv))) dep_mismatch,
        countif(seq=0 and ad is not null and displayed_d is null) variance_only,
        countif(seq=0 and ad<>displayed_d) corrected_origins
        from visits group by 1""")


def main():
    db = connect()
    db.execute("set timezone='America/New_York'")
    db.execute("""create macro clock(x) as try_strptime(trim(x),
       ['%m/%d/%Y %H:%M','%m/%d/%Y %I:%M:%S %p','%m/%d/%Y %H:%M:%S','%m/%d/%Y %I:%M %p']);
       create macro variance_s(x) as case when contains(x,':')
           then epoch(try_cast(case when len(string_split(x,':'))=2 then '00:'||x else x end as interval))
           else try_cast(x as double) end;
       create macro refine(s,a,v) as case
           when v is null or s is null then a
           when a is null then s+v*interval 1 second
           when date_trunc('minute',s+abs(v)*interval 1 second)=date_trunc('minute',a)
                then s+abs(v)*interval 1 second
           when date_trunc('minute',s-abs(v)*interval 1 second)=date_trunc('minute',a)
                then s-abs(v)*interval 1 second
           when a>=s then s+abs(v)*interval 1 second else s-abs(v)*interval 1 second end;
       create macro minutes(x) as epoch(x)/60.0;""")
    load_raw(db)
    join_sources(db)
    from src.measures import build
    build(db)


if __name__ == "__main__":
    main()
