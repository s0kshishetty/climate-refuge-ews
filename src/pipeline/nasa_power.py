"""Download daily NASA POWER data and aggregate to region-months."""
import argparse
import numpy as np
import pandas as pd
from . import config
from .http_cache import get_json

URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
VARS = ["T2M", "T2M_MAX", "PRECTOTCORR", "RH2M", "WS10M"]


def parse(body):
    fill = body.get("header", {}).get("fill_value", -999)
    df = pd.DataFrame(body["properties"]["parameter"])
    df.index = pd.to_datetime(df.index, format="%Y%m%d")
    return df.astype(float).replace(float(fill), np.nan)


def monthly(daily, min_share=0.9):
    """Average points per day, then aggregate. Sparse months stay empty."""
    day = daily.groupby(["region", "date"])[VARS].mean().reset_index()
    day["month"] = day.date.dt.to_period("M")
    g = day.groupby(["region", "month"])
    how = {"T2M": "mean", "T2M_MAX": "max", "PRECTOTCORR": "sum", "RH2M": "mean", "WS10M": "mean"}
    out = g.agg(how)
    days = out.index.get_level_values("month").days_in_month
    for v in VARS:
        valid = g[v].count()
        out[v] = out[v].where(valid >= min_share * days)
        out[f"{v}_valid_days"] = valid
    return out.reset_index()


def download(scope, start, end):
    points = pd.read_csv(config.INTERIM / f"points_{scope}.csv")
    frames, failed = [], []
    for i, p in enumerate(points.itertuples(), 1):
        params = {"parameters": ",".join(VARS), "community": "AG", "latitude": p.lat, "longitude": p.lon,
                  "start": f"{start}0101", "end": f"{end}1231", "format": "JSON"}
        try:
            df = parse(get_json(URL, params, source="nasa_power", pause=2.0))
        except (RuntimeError, KeyError, ValueError) as err:
            failed.append(f"{p.region} ({p.lat}, {p.lon}): {err}")
            continue
        frames.append(df.rename_axis("date").reset_index().assign(region=p.region))
        print(f"[{i}/{len(points)}] {p.region}")
    if failed:
        raise SystemExit("Not saved, because some points failed. Rerun; finished ones are cached.\n" + "\n".join(failed))
    out = config.PROCESSED / f"climate_monthly_{scope}.csv"
    monthly(pd.concat(frames)).to_csv(out, index=False)
    print("Saved", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("scope", choices=["india", "asia"])
    ap.add_argument("--start", type=int, default=1981)
    ap.add_argument("--end", type=int, default=2025)
    a = ap.parse_args()
    download(a.scope, a.start, a.end)
