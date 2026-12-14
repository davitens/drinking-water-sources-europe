"""Germany, district (Kreis) by district, from the Regionaldatenbank Deutschland table 32211-01-02-4.

    python scripts/build_de.py

The table gives, for each district, the water the public water-supply companies abstracted in the district in 2022,
by kind of water: groundwater, spring water, bank filtrate, enriched (recharged) groundwater, lake and reservoir water,
river water. This is where the water is taken, not where it is delivered (Stuttgart, for example, drinks Lake
Constance water abstracted in the Bodenseekreis), so this table ranks below the city statements in build_map.py.
Groundwater and spring water count as groundwater, lake, reservoir and river water as surface water, enriched
groundwater counts toward none of the kinds. A district takes the kind above 50% of its abstraction, otherwise
"Mixed". Every municipality (GISCO LAU 2021, 8-digit AGS) of the district gets the district's value. Districts that
abstract nothing, or whose figures are secret (Berlin), are left out.

The table was read from the public page of the Regionaldatenbank and stored in data/raw/de_regionalstatistik.

Output: data/places_de_withdrawal_communes.csv
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "de_regionalstatistik" / "32211-01-02-4_2022.txt"
LAU = ROOT / "data" / "raw" / "gisco_lau" / "LAU_RG_01M_2021_4326.shp"
URL = "https://www.regionalstatistik.de/datenbank/online/table/32211-01-02-4"
COLS = ["kreis", "total", "ground", "spring", "bank", "enriched", "lake", "river"]


def num(s):
    return 0.0 if s in ("-", ".") else float(s.replace(".", ""))


def main():
    d = pd.read_csv(RAW, sep=";", comment="#", names=COLS, dtype=str)
    for c in COLS[1:]:
        d[c] = d[c].map(num)
    d = d[d["total"] > 0]
    d["G"], d["B"], d["S"] = d["ground"] + d["spring"], d["bank"], d["lake"] + d["river"]
    name = {"G": "Groundwater", "B": "Bank filtration", "S": "Surface water"}
    d["category"] = d.apply(lambda r: next((name[k] for k in "GBS" if r[k] / r["total"] > 0.5), "Mixed"), axis=1)
    lau = gpd.read_file(LAU, where="CNTR_CODE='DE'", ignore_geometry=True)[["LAU_ID", "LAU_NAME"]]
    lau["kreis"] = lau["LAU_ID"].str[:5]
    j = lau.merge(d, on="kreis")
    pct = lambda r, k: f"{100 * r[k] / r['total']:.0f}%"
    out = pd.DataFrame({
        "country": "DE", "lau_id": j["LAU_ID"], "name": j["LAU_NAME"], "category": j["category"],
        "evidence": j.apply(lambda r: f"District {r['kreis']} public-supply abstraction 2022, {r['total']:,.0f} thousand m3: "
                                      f"ground+spring {pct(r, 'G')}, bank filtrate {pct(r, 'B')}, enriched "
                                      f"{pct(r, 'enriched')}, lake/reservoir/river {pct(r, 'S')}", axis=1),
        "year": 2022, "basis": "Regionaldatenbank 32211-01-02-4, abstraction by water kind in the district (Kreis)",
        "source_url": URL})
    out.to_csv(ROOT / "data" / "places_de_withdrawal_communes.csv", index=False)
    print("districts:", len(d), "| municipalities:", len(out), "of", len(lau))
    print(d["category"].value_counts().to_string())


if __name__ == "__main__":
    main()
