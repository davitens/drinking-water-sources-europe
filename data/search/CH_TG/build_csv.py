#!/usr/bin/env python3
"""Assemble data/search/CH_TG.csv (Kanton Thurgau, CH-TG).

    python data/search/CH_TG/build_csv.py

Input: data/search/CH_TG/municipalities.csv (built by build_municipalities.py) and
data/places_ch_communes.csv (the 514 existing trinkwasser.ch originals).

Rules applied:
- a municipality that already has a trinkwasser.ch original keeps it: the row records
  current_category/current_value_type and is NOT re-researched (status no source found);
- researched rows carry found_category, confidence, a quote and the URL that was opened;
- every other municipality stays `no source found` with notes "not searched (time box)".
"""
import csv
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "data/search/CH_TG.csv"
HEADER = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
          "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
          "notes", "water_body", "water_body_lat", "water_body_lon"]

TRINKWASSER = "trinkwasser.ch (SVGW)"
TW_URL = "https://www.trinkwasser.ch/karte"

# lau_id -> row fields for the researched municipalities
FOUND = {
    # ---- lake water, own municipal statement -------------------------------------------
    "CH4671": dict(
        cat="Surface water", conf="high", year="2025",
        ev=("Energie Kreuzlingen's drinking-water information for 2025 gives the origin as "
            "\"Herkunft des Wassers 100 % aufbereitetes Wasser aus dem Bodensee. Lieferung durch den "
            "Zweckverband Wasserversorgung der Region Kreuzlingen\" (100% treated water from Lake "
            "Constance, delivered by the WRK joint board), 23,407 supplied inhabitants."),
        name="Energie Kreuzlingen — Trinkwasser-Information 2025",
        url="https://www.energiekreuzlingen.ch/application/files/3217/7148/5028/Trinkwasser-Information-2025_Energie-Kreuzlingen.pdf",
        notes=("own municipal utility, whole city. The supply area is missing from "
               "data/places_ch_communes.csv because the supplier entry declares the water as 100% "
               "bought in and build_ch.py drops areas with a bought-in share of 50% or more."),
        body="Bodensee (Seewasserwerk Kreuzlingen)"),
    "CH4696": dict(
        cat="Surface water", conf="high", year="2025",
        ev=("The commune's Trinkwasser-Information 2025 states \"Herkunft des Wassers 100% Wasser aus "
            "dem Bodensee, über Seewasserwerk Kreuzlingen\" (100% water from Lake Constance via the "
            "Kreuzlingen lake water works); 5,761 supplied inhabitants including Gottlieben."),
        name="Politische Gemeinde Tägerwilen — Trinkwasser-Information 2025",
        url="https://www.taegerwilen.ch/public/upload/assets/3116/2025.10.30%20Trinkwasser%20Info%20Bev%C3%B6lkerung.pdf?fp=1",
        notes=("own communal utility, whole commune; it also delivers to Gottlieben. The 2021 and 2020 "
               "sheets still gave 96% lake water + 4% springs in Tägerwilen, so the 100% is new."),
        body="Bodensee (Seewasserwerk Kreuzlingen)"),
    "CH4651": dict(
        cat="Surface water", conf="high", year="2024",
        ev=("Gottlieben publishes the joint Trinkwasser-Information of the Tägerwilen and Gottlieben "
            "supply: \"Herkunft des Wassers 100% Wasser aus dem Bodensee, über Seewasserwerk "
            "Kreuzlingen\", 5,640 supplied inhabitants including Gottlieben."),
        name="Gemeinde Gottlieben — Trinkwasser-Information 2024",
        url="https://www.gottlieben.ch/service/aktuelles/aus-der-gemeindekanzlei.html/11/news/979",
        notes="own communal page, whole commune; the water comes from the Tägerwilen works.",
        body="Bodensee (Seewasserwerk Kreuzlingen)"),
    "CH4681": dict(
        cat="Surface water", conf="high", year="2025",
        ev=("The commune's Trinkwasserqualität 2025 gives \"Herkunft des Wassers 100% aufbereitetes "
            "Wasser aus dem Bodensee, Lieferung durch den Zweckverband Gruppenwasserversorgung "
            "Thurgauer Oberland\" (treated Lake Constance water from the Thurgauer Oberland group), "
            "≈1,580 supplied inhabitants."),
        name="Politische Gemeinde Langrickenbach — Trinkwasserqualität 2025",
        url="https://www.langrickenbach.ch/public/upload/assets/1024/Wasserqualit%C3%A4t_2025.pdf?fp=1",
        notes=("own communal utility, whole commune; the same sheet names hamlets of Birwinken, Erlen "
               "and Sommeri in its supply area (those communes are not typed from it)."),
        body="Bodensee (Seewasserwerk Kesswil)"),
    "CH4831": dict(
        cat="Surface water", conf="low", year="undated",
        ev=("The Zweckverband Wasserversorgung Region Kreuzlingen (WRK) states \"Die WRK ist ein "
            "Zweckverband und betreibt in Kreuzlingen ein eigenes Seewasserwerk. Das Wasser wird aus "
            "dem Bodensee entnommen und naturnah aufbereitet\" and names Müllheim's neighbour "
            "Wigoltingen / the other member communes it supplies."),
        name="Wasserversorgung Region Kreuzlingen (WRK)",
        url="https://www.wasserversorgung-region-kreuzlingen.ch/wasser",
        notes="placeholder — replaced below", body="Bodensee (Seewasserwerk Kreuzlingen)"),
}

# lake/bulk supplier rows: one statement, several municipalities
WRK_EV = ("The Zweckverband Wasserversorgung Region Kreuzlingen (WRK) writes \"Die WRK ist ein "
          "Zweckverband und betreibt in Kreuzlingen ein eigenes Seewasserwerk. Das Wasser wird aus dem "
          "Bodensee entnommen und naturnah aufbereitet\" (a joint board running its own lake water works "
          "in Kreuzlingen; the water is taken from Lake Constance) and lists the commune among its 15 "
          "members, which it supplies over its 50 km network. No other intake is named.")
WRK_NOTES = ("utility-level: the WRK is the bulk supplier and the commune is one of its 15 named "
             "members; the delivered share is not measured per commune. The commune's own annual "
             "Trinkwasser-Information was not opened (municipal site unreachable from this machine).")
for lid in ["CH4646", "CH4691", "CH4891", "CH4666", "CH4951", "CH4643", "CH4851", "CH4901",
            "CH4701", "CH4846"]:
    FOUND[lid] = dict(cat="Surface water", conf="low", year="undated", ev=WRK_EV,
                      name="Wasserversorgung Region Kreuzlingen (WRK)",
                      url="https://www.wasserversorgung-region-kreuzlingen.ch/wasser",
                      notes=WRK_NOTES, body="Bodensee (Seewasserwerk Kreuzlingen)")
del FOUND["CH4831"]

