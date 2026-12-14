#!/usr/bin/env python3
"""Build data/search/CH_GE.csv — Canton de Genève, one row per LAU 2021 unit.

Method: region-wide pass on the SIG/SITG drinking-water distribution zones
(see zone_shares.py). The four zones carry their origin in the DURETE
attribute of the SITG layer SIG_EAU_POTABLE_DURETE; SIG publishes the same
four zones with their origin on its "Eau de Genève" page. Each commune's
population (GHS-POP 2020, 1 km) inside each zone gives the share.

  zone 1  "Eau du lac"                        -> Surface water (Lac Léman)
  zone 4  "Nappe du Genevois"                 -> Groundwater
  zone 2  "Eau du lac et nappe de l'Allondon" -> Mixed (blend, no share)
  zone 3  "Eau du lac et nappe du Genevois"   -> Mixed (blend, no share)

Céligny is not served by SIG: ge.ch says the commune is attached to the
Services industriels de Nyon, whose 2025 split is used (utility-level).

Run after zone_shares.py. Writes data/search/CH_GE.csv.
"""
import csv
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / "CH_GE.csv"

SIG_URL = "https://ww2.sig-ge.ch/particuliers/offres/eau/offre-eau-de-geneve"
SIG_NAME = "SITG / SIG — Dureté du réseau d'eau potable SIG (SIG_EAU_POTABLE_DURETE)"
SITG_URL = "https://sitg.ge.ch/donnees/sig-eau-potable-durete"
NYON_URL = "https://www.sinyon.ch/nos-energies/eau/l-essentiel-sur-l-eau/"
NYON_NAME = "Services industriels de Nyon (SI Nyon) / SAPAN"
GE_CELIGNY = "https://www.ge.ch/qualite-eau-potable/informer-qualite-votre-eau-potable"

COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
        "notes", "water_body", "water_body_lat", "water_body_lon"]

ZONE_LABEL = {
    "Eau du lac": "zone 1 “Eau du lac” [lake water]",
    "Nappe du Genevois": "zone 4 “Nappe du Genevois” [Genevois water table]",
    "Eau du lac et nappe de l'Allondon": "zone 2 “Eau du lac et nappe de l'Allondon” "
                                        "[lake water and the Allondon water table]",
    "Eau du lac et nappe du Genevois": "zone 3 “Eau du lac et nappe du Genevois” "
                                       "[lake water and the Genevois water table]",
}

# the DURETE text of the polygon in the SITG layer, i.e. what the layer itself says
ZONE_ATTR = {
    "Eau du lac": "13.1° à 13.9°f (Eau du lac)",
    "Nappe du Genevois": "18.9° à 22.1°f (Nappe du Genevois)",
    "Eau du lac et nappe de l'Allondon": "13.1° à 24.8°f (Eau du lac et nappe de l'Allondon)",
    "Eau du lac et nappe du Genevois": "18.7° à 20.4°f (Eau du lac et nappe du Genevois)",
}


def pct(x):
    v = x * 100
    return "100 %" if v >= 99.95 else f"{v:.1f} %"


