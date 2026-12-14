#!/usr/bin/env python3
"""Build data/search/CH_ZG.csv (Kanton Zug) from data/search/CH_ZG/municipalities.csv.

    python data/search/CH_ZG/build_csv.py

The research itself is in RESULTS below: one entry per municipality that was searched. Municipalities that already
carry a trinkwasser.ch original in data/places_ch_communes.csv and were not re-searched keep the original in
current_category/current_value_type and get the note CH_TG uses for the same case.
"""
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "CH_ZG.csv"
PLACES = ROOT / "data" / "places_ch_communes.csv"
MAP_PAGE = "https://trinkwasser.ch/de/karte"

RESULTS = {
    "CH1711": dict(  # Zug
        found_category="Groundwater", confidence="high", year="undated",
        evidence=('The city states that its drinking water comes half from springs in the Lorzentobel and on the '
                  'Zugerberg and half from the groundwater of Oberwil and the Lorze plain [Das Trinkwasser der Stadt '
                  'Zug stammt zur Hälfte aus Quellen im Lorzentobel und am Zugerberg und zur Hälfte aus den '
                  'Grundwasservorkommen bei Oberwil und der Lorzenebene], i.e. springs and wells only.'),
        source_name="Stadt Zug — Trinkwasser (WWZ AG)",
        source_url="https://stadtzug.ch/de/natur/trinkwasser",
        notes=("already had a trinkwasser.ch original (Groundwater, 2025; WWZ AG reading spring 65%, ground 35%); "
               "this row adds the city's own statement, same category. WWZ AG runs the city's waterworks."),
    ),
    "CH1701": dict(  # Baar
        found_category="Groundwater", confidence="medium", year="undated",
        evidence=('The utility says its water comes for the most part from its own springs and that it also uses '
                  'groundwater [Das Wasser stammt zum grossen Teil aus unseren Quellen, daneben nutzen wir auch '
                  'Grundwasser]; the same page lists spring catchments (St. Martin, Talacher, Höllbach) and a '
                  'groundwater pumping station with three filter wells (Sennweid).'),
        source_name="Korporation Baar-Dorf — Wasserversorgung",
        source_url="https://www.korporationbaar.ch/taetigkeiten/wasserversorgung/",
        notes=("already had a trinkwasser.ch original (Groundwater, 2026; spring 59%, ground 41%); this row adds the "
               "utility's own statement. 'zum grossen Teil' (for the most part) counts as a majority, hence medium."),
    ),
    "CH1702": dict(  # Cham
        found_category="Groundwater", confidence="low", year="undated",
        evidence=('WWZ AG states that its drinking water is half regional spring water and half groundwater [Unser '
                  'Trinkwasser setzt sich je zur Hälfte aus regionalem Quell- und Grundwasser zusammen] and names '
                  'Cham, Hagendorn and Hünenberg among the areas it supplies.'),
        source_name="WWZ AG — Trinkwasser (Herkunft)",
        source_url="https://www.wwz.ch/de/unternehmen/wasser",
        notes=("utility-level: WWZ supplies Cham (incl. Hagendorn) together with Zug, Hünenberg, Walterswil and two "
               "Lucerne municipalities, so the statement is not Cham's own mix; the trinkwasser.ch reading for its "
               "Cham/Hünenberg area is spring 61%, ground 39%. Already had a trinkwasser.ch original (Groundwater, "
               "2025)."),
    ),
    "CH1703": dict(  # Hünenberg
        found_category="Groundwater", confidence="low", year="2025",
        evidence=('WWZ AG reports spring water 61% and groundwater 39% for its supply area "Cham Hagendorn und '
                  'Hünenberg" (PLZ 6330, 6331, 6332, 6333) and states on its own site that its water is half regional spring '
                  'water and half groundwater [je zur Hälfte aus regionalem Quell- und Grundwasser]; springs and '
                  'wells only.'),
        source_name="trinkwasser.ch (SVGW) — WWZ AG, supply area Cham Hagendorn und Hünenberg",
        source_url="https://trinkwasser.ch/de/versorger/635/wwz-ag/3230/cham-hagendorn-und-hunenberg",
        notes=("utility-level: the reading covers the whole supply area Cham Hagendorn und Hünenberg, not Hünenberg "
               "alone. WWZ's own statement is at https://www.wwz.ch/de/unternehmen/wasser. No trinkwasser.ch original "
               "of its own: build_ch.py places this supply area in Cham, the "
               "municipality containing its point."),
    ),
    "CH1707": dict(  # Risch
        found_category="Groundwater", confidence="high", year="2025",
        evidence=('The utility reports for 2025: 82% of the municipality\'s drinking water came from the Berchtwil '
                  'groundwater well and 9% from the Reussschachen groundwater well; 9% was spring water from the '
                  'springs in the Steintobel and the Honauerwald [82% ... stammten 2025 aus dem Grundwasserbrunnen '
                  'Berchtwil und 9% aus dem Grundwasserbrunnen Reussschachen. 9% waren Quellwasser aus den Quellen im '
                  'Steintobel und im Honauerwald]. Wells and springs only.'),
        source_name="Wassergenossenschaft Rotkreuz und Umgebung (WGR)",
        source_url="https://www.wgr-rotkreuz.ch/qualitatswerte",
        notes=("WGR supplies the whole municipality of Risch (Rotkreuz); its annual share table is the utility's own. "
               "100% groundwater once springs are counted as groundwater."),
    ),
    "CH1709": dict(  # Unterägeri
        found_category="Groundwater", confidence="high", year="undated",
        evidence=('The corporation gives the composition of Unterägeri\'s drinking-water production as about 93% '
                  'spring water, about 5% groundwater and about 2% lake water bought from the Ägerital lake water '
                  'works [rund 93 % Quellwasser, rund 5 % Grundwasser, rund 2 % Seewasser (Bezug vom Seewasserwerk '
                  'Ägerital)].'),
        source_name="Korporation Unterägeri — Wasserversorgung, Herkunft",
        source_url="https://www.korporation-unteraegeri.ch/wasserversorgung-unter%C3%A4geri/herkunft/",
        notes=("springs plus wells = 98%, lake water 2% bought from the Ägerital works (Oberägeri two thirds, "
               "Unterägeri one third). Already had a trinkwasser.ch original (Groundwater, 2025)."),
    ),
}

