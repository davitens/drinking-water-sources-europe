#!/usr/bin/env python3
"""Build data/search/CH_AR.csv (Kanton Appenzell Ausserrhoden).

One row per Appenzell Ausserrhoden municipality of CH_AR/municipalities.csv.

* CURRENT: the six municipalities that already had a trinkwasser.ch reading in
  data/places_ch_communes.csv. Their current_category/current_value_type are copied and the
  same category is written to found_category; they were not re-researched.
* MANUAL: the statements read one by one (utility report, municipality page, cantonal decision,
  local news) for the other fourteen municipalities.

Run:  python data/search/CH_AR/build_csv.py
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "CH_AR.csv"

HEADER = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
          "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
          "notes", "water_body", "water_body_lat", "water_body_lon"]

TW = "trinkwasser.ch (SVGW) — Appenzell Ausserrhoden supply-area pages"

# source_name per CURRENT row (all but Herisau are the trinkwasser.ch platform)
CUR_NAME = {lid: TW for lid in ("CH3022", "CH3023", "CH3024", "CH3032", "CH3037")}
CUR_NAME["CH3001"] = "Gemeinde Herisau — «Wasser kommt bald nicht mehr vom Bodensee»"

# lau_id -> (current_category, current_value_type, source_url, year, evidence, notes, confidence)
CURRENT = {
    "CH3001": ("Groundwater", "original",
               "https://www.herisau.ch/_rte/information/3058366", "2026",
               'The town\'s water supply announced that it had switched to Lake Constance water as an '
               '"emergency leg" during the drought and would end the lake intake at the beginning of December '
               '"and supply the town from its own water resources again" ("hatte die Wasserversorgung Herisau im '
               'August auf das Notstandbein Bodenseewasser umgestellt … wieder mit den eigenen Wasserressourcen '
               'versorgen"). The 2025 trinkwasser.ch reading of the Herisau supply area is spring 51%, ground 47%, '
               'lake 1%, bought in 1%: 98% groundwater, with lake water only as the emergency connection.',
               "Existing trinkwasser.ch value kept (current_category/current_value_type); not re-researched. "
               "The reading's own page on trinkwasser.ch (…/688/wasserversorgung-herisau/3490) answers 404; the "
               "shares are the ones stored in data/places_ch_communes.csv. The news page is the second, "
               "independent statement of the town's own resources.", "high"),
    "CH3022": ("Groundwater", "original",
               "https://trinkwasser.ch/de/versorger/1501/gais-ar/3036/default", "2025",
               'The 2025 reading of the municipality\'s supply area lists "Quellwasser (79%) Grundwasser (16%) '
               'Zugekauft (6%)" — 95% groundwater (springs and wells) and no lake water at all.',
               "Existing trinkwasser.ch value kept (current_category/current_value_type); not re-researched.",
               "high"),
    "CH3023": ("Groundwater", "original",
               "https://trinkwasser.ch/de/versorger/919/wasserversorgung-speicher/3722/default", "2025",
               'The 2025 reading of "Speicher und Speicherschwendi" lists "Quellwasser (63%) Seewasser (37%)": '
               'spring water 63%, lake water 37%, i.e. a spring majority.',
               "Existing trinkwasser.ch value kept (current_category/current_value_type); not re-researched.",
               "high"),
    "CH3024": ("Mixed", "original",
               "https://trinkwasser.ch/de/versorger/1039/wasserversorgung-teufen/3492/default", "2025",
               'The 2025 reading of "Teufen, Niederteufen, Lustmühle" lists "Quellwasser (50%) Zugekauft (49%)" — '
               'a spring share of exactly half and 49% bought in, so no kind reaches a majority as the platform '
               'records it. The supplier\'s own remark on the bought-in water splits that 49% into spring water '
               'from the Alpstein via the Regionale Wasserversorgung Appenzell Mittelland (23.3%), Lake Constance '
               'water via the RWSG (16.4%), water from the Bühler supply (8.8%) and a small share via MS Schlössli '
               '(0.7%).',
               "Existing trinkwasser.ch value kept (current_category/current_value_type); not re-researched. The "
               "supplier's own breakdown of the bought-in water would make the mix about 82% spring and 16% lake, "
               "i.e. Groundwater; the pipeline value Mixed was left unchanged — see README warning 1. The water body "
               "is the lake share only (Lake Constance water via the RWSG, Pumpwerk Speicherstrasse); the source "
               "gives no intake point, so no coordinates.",
               "medium"),
    "CH3032": ("Groundwater", "original",
               "https://trinkwasser.ch/de/versorger/1595/wasserversorgung-heiden/3509/default", "2025",
               'The 2025 reading lists "Quellwasser (32%) Grundwasser (24%) Seewasser (44%) Zugekauft (44%)", and '
               'the bought-in remark says "Zukauf Seewasser von Wasserversorgung Thal SG" (lake water bought from '
               'the Thal SG supply). The municipality\'s own springs and wells therefore give 56% of the water and '
               'the lake 44%.',
               "Existing trinkwasser.ch value kept (current_category/current_value_type); not re-researched. The 44% "
               "bought in and the 44% lake water are the same volume (the Thal lake water).", "high"),
    "CH3037": ("Groundwater", "original",
               "https://trinkwasser.ch/de/versorger/1618/wasserversorgung-walzenhausen/3814/default", "2026",
               'The 2026 reading lists "Grundwasser (100%)". The 2025 sheet explains the change: PFAS was found in '
               'some of the municipality\'s own springs, they were taken off the network in March 2025, and "since '
               'March 2025 the drinking water of the municipality of Walzenhausen comes entirely from the '
               'groundwater wells of the Gemeinschaftswasserversorgung St. Margrethen-Rheineck-Gaissau-Walzenhausen '
               'in the Rhine foreland at St. Margrethen" ("stammt seit März 2025 vollständig aus den '
               'Grundwasserbrunnen …").',
               "Existing trinkwasser.ch value kept (current_category/current_value_type); not re-researched. The "
               "water now comes from wells in the neighbouring canton of St. Gallen.", "high"),
}

# lau_id -> dict(found_category, confidence, evidence, source_name, source_url, year, status, notes)
MANUAL = {
    "CH3006": dict(  # Urnäsch
        found_category="Groundwater", confidence="medium",
        evidence='The new Büel drinking-water reservoir of the Wasserverbund Hinterland "is fed by five '
                 'groundwater wells and by the Tüfenberg springs, via the Schlatt reservoir" ("Gespiesen wird das '
                 'Trinkwasserreservoir von fünf Grundwasserbrunnen und von den Quellen Tüfenberg, via Reservoir '
                 'Schlatt"). The canton\'s approval of the protection zones of the Wasserversorgungskorporation '
                 'Hinterland names its wells Aplis I and II, Tal, Grünau and Schwaderau in the Urnäsch valley floor '
                 'and its Tüfenberg spring group (gallery of 8–18 springs).',
        source_name="appenzell24.ch — «Altes Reservoir genügt nicht mehr»",
        source_url="https://appenzell24.ch/news/altes-reservoir-genuegt-nicht-mehr/",
        year="2024", status="found",
        notes="Wells and springs, both groundwater. The cantonal decisions (https://oereblex.ar.ch/api/attachments/995 "
              "and /998) add that the wells have a proven hydraulic link to the Urnäsch stream, i.e. "
              "river-influenced groundwater; the source does not call it bank filtration, so the row is not typed "
              "that way. The village is supplied by the Hydrantenkorporation Urnäsch together with the "
              "Wasserversorgungskorporation Hinterland."),
    "CH3038": dict(  # Wolfhalden
        found_category="Groundwater", confidence="high",
        evidence='The utility\'s own 2025 consumer report lists three independent productions with their volumes: '
                 'lake water from the Wasserversorgungs-Korporation Vorderland 19,712 m³ (17%), Najenriet springs '
                 '44,932 m³ (38%) and Wässeren springs 55,012 m³ (45%). 83% of the water is therefore spring water.',
        source_name="Gemeinde Wolfhalden — Wasserversorgung, Bericht 2025 (Wasserqualität/Betriebsinformation)",
        source_url="https://www.wolfhalden.ch/public/upload/assets/2025/Wasserversorgung_Info%20Bev%C3%B6lkerung"
                   "%20Bericht%202025_23.04.2026.pdf?fp=1",
        year="2025", status="found",
        notes="Own springs (Wässeren, Najenriet) plus lake water bought from the Vorderland corporation; the "
              "municipality's 2026 PFAS note says the spring share had fallen to 10% in the 2026 drought, so the "
              "83% spring share is a normal year. Lake water 17%."),
    "CH3021": dict(  # Bühler
        found_category="Groundwater", confidence="high",
        evidence='"The municipality of Bühler owns springs in the areas Untere Hägni, Städeli-Hüsli, Weissen, '
                 'Moosweid, Kriegersmühle and Schlittern. With these resources we cover about 68% of our own '
                 'consumption… The groundwater is captured in the Hermoos area. With this groundwater resource the '
                 'remaining 32% of own consumption can normally be covered." ("Mit diesen Wasservorkommen decken wir '
                 'ca. 68% des Eigenverbrauches … Die restlichen 32%")',
        source_name="Gemeinde Bühler — Wasserversorgung",
        source_url="https://www.buehlerar.ch/politik-verwaltung/verwaltung/aemter/wasserversorgung.html/208",
        year="undated", status="found",
        notes="Springs 68% plus one groundwater well field (Hermoos) 32% — all groundwater. The RWAM connection "
              "(spring water from Innerrhoden) is only an emergency supply."),
    "CH3007": dict(  # Waldstatt
        found_category="Groundwater", confidence="high",
        evidence='"The water comes 70% from our own springs and about 25% from groundwater from Urnäsch. About 5% '
                 'is bought from Herisau." ("Das Wasser stammt zu 70% aus eigenen Quellen und ca. 25% aus '
                 'Grundwasser von Urnäsch. Rund 5% wird von Herisau bezogen.") The supply also states that it '
                 'serves about 95% of the population.',
        source_name="Ortskorporation Waldstatt — Wasserversorgung",
        source_url="https://ortskorporation.ch/",
        year="undated", status="found",
        notes="Springs 70% and wells 25%, both groundwater; the 5% from Herisau is that town's groundwater as well "
              "(its own resources)."),
    "CH3025": dict(  # Trogen
        found_category="Groundwater", confidence="high",
        evidence='"Water is obtained for the most part from about 30 of the municipality\'s own springs. In '
                 'addition to the spring catchments there are stream intakes, which are used mainly when the spring '
                 'yield is small." ("Die Wasserbeschaffung erfolgt zum grössten Teil aus ca. 30 eigenen Quellen. '
                 'Zusätzlich zu den Quellfassungen bestehen Bachfassungen, die vorallem in Zeiten von kleinerem '
                 'Quellertrag genutzt werden.")',
        source_name="Gemeinde Trogen — Versorgung, Wasserversorgung Trogen",
        source_url="https://www.trogen.ch/verwaltung/versorgung.html/124",
        year="undated", status="found",
        notes='"for the most part" is a majority statement. The stream intakes are the remainder and are not '
              "named, so no water_body. Lake water is only an option through the neighbouring Speicher supply in "
              "long droughts. The 2025 trinkwasser.ch reading (spring 80%, lake 20%) agrees but is not in "
              "data/places_ch_communes.csv because the supplier entered an impossible bought-in value (1945) — see "
              "README warning 2."),
    "CH3004": dict(  # Schwellbrunn
        found_category="Groundwater", confidence="high",
        evidence='"The Schwellbrunn water supply draws its water from its two own spring areas Tobelacker and '
                 'Oberer Wittenberg and from the Beldschwendi groundwater pumping station. In addition water is '
                 'bought from the Hydrantenkorporation Schönengrund and from the Gruppenwasserversorgung '
                 'Neckertal." Its own balance table gives the origin as "Quellwasser ca. 55% / Grundwasser ca. 45%".',
        source_name="Gemeinde Schwellbrunn — Wasserversorgungskommission",
        source_url="https://www.schwellbrunn.ch/kommissionen/17980",
        year="undated", status="found",
        notes="Springs 55% plus one groundwater pumping station 45% — all groundwater. 25,000 of the 140,000 m³ a "
              "year are bought from two neighbouring supplies (no origin given)."),
    "CH3005": dict(  # Stein (AR)
        found_category="Groundwater", confidence="medium",
        evidence='The canton\'s approval of the groundwater protection zones around the Möser springs records that '
                 'the Stein water supply "owns and operates 4 spring catchments in the Möser area on the territory '
                 'of the municipality of Hundwil and thereby supplies part of the 1,300 inhabitants of the '
                 'municipality of Stein"; their average yield of about 60,000 m³ a year covers "about 50% of the '
                 'annual drinking-water demand of about 115,000 m³". The rest comes from the '
                 'Wasserversorgungskorporation Hinterland.',
        source_name="Regierungsrat Appenzell Ausserrhoden — Grundwasserschutzzonen Möser, Hundwil (Beschluss)",
        source_url="https://oereblex.ar.ch/api/attachments/1562",
        year="2006", status="found",
        notes="2006 decision. The municipality also has its own Dorfbrunnen springs (protection area approved 2023, "
              "https://oereblex.ar.ch/api/attachments/2430). The Hinterland corporation, of which Stein is a "
              "member (https://oereblex.ar.ch/api/attachments/998), works groundwater wells in the Urnäsch valley "
              "and the Tüfenberg springs, so both halves are groundwater."),
    "CH3036": dict(  # Wald (AR)
        found_category="Groundwater", confidence="medium",
        evidence='The municipal council\'s review of 2026 records that "since the building of the municipality\'s '
                 'own water supply in 1899 it had always been self-sufficient, i.e. 100% dependent on the yields of '
                 'the spring catchments developed over time on the municipal territory" ("war diese stets autark, '
                 'd.h. zu 100% von den Schüttmengen der … Quellfassungen auf dem Gemeindegebiet abhängig"), and that '
                 'through the new connection to the Wasserversorgungskorporation Vorderland it took 4,709 m³ of '
                 'treated drinking water between 1 April and 30 November 2026.',
        source_name="nau.ch — «Wald AR: 4,7 Millionen Liter Wasser aus dem Bodensee bezogen»",
        source_url="https://www.nau.ch/ort/appenzell/wald-ar-47-millionen-liter-wasser-aus-dem-bodensee-bezogen-67213790",
        year="2026", status="found",
        notes="Own springs supplied the whole village until the new Vorderland connection opened on 1 April 2026; "
              "the water bought since (4,709 m³ in nine months, Lake Constance water) is supplementary. The "
              "article gives no annual total, so the exact share is not stated."),
    "CH3002": dict(  # Hundwil
        found_category="Groundwater", confidence="low",
        evidence='The cantonal decision records that the Hydrantenkorporation Urnäsch is integrated in the '
                 'Wasserversorgungskorporation Hinterland (WVKH) and that this improves supply security "for the '
                 'corporation\'s members (Urnäsch, Hundwil, Stein) as well as for the further contractually bound '
                 'buyers (including Waldstatt)" ("für die Korporationsmitglieder (Urnäsch, Hundwil, Stein) wie auch '
                 'für die vertraglich gebundenen weiteren Abnehmer (u.a. Waldstatt)"). The corporation\'s own works, '
                 'named in the same decision and in its neighbouring decision, are the groundwater wells Aplis I and '
                 'II, Tal, Grünau and Schwaderau in the Urnäsch valley floor plus the Tüfenberg spring group.',
        source_name="Regierungsrat Appenzell Ausserrhoden — Grundwasserschutzzonen Tüfenberg und Füliweid (Beschluss)",
        source_url="https://oereblex.ar.ch/api/attachments/998",
        year="2002", status="found",
        notes="utility-level: the decision names Hundwil only as a member of the Hinterland corporation; no "
              "statement about Hundwil itself was found, and the municipality's website (hundwil.ch) has no water "
              "page. All the works the cantonal decisions name for that corporation are wells and springs, i.e. "
              "groundwater (see also https://oereblex.ar.ch/api/attachments/995)."),
    "CH3034": dict(  # Rehetobel
        found_category="Groundwater", confidence="low",
        evidence='The canton\'s approval of the Gigeren-Gupfloch protection zones records that the 4 springs used by '
                 'the Rehetobel water supply (Gigeren 12, 13, Gupfloch 18, 20) yield about 25,000 m³ a year and that '
                 'the zones are meant to protect "part of the groundwater" of the supply ("ein Teil des Grundwassers '
                 'der Wasserversorgung Rehetobel"). No share and no complete list of the municipality\'s sources was '
                 'found.',
        source_name="Regierungsrat Appenzell Ausserrhoden — Grundwasserschutzzonen Gigeren-Gupfloch (Beschluss)",
        source_url="https://oereblex.ar.ch/api/attachments/1164",
        year="1998", status="needs check",
        notes="needs check: the spring group is documented (groundwater), but the decision protects only part of "
              "the supply's water and the rest of the municipality's sources are not named. The municipality's "
              "website has no water page (navigation, sitemap and the 'Wasserversorgung' service entry checked); "
              "Rehetobel is a member of the Vorderland water corporation, whose other water is Lake Constance water."),
    "CH3033": dict(  # Lutzenberg
        found_category="", confidence="",
        evidence='trinkwasser.ch carries two Lutzenberg areas. "Ortsteil Haufen-Brenden" reads 2026 "Quellwasser '
                 '(33%) Grundwasser (29%) Seewasser (36%) Zugekauft (65%)"; "Ortsteil Wienacht-Tobel" reads '
                 '"Seewasser (100%) Zugekauft (100%)", the lake water coming from the Wasserversorgung Rorschach. '
                 'Neither reading adds up to 100%, so neither types the municipality.',
        source_name=TW,
        source_url="https://trinkwasser.ch/de/versorger/1632/wasserversorgung-lutzenberg/3901/default",
        year="2026", status="needs check",
        notes="needs check: the two parts of the municipality differ (one mixed, one 100% lake water from "
              "Rorschach) and the supplier's percentages exceed 100%, so no municipal majority can be read. The "
              "canton's 2019 decision on the Ob der Bruggmühle / Gaismühle-Oberlindenberg springs records that "
              "Lutzenberg's own springs cover about 40% of its demand (https://oereblex.ar.ch/api/attachments/1208). "
              "The municipal website has no water page."),
    "CH3031": dict(  # Grub (AR)
        found_category="Groundwater", confidence="low",
        evidence='The canton\'s 1998 decision on the neighbouring Rehetobel springs notes that "the procedure for '
                 'the groundwater protection zones Kaien of the Wasserversorgung Grub is not affected by this '
                 'approval" ("Das Verfahren der Grundwasserschutzzonen Kaien der Wasserversorgung Grub wird durch '
                 'diese Genehmigung nicht tangiert"), i.e. Grub has its own spring catchments at Kaien. No share and '
                 'no statement about the rest of its supply was found.',
        source_name="Regierungsrat Appenzell Ausserrhoden — Grundwasserschutzzonen Gigeren-Gupfloch (Beschluss)",
        source_url="https://oereblex.ar.ch/api/attachments/1164",
        year="1998", status="needs check",
        notes="needs check: only the existence of the municipality's Kaien spring catchments is documented, without "
              "a share or a statement that they are the main source. Grub's website (www.grub.ch, sitemap with 30 "
              "pages) has no water page; the municipality is a member of the Vorderland water corporation, whose "
              "other water is Lake Constance water."),
    "CH3035": dict(  # Reute (AR)
        found_category="", confidence="",
        evidence="", source_name="", source_url="", year="", status="no source found",
        notes="Own site opened (reute.ch): the 'Wasserversorgung' page gives only the water hardness (28 °fH) and the "
              "water warden's contact; its publications are the water regulation, a tariff sheet, a legionella "
              "leaflet and one laboratory report (chemistry only). The municipality is a member of the Vorderland "
              "water corporation, but no page of the municipality or the corporation states where its water comes "
              "from (time box)."),
    "CH3003": dict(  # Schönengrund
        found_category="", confidence="",
        evidence="", source_name="", source_url="", year="", status="no source found",
        notes="schoenengrund.ch does not answer this machine (TCP timeout direct and through the text proxy), and no "
              "other page of the municipality was found. The only trace is the neighbouring Schwellbrunn supply "
              "buying water from the Hydrantenkorporation Schönengrund "
              "(https://www.schwellbrunn.ch/kommissionen/17980), which says who supplies whom, not where the water "
              "comes from (time box)."),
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
                             source_name=CUR_NAME[lid], source_url=url, year=year,
                             status="found", notes=notes,
                             water_body=("Bodensee (Lake Constance)" if lid == "CH3024" else ""),
                             water_body_lat="", water_body_lon=""))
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
