#!/usr/bin/env python3
"""Write data/search/CH_AG.csv: the main drinking-water source of every Aargau municipality.

Two kinds of evidence feed the file:

1. trinkwasser.ch (the SVGW platform where each supplier publishes the origin of its water). The map page
   https://trinkwasser.ch/karte embeds `var regions = [...]` with every supply area, its point and the supplier's
   yearly readings (spring %, ground %, lake %, bought-in %). For each area the latest reading that actually carries
   shares is used; the area is placed in the LAU 2021 municipality that contains its point, exactly as build_ch.py does.
   Reading rule: shares are taken as parts of the supplied volume, spring and ground water count as Groundwater, lake
   water as Surface water; a kind above 50% wins; if 50% or more of the volume is bought in, the origin of the majority
   is unknown and the municipality is left unresolved. A municipality whose areas disagree is recorded as Mixed.
2. A hand-written list below for the municipalities whose supplier published no shares but names its intakes, or whose
   own page states the origin. Each entry records the quote and the URL that was opened.

The raw page is not committed (it is 5.7 MB of crawled HTML). Re-create it with:
    curl -sL https://trinkwasser.ch/karte -o data/raw/ch_trinkwasser/karte.html
"""
import html
import json
import re
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
# data/raw/ does not exist in a search worktree; the map page downloaded by build_ch.py lives in the main checkout.
KARTE = ROOT / "data" / "raw" / "ch_trinkwasser" / "karte.html"
if not KARTE.exists():
    KARTE = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/ch_trinkwasser/karte.html")
LAU = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes"]

# Municipalities typed by hand because the supplier published no usable shares (or none at all) but states the
# intakes in words. Every URL below was opened; the quote is the supplier's / municipality's own wording.
MANUAL = {
    "CH4095": dict(
        category="Groundwater", confidence="high",
        evidence="Wasserversorgung Brugg, and the same supplier's trinkwasser.ch page: \"Das Wasser wird hauptsächlich "
                 "aus drei Grundwasserpumpwerken (Vorhard, Bad Schachen und Niedermatt) gefördert\" (the water is "
                 "mainly pumped from three groundwater works); the published split for 2025 is spring 4%, ground 96%, "
                 "lake 0%.",
        name="trinkwasser.ch (SVGW), Wasserversorgung Brugg", url=(
            "https://trinkwasser.ch/de/versorger/907/wasserversorgung-brugg/2551/wasserversorgung-brugg"),
        year=2025, status="found",
        notes="The supplier's own split (spring 4%, ground 96%) agrees with its description; the four lake-water "
              "percentages are about the Brugg municipal utility, not about a lake intake.",
    ),
    "CH4309": dict(
        category="Groundwater", confidence="high",
        evidence="Wasserversorgung Klingnau on trinkwasser.ch: \"Das Grundwasser wird aus dem Grundwasserpumpwerk "
                 "Unterwald der Gemeinde Döttingen bezogen\" (the groundwater comes from the Unterwald groundwater "
                 "works of the municipality of Döttingen); published split 100% groundwater.",
        name="trinkwasser.ch (SVGW), Wasserversorgung Klingnau", url=(
            "https://trinkwasser.ch/de/versorger/1392/wasserversorgung-klingnau/2048/wasserversorgung-klingnau"),
        year=2026, status="found",
        notes="Bought from the neighbouring municipality's well field; 100% groundwater in the supplier's own split.",
    ),
    "CH4175": dict(
        category="Groundwater", confidence="high",
        evidence="Wasserversorgung Oeschgen on trinkwasser.ch: \"Die Wasserversorgung Oeschgen bietet rund 1200 "
                 "Menschen jederzeit ausreichend mit qualitativ einwandfreiem Quell- und Grundwasser\" (spring and "
                 "groundwater); published split 100% groundwater.",
        name="trinkwasser.ch (SVGW), Wasserversorgung Oeschgen", url=(
            "https://trinkwasser.ch/de/versorger/1555/wasserversorgung-oeschgen/2988/oeschgen"),
        year=2026, status="found",
        notes="Spring water counts as Groundwater; no lake or river intake.",
    ),
    "CH4100": dict(
        category="Groundwater", confidence="medium",
        evidence="Wasserversorgung Hausen on trinkwasser.ch: \"100 % der Wassermenge stammt aus der regionalen "
                 "Wasserversorgung Birrfeld REWA. Das Trinkwasser kommt aus Quell- und Grundwasserfassungen\" (all of "
                 "it is bought from the regional supply REWA, whose water comes from spring and groundwater intakes).",
        name="trinkwasser.ch (SVGW), Hausen AG", url=(
            "https://trinkwasser.ch/de/versorger/1190/hausen-ag/3940/hausen-ag"),
        year=2026, status="found",
        notes="utility-level: Hausen buys its whole volume from REWA, so the kind is REWA's (springs + groundwater, no "
              "share given).",
    ),
    "CH4065": dict(
        category="Groundwater", confidence="medium",
        evidence="Gemeinde Dottikon, Wasserversorgung: \"Die Gemeinde Dottikon betreibt eine eigene Wasserversorgung mit "
                 "einem Grundwasserpumpwerk beim Schützenhaus. Zudem werden in den Gebieten Tieffurt und Rotenbühl "
                 "verschiedene Quellen gefasst … Ein geringer Teil des benötigten Wassers wird ab der Transportleitung "
                 "Lenzburg – Wohlen bezogen\" (own groundwater works and springs; a small part is bought).",
        name="Gemeinde Dottikon, Wasserversorgung", url="https://www.dottikon.ch/wasserversorgung/",
        year="undated", status="found",
        notes="Spring water counts as Groundwater; the bought-in part is called small (\"ein geringer Teil\"), so "
              "groundwater is the majority without a published share.",
    ),
}

