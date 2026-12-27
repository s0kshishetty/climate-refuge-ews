"""Fetch NASA POWER months that come after the historical file, up to last month."""
import pandas as pd
from . import config, nasa_power
from .http_cache import get_json


def main():
    history = pd.read_csv(config.PROCESSED / "climate_monthly_india.csv")
    start = (pd.Period(history.month.max(), "M") + 1).start_time
    end = pd.Timestamp.today().normalize().replace(day=1) - pd.Timedelta(days=1)  # last complete month
    if start > end:
        print("Already up to date.")
        return
    frames = []
    points = pd.read_csv(config.INTERIM / "points_india.csv")
    for i, p in enumerate(points.itertuples(), 1):
        params = {"parameters": ",".join(nasa_power.VARS), "community": "AG", "latitude": p.lat,
                  "longitude": p.lon, "start": f"{start:%Y%m%d}", "end": f"{end:%Y%m%d}", "format": "JSON"}
        # recent values can arrive late or be revised, so always ask again
        body = get_json(nasa_power.URL, params, source="nasa_power_recent", refresh=True, pause=2.0)
        frames.append(nasa_power.parse(body).rename_axis("date").reset_index().assign(region=p.region))
        print(f"[{i}/{len(points)}] {p.region}")
    out = config.PROCESSED / "climate_recent_india.csv"
    nasa_power.monthly(pd.concat(frames)).to_csv(out, index=False)
    print("Saved", out)


if __name__ == "__main__":
    main()
