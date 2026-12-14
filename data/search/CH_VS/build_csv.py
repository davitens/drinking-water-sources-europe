#!/usr/bin/env python3
"""Write data/search/CH_VS.csv: the main drinking-water source of every Valais municipality.

Three kinds of evidence feed the file:

1. trinkwasser.ch (the SVGW platform where each supplier publishes the origin of its water). The map page
   https://trinkwasser.ch/karte embeds `var regions = [...]` with every supply area, its point and the supplier's
   yearly readings (spring %, ground %, lake %, bought-in %). For each area the latest reading that carries a complete
   split is used; the area is placed in the LAU 2021 municipality that contains its point, exactly as build_ch.py and
   CH_AG/build_csv.py do. Spring and ground water count as Groundwater, lake water as Surface water; a kind above 50%
   wins; 50% or more bought in leaves the majority unknown. These rows start with `region-wide: trinkwasser.ch`.
2. The canton's own register of public drinking-water catchments ("Sources_Public" of the Layer
   eaux_souterrainesSPE, published on opendata.swiss, metadata record 13c8d6a0-0e83-4971-a976-4be0865d873c):
   per commune, the springs and wells that are tapped and used for drinking water. It is an abstraction register, not a
   supply mix, so those rows are confidence=medium and say so. Every such catchment is a spring or a well, i.e.
   Groundwater. These rows start with `region-wide: canton Valais catchment register`.
3. A hand-written list below for the municipalities whose commune or utility page states the origin in words. Each
   entry records the quote and the URL that was opened.

The raw page and the register query are not committed. Re-create the map page with:
    curl -sL https://trinkwasser.ch/karte -o data/raw/ch_trinkwasser/karte.html
and the register with:
    python data/search/CH_VS/fetch_register.py
"""
import json
import re
import urllib.parse
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
KARTE = ROOT / "data" / "raw" / "ch_trinkwasser" / "karte.html"
if not KARTE.exists():
    KARTE = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/ch_trinkwasser/karte.html")
LAU = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
REGISTER = Path("/tmp/opencode/register_sources_public.json")
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]
GEOCAT = ("https://www.geocat.ch/geonetwork/srv/api/records/13c8d6a0-0e83-4971-a976-4be0865d873c/"
          "formatters/vs_full_fr?language=fre")
SEN = "https://www.vs.ch/web/sen/eaux-souterraines-introduction"
QUERY = ("https://services1.arcgis.com/rMlsWo8szOzlrpCq/ArcGIS/rest/services/eaux_souterrainesSPE/"
         "FeatureServer/Sources_Public/query?")

# Supply areas whose point on trinkwasser.ch is demonstrably wrong: the supplier placed the area inside a Valais
# municipality that it does not serve (Altdorf is in Uri, Vordemwald in Aargau). Excluded so a misplaced point cannot
# type a Valais municipality.
EXCLUDE = {
    "Gemeinde Altdorf": "Wasserversorgung Altdorf (Altdorf UR) placed its point inside Obergoms",
    "Vordemwald (Quelle)": "EW Rothrist AG (Aargau) placed the point of this Aargau area inside Visperterminen",
}

