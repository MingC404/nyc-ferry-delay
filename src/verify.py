"""Regression checks for the audited snapshot and the offline HTML."""
from html.parser import HTMLParser
import re
import pandas as pd
from src.common import TABLES, ROOT


class Resources(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag in {"script", "link", "img", "iframe"}:
            for key, value in attrs:
                if key in {"src", "href"}:
                    assert value.startswith("data:"), "Non-embedded resource"


def read(name):
    return pd.read_csv(TABLES / (name + ".csv"))


def main():
    raw = read("raw_sources").set_index("source")
    assert raw.loc["AIS", "records"] == 124515608
    assert raw.loc["Swiftly", "records"] == 43580051
    assert raw.files.sum() == 50
    assert read("clocks")[["arr_mismatch","dep_mismatch","ref_mismatch"]].sum().sum() == 0
    assert read("exposure_check").sum().sum() == 0
    checks = read("errors").set_index("test")
    assert checks.drop("without_wait").failed.sum() == 0
    assert checks.loc["schedule_error","n"] == checks.loc["residual_error","n"] == 595357
    assert read("pair_checks").n.sum() == 753489
    trips = read("trip_network").iloc[0]
    assert trips.n == 140418 and trips.paths == 133475
    assert abs(trips.added + trips.recovery - trips.path_net) < 1e-6
    for dim in ["calendar","hour","route","direction","service","month","season"]:
        assert read("trip_"+dim).terminals.sum() == trips.terminals
    for threshold in ["low","high"]:
        events = read("events_"+threshold)
        assert events.n.sum() == 595357
        assert (events.at_risk + events.already_late == events.n).all()
        assert (events.recoveries + events.persisting == events.already_late).all()

    departures = read("dep_network").iloc[0]
    assert (departures.n, departures.late, departures.severe) == (600924, 111953, 26977)
    for dim in ["route", "service", "hour", "month", "season", "sequence", "calendar", "route_hour"]:
        summary = read("dep_"+dim)
        assert summary.n.sum() == departures.n and summary.late.sum() == departures.late
    dep = read("dep_checks").iloc[0]
    assert dep.possible_pairs == dep.paired + dep.missing_current + dep.missing_previous
    assert dep.decomposed == dep.paired - dep.missing_arrival == 460247
    assert dep.failed == 0 and dep.max_abs < 1e-6
    for dim in ["route","hour","segment"]:
        parts = read("dep_split_"+dim)
        assert parts.n.sum() == dep.decomposed
        assert (parts.dwell + parts.sail - parts.mean_change).abs().max() < 1e-6
    for threshold in ["low","high"]:
        pairs = read("dep_events_"+threshold)
        assert pairs.n.sum() == dep.paired == 461876
        assert (pairs.at_risk + pairs.already_late == pairs.n).all()
        assert (pairs.recovers + pairs.persists == pairs.already_late).all()
        assert (pairs.starts <= pairs.at_risk).all()

    html = (ROOT / "reports/phase1_eda.html").read_text(encoding="utf8")
    Resources().feed(html)
    assert html.count('class="plotly-graph-div"') == 10
    for field in ["trip_key", "row_id", "vehicle_id", "full_key", "trip_vessel", "block_id",
                  "actual_arrival_dt", "actual_departure_dt", "BaseDateTime"]:
        assert not re.search(r"\b" + field + r"\b", html), field
    assert not re.search(r"[A-Za-z]:[\\/](?:Users|MUSA)", html)
    assert not re.search(r"20(?:24|25)[01][0-9][0-3][0-9][0-9]{3,5}(?![0-9])", html)
    print("Snapshot, denominators, identities and HTML resource checks passed.")


if __name__ == "__main__":
    main()