# ---- groundwater, own municipal statements ---------------------------------------------
FOUND.update({
    "CH4571": dict(
        cat="Groundwater", conf="high", year="2025",
        ev=("The commune's Information zum Trinkwasser 2025 ends with \"Herkunft des Wassers 100 % aus "
            "Grundwasserstrom der Thur\" (100% from the Thur groundwater stream), fed by the Thuracker "
            "groundwater pumping works."),
        name="Politische Gemeinde Gachnang — Information zum Trinkwasser 2025",
        url="https://www.gachnang.ch/public/upload/assets/2758/Information%20zum%20Trinkwasser%202025.pdf?fp=1",
        notes=("own communal utility. The commune page adds that the Erzenholz area is supplied by "
               "Thurplus (Frauenfeld)."),
        body=""),
    "CH4506": dict(
        cat="Groundwater", conf="high", year="2024",
        ev=("The drinking-water information of the Sulgen supply, published in the official municipal "
            "notices, says \"Herkunft des Wassers: 100 % Thur-Grundwasser GWPW Auholz Sulgen\" (100% "
            "Thur groundwater from the Auholz pumping works)."),
        name="Politische Gemeinde Sulgen — Information zum Trinkwasser 2024",
        url="https://gewerbe-aachthurland.ch/wp-content/uploads/2024/09/Gemeindemitteilungen-September-2024.pdf",
        notes=("own communal utility, published as the official TBDV notice in the Neuer Anzeiger of "
               "27 September 2024. The same notice names Erlen and Bürglen-Leimbach as delivery "
               "communes."),
        body=""),
    "CH4476": dict(
        cat="Groundwater", conf="medium", year="2024",
        ev=("Sulgen's drinking-water information lists \"Wasserlieferung an: Politische Gemeinde Erlen\" "
            "with 3,412 supplied inhabitants in Erlen and gives the origin as \"100 % Thur-Grundwasser "
            "GWPW Auholz Sulgen\"."),
        name="Politische Gemeinde Sulgen — Information zum Trinkwasser 2024",
        url="https://gewerbe-aachthurland.ch/wp-content/uploads/2024/09/Gemeindemitteilungen-September-2024.pdf",
        notes=("supplier-level: Sulgen's notice names Erlen as a delivery commune (3,412 of Erlen's "
               "3,779 inhabitants); Erlen's own information sheet was not opened."),
        body=""),
    "CH4911": dict(
        cat="Groundwater", conf="low", year="2025",
        ev=("Bürglen's 2025 drinking-water information gives the origin per village: \"Bürglen/Istighofen "
            "69% des Trinkwassers aus der WV Bürglen (GWPW Auwald), 11% … aus den Quellen "
            "Heiligenschlächt (Schönenberg), 20% … aus der WV Weinfelden (GWPW Schachen)\", "
            "\"Opfershofen 100% … aus der WV Berg (Reservoir Hüttliberg)\", \"Leimbach 100% … aus der WV "
            "Sulgen (Reservoir Buchenberg)\"."),
        name="Politische Gemeinde Bürglen — Informationen zum Trinkwasser 2025",
        url="https://www.buerglen-tg.ch/public/upload/assets/2473/10_Gemeindemitteilungen%20Oktober.pdf?fp=1759304375352",
        notes=("own communal utility, but the four villages differ: Bürglen/Istighofen and Leimbach "
               "drink groundwater (springs count as groundwater), while Opfershofen is fed lake water "
               "from the WV Berg (a WRK member). No population split is published, so the category is "
               "the far larger groundwater part and the confidence is low."),
        body=""),
    "CH4864": dict(
        cat="Surface water", conf="high", year="undated",
        ev=("The Technische Betriebe of Steckborn write \"Unser Trinkwasser wird gewonnen aus "
            "durchschnittlich 55 Prozent Seewasser und 45 Prozent Quellwasser\" (on average 55% lake "
            "water and 45% spring water), from its own lake water works and spring catchments."),
        name="Stadt Steckborn — Technische Betriebe, Wasserwerk",
        url="https://www.steckborn.ch/aemter/24179",
        notes=("own communal utility, whole town. steckborn.ch does not answer this machine (connection "
               "timeout); the page was read through the text reader r.jina.ai on 2026-12-10. The 2024 "
               "annual report gives 56.45% spring / 43.55% lake for that year, i.e. the majority "
               "fluctuates year to year — the long-run figure of the utility is used."),
        body="Bodensee (Untersee, Seewasserwerk Steckborn)"),
    "CH4421": dict(
        cat="Groundwater", conf="high", year="2025",
        ev=("The commune's water page says \"Das Wasser stammt vom eigenen Grundwasserpumpwerk "
            "Langergeten. Das Horner Trinkwasser wird aus eigenen Grundwasservorräten gewonnen\" (the "
            "water comes from the commune's own Langergeten groundwater pumping works)."),
        name="Gemeinde Horn — Wasserversorgung",
        url="https://www.horn.ch/dienstleistungen/32810",
        notes=("own communal utility, whole commune. horn.ch does not answer this machine (connection "
               "timeout); the page was read through the text reader r.jina.ai on 2026-12-10."),
        body=""),
    "CH4941": dict(
        cat="Groundwater", conf="medium", year="undated",
        ev=("The commune writes \"Das Trinkwasser in Märstetten stammt grösstenteils aus dem "
            "Thur-Grundwasser-Strom. Ein leistungsstarkes Grundwasser-Pumpwerk fördert bis zu 18'000 "
            "Liter Trinkwasser pro Minute\" (mostly from the Thur groundwater stream, pumped by a "
            "groundwater works)."),
        name="Gemeinde Märstetten — Trinkwasserversorgung",
        url="https://www.maerstetten.ch/verwaltung/abteilungen/technische-gemeindewerke/trinkwasserversorgung.html/201",
        notes=("\"grösstenteils\" (mostly) counts as a majority, hence medium rather than high; no "
               "share is given. Own communal utility, whole commune."),
        body=""),
    "CH4561": dict(
        cat="Groundwater", conf="high", year="undated",
        ev=("The commune writes \"Unser Trink- und Brauchwasser ist eine Mischung von Quell- und "
            "Grundwasser\" and \"Je ausgiebiger unsere Quellen Wasser liefern, desto weniger Grundwasser "
            "muss vom Wasserwerk Frauenfeld zugekauft werden\" — springs, own groundwater and bought "
            "Thur groundwater, i.e. groundwater only."),
        name="Gemeinde Felben-Wellhausen — Ver- und Entsorgung, Wasser",
        url="https://www.felben-wellhausen.ch/verwaltung/ver-und-entsorgung-.html/55",
        notes=("own communal utility, whole commune. Both kinds it names (spring and groundwater, plus "
               "Frauenfeld's Thur groundwater) belong to the Groundwater category."),
        body=""),
    "CH4751": dict(
        cat="Groundwater", conf="high", year="2026",
        ev=("The commune's water-quality notice states \"Das Rickenbacher Trinkwasser ist von "
            "ausgezeichneter Qualität und besteht aus 100% Grundwasser\" (100% groundwater)."),
        name="Politische Gemeinde Rickenbach — Information zur Wasserqualität",
        url="https://www.rickenbach-tg.ch/gemeinde/aktuelles/amtliche-publikationen-archiv/information-zur-wasserqualitaet-in-rickenbach.html",
        notes=("own commune (Rickenbach TG, Wilenstrasse 41, 9532); not to be confused with Rickenbach "
               "ZH or Rickenbach LU."),
        body=""),
    "CH4711": dict(
        cat="Groundwater", conf="high", year="undated",
        ev=("The commune's water page: \"Die Wasserversorgung … liefert im Ortsteil Affeltrangen "
            "unbehandeltes Grundwasser von der Regionalwasserversorgung Mittelthurgau-Süd … aus dem "
            "Grundwasserstrom des Thurtals sowie Grundwasser aus dem Lauchetal\"; in Buch and Märwil "
            "additionally spring water, and Zezikon is supplied by the RVM only."),
        name="Gemeinde Affeltrangen — Wasserversorgung",
        url="https://www.affeltrangen.ch/versorgung-entsorgung/wasser.html/55",
        notes=("own communal utility, whole commune; every intake it names is groundwater or a spring, "
               "so the category does not depend on the (unpublished) mix."),
        body=""),
    "CH4786": dict(
        cat="Groundwater", conf="high", year="2023",
        ev=("The commune's budget message lists its water gain: \"Mit den Grundwasserpumpwerken in der "
            "Thurau, Rossrüti und Waldhof Wilen, dem Quellwasserpumpwerk Freudenau, dem Quellwasser "
            "Reservoir Boxloo und Waldhof Wilen, sowie dem Stufenpumpwerk Bronschhofen (RVM-Süd) stehen "
            "leistungsfähige Wassergewinnungs-Anlagen zur Verfügung\" — wells, springs and the RVM-Süd "
            "Thur groundwater, no surface water."),
        name="Politische Gemeinde Wilen — Botschaft zur Gemeindeversammlung 2023",
        url="https://www.wilen.ch/_docn/4297865/Botschaft_zur_Gemeindeversammlung_2023.pdf",
        notes=("own commune; the same page gives the 2022 split of its Waldhof works (19,259 m³ spring, "
               "175,925 m³ groundwater). wilen.ch does not answer this machine (connection timeout); "
               "the PDF was read through the text reader r.jina.ai on 2026-12-10."),
        body=""),
    "CH4776": dict(
        cat="Groundwater", conf="high", year="2025",
        ev=("Tobel-Tägerschen's Information zur Trinkwasserqualität 2025: \"Herkunft des Wassers: ca. "
            "60% Grundwasser, ca. 40% Quellwasser\", from the two spring catchments WK-Tobel and "
            "Staatsdomäne plus two RVM-Süd connections."),
        name="Gemeinde Tobel-Tägerschen — Information zur Trinkwasserqualität 2025",
        url="https://www.tobel-taegerschen.ch/userdata/gemeinde/Aktuelles/2025-gemeinde-tobel-taegerschen-information-zur-trinkwasserqualitaet.pdf",
        notes=("own communal utility, whole commune. Both kinds it names count as Groundwater; the "
               "sheet also says it supplies Isenegg (Affeltrangen) and Anet (Bettwiesen)."),
        body=""),
    "CH4511": dict(
        cat="Groundwater", conf="low", year="2020",
        ev=("The Sitter report states \"Die Grundwasserfassung 'Vogelsang' ist für die Wasserkorporation "
            "Zihlschlacht-Riet-Wilen das wichtigste Standbein (3/4 der Wasserversorgung)\" — three "
            "quarters of the supply of the corporation that serves Zihlschlacht, Riet and Wilen comes "
            "from one groundwater catchment."),
        name="Sitterbericht — Trink- und Brauchwassernutzung (Kantone AR/AI/SG/TG)",
        url="https://diesitter.ch/wp-content/uploads/2023/08/06_Trink-_und_Brauchwasser_lang_01.pdf",
        notes=("corporation-level: the Wasserkorporation Zihlschlacht-Riet-Wilen serves the villages "
               "Zihlschlacht, Riet and Wilen of the commune, not necessarily all of it; the report also "
               "notes the Sitter infiltrates into the groundwater at high water, which is why the "
               "hardness drops."),
        body=""),
})

