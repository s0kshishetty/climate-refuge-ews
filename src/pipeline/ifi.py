"""Download and audit IFI-Impacts (CC BY-NC 4.0)."""
import argparse, hashlib, shutil
import pandas as pd
import requests
from . import config

URL = "https://zenodo.org/records/16994648/files/India_Flood_Inventory_v3.csv?download=1"
MD5 = "fea75a9ff9eba8fb328eaddfacd21d67"
RAW_FILE = config.RAW / "ifi" / "India_Flood_Inventory_v3.csv"
ALIASES = {"orissa": "odisha", "uttaranchal": "uttarakhand",
           "madras": "tamil nadu",  # the record lists Chennai as its district
           "east rajasthan": "rajasthan", "parts of maharashtra": "maharashtra"}
# Recognised Union Territories: outside the 28-state scope, not unresolved
UTS = {"andaman & nicobar islands": "Andaman and Nicobar Islands", "chandigarh": "Chandigarh",
       "dadar&nagar haveli": "Dadra and Nagar Haveli and Daman and Diu",
       "dadra and nagar haveli": "Dadra and Nagar Haveli and Daman and Diu",
       "daman": "Dadra and Nagar Haveli and Daman and Diu", "diu": "Dadra and Nagar Haveli and Daman and Diu",
       "daman & diu": "Dadra and Nagar Haveli and Daman and Diu",
       "daman and diu": "Dadra and Nagar Haveli and Daman and Diu",
       "delhi": "Delhi", "new delhi": "Delhi", "jammu & kashmir": "Jammu and Kashmir",
       "jammu and kashmir": "Jammu and Kashmir", "ladakh": "Ladakh", "puducherry": "Puducherry"}


def fetch(local=None):
    if not RAW_FILE.exists():
        RAW_FILE.parent.mkdir(parents=True, exist_ok=True)
        if local:
            shutil.copy(local, RAW_FILE)
        else:
            r = requests.get(URL, timeout=120)
            r.raise_for_status()
            RAW_FILE.write_bytes(r.content)
    if hashlib.md5(RAW_FILE.read_bytes()).hexdigest() != MD5:
        raise SystemExit(f"Checksum mismatch: delete {RAW_FILE} and check the Zenodo record.")
    return RAW_FILE


def explode_states(df):
    """One row per event and state. An event listing several states counts in each."""
    names = {s.lower(): s for s in config.STATES}
    out = df.assign(raw_state=df["State"].fillna("").str.split(",")).explode("raw_state")
    out["raw_state"] = out.raw_state.str.strip()
    key = out.raw_state.str.lower().replace(ALIASES)
    out["state"] = key.map(names)
    out["start"] = pd.to_datetime(out["Start Date"], format="%d-%m-%Y %H:%M", errors="coerce")
    out["displaced"] = pd.to_numeric(out["Human Displaced"], errors="coerce")
    return out.drop_duplicates(["UEI", "raw_state"])


def write_resolution(rows):
    """Document every name that did not match a state directly."""
    direct = {s.lower() for s in config.STATES}
    lines = ["# IFI location resolution", "", "| Name in IFI | Resolved to | Status | Events |", "|---|---|---|---|"]
    for name, group in rows[rows.raw_state != ""].groupby("raw_state"):
        low = name.lower()
        if low in direct:
            continue
        if low in UTS:
            target, status = UTS[low], "Union Territory, out of scope"
        elif low in ALIASES:
            target, status = ALIASES[low].title(), "mapped to state"
        else:
            target, status = "-", "UNRESOLVED"
        lines.append(f"| {name} | {target} | {status} | {group.UEI.nunique()} |")
    no_state = int((rows.raw_state == "").sum())
    no_date = rows.loc[rows.start.isna(), "UEI"].drop_duplicates()
    lines += ["", f"Events with no state: {no_state}.",
              f"Events with no usable start date ({len(no_date)}, excluded from labels): {', '.join(no_date)}"]
    (config.DOCS / "location_resolution.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def audit():
    raw = pd.read_csv(RAW_FILE)
    rows = explode_states(raw)
    write_resolution(rows)
    good = rows.dropna(subset=["state", "start"])
    monthly = good.assign(month=good.start.dt.to_period("M")).groupby(["state", "month"]).UEI.nunique()
    monthly.rename("flood_events").to_csv(config.PROCESSED / "ifi_state_month.csv")  # no zero filling
    states = pd.DataFrame(index=pd.Index(config.STATES, name="state"))
    g = good.groupby("state")
    states["events"] = g.UEI.nunique()
    states["first_year"] = g.start.min().dt.year
    states["last_year"] = g.start.max().dt.year
    states["years_with_records"] = g.start.apply(lambda s: s.dt.year.nunique())
    states["numeric_displaced_values"] = g.displaced.count()
    states = states.fillna(0).astype(int).reset_index()
    states.to_csv(config.PROCESSED / "ifi_state_coverage.csv", index=False)
    starts = pd.to_datetime(raw["Start Date"], format="%d-%m-%Y %H:%M", errors="coerce")
    years = starts.dt.year.value_counts().sort_index()
    summary = {
        "events": len(raw),
        "events_without_start_date": int(starts.isna().sum()),
        "first_start": str(starts.min().date()),
        "last_start": str(starts.max().date()),
        "years_with_no_events": [y for y in range(int(years.index.min()), int(years.index.max()) + 1) if y not in years.index],
        "numeric_displaced_values": int(pd.to_numeric(raw["Human Displaced"], errors="coerce").count()),
        "events_per_year_since_2015": {int(y): int(n) for y, n in years.items() if y >= 2015},
        "out_of_scope_ut_names": sorted(n for n in set(rows.raw_state) if n.lower() in UTS),
        "unresolved_names": sorted(n for n in set(rows.loc[rows.state.isna(), "raw_state"])
                                   if n and n.lower() not in UTS),
    }
    return summary, states


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", help="use a CSV you already downloaded")
    fetch(ap.parse_args().file)
    print(audit()[0])
