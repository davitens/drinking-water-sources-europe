#!/usr/bin/env python3
"""Build data/search/CH_BL.csv from the canton's water statistic and trinkwasser.ch.

Inputs
  data/search/CH_BL/municipalities.csv        86 GISCO LAU 2021 units of the canton (build_municipalities.py)
  data/search/CH_BL/ch_bl_wasserstatistik.csv  what fetch_wasserstatistik.py read from statistik.bl.ch
  data/places_ch_communes.csv                 existing trinkwasser.ch readings (read only, never written)

Reading rules (CONTRIBUTING.md, "How to read the source's words"):
  * springs and groundwater wells both count as Groundwater, so a municipality's own public works are
    always Groundwater;
  * a municipality that buys most of its water from IWB or the Hardwasser AG receives Rhine water that is
    infiltrated into the Hardwald / Lange Erlen aquifer (artificial recharge). The canton calls it
    "mit Rheinwasser angereichertes Grundwasser"; the project counts artificial recharge as surface water
    and the abstracted water is about half native groundwater, so no kind is above 50% -> Mixed (the same
    reading the dataset already uses for the city of Basel in data/places_cities_communes.csv);
  * a municipality whose own works give more than half of its water keeps Groundwater, confidence medium;
    purchase-dominated rows are utility-level (confidence low).

Output: data/search/CH_BL.csv with the header of data/search/BRIEF.md.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LAU = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
WS = pd.read_csv(HERE / "ch_bl_wasserstatistik.csv", dtype={"gem_id": str}).fillna("")
EXISTING = pd.read_csv(ROOT / "data" / "places_ch_communes.csv", dtype={"lau_id": str})
# trinkwasser.ch added a slug to its supplier URLs; the old addresses 404. repair_trinkwasser_urls.py reads the
# current address from the live map.
TWURL = pd.read_csv(HERE / "trinkwasser_urls.csv", dtype=str).fillna("").set_index("lau_id")["new_url"]

COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]

CANTON_QUOTE = ("The canton's own water strategy puts the public supply at 24 of 28 million m3 (86 %) from about "
                "100 groundwater pumping works and 4 million m3 (14 %) from the ~200 springs used, with no lake or "
                "river intake anywhere in the canton (Wasserstrategie Basel-Landschaft 2024).")

# suppliers whose water is Rhine water infiltrated into the aquifer (artificial recharge)
HARD = {"Industrielle Werke Basel", "Hardwasser AG", "Einwohnergemeinde Allschwil"}
# summary lines of the 2_3_2_4 table that are not counterparties
SKIP = ("Wasserbezug/-abgabe Dritte",)

STAT_NAME = "Kanton Basel-Landschaft — Wasserstatistik (Wassergewinnung und Wasserbezug je Gemeinde)"
TRIW_NAME = "trinkwasser.ch (SVGW) — Basel-Landschaft supply-area pages"

# the three municipalities the canton's table cannot explain on its own: the municipality's or the canton's own words
EXTRA = {
    "Bretzwil": "The municipality's own page says \"Das Trinkwasser der Gemeinde Bretzwil stammt aus der Aumatt- und "
                "der Rappenlochquelle\" (the drinking water comes from the Aumatt and Rappenloch springs) — "
                "https://www.bretzwil.ch/de/entsorgung-und-umwelt/wasserversorgung/",
    "Lauwil": "Regionale Wasserversorgungsplanung Region 8 (2019): \"Die Gemeinde Lauwil nutzt das Quellwasser der "
              "Bürtengrabenquellen für die öffentliche Trinkwasserversorgung\" (Lauwil uses the Bürtengraben springs) "
              "— https://bl-api.webcloud7.ch/politik-und-behorden/direktionen/bau-und-umweltschutzdirektion/"
              "umweltschutz-energie/wasser/wasserversorgung/wasserversorgungsplanung/downloads/"
              "l3533_rwp_berichtleitbild_region_8.pdf/@@download/file/L3533_RWP_BerichtLeitbild_Region_8.pdf",
    "Burg im Leimental": "Gemeinde Burg im Leimental, Chochlöffel 4/2022: \"Wasserherkunft: Quelle Falkenfels und wenn "
                         "nötig Grundwasserpumpwerk «In der Klus»\" (origin: the Falkenfels spring and, when needed, "
                         "the groundwater pump in der Klus) — https://kanton.baselland.ch/gemeinden/burg-il/"
                         "chochloeffel-1/pdf_chochloeffel-1/4-chochloeffel-dezember-2022.pdf/@@download/file/"
                         "4.%20Chochl%C3%B6ffel%20Dezember%202022.pdf",
}


def f(x):
    return int(round(float(x))) if str(x).strip() not in ("", "nan") else 0


def fmt(n):
    return f"{n:,.0f}".replace(",", "\u2019")


def buyers(s):
    out = {}
    for part in str(s).split("; "):
        if "=" in part:
            k, v = part.rsplit("=", 1)
            if k.strip() not in SKIP:
                out[k.strip()] = f(v)
    return out


rows = []
for _, m in LAU.iterrows():
    w = WS[WS.municipality == m.LAU_NAME.replace(" (BL)", "")]
    if len(w) != 1:
        raise SystemExit(f"no single statistic row for {m.LAU_NAME}: {len(w)}")
    w = w.iloc[0]
    spring, ground, bought, sold = f(w.spring_m3), f(w.ground_m3), f(w.bought_m3), f(w.sold_m3)
    own = spring + ground
    net = max(own + bought - sold, 1)
    b = buyers(w.bought_from)
    hard = sum(v for k, v in b.items() if k in HARD)
    share_own = own / net
    share_hard = hard / net
    year = f(w.year)
    url = f"https://statistik.bl.ch/web_portal/2_3_2_1?Gemeinde={w.gem_id}&Jahre=19&sheet=3"
    bought_txt = "; ".join(f"{fmt(v)} m3 from {k}" for k, v in b.items() if v)

    cat = "Mixed" if share_hard > 0.5 else "Groundwater"
    if m.LAU_NAME == "Schönenbuch":
        cat = "Groundwater"          # trinkwasser.ch reading kept, see the note

    if own:
        prod = (f"{fmt(spring)} m3 from springs and {fmt(ground)} m3 from groundwater wells" if spring and ground
                else f"{fmt(own)} m3 from springs" if spring else f"{fmt(own)} m3 from groundwater wells")
        evidence = (f"Kanton BL water statistic {year}: the municipality's public works produced {prod} "
                    f"(springs and wells both count as groundwater)")
    else:
        evidence = f"Kanton BL water statistic {year}: the municipality has no public springs or wells of its own"
    if bought:
        evidence += f" and it bought {bought_txt}"
    evidence += f"; {fmt(sold)} m3 were passed on to neighbours. "

    if cat == "Mixed":
        evidence += ("The bought water is Rhine water infiltrated into the Hardwald / Lange Erlen aquifer and "
                     "delivered by IWB / Hardwasser AG — the canton calls it \"mit Rheinwasser angereichertes "
                     "Grundwasser\" (groundwater artificially enriched with Rhine water), i.e. artificial recharge, "
                     "which the project counts as surface water, while about half of the abstracted water is native "
                     "groundwater; no kind is above 50 %, so Mixed.")
    else:
        evidence += CANTON_QUOTE

    pct = min(round(share_own * 100), 100)
    if cat == "Mixed":
        conf = "low"
        notes = ["utility-level: the kind comes from the central works (Hardwasser AG / IWB), not from a statement "
                 "about the municipality itself. Artificial recharge is counted as surface water under the project "
                 "rules, and the same reading is used for the city of Basel in data/places_cities_communes.csv "
                 "(Mixed)."]
    elif share_own >= 0.5:
        conf = "medium"
        notes = [f"{pct}% of the water available in {year} came from the municipality's own springs/wells."]
    elif own == 0:
        conf = "low"
        notes = [f"utility-level: the municipality has no works of its own and buys all its water "
                 f"({bought_txt or 'from a neighbour'}); the kind is the supplier's."]
    else:
        conf = "low"
        notes = [f"utility-level: only {pct}% of the water is the municipality's own; the rest is bought "
                 f"({bought_txt or 'from a neighbour'}) and its kind is the supplier's."]

    # existing trinkwasser.ch reading: record it, do not re-research it
    ex = EXISTING[EXISTING.lau_id == m.LAU_ID]
    cur_cat = cur_type = ""
    src, src_year, src_name = url, str(year), STAT_NAME
    if len(ex) == 1:
        ex = ex.iloc[0]
        cur_cat, cur_type = ex.category, ex.value_type
        evidence = (f"trinkwasser.ch supplier reading: {ex.evidence} The canton's water statistic for {year} adds: "
                    f"{fmt(spring)} m3 from springs, {fmt(ground)} m3 from groundwater wells, {fmt(bought)} m3 "
                    f"bought, {fmt(sold)} m3 passed on.")
        src, src_year, src_name = ex.source_url, str(int(ex.year)), TRIW_NAME
        src = TWURL.get(m.LAU_ID) or src
        cat, conf = ex.category, "high"
        notes = ["region-wide: trinkwasser.ch (SVGW) supplier reading, already the value in "
                 "data/places_ch_communes.csv; not re-researched in this pass, only the volumes of the canton's "
                 "water statistic were added."]
        if m.LAU_NAME == "Schönenbuch":
            notes.append("Borderline: the canton's statistic splits 2024 into 49'454 m3 from the municipality's own "
                         "well Kappelenmatt and 54'351 m3 bought from Allschwil, whose water is Rhine-enriched "
                         "groundwater from IWB — about 52 % artificial recharge, i.e. Mixed under the same reading "
                         "as Allschwil. The trinkwasser.ch value (50 % spring / 50 % ground) is kept.")
    else:
        notes.insert(0, "region-wide: " + STAT_NAME)
        if m.LAU_NAME in EXTRA:
            notes.append(EXTRA[m.LAU_NAME])

    rows.append({
        "country": "CH", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME,
        "population": f(m.POP_2021), "current_category": cur_cat, "current_value_type": cur_type,
        "found_category": cat, "confidence": conf, "evidence": evidence,
        "source_name": src_name, "source_url": src, "year": src_year, "status": "found",
        "notes": " ".join(notes), "water_body": "", "water_body_lat": "", "water_body_lon": "",
    })

df = pd.DataFrame(rows, columns=COLS).sort_values("population", ascending=False)
df.to_csv(ROOT / "data" / "search" / "CH_BL.csv", index=False)
print(df.found_category.value_counts().to_string())
print(df.confidence.value_counts().to_string())
print(f"{len(df)} rows, population {df.population.sum():,.0f}")
print(df[["municipality", "found_category", "confidence", "population"]].head(15).to_string(index=False))
