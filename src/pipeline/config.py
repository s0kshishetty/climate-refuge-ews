from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW, INTERIM, PROCESSED, CACHE, MANUAL = (ROOT / "data" / n for n in ("raw", "interim", "processed", "cache", "manual"))
DOCS = ROOT / "docs"

STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat",
    "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh",
    "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan",
    "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
]

# UN M49 "Asia" (ISO3 codes). Check this list against the M49 site before publishing.
ASIA = ("AFG ARM AZE BHR BGD BTN BRN KHM CHN HKG MAC PRK CYP GEO IND IDN IRN IRQ ISR JPN JOR KAZ "
        "KWT KGZ LAO LBN MYS MDV MNG MMR NPL OMN PAK PHL QAT KOR SAU SGP LKA PSE SYR TJK THA TLS "
        "TUR TKM ARE UZB VNM YEM").split()