# Municipalities typed by hand: the commune's or the utility's own words. Every URL below was opened on 2026-12-10.
MANUAL = {
    "CH6266": dict(  # Sion
        category="Groundwater", confidence="high",
        evidence="Ville de Sion, \"Eau de Sion\" site, page Origine: the town's water comes from mountain springs and "
                 "from the Rhône plain aquifer — \"sources de montagne 80%\" and \"nappe phréatique plaine du Rhône "
                 "20%\"; both are groundwater (karstic/fissured springs and the porous Rhône aquifer).",
        name="Ville de Sion — Eau de Sion (OIKEN), Origine de l'eau", url="https://www.eaudesion.ch/origine",
        year="undated", status="found",
        notes="Springs and the Rhône aquifer are both Groundwater, so the whole supply is groundwater. The operator is "
              "OIKEN, which also publishes 2023-2024 split readings on trinkwasser.ch (Sion Plaine 46% spring, 12% "
              "ground, 42% bought in; the two coteau zones 85% and 95% spring)."),
    "CH6136": dict(  # Martigny
        category="Groundwater", confidence="medium",
        evidence="Ville de Martigny, page Eau: \"L'eau de Martigny provient de sources de haute qualité, assurant un "
                 "approvisionnement sûr et pur pour les plus de 22'000 habitants de la Commune\" (the water comes from "
                 "high-quality springs).",
        name="Ville de Martigny — Eau", url="https://www.martigny.ch/fr/votre-quotidien/eau-energie-environnement/eau-134/",
        year="undated", status="found",
        notes="Springs count as Groundwater. The commune gives no share and names no other intake."),
    "CH6153": dict(  # Monthey
        category="Groundwater", confidence="high",
        evidence="Ville de Monthey, \"Informations sur l'eau potable\": \"En moyenne annuelle, la part provenant des "
                 "sources est de 50% et la part provenant du mélange puits/Bex est de 50%\" — half from hillside "
                 "springs, half from the Iles d'en Bas well in the Rhône aquifer and the springs of Bex.",
        name="Ville de Monthey — Informations sur l'eau potable",
        url="https://www.monthey.ch/N1578/informations-sur-l-eau-potable.html", year=2026, status="found",
        notes="Springs and the Rhône-aquifer well are both Groundwater, so the whole supply is groundwater. The page "
              "also says spring water alone supplies the town during snowmelt and that the Bex interconnection is "
              "spring water."),
    "CH6023": dict(  # Conthey
        category="Groundwater", confidence="medium",
        evidence="Commune de Conthey, page Eau potable: the network \"dépendait d'une seule source principale\" and was "
                 "since reinforced \"grâce à la mise en service de la source de Glarey et à l'intégration de la source "
                 "de Motelon dans le réseau communal\" (spring catchments feed the communal network).",
        name="Commune de Conthey — Eau potable",
        url="https://www.conthey.ch/fr/administration/services-techniques/infrastructures-et-equipements/eau-potable-8215/",
        year="undated", status="found",
        notes="Springs count as Groundwater; the page names no lake or river intake. The canton's catchment register "
              "lists 6 tapped springs and no well for Conthey."),
    "CH6297": dict(  # Visp
        category="Groundwater", confidence="medium",
        evidence="Gemeinde Visp, Wasserversorgung: \"Die Wasseraufbereitungsanlage Hohbrunnen und das Reservoir Wasen "
                 "bilden zusammen mit dem ausgedehnten Leitungsnetz sowie den Quellfassungen im Baltschiedertal und den "
                 "Grundwasserbrunnen im Chatzuhüs-Hoobrunnu den Kern der Visper Versorgungsinfrastruktur\" (spring "
                 "catchments in the Baltschieder valley and groundwater wells).",
        name="Gemeinde Visp — Wasserversorgung",
        url="https://www.visp.ch/de/leben-wohnen/energie-wasserversorung/wasserversogung", year="undated", status="found",
        notes="Springs and wells are both Groundwater. trinkwasser.ch adds a 2024 reading for \"Visp und Eyholz\": "
              "spring 91%, ground 9%."),
    "CH6141": dict(  # Saxon
        category="Groundwater", confidence="medium",
        evidence="Commune de Saxon, \"Information sur la qualité de l'eau potable: situation au 15 septembre 2026\": "
                 "\"70% de l'eau potable provient des sources de montagne, 15 % provient de la station de pompage du "
                 "Vacco et 15 % provient de l'interconnexion avec le réseau de Riddes\".",
        name="Commune de Saxon — Information sur la qualité de l'eau potable",
        url="https://www.saxon.ch/information-sur-la-qualite-de-leau-potable/", year=2026, status="found",
        notes="Springs are 70% and the Vacco pumping station draws groundwater, so groundwater is the majority even "
              "though the origin of the 15% taken from Riddes' network is not stated."),
}

# Municipalities whose own website was opened on 2026-12-10 and showed no drinking-water page, and for which
# trinkwasser.ch and the canton's register have nothing usable. Vouvry, Savièse, Collombey-Muraz, Zermatt and
# Troistorrents were opened the same way but do have tapped drinking-water catchments in the canton's register, so they
# are typed from it above.
NEGATIVE = {
    "CH6217": "no source found: Saint-Maurice's website (home page and sitemap) has no drinking-water page, the canton's "
              "catchment register lists no tapped public drinking-water catchment under this name, and trinkwasser.ch "
              "has no supply area.",
}


