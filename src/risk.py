"""Chronological trip risk benchmarks. No realized operating features enter X."""
import os
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "3"

import tomllib
import joblib
import numpy as np
import pandas as pd
from sklearn import metrics as m
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder
from .common import ROOT, TABLES, DATA, connect

C = tomllib.loads((ROOT / "config/models.toml").read_text())
BLOCKS = {"Service": ["route", "direction", "stops"], "Clock": ["hr"],
          "Calendar": ["weekday", "month"]}


def masks(frame):
    day = frame.day
    return (day <= C["train_end"], day.between(C["validation_start"], C["validation_end"]),
            day >= C["test_start"])


def trips():
    db = connect()
    result = db.sql(f"""
        select day, route, dir as direction, hour(max(sd) filter(seq=0)) hr,
               countif(not terminal) stops, isodow(day) weekday, month(day) as month,
               count(dep) filter(not terminal)=stops as complete,
               max(dep) filter(not terminal)>{C['severe_minutes']} as severe,
               max(prev_stop_onboard)>{C['pressure_limit']} as pressure,
               max(prev_stop_onboard)>max(vessel_capacity) as inconsistent,
               max(vessel_capacity) capacity
        from 'processed/panel.parquet' group by trip_key,day,route,dir
        order by day,route,dir,hr,trip_key""").df()
    assert len(result)==140418 and result.complete.sum()==135565
    assert not result.drop(columns='severe').isna().any().any()
    result.groupby(["capacity","complete"]).agg(n=("day","size"),pressure=("pressure","sum"),
        inconsistent=("inconsistent","sum")).to_csv(TABLES/"cohorts.csv")
    return result


def scores(y, p):
    return dict(n=len(y), events=int(y.sum()), prevalence=y.mean(), predicted=p.mean(),
                auc=m.roc_auc_score(y,p) if y.nunique()>1 else None,
                ap=m.average_precision_score(y,p) if y.sum() else None,
                brier=m.brier_score_loss(y,p))


def save(rows, name):
    pd.DataFrame(rows).to_csv(TABLES/(name+".csv"),index=False)


def experiment(frame, label):
    X = frame[sum(BLOCKS.values(), [])].astype("category")
    y = frame[label].astype(int)
    tr, va, te = masks(frame)
    # Infer category levels only on training data. New levels become missing.
    for col in X:
        X[col] = X[col].cat.set_categories(sorted(X.loc[tr,col].unique()))
    models = {}
    all_cols = list(X)
    models["Logistic"] = (make_pipeline(OneHotEncoder(handle_unknown="ignore"),
                            LogisticRegression(max_iter=500)), all_cols)
    for leaves in C["leaves"]:
        models[f"Boost {leaves}"] = (tree(leaves), all_cols)
    rows = []
    def fit(name, estimator, cols):
        estimator.fit(X.loc[tr,cols],y[tr])
        p = estimator.predict_proba(X[cols])[:,1]
        rows.append(dict(model=name,split="Validation",**scores(y[va],p[va])))
        return p

    probs = {"Prevalence": np.full(len(X),y[tr].mean())}
    for name,(model,cols) in models.items():
        probs[name] = fit(name,model,cols)
    winner = max(rows,key=lambda r:r["ap"])["model"]
    best_tree = max(rows[1:],key=lambda r:r["ap"])["model"]
    for group, drop in BLOCKS.items():
        key = "Without "+group
        probs[key] = fit(key,tree(int(best_tree.split()[1])),[c for c in X if c not in drop])
    for name,p in probs.items():
        rows.append(dict(model=name,split="Test",**scores(y[te],p[te])))
    save(rows,label+"_scores")
    print(label, winner, tr.sum(),va.sum(),te.sum(),flush=True)
    joblib.dump((models[winner][0],X.dtypes,C), DATA/(label+".joblib"))
    risk = probs[winner]
    diagnostics = []
    for col in ["route","month"]:
        for group, part in frame[te].groupby(col):
            ix = frame.index.isin(part.index)
            diagnostics.append(dict(group=col,value=group,**scores(y[ix],risk[ix])))
    save(diagnostics,label+"_slices")
    pd.DataFrame(dict(p=risk[te],y=y[te])).groupby(pd.qcut(risk[te],10,
        duplicates="drop"),observed=True).agg(n=("p","size"),forecast=("p","mean"),
        observed=("y","mean")).to_csv(TABLES/(label+"_calibration.csv"),index=False)
    grid = []
    for threshold in np.r_[np.arange(101)/100,1.01]:
        for split,mask in [("val",va),("test",te)]:
            tn,fp,fn,tp = m.confusion_matrix(y[mask],risk[mask]>=threshold).ravel()
            grid.append(dict(split=split,threshold=threshold,tp=tp,fp=fp,fn=fn,tn=tn))
    save(grid,label+"_policy")
    save([dict(winner=winner,tree=best_tree,train=tr.sum(),validation=va.sum(),
               test=te.sum(),train_rate=y[tr].mean())],label+"_selection")


def tree(leaves):
    return HistGradientBoostingClassifier(max_leaf_nodes=leaves,max_iter=C["rounds"],
        learning_rate=C["learning_rate"],min_samples_leaf=C["min_leaf"],
        categorical_features="from_dtype",early_stopping=False,random_state=C["seed"])


if __name__=="__main__":
    data = trips()
    experiment(data[data.complete].copy(),"severe")
    experiment(data[~data.inconsistent].copy(),"pressure")
