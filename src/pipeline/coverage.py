"""Write docs/coverage_report.md from whatever has actually been downloaded."""
import pandas as pd
from . import config, ifi


def table(df):
    head = "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns)
    return "\n".join([head] + ["| " + " | ".join(map(str, r)) + " |" for r in df.itertuples(index=False)])


def climate(scope, expected):
    path = config.PROCESSED / f"climate_monthly_{scope}.csv"
    if not path.exists():
        return "Not downloaded yet."
    df = pd.read_csv(path)
    values = [c for c in ("T2M", "T2M_MAX", "PRECTOTCORR", "RH2M", "WS10M") if c in df]
    g = df.groupby("region")
    out = pd.DataFrame({"first": g.month.min(), "last": g.month.max(), "months": g.month.nunique(),
                        "missing_values": g[values].apply(lambda x: int(x.isna().sum().sum()))}).reset_index()
    return f"Regions missing: {sorted(set(expected) - set(df.region)) or 'none'}\n\n" + table(out)


def worldbank():
    path = config.PROCESSED / "worldbank_asia.csv"
    if not path.exists():
        return "Not downloaded yet."
    df = pd.read_csv(path).dropna(subset=["value"])
    out = df.groupby("indicator").agg(countries=("iso3", "nunique"), first=("year", "min"), last=("year", "max"))
    return f"Countries expected: {len(config.ASIA)}\n\n" + table(out.reset_index())


def main():
    parts = ["# Data coverage report", "Generated from local files. Missing records are not treated as zero.",
             "## IFI-Impacts (Indian floods)"]
    if ifi.RAW_FILE.exists():
        summary, states = ifi.audit()
        parts += ["\n".join(f"- {k}: {v}" for k, v in summary.items()), table(states),
                  "Source: Saharia et al., IFI-Impacts, Zenodo record 16994648, CC BY-NC 4.0. Aggregated by this project."]
    else:
        parts.append("Not downloaded yet.")
    parts += ["## NASA POWER, India", climate("india", config.STATES),
              "## NASA POWER, Asia", climate("asia", config.ASIA),
              "## World Bank", worldbank(),
              "## IDMC", "Response saved, not yet audited." if list((config.RAW / "idmc").glob("*.json")) else "Access not yet obtained.",
              "## Indian state population and vulnerability", "Not collected yet. See data/manual/README.md."]
    (config.DOCS / "coverage_report.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print("Wrote docs/coverage_report.md")


if __name__ == "__main__":
    main()