def areas():
    t = KARTE.read_text(encoding="utf-8")
    regs = json.JSONDecoder().raw_decode(t[t.find("var regions = ") + len("var regions = "):])[0]

    def total(x):
        return sum(x.get(k) or 0 for k in ("spring_water", "ground_water", "lake_water", "bought_in"))

    rows = []
    for r in regs:
        if r["name"] in EXCLUDE:
            print("excluded area (bad point):", r["name"], "-", EXCLUDE[r["name"]])
            continue
        sup = r.get("supplier") or {}
        tip = (r.get("tooltip") or {}).get("de") or ""
        m = re.search(r'href="([^"]+)"', tip)
        cand = [x for x in r["readings"]
                if any(x.get(k) is not None for k in ("spring_water", "ground_water", "lake_water"))
                and total(x) >= 90]
        rd = max(cand, key=lambda x: x["year"]) if cand else None
        rows.append({
            "area": r["name"], "supplier": sup.get("name", ""), "url": m.group(1) if m else "",
            "lon": r["long"], "lat": r["lat"],
            "year": int(rd["year"]) if rd else None,
            "spring": rd["spring_water"] if rd else None, "ground": rd["ground_water"] if rd else None,
            "lake": rd["lake_water"] if rd else None, "bought": rd["bought_in"] if rd else None,
        })
    return pd.DataFrame(rows)


def classify(r):
    sp, gr, la, bi = (0 if pd.isna(x) or x is None else x for x in (r.spring, r.ground, r.lake, r.bought))
    total = sp + gr + la + bi
    if total <= 0:
        return "no reading"
    if bi >= 50:
        return "unresolved (bought in)"
    if (sp + gr) / total > 0.5:
        return "Groundwater"
    if la / total > 0.5:
        return "Surface water"
    return "Mixed"


def shares_text(r):
    def f(x):
        return "-" if pd.isna(x) or x is None else f"{x:g}"
    return f"spring {f(r.spring)}%, ground {f(r.ground)}%, lake {f(r.lake)}%, bought in {f(r.bought)}%"


def register():
    d = json.loads(REGISTER.read_text())
    fs = pd.DataFrame([f["attributes"] for f in d["features"]])
    fs = fs[(fs["USAGE_FR"] == "Alimentation en eau potable") & (fs["tapped"] == "Y")]
    g = fs.groupby(["COMMUNE_NOM", "TYPE_FR"]).size().unstack(fill_value=0)
    for c in ("Source", "Puits"):
        if c not in g:
            g[c] = 0
    return g