# ---- trinkwasser.ch supplier pages, new URL scheme (2026-12-14 pass) --------------------
# `/de/versorger/<supplier-id>/<supplier-slug>/<area-id>/<area-slug>` states, per supply
# area, the origin in the "Herkunft und Aufbereitung des Wassers" tab ("Quellwasser (x%)",
# "Grundwasser (y%)", "Seewasser (z%)", "Zugekauft (w%)") plus an "Einzugsgebiet" text that
# often names the partner communes.  The URL recorded by the older pipeline stops after the
# area id and returns 404, which is why these rows were left as `no source found`.
# Pages were read through the text reader r.jina.ai: trinkwasser.ch does not answer this
# machine (TCP connect timeout on 185.117.168.181:443, 2026-12-14).
TW = "https://trinkwasser.ch"
READ_VIA = ("trinkwasser.ch does not answer this machine (TCP connect timeout); the page was "
            "read through the text reader r.jina.ai on 2026-12-14.")
TW_PASS = {
    "CH4566": dict(  # Frauenfeld
        cat="Groundwater", conf="high", year="2025", area="1460/thurplus/3203/frauenfeld",
        share="Grundwasser (100%)",
        quote=("Die Stadt Frauenfeld inklusive Partnergemeinden werden mit Grundwasser aus dem Thurthal "
               "(zu 96.4%) und dem Thunbachthal (zu 3.6%) versorgt. … Der Grundwasseranteil am gesamten "
               "Wasserverbrauch beträgt 100 %."),
        name="trinkwasser.ch (SVGW) — Thurplus, Versorgungsgebiet Frauenfeld",
        notes=("own municipal utility (Thurplus, the city's works), whole city; the same page names the "
               "places it supplies directly — \"Direktversorgte Gemeinden: Frauenfeld, Rüti (Thundorf), "
               "Dingenhart (Mazingen)\" — and \"Wasserlieferung: Hüttwilen, Gachnang, Aadorf, "
               "Felben-Wellhausen\". " + READ_VIA)),
    "CH4401": dict(  # Arbon
        cat="Surface water", conf="high", year="2025", area="1134/arbon-energie-ag/3863/arbon",
        share="Seewasser (100%)",
        quote=("Einzugsgebiet: \"Arbon + Steinach = vollversorgt / BHW (Berg, Häggenschwil, Wittenbach), "
               "Waldkirch, Neukirch-Egnach, Roggwil = teilversorgt\"; Herkunft: \"Seewasser (100%)\"."),
        name="trinkwasser.ch (SVGW) — Arbon Energie AG, Versorgungsgebiet Arbon",
        notes=("own utility (Arbon Energie AG), whole town. The same page names Roggwil (TG) as a partly "
               "supplied commune, which is why Roggwil is no longer typed from its lake-water-free "
               "original alone (see CH4431). " + READ_VIA)),
    "CH4461": dict(  # Amriswil
        cat="Surface water", conf="high", year="2025",
        area="1101/regio-energie-amriswil-rea/3235/amriswil-hefenhofen",
        share="Quellwasser (15%), Seewasser (85%)",
        quote=("Herkunft: \"Quellwasser (15%), Seewasser (85%)\"; the supply area is named "
               "\"Amriswil/Hefenhofen\"."),
        name="trinkwasser.ch (SVGW) — Regio Energie Amriswil (REA), Versorgungsgebiet Amriswil/Hefenhofen",
        notes=("own utility (Regio Energie Amriswil, REA). The area covers Amriswil and Hefenhofen, so "
               "the reading is the one both communes drink; Hefenhofen is typed from it utility-level. "
               + READ_VIA)),
    "CH4946": dict(  # Weinfelden
        cat="Groundwater", conf="high", year="2024",
        area="776/technische-betriebe-weinfelden-ag/2829/gemeinde-weinfelden",
        share="Quellwasser (7%), Grundwasser (93%)",
        quote=("Herkunft: \"Quellwasser (7%), Grundwasser (93%)\"; Einzugsgebiet: \"Die Technische "
               "Betriebe Weinfelden AG versorgt die Gemeinde Weinfelden mit Trinkwasser.\""),
        name="trinkwasser.ch (SVGW) — Technische Betriebe Weinfelden AG, Gemeinde Weinfelden",
        notes="own municipal utility, whole commune. " + READ_VIA),
    "CH4436": dict(  # Romanshorn
        cat="Surface water", conf="high", year="2021",
        area="656/genossenschaft-ew-romanshorn/178/stadt-romanshorn-und-angrenzende-gebiete",
        share="Seewasser (100%)",
        quote=("Herkunft: \"Seewasser (100%)\"; Einzugsgebiet: \"Die EW Romanshorn versorgt die Stadt "
               "Romanshorn, die Gemeinde Salmsach und den Dorfteil Egnach der Gemeinde Egnach direkt mit "
               "Trinkwasser.\""),
        name="trinkwasser.ch (SVGW) — Genossenschaft EW Romanshorn, Stadt Romanshorn",
        notes=("own utility (EW Romanshorn), whole town. The old pipeline had recorded Mixed here because "
               "it also counted the area \"Gemeinde Mellikon\" — a neighbouring Aargau commune whose "
               "network point falls inside the Romanshorn polygon; that area is not a Romanshorn supply "
               "area and is dropped here. " + READ_VIA)),
    "CH4551": dict(  # Aadorf
        cat="Groundwater", conf="high", year="2025",
        area="871/ew-aadorf/3431/aadorf-und-weiern",
        share="Aadorf und Weiern Quellwasser 15% / Grundwasser 85%",
        quote=("EW Aadorf publishes six areas: \"Aadorf und Weiern: Quellwasser (15%), Grundwasser (85%)\", "
               "\"Guntershausen: Quellwasser (100%)\", \"Ettenhausen: Quellwasser (35%), Grundwasser "
               "(65%)\", \"Häuslenen: Quellwasser (70%), Zugekauft (30%)\", \"Aawangen: Quellwasser "
               "(100%)\", \"Wittenwil: Quellwasser (80%), Grundwasser (20%)\"; Häuslenen's note: \"wird "
               "Wasser von Frauenfeld dazu gemischt\"."),
        name="trinkwasser.ch (SVGW) — EW Aadorf, Versorgungsgebiete Aadorf und Weiern (and 5 more)",
        notes=("own utility (EW Aadorf), whole commune. Every area is spring and/or groundwater; the 30% "
               "Häuslenen buys is Thur groundwater from Frauenfeld. " + READ_VIA)),
    "CH4761": dict(  # Sirnach
        cat="Groundwater", conf="high", year="2025",
        area="994/ew-sirnach-ag-8370-sirnach/3197/sirnach-littenheid-busswil-wiezikon-horben",
        share="Quellwasser (9%), Grundwasser (90%), Zugekauft (1%)",
        quote=("Herkunft: \"Quellwasser (9%), Grundwasser (90%), Zugekauft (1%)\"; Einzugsgebiet: \"Die "
               "Gemeinde Sirnach hat zwei Grundwasser-Pumpwerke, beide liegen an der Murg und eine "
               "Quellfassung in Littenheid\"."),
        name="trinkwasser.ch (SVGW) — EW Sirnach AG, Sirnach/Littenheid/Busswil/Wiezikon/Horben",
        notes="own utility (EW Sirnach AG), whole commune. " + READ_VIA),
    "CH4471": dict(  # Bischofszell
        cat="Groundwater", conf="medium", year="2025",
        area="1072/technische-gemeindebetriebe-bischofszell/3270/bischofszell",
        share="Quellwasser (5%), Grundwasser (62%), Zugekauft (33%)",
        quote=("Herkunft: \"Quellwasser (5%), Grundwasser (62%), Zugekauft (33%)\"; Einzugsgebiet: \"Stadt "
               "Bischofszell, Gebiet Halden, Stocken, Schweizersholz, Gemeinde Niederbüren: (Gebiet "
               "Gaisberg, Schorhus) Gemeinde Hauptwil-Gottshaus: (Eberswil) Gemeinde "
               "Zihlschlacht-Sitterdorf: (Ortsteil Sitterdorf, Leutswil)\"."),
        name="trinkwasser.ch (SVGW) — Technische Gemeindebetriebe Bischofszell, Bischofszell",
        notes=("own municipal utility, whole town. A third of the volume is bought in and its origin is "
               "not stated on this page, so the category rests on the 67% the town produces itself "
               "(spring + groundwater) and the confidence is medium, not high. The canton's supply plan "
               "lists a lake water works \"Romanshorn-Bischofszell\" (11,420 m³/d), which is probably "
               "where the bought water comes from — unverified. " + READ_VIA)),
    "CH4746": dict(  # Münchwilen (TG)
        cat="Groundwater", conf="high", year="2023",
        area="887/genossenschaft-ew-munchwilen/2066/9542-munchwilen-tg",
        share="Grundwasser (100%)",
        quote=("Herkunft: \"Grundwasser (100%)\"; Beurteilung: \"Das Münchwiler-Trinkwasser wird zu 100% "
               "aus dem Murg-Grundwasser gefördert. Der Hauptanteil liefert das Pumpwerk Kirchenfeld.\""),
        name="trinkwasser.ch (SVGW) — Genossenschaft EW Münchwilen, 9542 Münchwilen TG",
        notes="own utility (Genossenschaft EW Münchwilen), whole commune. " + READ_VIA),
    "CH4781": dict(  # Wängi
        cat="Groundwater", conf="medium", year="2021",
        area="654/technische-betriebe-wangi/760/politische-gemeinde-wangi",
        share="Quellwasser (22%), Grundwasser (42%), Zugekauft (36%)",
        quote=("Herkunft: \"Quellwasser (22%), Grundwasser (42%), Zugekauft (36%)\"; Einzugsgebiet: \"Die "
               "Wasserversorgung Wängi versorgt das ganze Gebiet der Gemeinde Wängi mit Trinkwasser\"."),
        name="trinkwasser.ch (SVGW) — Technische Betriebe Wängi, Politische Gemeinde Wängi",
        notes=("own communal utility, whole commune; 36% is bought in with no origin stated, so the "
               "category rests on the 64% the commune produces itself (spring + groundwater). "
               + READ_VIA)),
    "CH4724": dict(  # Eschlikon
        cat="Groundwater", conf="high", year="2025",
        area="826/technische-werke-eschlikon/3367/eschlikon-wallenwil-hurnen-holzmannshaus-rosenberg-sirnach",
        share="Grundwasser (100%)",
        quote=("Herkunft: \"Grundwasser (100%)\"; Einzugsgebiet: \"Die Technischen Betriebe Eschlikon "
               "versorgen die Politische Gemeinde Eschlikon, Holzmannshaus und den Rosenberg in Sirnach "
               "mit Trink-, Brauch- und Löschwasser.\""),
        name="trinkwasser.ch (SVGW) — Technische Werke Eschlikon, Eschlikon/Wallenwil",
        notes=("own utility, whole commune. The page's origin tabs are inconsistent — \"Grundwasser "
               "(100%)\" next to \"Zugekauft (31%)\", i.e. they sum to more than 100%; the 100% "
               "groundwater statement and the \"Grundwasser am Murgstrom und in Zisterwis\" in the "
               "assessment are what the category rests on. " + READ_VIA)),
    "CH4545": dict(  # Diessenhofen
        cat="Groundwater", conf="high", year="2025",
        area="1001/8253-diessenhofen/3839/diessenhofen",
        share="Quellwasser (33%), Grundwasser (67%)",
        quote="Herkunft: \"Quellwasser (33%), Grundwasser (67%)\".",
        name="trinkwasser.ch (SVGW) — 8253 Diessenhofen",
        notes="supplier named after the town's postcode (8253 Diessenhofen); whole town. " + READ_VIA),
    "CH4501": dict(  # Kradolf-Schönenberg
        cat="Groundwater", conf="high", year="2026",
        area="1475/wasserversorgung-kradolf-schonenberg/3667/kradolf-schonenberg",
        share="Kradolf Grundwasser (100%)",
        quote=("Wasserversorgung Kradolf-Schönenberg, three areas: \"Kradolf: Grundwasser (100%)\", "
               "\"Buhwil: Quellwasser (2%), Grundwasser (98%)\", \"Neukirch an der Thur: Quellwasser "
               "(97%), Grundwasser (3%)\"."),
        name="trinkwasser.ch (SVGW) — Wasserversorgung Kradolf-Schönenberg",
        notes=("own communal utility. All three village areas are spring and/or groundwater, so the "
               "commune is groundwater whichever village dominates. " + READ_VIA)),
    "CH4431": dict(  # Roggwil (TG)
        cat="Mixed", conf="low", year="2023",
        area="1371/wasserkorporation-freidorf-watt/1959/freidorf-watt",
        share="Quellwasser (65%), Seewasser (35%)",
        quote=("Wasserkorporation Freidorf-Watt (a district of Roggwil): \"Quellwasser (65%), Seewasser "
               "(35%)\"; Arbon Energie: \"Roggwil = teilversorgt\" with \"Seewasser (100%)\"; "
               "Wasserversorgung Egnach: \"Teile der Gemeinde Roggwil (Betenwil, Erbel, Esserswil und "
               "Ebnet)\" with \"Quellwasser (10%), Seewasser (90%)\"."),
        name="trinkwasser.ch (SVGW) — Wasserkorporation Freidorf-Watt, Freidorf-Watt",
        notes=("partial: three different supplies reach the commune and no page states a municipality-wide "
               "share. The Freidorf-Watt corporation (spring + lake) serves one district, Arbon Energie "
               "and the Egnach utility (both 90-100% lake water) serve the others, so spring/groundwater "
               "and lake water are both used — Mixed, low confidence. The trinkwasser.ch original in "
               "data/places_ch_communes.csv (Groundwater, 2023) is only the Freidorf-Watt reading. Other "
               "pages: " + TW + "/de/versorger/1134/arbon-energie-ag/3863/arbon and " + TW +
               "/de/versorger/1265/wasserversorgung-egnach/3259/neukirch-egnach-winden. " + READ_VIA)),
    "CH4721": dict(  # Bichelsee-Balterswil
        cat="Groundwater", conf="high", year="2021",
        area="677/werk-bichelsee-balterswil/527/gemeindegebiet-bichelsee-balterswil",
        share="Grundwasser (98%), Zugekauft (2%)",
        quote=("Herkunft: \"Grundwasser (98%), Zugekauft (2%)\"; Einzugsgebiet lists the hamlets "
               "\"Niederhofen - Höfli / Bichelsee / Steig - Grund - Sattellegi / Itaslen / Balterswil / "
               "Loh - Kienberg - Haselberg / Ifwil\"."),
        name="trinkwasser.ch (SVGW) — Werk Bichelsee-Balterswil, Gemeindegebiet Bichelsee-Balterswil",
        notes="own communal utility, whole commune. " + READ_VIA),
    "CH4726": dict(  # Fischingen
        cat="Groundwater", conf="high", year="2022",
        area="1380/genossenschaft-energie-fischingen/1107/gemeinde-fischingen",
        share="Quellwasser (70%), Grundwasser (30%)",
        quote="Herkunft: \"Quellwasser (70%), Grundwasser (30%)\".",
        name="trinkwasser.ch (SVGW) — Genossenschaft Energie Fischingen, Gemeinde Fischingen",
        notes=("own communal utility, whole commune; spring and groundwater both count as Groundwater. "
               "The page's Einzugsgebiet field is empty. " + READ_VIA)),
    "CH4806": dict(  # Eschenz
        cat="Groundwater", conf="medium", year="2025",
        area="1162/wasserversorgung-eschenz/3655/politische-gemeinde-eschenz",
        share="Quellwasser (75%), Zugekauft (25%)",
        quote="Herkunft: \"Quellwasser (75%), Zugekauft (25%)\".",
        name="trinkwasser.ch (SVGW) — Wasserversorgung Eschenz, Politische Gemeinde Eschenz",
        notes=("own communal utility, whole commune. A quarter is bought in with no origin stated; the "
               "75% the commune catches is spring water. " + READ_VIA)),
    "CH4536": dict(  # Basadingen-Schlattingen
        cat="Groundwater", conf="high", year="2021",
        area="867/wv-basadingen-schlattingen/543/basadingen-schlattingen",
        share="Grundwasser (100%)",
        quote=("Herkunft: \"Grundwasser (100%)\"; Einzugsgebiet: \"Ganzes Gebiet der Politischen Gemeinde "
               "Basadingen-Schlattingen, ausser 8 landwirtschaftliche Betriebe die von Schlatt und 1 "
               "Liegenschaft die von Unterstammheim das Trinkwasser beziehen.\""),
        name="trinkwasser.ch (SVGW) — WV Basadingen-Schlattingen",
        notes=("own communal utility, whole commune apart from eight farms and one property. " + READ_VIA)),
    "CH4821": dict(  # Hüttwilen
        cat="Groundwater", conf="medium", year="2022",
        area="1198/wasserversorgung-der-politische-gemeinde-huttwilen/1097/ortsteil-huttwilen",
        share="Hüttwilen Quellwasser 20% / Grundwasser 50% / Zugekauft 30%",
        quote=("Two areas: \"Ortsteil Hüttwilen: Quellwasser (20%), Grundwasser (50%), Zugekauft (30%)\" "
               "and \"Ortsteil Nussbaumen: Quellwasser (15%), Zugekauft (85%)\"; the assessment adds \"Als "
               "Sofortmassnahme wird das Wasser mit Fremdwasser vermengt\"."),
        name="trinkwasser.ch (SVGW) — Wasserversorgung der Politischen Gemeinde Hüttwilen",
        notes=("own communal utility. Both village areas draw spring water and buy the rest (Nussbaumen "
               "mostly); no lake water is stated anywhere, and Hüttwilen also receives Thur groundwater "
               "from Frauenfeld (named as a Wasserlieferung on the Frauenfeld page). " + READ_VIA)),
    "CH4683": dict(  # Lengwil
        cat="Surface water", conf="high", year="2021",
        area="905/wasserversorgung-lengwil/181/gebiet-der-politischen-gemeinde-lengwil",
        share="Seewasser (100%)",
        quote=("Herkunft: \"Seewasser (100%)\"; Einzugsgebiet: \"Ortsteile: Dettighofen, Illighausen, "
               "Oberhofen und Lengwil\"."),
        name="trinkwasser.ch (SVGW) — Wasserversorgung Lengwil, Gebiet der Politischen Gemeinde Lengwil",
        notes=("own communal utility, whole commune; Lengwil buys lake water. " + READ_VIA)),
    "CH4426": dict(  # Kesswil
        cat="Surface water", conf="high", year="2023",
        area="1195/politische-gemeinde-kesswil/1533/kesswil",
        share="Seewasser (100%)",
        quote="Herkunft: \"Seewasser (100%)\".",
        name="trinkwasser.ch (SVGW) — Politische Gemeinde Kesswil, Kesswil",
        notes=("own communal utility, whole commune. Kesswil is the canton's lake water works for the "
               "Thurgauer Oberland group (concession 10,200 m³/d in the cantonal supply plan). "
               + READ_VIA)),
    "CH4411": dict(  # Egnach — was `needs check`, now typed by its own utility's two areas
        cat="Surface water", conf="high", year="2025",
        area="1265/wasserversorgung-egnach/3262/niederzone-west",
        share="Niederzone West Seewasser (100%)",
        quote=("Wasserversorgung Egnach, two areas: \"Niederzone West: Seewasser (100%), Zugekauft "
               "(99%)\" with Einzugsgebiet \"Steinebrunn, Sonnental, Erdhausen, Herzogsbach, "
               "Hagenbuchen, Wilen, Langgreut, Stickelholz, Praliswinden, untere Buhreute\", and "
               "\"Neukirch- Egnach- Winden: Quellwasser (10%), Seewasser (90%), Zugekauft (90%)\"."),
        name="trinkwasser.ch (SVGW) — Wasserversorgung Egnach, Niederzone West",
        notes=("own communal utility (Wasserversorgung Egnach) now publishes both of its areas, which "
               "resolves the earlier `needs check`: both are lake water (90% and 100%). Egnach's own "
               "groundwater works Oberwiese/Olmishausen still exists for emergencies; the drinking water "
               "measured in 2025 is lake water. The earlier note that Romanshorn and Arbon also supply "
               "Egnach is consistent (both are 100% lake water). " + READ_VIA)),
    "CH4441": dict(  # Salmsach — Romanshorn's page names it as directly supplied
        cat="Surface water", conf="high", year="2021",
        area="656/genossenschaft-ew-romanshorn/178/stadt-romanshorn-und-angrenzende-gebiete",
        share="Seewasser (100%)",
        quote=("EW Romanshorn: \"Die EW Romanshorn versorgt die Stadt Romanshorn, die Gemeinde Salmsach "
               "und den Dorfteil Egnach der Gemeinde Egnach direkt mit Trinkwasser\"; Herkunft: "
               "\"Seewasser (100%)\"."),
        name="trinkwasser.ch (SVGW) — Genossenschaft EW Romanshorn, Stadt Romanshorn",
        notes=("the whole commune is directly supplied by EW Romanshorn, whose single source is lake water; "
               "the statement is on the supplier's page, not on a Salmsach page. " + READ_VIA)),
    "CH4416": dict(  # Hefenhofen — REA area shared with Amriswil
        cat="Surface water", conf="low", year="2025",
        area="1101/regio-energie-amriswil-rea/3235/amriswil-hefenhofen",
        share="Quellwasser (15%), Seewasser (85%)",
        quote=("Regio Energie Amriswil publishes one area \"Amriswil/Hefenhofen\" with \"Quellwasser "
               "(15%), Seewasser (85%)\"."),
        name="trinkwasser.ch (SVGW) — Regio Energie Amriswil (REA), Versorgungsgebiet Amriswil/Hefenhofen",
        notes=("utility-level: the reading is for the joint REA area that covers Amriswil and Hefenhofen; "
               "the page gives no separate Hefenhofen figure and no Einzugsgebiet entry. " + READ_VIA)),
}