NEEDS_CHECK = {
    "CH4280": dict(
        evidence="Wasserversorgung Oftringen, trinkwasser.ch reading 2026: spring 10%, ground 0%, lake 0%, "
                 "bought in 90%. Nine tenths of the water is bought from another supplier and the reading does not say "
                 "where that water comes from.",
        name="trinkwasser.ch (SVGW), Wasserversorgung Oftringen",
        url="",
        year=2026,
        notes="More than half the volume is bought in from an unnamed supplier, so the majority kind cannot be read "
              "from the published split.",
    ),
    "CH4304": dict(
        evidence="Gemeinde Döttingen, Wasserversorgung: \"Die Wasserversorgung versorgt die Gemeinde Döttingen mit "
                 "Trink- und Brauchwasser. Sie ist dazu mit der Nachbargemeinde Klingnau in einem Wasserverbund "
                 "zusammengeschlossen\" (a water association with Klingnau). Klingnau states that it draws groundwater "
                 "from Döttingen's Unterwald well field.",
        name="Gemeinde Döttingen, Wasserversorgung", url="https://www.doettingen.ch/verwaltung/werke/wasserversorgung/",
        year="undated",
        notes="The utility's page names no intake of its own; the neighbouring municipality's page shows that the "
              "Unterwald groundwater works is Döttingen's, but Döttingen's own mix is not published.",
    ),
}


# Municipalities whose own site was tried on 2026-12-10 and refused the search machine (HTTP 403 from the shared
# municipal CMS, or no answer at all), and for which no other statement was found. They are recorded as a documented
# negative rather than as "not searched".
BLOCKED = {
    "CH4141", "CH4271", "CH4139", "CH4008", "CH4252", "CH4029", "CH4062", "CH4075", "CH4239", "CH4005",
    "CH4081", "CH4026", "CH4131", "CH4146", "CH4279", "CH4042", "CH4076", "CH4228", "CH4305", "CH4068",
}


