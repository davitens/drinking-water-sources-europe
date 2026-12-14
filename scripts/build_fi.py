"""Finland, kunta by kunta, from SYKE's water-supply register VEETI (open OData interface, CC BY 4.0).

    python scripts/build_fi.py

Source: VEETI open interface, https://api.ymparisto.fi/veeti/odata/ (api-version 1.0), year 2024. Entities used:
Vedenottamo (intake plant, with its water type), Vedenotto (yearly volume abstracted per intake and utility),
TalousvedenOstoJaMyynti (drinking water bought and sold between utilities), Verkko (water network, with its kunta) and
LiittyjaMaara (residents connected to each network).

How the per-kunta figures in data/raw/fi_veeti/veeti_kunta_sources_2024.csv were computed (in the browser, from the API):
1. Each utility's own mix: the 2024 volumes of its intakes, by water type. Pohjavesi and kalliopohjavesi (groundwater,
   bedrock groundwater) count as groundwater; pintavesi (surface water) and tekopohjavesi (artificial groundwater, i.e.
   infiltrated surface water) as surface water; "pohjavesi + rantaimeytyminen" as bank filtration; unknown is left out.
2. Water a utility bought in 2024 is added with the seller's mix (three passes, so chains of resale are followed).
3. Every 2024 drinking-water network (verkkotyyppi 1) gives its connected residents to its kunta, split by its
   utility's mix. Networks of a utility with no typed water are counted as residents_no_source.

Category: a kind above 50% of the typed residents wins, otherwise Mixed. A kunta is kept only if its typed residents are
at least MIN_SHARE of its 2021 population; the Helsinki region utility HSY files its networks under Helsinki, so Espoo,
Vantaa and Kauniainen have almost no residents of their own and stay with the national average.

Output: data/places_fi_communes.csv (value_type original: networks registered in the kunta)
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "fi_veeti" / "veeti_kunta_sources_2024.csv"
LAU = ROOT / "data" / "raw" / "gisco_lau" / "LAU_RG_01M_2021_4326.shp"
URL = "https://api.ymparisto.fi/veeti/odata/"
YEAR = 2024
MIN_SHARE = 0.25


def main():
    t = pd.read_csv(RAW, dtype={"kunta_code": str})
    lau = gpd.read_file(LAU, where="CNTR_CODE='FI'", ignore_geometry=True)[["LAU_ID", "LAU_NAME", "POP_2021"]]
    t = t.merge(lau, left_on="kunta_code", right_on="LAU_ID", how="left")
    print("kunnat in VEETI without a GISCO unit:", t.loc[t["LAU_ID"].isna(), "kunta"].tolist())
    rows, dropped = [], []
    for _, k in t[t["LAU_ID"].notna()].iterrows():
        typed = k["residents_ground"] + k["residents_surface"] + k["residents_bank"]
        if typed == 0 or typed < MIN_SHARE * k["POP_2021"]:
            dropped.append(k["kunta"])
            continue
        share = {"Groundwater": 100 * k["residents_ground"] / typed,
                 "Surface water": 100 * k["residents_surface"] / typed,
                 "Bank filtration": 100 * k["residents_bank"] / typed}
        cat = next((c for c, v in share.items() if v > 50), "Mixed")
        rows.append({
            "country": "FI", "lau_id": k["LAU_ID"], "name": k["LAU_NAME"], "category": cat,
            "evidence": f"VEETI {YEAR}: {int(typed)} residents connected to drinking-water networks registered in the kunta "
                        f"({k['utilities']} utilities): groundwater {share['Groundwater']:.0f}%, surface water incl. "
                        f"artificial groundwater {share['Surface water']:.0f}%, bank filtration {share['Bank filtration']:.0f}% "
                        f"(each utility's own intakes by volume, plus water bought from other utilities)",
            "year": YEAR, "basis": "SYKE VEETI open interface: intakes, abstraction, water trade, networks, connected residents",
            "source_url": URL, "value_type": "original", "averaging": "",
        })
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "data" / "places_fi_communes.csv", index=False)
    print("kunnat with a value:", len(out), "| dropped (too few typed residents):", len(dropped), dropped)
    print(out["category"].value_counts().to_string())


if __name__ == "__main__":
    main()