# ---- communal pages opened on 2026-12-14 (second part of the pass) -------------------
FOUND.update({
    "CH4921": dict(   # Bussnang
        cat="Groundwater", conf="high", year="2025",
        ev=("The commune's \"Hervorragende Qualität Bussnanger Trinkwasser 2025\": \"Rund 58% des "
            "Trinkwassers stammt aus den Grundwasserfassungen Friltschen, Schlatt und Tannerwies. 10% aus "
            "der Quelle Itobel. 20% aus dem Netz Weinfelden und 12% beziehen wir von der RVM-Süd.\""),
        name="Politische Gemeinde Bussnang — Hervorragende Qualität Bussnanger Trinkwasser 2025 (PDF)",
        url="https://bussnang.ch/images/pdf/aktuell/Hervorragende%20Qualitaet%20Bussnang.pdf",
        notes=("own communal utility, whole commune. Every component is groundwater or spring water (the 20% "
               "from Weinfelden is Thur groundwater, the 12% from RVM-Süd is Thur groundwater), and the "
               "commune's own intake Friltschen has its own protection zones."),
        body=""),
    "CH4606": dict(   # Stettfurt
        cat="Groundwater", conf="high", year="2025",
        ev=("The commune's Wasserversorgung page: \"Die Wasserversorgung Stettfurt bezieht die gesamte "
            "jährliche Wassermenge von ca. 180'000 m³ von der RVM Süd (der Regionalen Wasserversorgung "
            "Mittelthurgau Süd), welche unbehandeltes Grundwasser aus dem Grundwasserstrom des Thurtals in "
            "der Region Amlikon fasst und über Chöll nach Stettfurt liefert.\""),
        name="Gemeinde Stettfurt — Technische Betriebe, Wasserversorgung",
        url="https://www.stettfurt.ch/verwaltung/technische-betriebe/wasserversorgung.html/107",
        notes=("own communal supply, whole commune, but all of it is bought: the source is the RVM-Süd "
               "Thur groundwater. stettfurt.ch answers with a 403 to this machine; the page was read "
               "through the text reader r.jina.ai on 2026-12-14."),
        body=""),
    "CH4601": dict(   # Neunforn
        cat="Groundwater", conf="high", year="2025",
        ev=("Neunforn's \"Informationen zur Trinkwasserqualität Jahr 2025\": \"Herkunft des Wassers: aus "
            "den Quellen Rossbuck, Nussbaumen 45 %, aus dem Grundwasserreservoir Riet 36 %, aus dem "
            "Grundwasserreservoir Inseli 19 %\", 1,116 supplied inhabitants."),
        name="Gemeinde Neunforn — Informationen zur Trinkwasserqualität 2025 (PDF)",
        url="https://www.neunforn.ch/wp-content/uploads/2026/04/Information-Trinkwasserqualitaet-2025.pdf",
        notes=("own communal utility, whole commune apart from Wilen, which is connected to the "
               "Schafferetsbuck supply; the commune's water page says the network \"keine Verbindung zu "
               "anderen regionalen Wasserversorgungen\" has. Spring 45% + groundwater 55% = Groundwater."),
        body=""),
    "CH4546": dict(   # Schlatt (TG)
        cat="Groundwater", conf="medium", year="2016",
        ev=("The commune's water-quality sheet: \"In Schlatt wird die Wasserversorgung mit Grundwasser, "
            "sowohl auch mit Quellwasser versorgt\"; the table gives \"Anteil Quellwasser % 54 (2015) / 64 "
            "(2016)\" and \"Anteil Grundwasser % 46 (2015) / 36 (2016)\"."),
        name="Gemeinde Schlatt — Trinkwasserqualität 2015/16 (PDF)",
        url="https://www.schlatt.ch/public/upload/assets/435/Trinkwasserqualitaet_2015-2016.pdf",
        notes=("own communal utility, whole commune. Both kinds are spring and groundwater (Groundwater "
               "category); the published split is from 2015/16, hence medium. Since 2024 the commune is "
               "also connected to the Schlatt–Hofstetten–Diessenhofen network, which carries Zell (ZH) "
               "Töss groundwater and the Diessenhofen springs — still groundwater."),
        body=""),
    "CH4871": dict(   # Wagenhausen
        cat="Groundwater", conf="high", year="2024",
        ev=("The commune's \"Informationen zur Wasserversorgung\" (December 2024): \"Woher kommt unser "
            "Wasser? 60% aus dem Grundwasserpumpwerk Rheinklingen, 35% aus den Quellen in Kaltenbach und 5% "
            "aus dem Grundwasserpumpwerk Wiesental in Wagenhausen.\" The supply area is Etzwilen, "
            "Kaltenbach, Rheinklingen and Wagenhausen, ≈1,800 inhabitants."),
        name="Gemeinde Wagenhausen — Informationen zur Wasserversorgung 2024 (PDF)",
        url="https://www.wagenhausen.ch/public/upload/assets/2675/Wasserqualit%C3%A4t-2024.pdf?fp=1",
        notes=("own communal utility, whole commune; the wells and the Kaltenbach springs are all "
               "groundwater/spring water, no surface water. The 2022 sheet gave 76 / 22 / 2 %."),
        body=""),
    "CH4881": dict(   # Amlikon-Bissegg
        cat="Groundwater", conf="high", year="2024",
        ev=("The commune's information on drinking water inside Rechnung 2024: \"Herkunft des Wassers: "
            "Alle Bezüge resultieren aus der Produktion der Regionalwasserversorgung Mittelthurgau-Süd, "
            "sowie bis Sommer 2024 der Politischen Gemeinde Bussnang (Weiler Hünikon). Diese liefern "
            "unbehandeltes Grundwasser aus dem Grundwasserstrom des Thurtals.\""),
        name="Politische Gemeinde Amlikon-Bissegg — Informationen zum Trinkwasser 2024 (in Rechnung 2024)",
        url="https://www.amlikon-bissegg.ch/public/upload/assets/1622/Rechnung%202024.pdf?fp=2",
        notes=("own communal utility, whole commune; all water is bought from the RVM-Süd (and until summer "
               "2024 from Bussnang's Hünikon hamlet), both Thur groundwater. The same text appears in the "
               "2021, 2022 and 2023 accounts."),
        body=""),
    "CH4451": dict(   # Uttwil
        cat="Surface water", conf="medium", year="2025",
        ev=("The commune publishes \"Trinkwasserinformation EW Romanshorn\" as its drinking-water "
            "information: \"Trinkwasseranalyse Vom 6. März 2025, Probe: Seewasserwerk Romanshorn, Wasser "
            "aufbereitet\" with 16.0 °fH and 3.99 mg/l nitrate."),
        name="Gemeinde Uttwil — Trinkwasserinformation EW Romanshorn (PDF)",
        url="https://www.uttwil.ch/public/upload/assets/2088/Trinkwasserinfo%20EW%20Romanshorn.pdf?fp=7",
        notes=("the commune's Werke page lists this analysis as its drinking-water information, and the "
               "sample is the finished water of the Romanshorn lake water works; EW Romanshorn's supply "
               "area is called \"Stadt Romanshorn und angrenzende Gebiete\". The page does not spell the "
               "supply contract out, hence medium confidence. uttwil.ch answers with a 403 to this machine; "
               "the PDF was read through the text reader r.jina.ai on 2026-12-14."),
        body="Bodensee (Seewasserwerk Romanshorn)"),
})

