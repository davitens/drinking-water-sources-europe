"""Write data/search/MT.csv (68 localities) and data/search/MT/municipalities.csv.

The Water Services Corporation (WSC) is by law the "sole and exclusive entity to acquire, produce, distribute, and sell
water" in Malta. Its 2023 annual report gives the blend of the whole public supply: 64% from seawater reverse-osmosis
plants, 36% groundwater. That is a supplier statement, applied (CONTRIBUTING: bulk supplier, utility-level,
confidence low) to the localities of the island of Malta (LAU MT01...). Gozo (MT02...) stays `needs check`: before the
Hondoq plant (2021) Gozo's tap water was mostly polished groundwater, and no current Gozo split is published.
Run from the repository root: python data/search/MT/apply_sources.py
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
SEARCH = HERE.parent
AR = "https://www.wsc.com.mt/wp-content/uploads/2024/05/AR2023.pdf"
AR_NAME = "Water Services Corporation, Annual Report 2023"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
QUOTES = ('WSC Annual Report 2023, p.26: "13.1 million cubic metres, approximately 36% of the potable water production, '
          'was abstracted from groundwater, whereas 64% was produced from the four seawater RO plants"; p.28: "the RO '
          'plants, which are the primary source of water production for the Maltese Islands". Financial statements: '
          'WSC acts "as the sole and exclusive entity to acquire, produce, distribute, and sell water for domestic, '
          'industrial, and commercial use".')

lau = pd.read_csv(SEARCH / "lau_2021_list.csv", dtype=str)
lau = lau[lau.CNTR_CODE == "MT"]
out = lau.rename(columns={"CNTR_CODE": "country", "LAU_ID": "lau_id", "LAU_NAME": "municipality",
                          "POP_2021": "population"}).copy()
out["population"] = out["population"].astype(float).astype(int)
for c in COLS[4:]:
    out[c] = ""
malta = out.lau_id.str.startswith("MT01")
out.loc[malta, ["found_category", "confidence", "status", "year"]] = ["Desalinated seawater", "low", "found", "2023"]
out.loc[malta, "notes"] = ("region-wide: WSC Annual Report 2023; utility-level: national blend of the single public "
                           "supplier (64% seawater RO), not a measured share for this locality.")
out.loc[~malta, "status"] = "needs check"
out.loc[~malta, "notes"] = ("Gozo: the national 64% RO blend includes Gozo's own Hondoq RO plant (2021, about 9,000 "
                            "m3/day), but before it Gozo's tap water was mostly polished groundwater; no current Gozo "
                            "split found.")
out["evidence"] = QUOTES
out["source_name"] = AR_NAME
out["source_url"] = AR
out[COLS].sort_values("lau_id").to_csv(SEARCH / "MT.csv", index=False)
lau.rename(columns={"CNTR_CODE": "country", "LAU_ID": "lau_id", "LAU_NAME": "municipality",
                    "POP_2021": "population"}).to_csv(HERE / "municipalities.csv", index=False)
f = out[out.status == "found"]
print(len(out), "localities;", len(f), "found;", f.population.sum(), "people;",
      f"{f.population.sum() / out.population.sum():.0%} of population")
