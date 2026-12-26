"""Export rounded landing summaries and simplified borough outlines only."""
import json
import pandas as pd
from .common import TABLES, catalog


def features(index):
    return json.loads(catalog[index].read_text(encoding="utf-8-sig"))["features"]


def run():
    totals = pd.read_csv(TABLES/"dep_stop.csv").groupby("landing_name")[["n","late"]].sum()
    points = {f["properties"]["stop_name"]: f["geometry"]["coordinates"][:2]
              for f in features(151)}
    assert set(points)==set(totals.index) and totals.n.sum()==600924
    coords = pd.DataFrame.from_dict(points,orient="index",columns=["lon","lat"]).round(4)
    totals.join(coords).to_csv(TABLES/"harbor.csv")
    lines = []
    for feature in features(149):
        for polygon in feature["geometry"]["coordinates"]:
            ring = polygon[0]
            if len(ring)<120:
                continue
            line = [ring[0]]
            for x,y in ring:
                if abs(x-line[-1][0])+abs(y-line[-1][1])>.0013:
                    line.append([x,y])
            lines.extend(line+[ring[0],[None,None]])
    pd.DataFrame(lines,columns=["lon","lat"]).round(4).to_csv(TABLES/"shore.csv",index=False)


if __name__=="__main__":
    run()