# Municipalities covered by a supply area whose supplier states in words that it serves them as well (CONTRIBUTING.md,
# bulk-supplier rule): the supplier's majority kind is applied with confidence=low and "utility-level" in notes.
# value = (supply area on trinkwasser.ch, the supplier's own wording, extra caveat)
MULTI = {
    "CH4008": ("Aarau - Küttigen - Eppenberg-Wöschnau - Erlinsbach AG",
               "\"Eniwa beliefert zusätzlich die Gemeinden Küttigen, Eppenberg-Wöschnau und Erlinsbach AG\" (Eniwa "
               "additionally supplies the municipalities of Küttigen, Eppenberg-Wöschnau and Erlinsbach AG)", ""),
    "CH4005": ("Aarau - Küttigen - Eppenberg-Wöschnau - Erlinsbach AG",
               "\"Eniwa beliefert zusätzlich die Gemeinden Küttigen, Eppenberg-Wöschnau und Erlinsbach AG\" (Eniwa "
               "additionally supplies the municipalities of Küttigen, Eppenberg-Wöschnau and Erlinsbach AG)", ""),
    "CH4252": ("Gesamtes Stadtnetz, Industrie ost, Nachbargemeinden",
               "\"Versorgt wird das gesamte Stadtnetz … sowie teilweise unsere Nachbargemeinden Magden, Kaiseraugst "
               "und Badisch Rheinfelden\" (the whole town network and partly the neighbouring municipalities Magden, "
               "Kaiseraugst and Badisch Rheinfelden are supplied)", "the supplier says the neighbouring municipalities "
               "are supplied only partly (\"teilweise\"), so part of Kaiseraugst may come from elsewhere"),
    "CH4096": ("Bözen, Effingen, Elfingen, Hornussen",
               "\"Die Wasserversorgung Böztal gewährleistet, dass rund 3000 Menschen in den Ortsteilen Bözen, Effingen, "
               "Elfingen und Hornussen jederzeit ausreichend mit qualitativ einwandfreiem Quell- und Grundwasser "
               "versorgt werden\" (the Böztal supply serves the four parts with spring and groundwater)", ""),
    "CH4097": ("Bözen, Effingen, Elfingen, Hornussen",
               "\"Die Wasserversorgung Böztal gewährleistet, dass rund 3000 Menschen in den Ortsteilen Bözen, Effingen, "
               "Elfingen und Hornussen jederzeit ausreichend mit qualitativ einwandfreiem Quell- und Grundwasser "
               "versorgt werden\" (the Böztal supply serves the four parts with spring and groundwater)", ""),
    "CH4167": ("Bözen, Effingen, Elfingen, Hornussen",
               "\"Die Wasserversorgung Böztal gewährleistet, dass rund 3000 Menschen in den Ortsteilen Bözen, Effingen, "
               "Elfingen und Hornussen jederzeit ausreichend mit qualitativ einwandfreiem Quell- und Grundwasser "
               "versorgt werden\" (the Böztal supply serves the four parts with spring and groundwater)", ""),
    "CH4106": ("Gemeinden Bözberg und Mönthal",
               "the supply area's name is \"Gemeinden Bözberg und Mönthal\" (the municipalities of Bözberg and Mönthal)",
               "the same area's split is mostly bought-in water, so the majority kind is unknown"),
    "CH4122": ("Gemeinden Bözberg und Mönthal",
               "the supply area's description lists \"Hochzone Villnachern\" as part of it (the high zone of "
               "Villnachern)", "the same area's split is mostly bought-in water, so the majority kind is unknown"),
    "CH4173": ("Oberhof und Wölflinswil",
               "the supply area and its supplier are named \"Wasserverband Oberhof-Wölflinswil\" (the water association "
               "of Oberhof and Wölflinswil)", ""),
    "CH4067": ("Niederwil  Fischbach-Göslikon",
               "the supply area and its supplier are named \"Wasserversorgung Niederwil und Fischbach-Göslikon\" (the "
               "water supply of Niederwil and Fischbach-Göslikon)", ""),
    "CH4093": ("Birr und Birrhard",
               "the supply area is named \"Birr und Birrhard\" and run by the IKA Werkhof Birrfeld", ""),
}


# Supply areas whose point on trinkwasser.ch is demonstrably wrong: the supplier placed the area far from the
# municipality it belongs to, and the point landed in an Aargau municipality that the area does not serve. Excluded so
# that the misplaced point cannot type a municipality. (build_ch.py has no such filter and does type them.)
EXCLUDE = {
    "Meilen, Mittlere Versorgungszone (Zone 2, Büelen-Hohenegg)":
        "Infrastruktur Zürichsee AG put the point of this Meilen (ZH) zone 24 km away from its four sibling zones and "
        "inside Oberrüti (AG)",
    "Obergoms Hungerberg und Gerendorf":
        "Gemeinde Obergoms (VS) put the point 111 km away from Obergoms and inside Siglistorf (AG)",
}