# rows searched but without a usable category statement
NEEDS_CHECK = {
    "CH4816": dict(   # Homburg — new evidence 2026-12-14, still no municipality-wide statement
        ev=("The commune's own water page: \"Ein Teil der Gemeinde wird von der gemeindeeigenen "
            "Wasserversorgung bedient. Nebst der Gemeindewasserversorgung bestehen noch sechs "
            "Korporationen und über 60 Privatwasserversorgungen. … Das Wasser (Gemeinde) stammt zum einen "
            "aus den Quellen Geisshus und Ibtobel. Mit dem Anschluss an die Wasserversorgung Seerücken "
            "West konnte auch für das Gebiet Gündelhart die Trinkwasserversorgung … sichergestellt werden. "
            "… Zusätzlich wird Wasser von der Wasserkorporation Hinterhomburg und der Gemeinde Pfyn "
            "bezogen.\" The Seerücken West joint board's springs at Bannholz are its \"Hauptstandbein\", "
            "with a 600 m³/day purchase right at the Steckborn lake water works for summer peaks."),
        name="Gemeinde Homburg — Wasserversorgung",
        url="https://www.homburg.ch/Amt/ID/18",
        year="2026",
        notes=("needs check: four suppliers reach the commune — the communal springs Geisshus/Ibtobel, six "
               "water corporations, the Seerücken West board (springs plus a lake-water right at Steckborn) "
               "and the commune of Pfyn — and no page gives a share for the commune as a whole, so neither "
               "Groundwater nor Mixed can be stated.")),
    "CH4641": dict(
        ev=("The Gruppenwasserversorgung Thurgauer Oberland, \"von der die Gemeinden Altnau, Güttingen "
            "und Langrickenbach Wasser beziehen\", takes its water from the Seewasserwerk Kesswil; "
            "Altnau's own tariff sheet was not reachable."),
        name="St. Galler Tagblatt — In Altnau, Güttingen und Langrickenbach wird der Wasserhahn zugedreht",
        url="https://www.tagblatt.ch/ostschweiz/kreuzlingen/in-altnau-guettingen-und-langrickenbach-wird-das-wasser-knapp-ld.1042169",
        year="2018",
        notes=("needs check: the group and its lake water works are named, but altnau.ch (which carries "
               "the commune's own \"100% Bodenseewasser\" statement) does not answer this machine and "
               "the newspaper article does not state the type for Altnau itself.")),
    "CH4656": dict(
        ev=("Güttingen's notices are issued jointly with \"Gruppenwasserversorgung Thurgauer Oberland, "
            "Gemeinde Güttingen, Gemeinde Altnau, Gemeinde Langrickenbach\"; the group's water comes "
            "from the Seewasserwerk Kesswil (Langrickenbach's sheet: 100% Lake Constance water)."),
        name="Gemeinde Güttingen — amtliche Mitteilung",
        url="https://www.guettingen.ch/verwaltung/aktuelles-amtliche-mitteilungen/detail.html/109/news/1990",
        year="2026",
        notes=("needs check: membership in the lake-water group is documented, but no Güttingen "
               "statement of origin was opened (the group's own site was not found).")),
    "CH4591": dict(
        ev=("The commune writes \"Unsere Wasserversorgung erfolgt über das Pumpwasserwerk Lützelmurg\" "
            "(our supply comes from the Lützelmurg pumping works); an Aadorf river-correction report "
            "calls the same works the \"Grundwasserpumpwerk\" of the Dorfgemeinde Matzingen."),
        name="Gemeinde Matzingen — Entwarnung zur Trinkwasserqualität",
        url="https://www.matzingen.ch/politik-verwaltung/aktuelles/allgemein.html/207/news/2918",
        year="2026",
        notes=("needs check: the intake is named and a second official document calls it a groundwater "
               "works, but neither says explicitly that all the delivered water is groundwater. "
               "Thurplus also delivers to Matzingen (Thur groundwater).")),
    "CH4801": dict(
        ev=("The cantonal water-supply plan lists a lake water works \"Berlingen\" with a concession of "
            "1,800 m³/day (20 h operation); Berlingen has no trinkwasser.ch reading."),
        name="Kanton Thurgau — Koordinierte Trinkwasserversorgungsplanung, Technischer Bericht",
        url="https://umwelt.tg.ch/public/upload/assets/77304/20190304_KWVP_Technischer_Bericht.pdf?fp=4",
        year="2018",
        notes=("needs check: the plant is named after the commune, but no page was opened that says the "
               "commune is supplied from it, and the plant also feeds neighbours. Naming a plant is not "
               "a supply statement.")),
}