# municipalities that keep their existing trinkwasser.ch original without a new search
ORIGINAL_NOTE = {
    "CH1708": ("already has a trinkwasser.ch original in data/places_ch_communes.csv (Groundwater, 2025; Wasser- und "
               "Elektrizitätswerk Steinhausen AG reading groundwater 84%, bought in 16%); not re-researched here. "
               "The utility's own site west-steinhausen.ch did not answer this machine (connection timeout), so no "
               "second statement could be added."),
    "CH1706": ("already has a trinkwasser.ch original in data/places_ch_communes.csv (Groundwater, 2025; "
               "Einwohnergemeinde Oberägeri); not re-researched here. The canton's Umwelt Zug 2024 says Oberägeri "
               "runs its supply through its own municipal works."),
    "CH1704": ("already has a trinkwasser.ch original in data/places_ch_communes.csv (Groundwater, 2026; two village "
               "supplies: Wassergenossenschaft Finstersee 100% spring 2025 and Dorfgenossenschaft Menzingen 97% "
               "spring 2026); not re-researched here."),
    "CH1710": ("already has a trinkwasser.ch original in data/places_ch_communes.csv (Groundwater, 2025; "
               "Wasserversorgung Walchwil); not re-researched here."),
    "CH1705": ("already has a trinkwasser.ch original in data/places_ch_communes.csv (Groundwater, 2025; WWZ AG); "
               "not re-researched here. The canton's Umwelt Zug 2024 says Neuheim runs its supply through its own "
               "municipal works."),
}


def main():
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"lau_id": str})
    places = pd.read_csv(PLACES, dtype={"lau_id": str})
    places = places.drop_duplicates("lau_id").set_index("lau_id")
    rows = []
    for _, r in m.iterrows():
        lau, name = r["lau_id"], r["lau_name"]
        orig = places.loc[lau] if lau in places.index else None
        base = dict(country="CH", lau_id=lau, municipality=name,
                    population="" if pd.isna(r["population"]) else int(r["population"]),
                    current_category="" if orig is None else orig["category"],
                    current_value_type="" if orig is None else orig["value_type"],
                    found_category="", confidence="", evidence="", source_name="", source_url="", year="",
                    status="no source found", notes="", water_body="", water_body_lat="", water_body_lon="")
        if name.endswith("see") or "see (" in name:            # lake LAU units carry no supply
            base["notes"] = "lake area, no supply of its own"
        elif lau in RESULTS:
            base.update(RESULTS[lau])
            base["status"] = "found"
        else:
            base["source_name"] = "trinkwasser.ch (SVGW)"
            base["source_url"] = MAP_PAGE
            base["year"] = "" if orig is None else orig["year"]
            base["notes"] = ORIGINAL_NOTE.get(lau, "not searched (time box)")
        rows.append(base)
    d = pd.DataFrame(rows).sort_values("population", key=lambda s: s.astype(float), ascending=False)
    d.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(d)} rows")
    print(d[["lau_id", "municipality", "population", "current_category", "found_category", "confidence", "status"]]
          .to_string(index=False))


if __name__ == "__main__":
    main()