def main():
    m = pd.read_csv(BASE / "municipalities.csv", dtype={"lau_id": str})
    shares = pd.read_csv(BASE / "zone_shares.csv", dtype={"lau_id": str})

    rows = []
    for _, mu in m.iterrows():
        if mu["is_lake_area"]:
            rows.append({"country": "CH", "lau_id": mu["lau_id"], "municipality": mu["name"],
                         "population": "", "current_category": "", "current_value_type": "",
                         "found_category": "", "confidence": "", "evidence": "", "source_name": "",
                         "source_url": "", "year": "", "status": "no source found",
                         "notes": "Lake LAU area (Lac Léman), not a political municipality: no supply of its own.",
                         "water_body": "", "water_body_lat": "", "water_body_lon": ""})
            continue

        if mu["name"] == "Céligny":
            rows.append({
                "country": "CH", "lau_id": mu["lau_id"], "municipality": mu["name"],
                "population": int(mu["population"]), "current_category": "", "current_value_type": "",
                "found_category": "Groundwater", "confidence": "low",
                "evidence": "Céligny is the only Geneva commune outside SIG: ge.ch states that “cette commune "
                            "est rattachée aux services industriels de Nyon” [this commune is attached to the "
                            "Nyon utilities]. SI Nyon says its network “s'étend sur le territoire des communes "
                            "d'Arnex, Borex, Crans, Céligny, Nyon, Prangins, et Signy” and that in 2025 “les "
                            "sources ont participé à hauteur de 56% à la consommation. Les apports de la SAPAN "
                            "ont représenté 28%, le solde provenant des nappes phréatiques” — springs plus water "
                            "tables are 72 %.",
                "source_name": NYON_NAME, "source_url": NYON_URL, "year": "2025", "status": "found",
                "notes": f"utility-level: 56 % springs + 16 % water tables = 72 % groundwater, 28 % filtered "
                         f"lake water (SAPAN). Céligny's attachment to SI Nyon: {GE_CELIGNY}",
                "water_body": "", "water_body_lat": "", "water_body_lon": "",
            })
            continue

        s = shares[shares["lau_id"] == mu["lau_id"]]
        pop = dict(zip(s["zone"], s["pop_share"]))
        if not pop:
            rows.append({"country": "CH", "lau_id": mu["lau_id"], "municipality": mu["name"],
                         "population": int(mu["population"]), "current_category": "",
                         "current_value_type": "", "found_category": "", "confidence": "",
                         "evidence": "", "source_name": "", "source_url": "", "year": "",
                         "status": "needs check",
                         "notes": "No SIG distribution zone covers the commune in the SITG layer.",
                         "water_body": "", "water_body_lat": "", "water_body_lon": ""})
            continue

        surf = pop.get("Eau du lac", 0)
        ground = pop.get("Nappe du Genevois", 0)
        blend = pop.get("Eau du lac et nappe de l'Allondon", 0) + pop.get("Eau du lac et nappe du Genevois", 0)

        if surf > 0.5:
            cat, dom = "Surface water", surf
        elif ground > 0.5:
            cat, dom = "Groundwater", ground
        else:
            cat, dom = "Mixed", blend

        conf = "medium" if dom >= 0.75 else "low"

        # main zone and its wording
        real = [(z, p) for z, p in sorted(pop.items(), key=lambda kv: -kv[1]) if p >= 0.005]
        main_zone = s.loc[s["pop_share"].idxmax()]
        zone = main_zone["zone"]
        attr = ZONE_ATTR[zone]
        split = "; ".join(f"{p * 100:.1f} % {z}" for z, p in real)

        if cat == "Surface water":
            ev = (f"The SIG drinking-water distribution zone that covers the commune is labelled "
                  f"“{attr}” in the SITG zone layer — lake water, zone 1 of the four zones SIG publishes. "
                  f"{pct(surf)} of the commune's GHS-POP 2020 population lies in a lake-water zone.")
            wb = "Lac Léman"
        elif cat == "Groundwater":
            ev = (f"The SIG drinking-water distribution zone that covers the commune is labelled "
                  f"“{attr}” in the SITG zone layer — water from the Genevois groundwater table, zone 4. "
                  f"{pct(ground)} of the commune's GHS-POP 2020 population lies in the Genevois-table zone.")
            wb = ""
        else:
            ev = (f"The SIG drinking-water distribution zone that covers the commune is labelled "
                  f"“{attr}” in the SITG zone layer: the zone is by definition a blend of lake water and a "
                  f"groundwater table, and no share is published for it, so neither kind is shown to be above "
                  f"50 %. {pct(blend)} of the commune's GHS-POP 2020 population lies in a blend zone.")
            wb = "Lac Léman"

        straddle = ""
        if len(real) > 1:
            straddle = " Commune in more than one zone; the majority is taken on population."

        notes = (f"region-wide: SIG distribution zone on the LAU 2021 polygon, from the SITG layer "
                 f"SIG_EAU_POTABLE_DURETE ({SITG_URL}), population-weighted with GHS-POP 2020. "
                 f"Zones: {split}.{straddle} "
                 f"Utility-level: SIG is the only public drinking-water distributor in the canton. "
                 f"Same zone named on SIG's page ({SIG_URL}).")

        rows.append({
            "country": "CH", "lau_id": mu["lau_id"], "municipality": mu["name"],
            "population": int(mu["population"]), "current_category": "", "current_value_type": "",
            "found_category": cat, "confidence": conf, "evidence": ev,
            "source_name": SIG_NAME, "source_url": SITG_URL, "year": "2026", "status": "found",
            "notes": notes, "water_body": wb, "water_body_lat": "", "water_body_lon": "",
        })

    rows.sort(key=lambda r: -(int(r["population"]) if str(r["population"]).isdigit() else 0))
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    d = pd.DataFrame(rows)
    print(d["found_category"].replace("", "(blank)").value_counts().to_string())
    print()
    print(d["status"].value_counts().to_string())
    print()
    print(d["confidence"].replace("", "(blank)").value_counts().to_string())
    print(f"\n{len(rows)} rows written to {OUT}")


if __name__ == "__main__":
    main()
