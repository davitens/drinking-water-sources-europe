#!/usr/bin/env python3
"""Build data/search/CH_AI.csv (Kanton Appenzell Innerrhoden).

One row per Innerrhoden municipality of CH_AI/municipalities.csv (GISCO LAU 2021: six units;
Schwende and Rüte merged into the Bezirk Schwende-Rüte in 2022, but LAU 2021 keeps them apart).

* CURRENT: the two municipalities that already had a trinkwasser.ch reading in
  data/places_ch_communes.csv (Appenzell, Oberegg). Their current_category/current_value_type
  are copied and the same category is written to found_category; they were not re-researched.
* MANUAL: the four municipalities searched here (Gonten, Rüte, Schwende, Schlatt-Haslen), all
  from the joint 2025 Trinkwasser-Information of the five Innerrhoden supplies and the utilities'
  own pages.

Run:  python data/search/CH_AI/build_csv.py
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "CH_AI.csv"

HEADER = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
          "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
          "notes", "water_body", "water_body_lat", "water_body_lon"]

TW = "Trinkwasser-Information Appenzell Innerrhoden 2025 (Feuerschaugemeinde Appenzell / EWA)"
TW_URL = ("https://publisher-ai.webcloud7.ch/feuerschaugemeinde/wasserversorgung/wasserqualitaet/downloads/"
          "berich2018.pdf/@@download/file/2025_Trinkwasserinformation_AI.pdf")
WKR = "Wasserkorporation Rüte (Bezirk Schwende-Rüte) — Wassergewinnung und -verteilung"
WKR_URL = "https://schwende-ruete.ch/wkr"

# lau_id -> (current_category, current_value_type, source_url, year, evidence, notes, confidence)
CURRENT = {
    "CH3101": ("Groundwater", "original", TW_URL, "2025",
               'The joint 2025 Trinkwasser-Information of the five Innerrhoden supplies gives the town supply '
               'WV Appenzell "aufbereitetes Quellwasser 90%, Grundwasser 10%, Seewasser –" (treated spring water '
               '90%, groundwater 10%, no lake water). That is exactly the reading already stored for Appenzell '
               '(spring 90%, ground 10%, lake 0%, bought in 0%).',
               "Existing trinkwasser.ch value kept (current_category/current_value_type); not re-researched. The "
               "cantonal sheet is the same year's statement of the five supplies and confirms the stored reading. "
               "The utility's own page adds that its supply includes \"eine Quellwasserfassung, ein "
               "Grundwasserpumpwerk und drei Reservoirs\" (a spring catchment, a groundwater pumping station and "
               "three reservoirs): https://kanton.ai.ch/feuerschaugemeinde/wasserversorgung. Parts of the Bezirk "
               "Appenzell are also served by the Wasserkorporation Rüte (67% spring, 33% groundwater).", "high"),
    "CH3111": ("Groundwater", "original", TW_URL, "2025",
               'The joint 2025 Trinkwasser-Information gives WV Oberegg "aufbereitetes Quellwasser 94%, '
               'Grundwasser –, Seewasser 6%" and explains that "Das aufbereitete Seewasser wird von der '
               'Wasserversorgung Thal bezogen" (the treated lake water is bought from the Thal supply). That '
               'matches the stored reading (spring 94%, ground 0%, lake 0%, bought in 6%): the 6% bought in is the '
               'lake water from Thal.',
               "Existing trinkwasser.ch value kept (current_category/current_value_type); not re-researched. The "
               "district's own page says the same in words: \"Das Wasser wird, soweit möglich, aus bezirkseigenen "
               "Quellen beschafft. Zur Absicherung der Versorgung besteht ein Anschluss für Seewasserbezug über die "
               "Wasserversorgungskorporation Vorderland\" (water is taken from the district's own springs as far as "
               "possible; a lake-water connection exists to secure supply): "
               "https://oberegg.ch/verwaltung/abteilungen-aemter/wasserversorgung.html/81/unit/7. That page was read "
               "once; oberegg.ch then answered 403 to further requests from this machine, as did its Impressum.", "high"),
}

# lau_id -> dict(found_category, confidence, evidence, source_name, source_url, year, status, notes)
MANUAL = {
    "CH3102": dict(  # Gonten
        found_category="Groundwater", confidence="high",
        evidence='"The population and businesses of Gonten take their water for the larger part from the Wees '
                 'groundwater intake and for the smaller part from various springs." ("Die Bevölkerung und die '
                 'Betriebe von Gonten beziehen ihr Wasser zum grösseren Teil von der Grundwasserfassung Wees, zum '
                 'kleineren Teil von verschiedenen Quellen.") The cantonal 2025 Trinkwasser-Information gives the '
                 'supply WK Gonten as "aufbereitetes Quellwasser 18%, Grundwasser 82%".',
        source_name="Bezirk Gonten — Wasserversorgung",
        source_url="https://www.gonten.ch/bezirk/dienstleistungen/wasserversorgung",
        year="undated", status="found",
        notes="Municipality-level statement; both kinds are groundwater (a well field and springs), so the "
              "category does not depend on the split. The 82/18 split is in the joint 2025 sheet: "
              + TW_URL + " (WK Gonten column)."),
    "CH3103": dict(  # Rüte
        found_category="Groundwater", confidence="medium",
        evidence='"13 springs in the Fähneren area deliver two thirds of the required volume of water … The '
                 'remaining third comes from the Pfannenstiel groundwater intake in Brülisau." ("13 Quellen aus dem '
                 'Fähnerengebiet liefern 2/3 der erforderlichen Wassermenge … Das restliche Drittel stammt von der '
                 'Grundwasserfassung Pfannenstiel in Brülisau.") The joint 2025 Trinkwasser-Information gives WK '
                 'Rüte "aufbereitetes Quellwasser 67%, Grundwasser 33%".',
        source_name=WKR, source_url=WKR_URL, year="undated", status="found",
        notes="Springs 67% plus one well field 33% — all groundwater. The corporation serves the rural parts of "
              "the former Bezirke Rüte and Schwende and of Appenzell and Schlatt-Haslen; the Bezirk Schwende-Rüte "
              "states that its water supply is provided by the Wasserkorporation Rüte and the Energie- und "
              "Wasserversorgung Appenzell (https://schwende-ruete.ch/themen/versorgung). Both supplies are "
              "groundwater, so the category holds whichever one serves a given hamlet; how much of the district each "
              "supplies is not published, hence medium."),
    "CH3105": dict(  # Schwende
        found_category="Groundwater", confidence="medium",
        evidence='The Wasserkorporation Rüte, one of the two supplies of the Bezirk Schwende-Rüte, states: "13 '
                 'springs in the Fähneren area deliver two thirds of the required volume of water … The remaining '
                 'third comes from the Pfannenstiel groundwater intake in Brülisau." The Bezirk adds that "the '
                 'water supply in the Bezirk Schwende-Rüte is provided by the Wasserkorporation Rüte and the '
                 'Energie- und Wasserversorgung Appenzell"; the EWA supply is spring 90% / groundwater 10%.',
        source_name=WKR, source_url=WKR_URL, year="undated", status="found",
        notes="LAU 2021 keeps Schwende and Rüte as separate units; the two Bezirke merged into Schwende-Rüte in "
              "2022. Both supplies named for the district are groundwater (springs and wells), so the category holds "
              "whether a hamlet is on the Rüte or the Appenzell network; the share of each is not published, hence "
              "medium. The 2025 sheet gives WK Rüte 67% spring / 33% groundwater: " + TW_URL),
    "CH3104": dict(  # Schlatt-Haslen
        found_category="Groundwater", confidence="high",
        evidence='The joint 2025 Trinkwasser-Information gives WV Haslen-Enggenhütten "aufbereitetes Quellwasser '
                 '67%, Grundwasser 33%, Seewasser –" and records that "Das Trinkwasser wird von der WK Rüte '
                 'bezogen" (the drinking water is bought from the Rüte corporation, whose own mix is 67% spring / '
                 '33% groundwater).',
        source_name=TW, source_url=TW_URL, year="2025", status="found",
        notes="The cantonal page names the supply serving the Bezirk — \"Wasserversorgung "
              "Enggenhütten-Haslen\" (https://www.ai.ch/themen/versorgung-entsorgung/wasserversorgung) — and the "
              "district explains the split of its area: \"Der Wasserversorgung Haslen-Enggenhütten sind rund 191 "
              "Liegenschaften angeschlossen. Das restliche Gebiet von Schlatt-Haslen wird durch die "
              "Wasserkooperation Rüte versorgt\" (https://schlatt-haslen.ch/wasserversorgung). Both supplies are "
              "67% spring / 33% groundwater, so the whole district is groundwater."),
}


def main():
    lau = list(csv.DictReader((HERE / "municipalities.csv").open()))
    rows = []
    for m in lau:
        lid, name, pop = m["LAU_ID"], m["LAU_NAME"], str(int(float(m["POP_2021"])))
        if lid in CURRENT:
            cur_cat, cur_vt, url, year, ev, notes, conf = CURRENT[lid]
            rows.append(dict(country="CH", lau_id=lid, municipality=name, population=pop,
                             current_category=cur_cat, current_value_type=cur_vt,
                             found_category=cur_cat, confidence=conf, evidence=ev,
                             source_name=TW, source_url=url, year=year,
                             status="found", notes=notes,
                             water_body="", water_body_lat="", water_body_lon=""))
        elif lid in MANUAL:
            d = MANUAL[lid]
            rows.append(dict(country="CH", lau_id=lid, municipality=name, population=pop,
                             current_category="", current_value_type="",
                             found_category=d["found_category"], confidence=d["confidence"],
                             evidence=d["evidence"], source_name=d["source_name"],
                             source_url=d["source_url"], year=d["year"], status=d["status"],
                             notes=d["notes"], water_body="", water_body_lat="", water_body_lon=""))
        else:
            raise SystemExit(f"no row for {lid} {name}")
    rows.sort(key=lambda r: -int(float(r["population"] or 0)))
    with OUT.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=HEADER)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT} ({len(rows)} rows)")
    tot = sum(int(float(r["population"])) for r in rows)
    for st in ("found", "needs check", "no source found"):
        sel = [r for r in rows if r["status"] == st]
        print(f"  {st:16} {len(sel):3} rows  {sum(int(float(r['population'])) for r in sel):6} people"
              f"  {100*sum(int(float(r['population'])) for r in sel)/tot:5.1f}%")


if __name__ == "__main__":
    main()
