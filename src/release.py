"""Validate the V1 snapshot and stage the offline HTML. No network or Git actions."""
import re
from datetime import date
from .verify import Resources, read, ROOT
from .risk import BLOCKS, C



def checks():
    assert set(sum(BLOCKS.values(),[])) == {"route","direction","stops","hr","month","weekday"}
    assert C["severe_minutes"]==10 and C["pressure_limit"]==150
    for left,right in [("train_end","validation_start"),("validation_end","test_start")]:
        assert (date.fromisoformat(C[right])-date.fromisoformat(C[left])).days>=3
    assert read("harbor").n.sum()==600924 and len(read("harbor"))==25
    assert read("cohorts").inconsistent.sum()==124
    fits=read("associations")
    assert fits.test.eq(83338).all() and fits.r2.iloc[-1].round(3)==.827
    assert fits.change_r2.iloc[-1].round(3)==.159
    for label,n,events,auc,ap in [("severe",24669,1746,.749,.156),("pressure",25174,726,.945,.384)]:
        results=read(label+"_scores")
        candidates=results[(results.split=="Validation") & ~results.model.str.startswith("Without")]
        winner=candidates.loc[candidates.ap.idxmax(),"model"]
        assert winner==read(label+"_selection").winner.iloc[0]
        test=results[(results.split=="Test") & (results.model==winner)].iloc[0]
        assert (test.n,test.events,round(test.auc,3),round(test.ap,3))==(n,events,auc,ap)
        grid=read(label+"_policy")
        val,held=[grid[grid.split==s].set_index("threshold").drop(columns="split") for s in ("val","test")]
        assert (held.tp+held.fn==events).all() and (held.fp+held.tn==n-events).all()
        assert held.tp.is_monotonic_decreasing and held.fp.is_monotonic_decreasing
        if label=="pressure":
            score=val.tp*50-(val.tp+val.fp)*5
            cutoff=score[score==score.max()].index.max()
            assert cutoff==.06 and held.loc[cutoff].tolist()==[589,2504,137,21944]
        else:
            cutoff=(2*val.tp/(2*val.tp+val.fp+val.fn)).idxmax()
            assert cutoff==.11 and held.loc[cutoff].tolist()==[1059,5873,687,17050]


def stage():
    public=ROOT/"public"
    assert {f.name for f in public.iterdir()} <= {"index.html","portfolio.html",".nojekyll"}
    assert 'href="index.html"' in (public/"portfolio.html").read_text(encoding="utf8")
    report=ROOT/"reports/nyc_ferry.html"
    html=report.read_text(encoding="utf8")
    Resources().feed(html)
    assert html.count('class="plotly-graph-div"')==15
    assert all(s in html for s in ["140,000+","960,000+","750,000+","18 months","6,932 trips"])
    forbidden = r"\b(trip_key|full_key|trip_vessel|row_id|vehicle_id|block_id|actual_departure_dt|actual_arrival_dt|BaseDateTime)\b"
    assert not re.search(forbidden,html)
    # Embedded Plotly includes empty tile URL templates. Reject populated keys.
    assert not re.search(r"""(?:api_key|access_token)["']?\s*[:=]\s*["']?[a-zA-Z0-9._-]{8,}""",html,re.I)
    assert not re.search(r"[A-Za-z]:[\\/](?:Users|MUSA)|file:///[a-zA-Z]:|20(?:24|25)[01]\d[0-3]\d\d{3,5}(?!\d)",html)
    for f in (ROOT/"reports/portfolio.css", public/"portfolio.html"):
        assert "file:///" not in f.read_text(encoding="utf8")
    dest=public/"index.html"
    dest.write_bytes(report.read_bytes())
    assert dest.read_bytes()==report.read_bytes()
    print("Aggregate checks passed. Offline copy staged for review in public/.")


if __name__=="__main__":
    checks()
    stage()