# searched, nothing usable
NO_SOURCE = {
    "CH4841": ("searched: the commune's water page, the cantonal water-hardness sheet and the "
               "water-supply groups; no page was found that names Pfyn's intake or its kind."),
    "CH4831": ("searched: the commune's Wasserversorgung page names a contact and opening hours only; the "
               "Thurgauer Zeitung report of 5 June 2013 (\"Die Gemeinde Müllheim bezieht ihr Trinkwasser "
               "aus dem Grundwasser. Das Pumpwerk liegt direkt am Thurdamm\") is behind a Cloudflare check "
               "and could not be opened, so it is not cited here."),
}


def main():
    munis = pd.read_csv(HERE / "municipalities.csv", dtype={"lau_id": str})
    places = pd.read_csv(ROOT / "data/places_ch_communes.csv", dtype={"lau_id": str})
    places = places.set_index("lau_id")

    rows = []
    for _, m in munis.iterrows():
        lid, name = m["lau_id"], m["lau_name"]
        pop = int(m["population"]) if pd.notna(m["population"]) else ""
        row = dict(country="CH", lau_id=lid, municipality=name, population=pop,
                   current_category="", current_value_type="", found_category="", confidence="",
                   evidence="", source_name="", source_url="", year="", status="no source found",
                   notes="", water_body="", water_body_lat="", water_body_lon="")

        if lid in places.index:
            p = places.loc[lid]
            row["current_category"] = p["category"]
            row["current_value_type"] = p["value_type"]
            row["source_name"] = TRINKWASSER
            row["source_url"] = TW_URL
            row["year"] = int(p["year"]) if pd.notna(p["year"]) else "undated"
            row["notes"] = ("already has a trinkwasser.ch original in data/places_ch_communes.csv "
                            f"(recorded in current_category/current_value_type, reading {row['year']}); "
                            "not re-researched here. The deep supplier link stored there is given in that "
                            "file; this row cites the working map page.")
            if lid not in TW_PASS:      # a TW_PASS row replaces the placeholder below
                rows.append(row)
                continue

        if lid == "CH9329":
            row["notes"] = ("lake area: a GISCO LAU unit (Lake Constance surface) without inhabitants "
                            "and without a water supply of its own")
            rows.append(row)
            continue

        if lid in FOUND:            # researched before the trinkwasser.ch deep links worked
            f = FOUND[lid]
            row.update(found_category=f["cat"], confidence=f["conf"], evidence=f["ev"],
                       source_name=f["name"], source_url=f["url"], year=f["year"], status="found",
                       notes=f["notes"], water_body=f.get("body", ""))
        elif lid in TW_PASS:        # trinkwasser.ch supplier reading, new URL scheme (2026-12-14)
            f = TW_PASS[lid]
            url = f"{TW}/de/versorger/{f['area']}"
            ev = f"trinkwasser.ch supplier reading, area \"{f['share']}\": {f['quote']}"
            note = f["notes"]
            if lid in places.index:
                p = places.loc[lid]
                ev += (f" The older pipeline had recorded the same area as {p['category']} "
                       f"({p['year']}); its URL stops after the area id and now returns 404.")
                note += (" The original trinkwasser.ch value in data/places_ch_communes.csv is kept in "
                         "current_category/current_value_type; this row is refilled from the supplier's "
                         "current page.")
            row.update(found_category=f["cat"], confidence=f["conf"], evidence=ev,
                       source_name=f["name"], source_url=url, year=f["year"], status="found",
                       notes=note)
        elif lid in NEEDS_CHECK:
            f = NEEDS_CHECK[lid]
            row.update(evidence=f["ev"], source_name=f["name"], source_url=f["url"],
                       year=f["year"], status="needs check", notes=f["notes"])
        elif lid in NO_SOURCE:
            row["notes"] = NO_SOURCE[lid]
        else:
            row["notes"] = "not searched (time box)"
        rows.append(row)

    out = pd.DataFrame(rows, columns=HEADER)
    out.to_csv(OUT, index=False, quoting=csv.QUOTE_MINIMAL)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(out)} rows")
    print(out["status"].value_counts().to_string())
    found = out[out["status"] == "found"]
    print(f"found population {found['population'].sum():,.0f} of {out['population'].sum():,.0f} "
          f"({100 * found['population'].sum() / out['population'].sum():.1f}%)")
    cur = out[(out["status"] != "found")
              & out["current_category"].notna() & (out["current_category"] != "")]
    total = found["population"].sum() + cur["population"].sum()
    print(f"found + still-unrefilled existing originals: {total:,.0f} "
          f"({100 * total / out['population'].sum():.1f}%)")


if __name__ == "__main__":
    main()
