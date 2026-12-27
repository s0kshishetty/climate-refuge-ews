"""Compare IDMC gaps with GLIDE's event list. Fills nothing and changes no label."""
import pandas as pd
from . import config, displacement

WEATHER = {"FL", "FF", "TC", "ST", "VW", "TO", "DR", "HT", "CW", "WV", "LS", "MS", "SL", "AV", "WF", "SS"}


def clean(raw):
    """Country code comes from geocode or the GLIDE number. Coordinates are not used."""
    d = raw.copy()
    from_geo = d.geocode.astype(str).str.strip().str.upper().str.extract(r"^([A-Z]{3})$")[0]
    from_id = d.glidenumber.astype(str).str.strip().str.upper().str.extract(r"-([A-Z]{3})$")[0]
    d["iso3"] = from_geo.fillna(from_id)
    d["year"] = pd.to_numeric(d.year, errors="coerce")
    d = d[d.event.isin(WEATHER) & d.year.between(2008, 2025)]
    no_code = d[d.iso3.isna()]
    d = d[d.iso3.isin(config.ASIA)].drop_duplicates(["iso3", "event", "year", "month", "day"])
    return d, no_code


def compare(gaps, glide):
    counts = glide.groupby(["iso3", "year"]).size().rename("glide_events").reset_index()
    out = gaps.merge(counts, on=["iso3", "year"], how="left")
    out["glide_events"] = out.glide_events.fillna(0).astype(int)  # zero LISTED events, not zero disasters
    return out


def main():
    files = sorted((config.RAW / "glide").glob("*.csv"))
    if len(files) != 1:
        raise SystemExit(f"Put exactly one GLIDE CSV in data/raw/glide (found {len(files)}).")
    raw = pd.read_csv(files[0], encoding="utf-8-sig")
    glide, no_code = clean(raw)
    out = compare(pd.read_csv(config.PROCESSED / "displacement_gaps.csv"), glide)
    out.to_csv(config.PROCESSED / "glide_check.csv", index=False)
    g = out.assign(listed=out.glide_events > 0).groupby("status")
    summary = pd.DataFrame({"country_years": g.size(), "with_glide_event": g.listed.sum()}).reset_index()
    summary["share_pct"] = (100 * summary.with_glide_event / summary.country_years).round(1)
    gap = out[(out.status != "recorded") & (out.glide_events > 0)]
    by_country = gap.groupby("iso3").size().sort_values(ascending=False).rename("gap_years_with_event").reset_index()
    parts = ["# GLIDE cross-check of IDMC gaps",
             "A listed event shows a disaster was reported, not that people were displaced. "
             "No listed event does not show that nothing happened. All gaps remain Insufficient Data.",
             f"- GLIDE rows read: {len(raw)}\n- Asian weather events used (after removing repeats): {len(glide)}\n"
             f"- weather rows 2008-2025 with no country code, any region (not used): {len(no_code)}",
             "## By IDMC record status", displacement.table(summary),
             "## Gap years that have a listed event", displacement.table(by_country),
             "Source: GLIDE Initiative, via HDX. Check the licence on the HDX page."]
    (config.DOCS / "glide_check.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print("Wrote docs/glide_check.md")


if __name__ == "__main__":
    main()
