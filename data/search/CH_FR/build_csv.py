#!/usr/bin/env python3
"""Build data/search/CH_FR.csv — the drinking-water source of every Fribourg LAU unit.

    python data/search/CH_FR/build_csv.py

Inputs
- data/search/CH_FR/municipalities.csv   (the 134 FR political communes found by geometry, see build_municipalities.py)
- data/search/CH_FR/trinkwasser_areas.csv (region-wide pass, see trinkwasser_fr.py)
- data/places_ch_communes.csv            (the 514 existing trinkwasser.ch originals; recorded as current_*)
- the rows added by hand in EXTRA below  (gap pass, one source page per commune)

Reading rules applied here (CONTRIBUTING.md, "How to read the source's words"):
- spring + ground = groundwater; lake = surface water; "bought in" is the share of the distributed volume that
  comes from another supplier and is typed only when the supplier's own reading names its origin.
- a kind above 50% of the resolved volume wins; otherwise Mixed.
- rows from the supplier platform are marked "region-wide: trinkwasser.ch …" in notes; rows that rest on a
  supplier serving several communes are confidence=low with "utility-level" in notes.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
SEARCH = HERE.parent
ROOT = SEARCH.parents[1]
OUT = SEARCH / "CH_FR.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]

# Category read for each commune of the trinkwasser.ch region-wide pass.
# (category, confidence, extra note) — the note explains a mixed or imported volume where needed.
TW_READ = {
    "CH2054": ("", "low", "Four separate zones: the town network (GRAC) is 100% lake water, the hamlet zones "
                           "Franex, La Vounaise/Montborget and Vuissens are spring water; the platform gives no "
                           "volume per zone, so no kind can be shown above 50% of the commune."),
    "CH2063": ("Groundwater", "high", "26% own spring (Captage des Dailles) + 74% bought from RSG (100% spring) and "
                                        "Romont (spring + EauSud groundwater): groundwater throughout."),
    "CH2096": ("Groundwater", "high", "28% own sources of the Gibloux + 72% EauSud, whose water is the Charmey and "
                                        "Grandvillard groundwater."),
    "CH2102": ("Groundwater", "high", ""),
    "CH2114": ("Groundwater", "high", ""),
    "CH2122": ("Groundwater", "high", "Source des Monts and the Echarlens/Gibloux wells: springs and groundwater."),
    "CH2125": ("Groundwater", "high", "Bulle and Tour de Trême are fed from the Pont du Roc (Charmey) and "
                                        "Grandvillard groundwater; the third zone buys EauSud water from the same wells "
                                        "and from Vaulruz."),
    "CH2131": ("Groundwater", "high", "97% from the Echarlens well field, 3% from EauSud."),
    "CH2134": ("Groundwater", "high", ""),
    "CH2138": ("Groundwater", "high", ""),
    "CH2140": ("Groundwater", "high", "96%/74% of the bought water comes from the Echarlens well field, the rest from "
                                        "Pont-en-Ogoz springs and EauSud."),
    "CH2145": ("Groundwater", "high", "Own springs (Deléjè, Fontanetta, Ciernes des Heures, Prali) plus a little water "
                                        "bought from Gruyères."),
    "CH2148": ("Groundwater", "low", "utility-level: 100% of the lower network comes from the EauSud network, whose "
                                        "water is the Pont du Roc (Charmey) and Grandvillard groundwater."),
    "CH2153": ("Groundwater", "high", "Own spring and wells plus bought water from the Echarlens well field and the "
                                        "Source des Monts."),
    "CH2175": ("Groundwater", "medium", "81% of the own production is spring, the bought 63% comes from the SINEF/"
                                          "CEFREN network (itself about three quarters groundwater)."),
    "CH2183": ("Groundwater", "high", ""),
    "CH2196": ("Groundwater", "high", ""),
    "CH2197": ("Groundwater", "high", ""),
    "CH2208": ("Groundwater", "medium", "59% of the own production is groundwater and the 52% bought in comes from "
                                          "the SINEF network (about three quarters groundwater)."),
    "CH2211": ("Groundwater", "medium", "94% of the own production is spring and groundwater; the 68% bought in "
                                          "comes from the SINEF/CEFREN network."),
    "CH2217": ("Groundwater", "low", "utility-level: the commune buys its water from SINEF, whose network is fed from "
                                        "groundwater and springs."),
    "CH2228": ("Groundwater", "medium", "82% of the own production is spring and groundwater; the 77% bought in comes "
                                          "from the SINEF/CEFREN network."),
    "CH2233": ("Groundwater", "high", ""),
    "CH2235": ("Groundwater", "high", ""),
    "CH2237": ("Groundwater", "high", ""),
    "CH2254": ("Groundwater", "high", "SINEF zone 78% spring and groundwater, the Villarepos zone 100% groundwater and "
                                        "the Bibera zone 75% spring and groundwater."),
    "CH2272": ("Groundwater", "high", ""),
    "CH2291": ("Groundwater", "high", ""),
}

# Gap pass: one entry per commune, written from the page named in source_url (opened on 2026-12-10).
EXTRA = []

csv_path = SEARCH / "CH_FR.csv"

def extra(lau_id, municipality, population, category, confidence, evidence, source_name, source_url, year,
          status="found", notes="", water_body="", wb_lat="", wb_lon=""):
    EXTRA.append(dict(country="CH", lau_id=lau_id, municipality=municipality, population=population,
                      found_category=category, confidence=confidence, evidence=evidence, source_name=source_name,
                      source_url=source_url, year=year, status=status, notes=notes, water_body=water_body,
                      water_body_lat=wb_lat, water_body_lon=wb_lon))


def main():
    # ---- Murten / IB-Murten (Seebezirk) ------------------------------------------------------------
    IBB = ("https://www.ibmurten.ch/fileadmin/user_upload/ibmurten/PDF-Downloads/Wasser/"
           "IB-Murten_Trinkwasserinformation_2025_DE.pdf")
    IBO = "https://www.ibmurten.ch/privatkunden/wasser/uebersicht"
    extra("CH2275", "Murten", 8259, "Surface water", "high",
          'IB-Murten, Trinkwasserinformation 2025, area "Murten, Altavilla und Burg": "Es besteht aus etwa 15 % '
          'UV-behandeltem Quellwasser und rund 85 % aufbereitetem Seewasser (Filtration, Ozonisierung und '
          'Chlordioxid)" (about 15% UV-treated spring water and around 85% treated lake water); the utility sums its '
          'whole area up as "67 % Seewasser, 27 % Quellwasser und 6 % Grundwasser".',
          "IB-Murten (Industrielle Betriebe Murten) — Trinkwasserinformation 2025", IBB, 2025,
          notes="The commune also has two hamlet networks on groundwater (Lurtigen 86% spring, Jeuss/Büchslen via the "
                "TWB); both the town zone and the utility's overall figure are above 50% lake water.",
          water_body="Murtensee")
    extra("CH2274", "Muntelier", 954, "Surface water", "low",
          'IB-Murten names the communes it supplies — "Wir sind Wasserversorger für Murten mit all seinen Ortsteilen, '
          'Muntelier und Meyriez" — and gives its whole area 67% lake water, 27% spring water and 6% groundwater.',
          "IB-Murten (Industrielle Betriebe Murten) — Wasser", IBO, 2025,
          notes="utility-level: Muntelier has no published zone of its own; the value is the IB-Murten area mix "
                "applied to a commune the utility names as served.",
          water_body="Murtensee")
    extra("CH2271", "Meyriez", 573, "Surface water", "low",
          'IB-Murten names the communes it supplies — "Wir sind Wasserversorger für Murten mit all seinen Ortsteilen, '
          'Muntelier und Meyriez" — and gives its whole area 67% lake water, 27% spring water and 6% groundwater.',
          "IB-Murten (Industrielle Betriebe Murten) — Wasser", IBO, 2025,
          notes="utility-level: no published zone for Meyriez; the IB-Murten area mix applied to a commune the "
                "utility names as served.",
          water_body="Murtensee")
    extra("CH2259", "Galmiz", 727, "Surface water", "high",
          'IB-Murten, Trinkwasserinformation 2025, area Galmiz: "Zusammensetzung: 28 % Quellwasser aus Galmiz und '
          '72 % Aufbereitetes Seewasser (Filtration, Ozonisierung, flüssiges Chlordioxid)" (28% spring water from '
          'Galmiz and 72% treated lake water).',
          "IB-Murten (Industrielle Betriebe Murten) — Trinkwasserinformation 2025", IBB, 2025, water_body="Murtensee")
    extra("CH2260", "Gempenach", 313, "Groundwater", "medium",
          'IB-Murten, Trinkwasserinformation 2025, area Gempenach: "100 % TWB … Das Wasser ist eine Mischung aus 31% '
          'vom CEFREN, aus 20% von den Gurmels-Quellen und aus 49% von der Grundwasserfassung Jeuss" (31% CEFREN, 20% '
          'Gurmels springs, 49% Jeuss groundwater). The CEFREN reading itself is 76% groundwater and 24% lake water.',
          "IB-Murten (Industrielle Betriebe Murten) — Trinkwasserinformation 2025", IBB, 2025,
          notes="About 69% of the mixture is spring and groundwater, at most 7% is lake water through the CEFREN.")
    extra("CH0661", "Clavaleyres", 48, "Groundwater", "high",
          'IB-Murten, Trinkwasserinformation 2025, area Clavaleyres: "100 % aus Courgevaux … Zusammensetzung: 60 % '
          'Grundwasser und 40 % Quellwasser" (60% groundwater and 40% spring water).',
          "IB-Murten (Industrielle Betriebe Murten) — Trinkwasserinformation 2025", IBB, 2025)

    # ---- ABV, lake Neuchâtel (Broye / Vully) -------------------------------------------------------
    ABV = ("https://a-b-v.ch/fileadmin/user_upload/abv/Technique/Qualite_de_l_eau/Rapports_annuels/"
           "info_qualite_membres_25.pdf")
    ABV_NOTE = ("utility-level: the association supplies the member commune at the inlet of its network; the "
                "commune distributes it. Member list: https://a-b-v.ch/informations/communes-membres "
                "(Belmont-Broye, Delley-Portalban, Gletterens, Mont-Vully, Saint-Aubin, Vallon of the Fribourg side).")
    for lid, name, pop in [("CH2053", "Belmont-Broye", 5559), ("CH2051", "Delley-Portalban", 1173),
                           ("CH2022", "Gletterens", 1097), ("CH2041", "Saint-Aubin (FR)", 1835),
                           ("CH2045", "Vallon", 455)]:
        extra(lid, name, pop, "Surface water", "low",
              'Association des eaux Broye-Vully, information annuelle 2025: "L\'eau distribuée par l\'association '
              'provient du lac de Neuchâtel. Les stations de Portalban et Cudrefin en assurent le traitement" (the '
              'water distributed by the association comes from Lake Neuchâtel).',
              "Association des eaux Broye-Vully (ABV) — information annuelle sur la qualité de l'eau 2025", ABV, 2025,
              notes=ABV_NOTE, water_body="Lac de Neuchâtel")
    extra("CH2284", "Mont-Vully", 4015, "Surface water", "low",
          'Commune de Mont-Vully, information sur l\'eau 2025: "Environ 365\'000 m³ ont été fournis au réseau en 2025 '
          'à raison de 44 % de la production de nos sources et 56 % du réseau de l\'ABV … L\'ABV nous fournit de '
          'l\'eau prélevée au lac de Neuchâtel" (44% own springs, 56% ABV water taken from Lake Neuchâtel).',
          "Commune de Mont-Vully — Information sur l'eau 2025",
          "https://mont-vully.ch/services-techniques/eaux/information-sur-leau", 2025,
          notes="Own springs 44%, lake water 56% of the volume supplied in 2025.",
          water_body="Lac de Neuchâtel")

    # ---- Trinkwasserverbund Bibera (TWB) -----------------------------------------------------------
    TWB = ("https://www.eaupotable.ch/fr/distributeur/1596/trinkwasserverbund-bibera/3528/"
           "obere-druckzone-tschenets-und-untere-druckzone-630-m-u-m")
    TWB_NOTE = ("utility-level: the TWB zone lists the communes it supplies "
                "(Courtepin, Courtaman, Cordast, Monterschu, Guschelmuth, Gurmels, Kleinbösingen, Jeuss, Liebistorf, "
                "Ulmiz, Gempenach, Büchslen).")
    for lid, name, pop in [("CH2262", "Gurmels", 4404), ("CH2266", "Kleinbösingen", 702), ("CH2278", "Ulmiz", 449)]:
        extra(lid, name, pop, "Groundwater", "low",
              'Trinkwasserverbund Bibera, 2025 reading: spring 18%, ground 57%, lake 25%, bought in 0% — the zone '
              'page names the communes it supplies, including this one.',
              "trinkwasser.ch (SVGW) — supply-area page", TWB, 2025, notes=TWB_NOTE)

    # ---- Marly ------------------------------------------------------------------------------------
    extra("CH2206", "Marly", 8138, "Groundwater", "high",
          'Commune de Marly, "Qualité de l\'eau potable, bilan 2025": "50.1 % de la nappe phréatique de la plaine de '
          'l\'Auge … 27.1 % des sources A, B et C … 17 % de la nappe phréatique du puits du Zamachu … 3 % du CEFREN … '
          '2.8 % du réseau de la Commune de Tinterin" (50.1% Auge plain aquifer + 27.1% springs + 17% Zamachu well).',
          "Commune de Marly — Qualité de l'eau potable, bilan 2025",
          "https://www.marly.ch/fileadmin/user_upload/marly.ch/Technique/Eau_Assainissement/"
          "Infos_offcielles_Eau_Devoir_info_2025.pdf", 2025,
          notes="About 94% of the 2025 volume is spring and groundwater; 3% lake water through the CEFREN.")

    # ---- Gibloux -----------------------------------------------------------------------------------
    extra("CH2236", "Gibloux", 7606, "Groundwater", "high",
          'Commune de Gibloux, information annuelle sur la qualité de l\'eau: "L\'eau provient de 12 sources, 4 puits, '
          'et 6 stations de pompages" (the water comes from 12 springs, 4 wells and 6 pumping stations), and the page '
          'lists the spring and well catchments (Les Planches, Kaisa, La Vuisterna, Pra-Salley, Bouleyres…).',
          "Commune de Gibloux — Information annuelle sur la qualité de l'eau",
          "https://commune-gibloux.ch/fileadmin/user_upload/Documents/Gibloux/WWW/Users/Service_technique/Eau/"
          "Qualite_de_l_eau_-_18.2023v_finale_3010_PAE.pdf", 2023,
          notes="Every intake the commune lists is a spring or a well; no surface-water intake is named.")

    m = pd.read_csv(HERE / "municipalities.csv", dtype={"lau_id": str})
    a = pd.read_csv(HERE / "trinkwasser_areas.csv", dtype={"lau_id": str})
    cur = pd.read_csv(ROOT / "data" / "places_ch_communes.csv", dtype={"lau_id": str})
    cur = cur.set_index("lau_id")

    # region-wide pass: one row per commune with a trinkwasser.ch reading
    rows = []
    for lau_id, g in a.groupby("lau_id"):
        name = m.loc[m.lau_id == lau_id, "lau_name"].iloc[0]
        pop = m.loc[m.lau_id == lau_id, "population"].iloc[0]
        cat, conf, extra_note = TW_READ[lau_id]
        parts = []
        for _, r in g.sort_values("year", ascending=False).iterrows():
            piece = (f"{r['area']} ({r['supplier']}, {r['year']}): spring {r['spring']:.0f}%, "
                     f"ground {r['ground']:.0f}%, lake {r['lake']:.0f}%, bought in {r['bought']:.0f}%")
            note = ""
            for c in ("notes_ground", "notes_spring", "notes_lake", "notes_bought"):
                v = r[c]
                if isinstance(v, str) and v.strip():
                    note = f' — "{v.strip()}"'
                    break
            parts.append(piece + note)
        notes = ("region-wide: trinkwasser.ch / eaupotable.ch supplier readings (SVGW platform), supply areas placed "
                 "in the commune that contains the area's point.")
        if extra_note:
            notes += " " + extra_note
        if cat == "":
            notes += " Set to needs check because no kind reaches 50% of the commune's volume."
        rows.append(dict(country="CH", lau_id=lau_id, municipality=name, population=pop,
                         found_category=cat, confidence=conf, evidence=" | ".join(parts),
                         source_name="trinkwasser.ch (SVGW) — supply-area page",
                         source_url=g.sort_values("year", ascending=False)["url"].iloc[0],
                         year=int(g.year.max()), status="found" if cat else "needs check", notes=notes,
                         water_body="", water_body_lat="", water_body_lon=""))

    # gap pass rows
    rows.extend(EXTRA)
    d = pd.DataFrame(rows)

    # every other commune: documented negative
    done = set(d.lau_id)
    rest = m[~m.lau_id.isin(done)]
    neg = pd.DataFrame([dict(country="CH", lau_id=r.lau_id, municipality=r.lau_name, population=r.population,
                             found_category="", confidence="", evidence="", source_name="", source_url="", year="",
                             status="no source found",
                             notes="not searched (time box)", water_body="", water_body_lat="", water_body_lon="")
                        for r in rest.itertuples()])
    d = pd.concat([d, neg], ignore_index=True)

    # current_* from the existing trinkwasser.ch table
    d["current_category"] = d.lau_id.map(lambda x: cur.category.get(x, "") if x in cur.index else "")
    d["current_value_type"] = d.lau_id.map(lambda x: cur.value_type.get(x, "") if x in cur.index else "")
    d["current_category"] = d["current_category"].fillna("")
    d["current_value_type"] = d["current_value_type"].fillna("")

    d = d[COLS].sort_values("population", ascending=False, na_position="last")
    d["population"] = d["population"].map(lambda x: "" if pd.isna(x) else int(x))
    d.to_csv(OUT, index=False, quoting=1)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(d)} rows | "
          f"{(d.status == 'found').sum()} found | {(d.status == 'needs check').sum()} needs check | "
          f"{(d.status == 'no source found').sum()} no source found")
    print(d.found_category.value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()
