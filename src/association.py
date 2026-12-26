"""Retrospective models of adjacent departure levels and changes."""
from .risk import C, masks, save, connect, TABLES, np, pd, m
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import Ridge
from scipy.sparse import hstack


def run():
    db = connect()
    df = db.sql("""
    with visits as (
        select day, trip_key, route, dir, seq, landing_name, day_type, hour(sd) hr,
            dep, terminal, lag(dep) over w as upstream, lag(seq) over w as last_seq,
            planned_sailing, prev_stop_onboard as onboard, vessel_capacity as capacity,
            prev_stop_boardings as boarding, prev_stop_alightings as alighting,
            env_wind_speed_mps as wind, env_precipitation_mm as rain,
            prev_stop_hourly_vessel_count_all as traffic
        from 'processed/panel.parquet' window w as (partition by trip_key order by seq))
    select * exclude(trip_key,terminal,last_seq) from visits
    where not terminal and upstream is not null and dep is not null and seq=last_seq+1
    order by day, trip_key, seq""").df()
    assert len(df)==461876
    tr, _, te = masks(df)
    fixed = ["route","dir","landing_name","day_type","hr","seq"]
    operational = ["planned_sailing"]
    flow = ["onboard","capacity","boarding","alighting"]
    context = ["wind","rain","traffic"]
    num = operational+flow+context+["upstream"]
    raw = df[num].astype(float).replace([np.inf,-np.inf],np.nan)
    z = raw.fillna(raw[tr].median())
    assert np.isfinite(z.values).all()
    z = pd.DataFrame(StandardScaler().fit(z[tr]).transform(z),columns=num)
    fe = OneHotEncoder(handle_unknown="ignore").fit(df.loc[tr,fixed]).transform(df[fixed])
    y = df.dep
    out = []
    def evaluate(name, pred):
        actual = y[te].values
        lag = df.upstream[te].values
        out.append(dict(model=name,train=tr.sum(),test=te.sum(),r2=m.r2_score(actual,pred),
            change_r2=m.r2_score(actual-lag,pred-lag),mae=m.mean_absolute_error(actual,pred),
            rmse=m.root_mean_squared_error(actual,pred)))
    evaluate("Persistence",df.upstream[te].values)
    # Training-only timetable offset, with pooled fallback for unseen cells.
    keys = ["route","dir","landing_name","hr","day_type"]
    offsets = df[tr].groupby(keys).dep.median()
    typical = df[te].join(offsets.rename("typical"),on=keys).typical
    evaluate("Historical median",typical.fillna(y[tr].median()).values)
    full = operational+flow+context
    for name,cols in [("Fixed effects",[]),("+ Schedule",operational),
                      ("+ Passenger flows",operational+flow),("+ Environment",full),
                      ("Fixed + prior",["upstream"]),("All + prior",full+["upstream"])]:
        x = hstack([fe,z[cols].to_numpy()],format="csr") if cols else fe
        model = Ridge(alpha=C["ridge_alpha"],solver="lsqr",tol=1e-6)
        model.fit(x[tr.values],y[tr])
        evaluate(name,model.predict(x[te.values]))
    save(out,"associations")
    df.loc[tr,num+["dep"]].corr().to_csv(TABLES/"correlations.csv")
    pd.DataFrame({"missing":raw.isna().sum()}).to_csv(TABLES/"missing.csv")
    print(pd.DataFrame(out).round(4).to_string(index=False))


if __name__=="__main__":
    run()