# Municipalities whose only trinkwasser.ch area is excluded above because the supplier's point is wrong. The existing
# data/places_ch_communes.csv does type them from that point, which is why they are called out here.
MISPLACED = {
    "CH4237": "No usable source. The only trinkwasser.ch area mapped here is \"Meilen, Mittlere Versorgungszone\" "
              "(Infrastruktur Zürichsee AG), whose point the supplier placed 24 km from its sibling zones, inside "
              "Oberrüti; it describes Meilen (ZH) and not this municipality. data/places_ch_communes.csv types Oberrüti "
              "from that point. No other statement found.",
    "CH4319": "No usable source. The only trinkwasser.ch area mapped here is \"Obergoms Hungerberg und Gerendorf\" "
              "(Gemeinde Obergoms, VS), whose point the supplier placed 111 km from Obergoms, inside Siglistorf; it "
              "describes Obergoms and not this municipality. data/places_ch_communes.csv types Siglistorf from that "
              "point. No other statement found.",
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
        sup = r["supplier"] or {}
        tip = (r.get("tooltip") or {}).get("de") or ""
        m = re.search(r'href="([^"]+)"', tip)
        # Only readings that carry a complete split are used; a few suppliers publish a single stray percentage
        # (spring 0%, ground 1%, ...), which says nothing about the mix.
        cand = [x for x in r["readings"]
                if any(x.get(k) is not None for k in ("spring_water", "ground_water", "lake_water"))
                and total(x) >= 90]
        rd = max(cand, key=lambda x: x["year"]) if cand else None
        rows.append({
            "area": r["name"], "supplier": sup.get("name", ""), "url": m.group(1) if m else "",
            "lon": r["long"], "lat": r["lat"], "desc": r["area"],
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
    return (f"spring {f(r.spring)}%, ground {f(r.ground)}%, lake {f(r.lake)}%, bought in {f(r.bought)}%")


def main():
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
    areas_df = areas()
    areas_df["cls"] = areas_df.apply(classify, axis=1)
    pts = gpd.GeoDataFrame(areas_df, geometry=gpd.points_from_xy(areas_df.lon, areas_df.lat), crs="EPSG:4326")
    lau = gpd.read_file(LAU, where="CNTR_CODE='CH'")[["LAU_ID", "geometry"]]
    j = gpd.sjoin(pts, lau, predicate="within")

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

        if mun.LAU_ID in MANUAL and MANUAL[mun.LAU_ID]["status"]:
            e = MANUAL[mun.LAU_ID]
            row.update(found_category=e["category"], confidence=e["confidence"], evidence=e["evidence"],
                       source_name=e["name"], source_url=e["url"], year=e["year"], status=e["status"],
                       notes=e["notes"])
            rows.append(row)
            continue

        if mun.LAU_ID in NEEDS_CHECK:
            e = NEEDS_CHECK[mun.LAU_ID]
            url, year = e["url"], e["year"]
            if not url:
                unresolved = d[d.cls == "unresolved (bought in)"]
                if len(unresolved):
                    r0 = unresolved.iloc[-1]
                    url = r0.url
                    year = int(r0.year) if not pd.isna(r0.year) else year
            row.update(evidence=e["evidence"], source_name=e["name"], source_url=url, year=year,
                       status="needs check", notes=e["notes"])
            rows.append(row)
            continue

        if mun.LAU_ID in MULTI:
            area_name, quote, caveat = MULTI[mun.LAU_ID]
            a = areas_df[areas_df.area == area_name]
            if len(a):
                r0 = a.iloc[0]
                cat = r0.cls
                note = (f"utility-level: {quote}. The area's own split is {shares_text(r0)} "
                        f"({int(r0.year) if not pd.isna(r0.year) else 'undated'}).")
                if caveat:
                    note += f" Caveat: {caveat}."
                if cat in ("Groundwater", "Surface water", "Mixed"):
                    row.update(found_category=cat, confidence="low",
                               evidence=f"{quote}. The supplier's published split for the area is {shares_text(r0)}.",
                               source_name=f"trinkwasser.ch (SVGW), {r0.supplier}", source_url=r0.url,
                               year=int(r0.year), status="found", notes=note)
                    rows.append(row)
                    continue
                if cat == "unresolved (bought in)":
                    row.update(evidence=f"{quote}. The published split for the area is {shares_text(r0)}, so most of "
                                        "it is bought in and its origin is not published.",
                               source_name=f"trinkwasser.ch (SVGW), {r0.supplier}", source_url=r0.url,
                               year=int(r0.year), status="needs check",
                               notes=f"utility-level: {quote}. " + (f"Caveat: {caveat}." if caveat else ""))
                    rows.append(row)
                    continue

        typed = d[d.cls.isin(["Groundwater", "Surface water", "Mixed"])]
        if len(typed):
            cats = sorted(set(typed.cls))
            cat = cats[0] if len(cats) == 1 else "Mixed"
            ev = " | ".join(
                f"{r.area} ({r.supplier}, {int(r.year) if not pd.isna(r.year) else 'undated'}): {shares_text(r)}" for r in typed.itertuples())
            representative = typed.sort_values("year").iloc[-1]
            years = [int(y) for y in typed.year.dropna()]
            note = ("region-wide: trinkwasser.ch supplier readings (SVGW platform). Shares published by the supplier "
                    "for its supply area, placed in the municipality that contains the area's point.")
            if len(cats) > 1:
                note += " This municipality's areas disagree, so it is recorded as Mixed."
            if cur is not None:
                note += " The value already in data/places_ch_communes.csv is kept as current_category."
            row.update(found_category=cat, confidence="high" if len(cats) == 1 else "medium", evidence=ev,
                       source_name=f"trinkwasser.ch (SVGW), {representative.supplier}",
                       source_url=representative.url, year=max(years) if years else "undated", status="found",
                       notes=note)
            rows.append(row)
            continue

        unresolved = d[d.cls == "unresolved (bought in)"]
        if len(unresolved):
            ev = " | ".join(f"{r.area} ({r.supplier}, {int(r.year) if not pd.isna(r.year) else 'undated'}): {shares_text(r)}" for r in unresolved.itertuples())
            r0 = unresolved.iloc[-1]
            row.update(evidence=ev, source_name=f"trinkwasser.ch (SVGW), {r0.supplier}", source_url=r0.url,
                       year=f"{int(r0.year)}" if not pd.isna(r0.year) else "undated", status="needs check",
                       notes="region-wide: trinkwasser.ch supplier readings (SVGW platform). More than half of the "
                             "volume is bought in from another supplier and its origin is not published, so the "
                             "majority kind cannot be read from the split.")
            rows.append(row)
            continue

        # no trinkwasser.ch area at all
        if mun.LAU_ID in MISPLACED:
            row.update(status="no source found", notes=MISPLACED[mun.LAU_ID])
        elif mun.LAU_ID in BLOCKED:
            row.update(status="no source found",
                       notes="No statement on the origin of the water was found. The municipality's own site (and its "
                             "Wasserversorgung page) could not be opened from the search machine on 2026-12-10 "
                             "(HTTP 403 or no answer), and trinkwasser.ch has no supply area for it.")
        else:
            row.update(status="no source found", notes="not searched (time box)")
        rows.append(row)

    out = pd.DataFrame(rows, columns=COLS)
    out.to_csv(HERE.parent / "CH_AG.csv", index=False)
    print(out.status.value_counts().to_string())
    print(out.found_category.replace("", "(blank)").value_counts().to_string())
    pop = pd.to_numeric(out.population)
    print(f"rows {len(out)} | found population {pop[out.status == 'found'].sum():.0f} of {pop.sum():.0f} "
          f"({pop[out.status == 'found'].sum() / pop.sum():.0%})")


if __name__ == "__main__":
    main()
