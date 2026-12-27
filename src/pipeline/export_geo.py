"""Write the map GeoJSON from geoBoundaries (or an official India file you supply)."""
import argparse, json
from shapely.geometry import mapping, shape
from . import config, points

OUT = config.ROOT / "frontend" / "public" / "geo"


def feature(geom, tolerance, **props):
    return {"type": "Feature", "properties": props,
            "geometry": mapping(shape(geom).simplify(tolerance, preserve_topology=True))}


def save(name, features):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps({"type": "FeatureCollection", "features": features}))
    print(name, len(features), "shapes")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--india-file", help="GeoJSON of Indian states from an official source")
    ap.add_argument("--name-field", default="shapeName")
    a = ap.parse_args()
    asia = []
    for iso in config.ASIA:
        try:
            meta, feats = points.boundaries(iso, "ADM0")
            asia += [feature(f["geometry"], 0.03, iso3=iso, name=meta.get("boundaryName", iso)) for f in feats]
        except (RuntimeError, KeyError, ValueError) as err:
            print("No boundary for", iso, err)
    save("asia.geojson", asia)
    feats = (json.load(open(a.india_file, encoding="utf-8"))["features"] if a.india_file
             else points.boundaries("IND", "ADM1")[1])
    wanted = {points.plain(s): s for s in config.STATES}
    india = []
    for f in feats:
        raw = f["properties"][a.name_field]
        state = wanted.get(points.plain(raw))
        india.append(feature(f["geometry"], 0.01, name=state or raw, state=state))
    save("india.geojson", india)
    print("States not matched:", sorted(set(config.STATES) - {f["properties"]["state"] for f in india}) or "none")


if __name__ == "__main__":
    main()
