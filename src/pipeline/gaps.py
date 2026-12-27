"""Where are displacement records missing? Nothing is filled in."""
import pandas as pd
from . import config, displacement

SPLITS = {"train": range(2009, 2019), "validation": range(2019, 2022), "test": range(2022, 2026)}
THRESHOLD = 100  # proposed, per 100,000 people


def classify(grid):
    """Label each country-year. Every gap stays 'Insufficient Data'."""
    out = grid.sort_values(["iso3", "year"]).copy()
    span = out[out.has_record].groupby("iso3").year.agg(["min", "max"])
    first, last = out.iso3.map(span["min"]), out.iso3.map(span["max"])
    out["status"] = "gap_between_records"
    out.loc[out.year < first, "status"] = "before_first_record"
    out.loc[out.year > last, "status"] = "after_last_record"
    out.loc[first.isna(), "status"] = "never_recorded"
    out.loc[out.has_record, "status"] = "recorded"
    return out


def main():
    events = displacement.load()
    _, grid = displacement.country_year(events)
    pop = pd.read_csv(config.PROCESSED / "worldbank_asia.csv")
    pop = pop[pop.indicator == "population"][["iso3", "year", "value"]].rename(columns={"value": "population"})
    g = classify(grid.merge(pop, on=["iso3", "year"], how="left"))
    g["per_100k"] = g.displaced / g.population * 100_000
    g["label"] = "Insufficient Data"
    usable = g.has_record & g.per_100k.notna() & (g.events_without_figure == 0)
    g.loc[usable, "label"] = (g.per_100k[usable] >= THRESHOLD).map({True: "high", False: "not_high"})
    # a partial total at or above the threshold is still certainly high
    g.loc[g.has_record & (g.per_100k >= THRESHOLD), "label"] = "high"
    g.to_csv(config.PROCESSED / "displacement_gaps.csv", index=False)

    status = g.status.value_counts().rename_axis("status").reset_index(name="country_years")
    by_year = g.groupby("year").has_record.sum().astype(int).rename("countries_with_record").reset_index()
    rows = []
    for name, years in SPLITS.items():
        d = g[g.year.isin(years)]
        rows.append({"split": name, "country_years": len(d), "high": int((d.label == "high").sum()),
                     "not_high": int((d.label == "not_high").sum()),
                     "insufficient": int((d.label == "Insufficient Data").sum())})
    countries = []
    for iso in config.ASIA:
        d = g[g.iso3 == iso]
        n = {k: int((d[d.year.isin(v)].label != "Insufficient Data").sum()) for k, v in SPLITS.items()}
        missing = ", ".join(str(y) for y in d[~d.has_record].year) or "none"
        countries.append({"iso3": iso, **n, "missing_years": missing})
    zero = int((pd.to_numeric(events.new_displacement, errors="coerce") == 0).sum())
    parts = ["# Displacement data coverage",
             "A missing record is **Insufficient Data**, not zero and not low risk. IDMC notes that small and "
             "remote events are under-reported.",
             f"Rows in the source file with a displacement of exactly 0: {zero}",
             "## Record status", displacement.table(status),
             "## Countries with a weather-related record, by year", displacement.table(by_year),
             f"## Usable labels (threshold {THRESHOLD} per 100,000, not yet final)", displacement.table(pd.DataFrame(rows)),
             "## By country (number of usable years per split)", displacement.table(pd.DataFrame(countries))]
    (config.DOCS / "displacement_gaps.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print("Wrote docs/displacement_gaps.md")


if __name__ == "__main__":
    main()
