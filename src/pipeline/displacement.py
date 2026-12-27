"""Audit IDMC disaster displacement for Asia and build the country-year table."""
import pandas as pd
from . import config

FOLDER = config.RAW / "idmc"
TRAIN_YEARS = range(2009, 2019)


def load():
    files = sorted(FOLDER.glob("*.csv"))
    if len(files) != 1:
        raise SystemExit(f"Put exactly one IDMC disasters CSV in {FOLDER} (found {len(files)}).")
    return pd.read_csv(files[0], encoding="utf-8-sig")


def country_year(events):
    """One row per country and year. No record stays empty, it is not called zero."""
    d = events[(events.hazard_category_name == "Weather related") & events.iso3.isin(config.ASIA)].copy()
    d["new_displacement"] = pd.to_numeric(d.new_displacement, errors="coerce")
    g = d.groupby(["iso3", "year"])
    out = pd.DataFrame({"events": g.size(), "displaced": g.new_displacement.sum(min_count=1),
                        "events_without_figure": g.new_displacement.apply(lambda x: int(x.isna().sum()))})
    for name in ("Flood", "Storm", "Drought"):
        out[f"{name.lower()}_events"] = d[d.hazard_type_name == name].groupby(["iso3", "year"]).size()
    years = range(int(events.year.min()), int(events.year.max()) + 1)
    out = out.reindex(pd.MultiIndex.from_product([config.ASIA, years], names=["iso3", "year"])).reset_index()
    out["has_record"] = out.events.notna()
    return d, out


def table(df):
    head = "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns)
    return "\n".join([head] + ["| " + " | ".join(map(str, r)) + " |" for r in df.itertuples(index=False)])


def main():
    events = load()
    d, out = country_year(events)
    pop = pd.read_csv(config.PROCESSED / "worldbank_asia.csv")
    pop = pop[pop.indicator == "population"][["iso3", "year", "value"]].rename(columns={"value": "population"})
    out = out.merge(pop, on=["iso3", "year"], how="left")
    out["per_100k"] = out.displaced / out.population * 100_000
    out.to_csv(config.PROCESSED / "displacement_asia.csv", index=False)

    g = out[out.has_record].groupby("iso3")
    coverage = pd.DataFrame({"years_with_records": g.year.count(), "first": g.year.min(), "last": g.year.max(),
                             "events": g.events.sum().astype(int)}).reindex(config.ASIA).fillna(0).astype(int)
    train = out[out.year.isin(TRAIN_YEARS) & out.population.notna()]
    rate = train.per_100k[train.has_record]  # missing records are never treated as zero
    rate = rate.dropna()  # records with no usable figure are left out
    cuts = pd.DataFrame([{"threshold_per_100k": t, "high_country_years": int((rate >= t).sum()),
                          "share_pct": round(100 * float((rate >= t).mean()), 1)} for t in (10, 50, 100, 500, 1000)])
    types = d.hazard_type_name.value_counts().rename_axis("hazard").reset_index(name="events")
    parts = ["# IDMC displacement audit (Asia, weather-related)",
             f"- rows in file: {len(events)}\n- Asian weather-related rows: {len(d)}\n"
             f"- years: {events.year.min()} to {events.year.max()}\n"
             f"- rows without a displacement figure: {int(d.new_displacement.isna().sum())}\n"
             f"- duplicated rows: {int(d.duplicated().sum())}\n"
             f"- country-years with no record: {int((~out.has_record).sum())} of {len(out)}",
             "## Hazard types", table(types),
             "## Coverage by country", table(coverage.rename_axis("iso3").reset_index()),
             "## Possible 'high displacement' thresholds (training years 2009-2018 only)",
             f"Quartiles of displaced per 100,000: {[round(float(q), 1) for q in rate.quantile([.25, .5, .75])]}",
             table(cuts),
             "Source: IDMC Global Internal Displacement Database, via HDX. Check the licence on the HDX page."]
    (config.DOCS / "displacement_audit.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print("Wrote docs/displacement_audit.md")


if __name__ == "__main__":
    main()