def main():
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
    areas_df = areas()
    areas_df["cls"] = areas_df.apply(classify, axis=1)
    pts = gpd.GeoDataFrame(areas_df, geometry=gpd.points_from_xy(areas_df.lon, areas_df.lat), crs="EPSG:4326")
    lau = gpd.read_file(LAU, where="CNTR_CODE='CH'")[["LAU_ID", "geometry"]]
    j = gpd.sjoin(pts, lau, predicate="within")
    reg = register()

    places = pd.read_csv(ROOT / "data" / "places_ch_communes.csv", dtype=str)
    current = places.set_index("lau_id")

    rows = []
    for mun in m.itertuples():
        d = j[j.LAU_ID == mun.LAU_ID]
        cur = current.loc[mun.LAU_ID] if mun.LAU_ID in current.index else None
        row = {c: "" for c in COLS}
        row.update(country="CH", lau_id=mun.LAU_ID, municipality=mun.LAU_NAME, population=f"{mun.POP_2021:.0f}")
        if cur is not None:
            row["current_category"], row["current_value_type"] = cur["category"], cur["value_type"]

        if mun.LAU_ID in MANUAL:
            e = MANUAL[mun.LAU_ID]
            row.update(found_category=e["category"], confidence=e["confidence"], evidence=e["evidence"],
                       source_name=e["name"], source_url=e["url"], year=e["year"], status=e["status"],
                       notes=e["notes"])
            rows.append(row)
            continue

        typed = d[d.cls.isin(["Groundwater", "Surface water", "Mixed"])]
        if len(typed):
            cats = sorted(set(typed.cls))
            cat = cats[0] if len(cats) == 1 else "Mixed"
            ev = " | ".join(f"{r.area} ({r.supplier}, "
                            f"{int(r.year) if not pd.isna(r.year) else 'undated'}): {shares_text(r)}"
                            for r in typed.itertuples())
            rep = typed.sort_values("year").iloc[-1] if typed.year.notna().any() else typed.iloc[-1]
            years = [int(y) for y in typed.year.dropna()]
            note = ("region-wide: trinkwasser.ch supplier readings (SVGW platform). Shares published by the supplier "
                    "for its supply area, placed in the municipality that contains the area's point.")
            if len(cats) > 1:
                note += " This municipality's areas disagree, so it is recorded as Mixed."
            if cur is not None:
                note += " The value already in data/places_ch_communes.csv is kept as current_category."
            row.update(found_category=cat, confidence="high" if len(cats) == 1 else "medium", evidence=ev,
                       source_name="trinkwasser.ch (SVGW)",
                       source_url=rep.url, year=max(years) if years else "undated", status="found", notes=note)
            rows.append(row)
            continue

        unresolved = d[d.cls == "unresolved (bought in)"]
        if len(unresolved):
            ev = " | ".join(f"{r.area} ({r.supplier}, "
                            f"{int(r.year) if not pd.isna(r.year) else 'undated'}): {shares_text(r)}"
                            for r in unresolved.itertuples())
            r0 = unresolved.iloc[-1]
            row.update(evidence=ev, source_name="trinkwasser.ch (SVGW)", source_url=r0.url,
                       year=f"{int(r0.year)}" if not pd.isna(r0.year) else "undated", status="needs check",
                       notes="region-wide: trinkwasser.ch supplier readings (SVGW platform). More than half of the "
                             "volume is bought in from another supplier whose origin is not published, so the "
                             "majority kind cannot be read from the split.")
            rows.append(row)
            continue

        r = reg.loc[mun.LAU_NAME] if mun.LAU_NAME in reg.index else None
        if r is not None and (r.Source + r.Puits) > 0:
            parts = []
            if r.Source:
                parts.append(f"{int(r.Source)} tapped spring catchment(s)")
            if r.Puits:
                parts.append(f"{int(r.Puits)} tapped pumping well(s)")
            row.update(
                found_category="Groundwater", confidence="medium",
                evidence=(f"Canton Valais register of public drinking-water catchments (layer Sources_Public): "
                          f"\"{mun.LAU_NAME}\" has {' and '.join(parts)} used for drinking water. The canton adds that "
                          f"groundwater \"assure en Valais près de 90% de l'approvisionnement en eau potable\" (covers "
                          f"nearly 90% of the drinking-water supply in Valais)."),
                source_name="Canton du Valais — Résurgences, captages et installations d'alimentation artificielle "
                            "(Sources_Public)",
                source_url=QUERY + urllib.parse.urlencode({
                    "where": f"COMMUNE_NOM='{mun.LAU_NAME}' AND USAGE_FR='Alimentation en eau potable' AND tapped='Y'",
                    "outFields": "COMMUNE_NOM,TYPE_FR,USAGE_FR,tapped,CAPTAGE_FR",
                    "returnGeometry": "false", "f": "json"}),
                year=2025, status="found",
                notes=("region-wide: canton Valais catchment register (abstraction, not the supply mix): the register "
                       "lists the commune's own tapped drinking-water catchments, all of them springs or wells, i.e. "
                       "Groundwater; spring water counts as Groundwater. It does not say how much of the commune's "
                       "supply comes from each catchment or whether part is bought from a neighbour. source_url is "
                       "the register's own query for this commune; the dataset description is "
                       f"{GEOCAT} and the 'nearly 90%' statement is {SEN}."))
            rows.append(row)
            continue

        if mun.LAU_ID in NEGATIVE:
            row.update(status="no source found", notes=NEGATIVE[mun.LAU_ID])
        else:
            row.update(status="no source found", notes="not searched (time box)")
        rows.append(row)

    out = pd.DataFrame(rows, columns=COLS)
    out.to_csv(HERE.parent / "CH_VS.csv", index=False)
    print(out.status.value_counts().to_string())
    print(out.found_category.replace("", "(blank)").value_counts().to_string())
    print(out.confidence.replace("", "(blank)").value_counts().to_string())
    pop = pd.to_numeric(out.population)
    print(f"rows {len(out)} | found population {pop[out.status == 'found'].sum():.0f} of {pop.sum():.0f} "
          f"({pop[out.status == 'found'].sum() / pop.sum():.0%})")
    print("\nnot found:")
    print(out.loc[out.status != "found", ["lau_id", "municipality", "population", "status"]].to_string(index=False))


if __name__ == "__main__":
    main()
