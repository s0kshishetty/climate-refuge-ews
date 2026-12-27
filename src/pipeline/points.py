"""Make several sampling points per region from geoBoundaries polygons."""
import argparse, json, unicodedata
import pandas as pd
from shapely.geometry import Point, shape
from . import config
from .http_cache import get_json

API = "https://www.geoboundaries.org/api/current/gbOpen/{iso}/{level}/"


def plain(name):
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return " ".join(text.replace("&", "and").split()).lower()


def grid_points(geom, n=9):
    """Up to about n x n centre points that fall inside the polygon."""
    minx, miny, maxx, maxy = geom.bounds
    dx, dy = (maxx - minx) / n, (maxy - miny) / n
    pts = [Point(minx + (i + .5) * dx, miny + (j + .5) * dy) for i in range(n) for j in range(n)]
    pts = [p for p in pts if geom.contains(p)] or [geom.representative_point()]
    return [(round(p.y, 3), round(p.x, 3)) for p in pts]


def thin(items, limit):
    step = max(1, len(items) / limit)
    return [items[int(i * step)] for i in range(min(limit, len(items)))]


def boundaries(iso, level):
    meta = get_json(API.format(iso=iso, level=level), source="boundaries")
    geo = get_json(meta["gjDownloadURL"], source="boundaries")
    return meta, geo["features"]


def build(scope, per_region):
    rows, attribution, problems = [], [], []
    targets = [("IND", "ADM1")] if scope == "india" else [(i, "ADM0") for i in config.ASIA]
    wanted = {plain(s): s for s in config.STATES}
    for iso, level in targets:
        try:
            meta, features = boundaries(iso, level)
        except (RuntimeError, KeyError, TypeError, ValueError) as err:
            problems.append(f"{iso}: {err}")
            continue
        attribution.append({k: meta.get(k) for k in ("boundaryISO", "boundarySource", "boundaryLicense")})
        for f in features:
            region = iso
            if scope == "india":
                region = wanted.get(plain(f["properties"]["shapeName"]))
                if not region:
                    continue
            for lat, lon in thin(grid_points(shape(f["geometry"])), per_region):
                rows.append({"region": region, "lat": lat, "lon": lon})
    out = pd.DataFrame(rows, columns=["region", "lat", "lon"])
    out.to_csv(config.INTERIM / f"points_{scope}.csv", index=False)
    (config.INTERIM / f"points_{scope}_attribution.json").write_text(json.dumps(attribution, indent=2))
    expected = config.STATES if scope == "india" else config.ASIA
    missing = sorted(set(expected) - set(out.region))
    print(f"{out.region.nunique()}/{len(expected)} regions, {len(out)} points")
    print("Missing:", missing or "none")
    for p in problems:
        print("Problem:", p)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("scope", choices=["india", "asia"])
    ap.add_argument("--per-region", type=int, default=5)
    a = ap.parse_args()
    build(a.scope, a.per_region)
