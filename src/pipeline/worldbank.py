"""Country population and vulnerability indicators (World Bank, CC BY 4.0)."""
import pandas as pd
from . import config
from .http_cache import get_json

INDICATORS = {
    "SP.POP.TOTL": "population",
    "EN.POP.DNST": "population_density",
    "SP.RUR.TOTL.ZS": "rural_pct",
    "NY.GDP.PCAP.KD": "gdp_per_capita_constant_usd",
    "SI.POV.DDAY": "extreme_poverty_pct",
}


def parse(body, name):
    if len(body) < 2 or body[1] is None:
        raise ValueError(f"World Bank returned no data for {name}: {body[0]}")
    if body[0].get("pages", 1) > 1:
        raise ValueError("Response was split into pages; raise per_page.")
    return [{"iso3": r["countryiso3code"], "year": int(r["date"]), "indicator": name, "value": r["value"]}
            for r in body[1]]


def main():
    rows = []
    for code, name in INDICATORS.items():
        url = f"https://api.worldbank.org/v2/country/{';'.join(config.ASIA)}/indicator/{code}"
        rows += parse(get_json(url, {"format": "json", "per_page": 20000, "date": "1981:2025"}, source="worldbank"), name)
    out = config.PROCESSED / "worldbank_asia.csv"
    pd.DataFrame(rows).to_csv(out, index=False)  # missing values stay empty
    print("Saved", out)


if __name__ == "__main__":
    main()
