#!/usr/bin/env python3
"""Build data/search/AT.csv from the GISCO LAU 2021 list plus curated evidence.

Every evidence row is a statement that was read on the cited page or PDF.
Municipalities without a municipality- or utility-level statement stay
`no source found`; Austria's national groundwater average
(build_national_average.py) applies to them.

Run: python build_at.py
"""
import csv
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "AT.csv")
MUNI = os.path.join(HERE, "municipalities.csv")

HEADER = ["country", "lau_id", "municipality", "population", "current_category",
          "current_value_type", "found_category", "confidence", "evidence",
          "source_name", "source_url", "year", "status", "notes",
          "water_body", "water_body_lat", "water_body_lon"]

ENAME = {}
LID = {}          # lau_id -> name, for entries whose name is not unique


def add(name, cat, conf, ev, src, url, year, note="", status="found", lau_id=""):
    ENAME[name] = dict(cat=cat, conf=conf, ev=ev, src=src, url=url, year=year,
                       note=note, status=status)
    if lau_id:
        LID[lau_id] = name


# ---------------------------------------------------------------------------
# 1. Cities/towns with a published utility statement on the origin of the water
# ---------------------------------------------------------------------------
add("Wien", "Groundwater", "high",
    "Wiener Wasser: \"Die Haushalte und zahlreichen Brunnen in Wien werden mit frischem "
    "Quellwasser aus den niederösterreichisch-steirischen Alpen versorgt.\" The two "
    "Hochquellleitungen tap karst springs (Rax/Schneeberg, Hochschwab); the city also "
    "operates groundwater works in the Lobau and at Moosbrunn.",
    "Wiener Wasser / Stadt Wien", "https://www.wien.gv.at/umwelt/wasser", "2026",
    "Springs count as groundwater; no surface-water intake.")

add("Graz", "Groundwater", "high",
    "Holding Graz: \"Das gewonnene Wasser ist zu 100% Grundwasser\"; it comes from the "
    "waterworks Andritz, Friesach and Feldkirchen and from the Hochschwab-Süd karst "
    "springs.",
    "Holding Graz - Graz Wasserwirtschaft",
    "https://www.holding-graz.at/de/wasser/information-gemaess-der-eu-trinkwasserrichtlinie",
    "2026", "Supplies Graz and some surrounding municipalities and associations.")

add("Linz", "Groundwater", "high",
    "LINZ AG: Linz tap water \"stammt zu 100 Prozent aus dem Grundwasserstrom der Donau "
    "sowie der Welser Heide\"; 27 wells feed the waterworks Scharlinz, Heilham, Plesching "
    "and Goldwörth.",
    "LINZ AG Wasser",
    "https://www.linz.at/medienservice/2025/files/PK20250320_Weltwassertag2025.pdf",
    "2025", "Supplies Linz and about 25 surrounding municipalities.")

add("Salzburg", "Groundwater", "high",
    "Salzburg AG: \"Zwei eigene Grundwasserwerke, fünf Quellen und insgesamt neun Speicher "
    "stellen die Wasserversorgung sicher\"; 90% of the city's water is delivered untreated "
    "from the groundwater works and the transport main.",
    "Salzburg AG", "https://www.salzburg-ag.at/trinkwasser", "undated",
    "Wells plus springs, both groundwater.")

add("Innsbruck", "Groundwater", "high",
    "IKB: Innsbruck's water comes from the Mühlauer Quelle, a karst spring reached after a "
    "ten-year underground passage; \"Rund 98 Prozent des Trinkwassers können ohne "
    "zusätzliche Aufbereitung direkt von der Quelle in die Haushalte der Stadt geleitet "
    "werden\".",
    "Innsbrucker Kommunalbetriebe (IKB)", "https://www.ikb.at/wasser", "undated",
    "Spring = groundwater; small additional wells.")

add("Klagenfurt am Wörthersee", "Groundwater", "high",
    "Stadtwerke Klagenfurt: \"Auch die STADTWERKE Klagenfurt gewinnen das Trinkwasser für "
    "unsere Landeshauptstadt aus den Grundwasservorkommen in der Umgebung.\"",
    "Stadtwerke Klagenfurt", "https://www.stw.at/wasser", "undated", "")

add("Villach", "Groundwater", "high",
    "Wasserwerk Villach: \"Rund 80 Prozent des Trinkwasservorkommens stammen aus dem "
    "Karststock des Villacher Hausbergs\" (Obere Fellach, Union- and Thomasquelle); the "
    "rest comes from the Urlaken well field and the St. Magdalen emergency well.",
    "Wasserwerk Villach",
    "https://villach.at/getmedia/505d2041-3f68-428e-a098-f85d74d7d0a0/Flyer_Trinkwasserinformation.pdf.aspx",
    "undated", "Karst springs plus wells; no surface water.")

add("St. Pölten", "Groundwater", "high",
    "Wasserwerk St. Pölten: \"Es ist ein reines Grundwasserwerk und besitzt zwei "
    "betriebseigene Brunnenfelder. Die Wasserentnahme erfolgt aus vier Betonschachtbrunnen "
    "und drei Großvertikalfilterbrunnen\", from the \"Ur-Traisen\" aquifer.",
    "Wasserwerk St. Pölten",
    "https://www.st-poelten.at/news/16351-beste-qualitaet-und-versorgung-beim-trinkwasser-garantiert",
    "undated", "Also supplies Pyhra, Gerersdorf and part of Karlstetten.")

add("Wels", "Groundwater", "high",
    "eww ag (Wels): up to 15 million litres of spring water per day are supplied "
    "\"quellfrisch und naturrein aus dem Almtal\" for more than 80,000 people; additional "
    "wells in the Welser Heide.",
    "eww ag (Energie AG Oberösterreich)", "http://www.eww.at/privat/wasser.html",
    "undated", "Spring water from the Almtal plus local groundwater.")

add("Steyr", "Groundwater", "medium",
    "Stadtbetriebe Steyr: the city supply was built on \"Brunnen im Wasserschutzgebiet "
    "Dietach\" and \"mehreren Hochquellen\"; the historic abstraction from the Enns was "
    "abandoned.",
    "Stadtbetriebe Steyr",
    "https://www.steyr.gv.at/Leben/Bauen_Wohnen/Wohnen_in_Steyr/Wasser", "undated",
    "Wells and springs, both groundwater.")

add("Baden", "Groundwater", "medium",
    "Stadtgemeinde Baden: the waterworks on the Badener Berg was built on a \"Pumpstation "
    "mit Brunnenreihe\" (1902) drawing from the Mitterndorfer Senke aquifer.",
    "Stadtgemeinde Baden",
    "https://www.baden.at/Unsere_Stadt/Umwelt/Wasserwerk/Geschichte", "undated", "")

add("Vöcklabruck", "Groundwater", "high",
    "Stadtgemeinde Vöcklabruck: the \"Versorgungsgebiet Diesenbachquelle\" \"wird "
    "ausschließlich von den Diesenbach-Quellen versorgt\", the rest of the town "
    "\"ausschließlich vom Tiefbrunnen Vöcklabruck\".",
    "Stadtgemeinde Vöcklabruck",
    "https://www.voecklabruck.at/Leben_in_Voecklabruck/Bauen/Infrastruktur/Wasserversorgung",
    "undated", "Springs plus a deep well; both groundwater.")

add("Dornbirn", "Groundwater", "high",
    "Stadt Dornbirn: \"50 % aus Mäder über den Trinkwasserverband Rheintal, 35 % aus den "
    "Quellen im Ebnitertal, 15 % aus dem Pumpwerk Klien\".",
    "Stadt Dornbirn", "https://www.dornbirn.at/leben-in-dornbirn/umwelt/wasser",
    "undated", "All three components are groundwater or spring water.")

add("Bregenz", "Groundwater", "high",
    "Landeshauptstadt Bregenz: \"95 % davon werden aus bis zu 30 m Tiefe unterhalb des "
    "Mehrerauerwaldes aus dem Grundwasserbegleitstrom der Bregenzerach entnommen. Die "
    "restlichen 5 % stammen von Quellen auf der Fluh.\"",
    "Landeshauptstadt Bregenz",
    "https://www.bregenz.gv.at/rathaus/news/bestes-trinkwasser", "undated",
    "Groundwater accompanying the river, not bank filtration of river water.")

add("Wiener Neustadt", "Groundwater", "high",
    "Wasserwerk Wiener Neustadt: \"Die Wasserversorgung der Stadt Wiener Neustadt erfolgt "
    "ausschließlich aus Grundwasser aus der sogenannten 'Mitterndorfer Senke'\"; 13 wells.",
    "Wiener Neustädter Stadtwerke (WNSKS)",
    "https://www.wiener-neustadt.at/de/service/wasserwerk", "undated", "")

add("Lochau", "Groundwater", "medium",
    "Lochau is supplied by Stadtwerke Bregenz: \"Die Stadtwerke Bregenz versorgen Haushalte "
    "und Unternehmen in der Landeshauptstadt Bregenz, Bregenz Fluh und Lochau\"; the water "
    "is 95% groundwater from the Bregenzer Ach groundwater stream, 5% springs on the Fluh.",
    "Stadtwerke Bregenz",
    "https://www.stadtwerke-bregenz.at/wasser-kanal-muell/wassergewinnung", "undated",
    "Utility-level attribution: Bregenz supplies Bregenz, Bregenz-Fluh and Lochau.")

add("Pyhra", "Groundwater", "medium",
    "St. Pölten supplies Pyhra, Gerersdorf and part of Karlstetten under a water-delivery "
    "agreement; the city waterworks is a pure groundwater works on the \"Ur-Traisen\".",
    "Wasserwerk St. Pölten",
    "https://www.st-poelten.at/gv-buergerservice/ueberblick/84-bauen-und-wohnen/93-bauen/8927-wasserversorgung-in-st-poelten",
    "undated", "Utility-level attribution (delivery agreement named on the city page).")

add("Gerersdorf", "Groundwater", "medium",
    "St. Pölten supplies Pyhra, Gerersdorf and part of Karlstetten under a water-delivery "
    "agreement; the city waterworks is a pure groundwater works on the \"Ur-Traisen\".",
    "Wasserwerk St. Pölten",
    "https://www.st-poelten.at/gv-buergerservice/ueberblick/84-bauen-und-wohnen/93-bauen/8927-wasserversorgung-in-st-poelten",
    "undated", "Utility-level attribution (delivery agreement named on the city page).")

add("Klosterneuburg", "Groundwater", "high",
    "Wasserversorgung Klosterneuburg: \"Mit 8 Brunnen, 15 Hochbehältern, 275 Kilometern an "
    "Wasserleitungen ... hat Klosterneuburg eines der besten und sichersten Versorgungsnetze "
    "des Landes. Selbst lange Trockenperioden halten die Brunnen, allesamt in den Augebieten "
    "gelegen, durch.\" Only in an emergency is water taken from Vienna. The WIS "
    "Niederösterreich extract confirms groundwater from the municipal wells in the "
    "Kritzendorfer Au.",
    "Stadtgemeinde Klosterneuburg / WIS Niederösterreich",
    "https://www.klosterneuburg.at/Wasser", "undated",
    "Eight own wells in the Danube floodplain (Augebiete); Vienna's mains only as an "
    "emergency reserve. The page was re-worded since the first pass (it then said 99 % from "
    "seven wells); the quote above is the version of 2026-12-10.")

add("Krems an der Donau", "Groundwater", "high",
    "Stadt Krems: \"Rund 97 Prozent stammen aus Grundwasser, drei [Prozent ...]\"; the "
    "waterworks pumps from the Schlickendorf and Landersdorf well fields (WIS "
    "Niederösterreich: \"Entnahme von Grundwasser aus dem Brunnenfeld Schlickendorf\").",
    "Stadt Krems / NÖN", 
    "https://www.noen.at/krems/spar-appell-der-stadt-kremser-brauchen-an-spitzentagen-zwoelf-millionen-liter-wasser-a4447878",
    "undated", "97% groundwater; the remaining ~3% is spring water, also groundwater.")

add("Wolfsberg", "Groundwater", "medium",
    "Stadtwerke Wolfsberg: \"83 Quellen werden genützt, die im Schnitt 120 Sekundenliter "
    "liefern. 29 Hochbehälter stehen bereit\"; the water needs no chlorination.",
    "Stadtwerke Wolfsberg", 
    "https://unterkaerntner.at/politik/ueberregional/auf-die-wolfsberger-kommen-hoehere-gebuehren-z",
    "undated", "Springs only (Karst/Kluft groundwater).")

add("Mürzzuschlag", "Groundwater", "medium",
    "Stadtgemeinde Mürzzuschlag: \"57 Quellen, die wichtigsten sind die Kohlebenquellen "
    "und die Pretulquellen, sowie 8 Wasserbehälter sorgen für eine rund um die Uhr "
    "reibungslose Wasserversorgung\".",
    "Stadtgemeinde Mürzzuschlag",
    "https://www.muerzzuschlag.at/service/wasserversorgung", "undated",
    "Springs only.")

add("Lustenau", "Groundwater", "high",
    "Marktgemeinde Lustenau: \"Aber nicht nur, dass 100 Prozent des Trinkwassers aus dem "
    "eigenen Grundwasserfeld im Rheinvorland stammt, ist ein Privileg\".",
    "Marktgemeinde Lustenau",
    "https://www.lustenau.at/de/buergerservice/gemeindebetriebe/wasserwerk",
    "undated", "")

add("Freistadt", "Groundwater", "medium",
    "Stadtgemeinde Freistadt: \"Die Stadtgemeinde bezieht das Trinkwasser aus dem "
    "Quellgebiet im Norden der Stadt ... aus dem Brunnenfeld Galgenau im Süden des "
    "Versorgungsgebietes sowie aus einem Tiefbrunnen in der Zelletau.\"",
    "Stadtgemeinde Freistadt",
    "https://www.freistadt.at/de/Leben_in_Freistadt/Umwelt/Wasserqualitaet",
    "undated", "Springs plus wells, both groundwater.")

add("Höchst", "Groundwater", "medium",
    "Gemeinde Höchst: the water comes from the groundwater field in the Bruggerhorn - "
    "\"Schutz des Grundwasserfeldes Im Bruggerhorn, am Standort unserer "
    "Wasserversorgung\"; earlier the village drew from Schlag- und Schachtbrunnen.",
    "Gemeinde Höchst",
    "https://www.hoechst.at/Einrichtungen/Infrastruktur/Wasserwerk", "undated", "")

add("Hallein", "Groundwater", "medium",
    "Salzburger Nachrichten on the Tennengau: \"Hallein bezieht den Großteil aus den "
    "beiden Tiefbrunnen im Ortsteil Gamp und verfügt über eine Reserveversorgung in "
    "Rehhof und Quellen\"; the water is delivered untreated.",
    "Stadt Hallein / Salzburger Nachrichten",
    "https://www.sn.at/salzburg/chronik/trinkwasser-im-tennengau-woher-unser-trinkwasser-wirklich-kommt-art-660066",
    "undated", "Deep wells in Gamp; springs only as reserve.")

add("Kufstein", "Groundwater", "high",
    "Stadtwerke Kufstein: the town and parts of Ebbs and Langkampfen are supplied "
    "\"seit 1894 mit frischem Trinkwasser. Dieses stammt aus der Hofinger Quelle "
    "(Quellwasser) und dem Tiefbrunnen Fürhölzl (Grundwasser).\"",
    "Stadtwerke Kufstein GmbH", "https://stwk.at/wasser", "undated",
    "Spring plus deep well, both groundwater.")

add("Sieggraben", "Groundwater", "medium",    "Wasserverband Mittleres Burgenland: \"Die Quelle in Sieggraben wird mit einer "
    "Tagesförderung von 25 m3 in das Ortsnetz Sieggraben eingespeist\"; the association's "
    "other water comes from ten wells (Neckenmarkt, Lackendorf).",
    "Wasserverband Mittleres Burgenland", "https://www.wvmb.at/trinkwasser/herkunft",
    "undated", "Own local spring in the village network plus association well water.")

# ---------------------------------------------------------------------------
# 2. Wasserverband Grazerfeld Südost und Umland Graz (13 member municipalities)
# ---------------------------------------------------------------------------
GRAZ_VB = ["Raaba-Grambach", "Vasoldsberg", "Fernitz-Mellach", "Gössendorf",
           "Hart bei Graz", "Hausmannstätten", "Dobl-Zwaring", "Premstätten",
           "Wundschuh", "Feldkirchen bei Graz", "Seiersberg-Pirka",
           "Kalsdorf bei Graz", "Werndorf"]
for nm in GRAZ_VB:
    add(nm, "Groundwater", "low",
        "Wasserverband Grazerfeld Südost und Umland Graz, member municipality; the "
        "association's \"Anlagen & Infrastruktur\" page describes its plant as vertical filter "
        "wells only: \"Das Wasserwerk Gössendorf verfügt über zwei rund 18 Meter tiefe "
        "Vertikalfilterbrunnen ... Seit 2024 sind in Thondorf zwei weitere Vertikalfilterbrunnen "
        "mit 20 Meter Tiefe ... in Betrieb.\"",
        "Wasserverband Grazerfeld Südost und Umland Graz",
        "https://wasserverband.at/gfso-anlagen-infrastruktur/", "2026",
        "Utility-level attribution: association member, no municipality-specific share "
        "published. The association's site was rebuilt in 2026; the earlier citation "
        "(wasserverband.at/wasserqualitaet, \"stammt aus Grundwasserfeldern\") now returns 404, "
        "and the plant page above replaces it (re-checked 2026-12-11). Member list: "
        "https://wasserverband.at/gfso-versorgungsgebiet/")

# ---------------------------------------------------------------------------
# 3. Wasserleitungsverband Nördliches Burgenland (65 member municipalities)
# ---------------------------------------------------------------------------
WLV_EV = ("Wasserleitungsverband Nördliches Burgenland: \"Der Wasserleitungsverband "
          "gewinnt das Trinkwasser zu 100% aus dem Grundwasser\" - 10 horizontal filter "
          "wells, 30 vertical filter wells, 3 shaft wells and 9 springs in the Leitha and "
          "Rosalia hills.")
WLV_URL = ("https://www.wasserleitungsverband.at/service-infos/"
           "information-gemaess-6-trinkwasserverordnung.html")
WLV_NOTE = ("Utility-level attribution: the municipality appears in the association's "
            "water-quality list of member municipalities; the association supplies 96% of "
            "the population of the districts Eisenstadt, Mattersburg and Neusiedl. Local "
            "wells may add a small share, so the share is not municipality-specific.")
WLV = ["Andau", "Antau", "Apetlon", "Bad Sauerbrunn", "Baumgarten",
       "Breitenbrunn am Neusiedler See", "Bruckneudorf", "Deutsch Jahrndorf",
       "Donnerskirchen", "Drassburg", "Edelstal", "Eisenstadt", "Forchtenstein",
       "Frauenkirchen", "Gattendorf", "Gols", "Großhöflein", "Halbturn", "Hirm",
       "Hornstein", "Illmitz", "Jois", "Kittsee", "Klingenbach", "Krensdorf",
       "Loipersbach im Burgenland", "Marz", "Mattersburg", "Mörbisch am See",
       "Müllendorf", "Neudorf", "Neudörfl", "Neufeld an der Leitha",
       "Neusiedl am See", "Nickelsdorf", "Oggau am Neusiedler See", "Oslip", "Pama",
       "Pamhagen", "Parndorf", "Podersdorf am See", "Potzneusiedl",
       "Pöttelsdorf", "Pöttsching", "Purbach am Neusiedler See",
       "Rohrbach bei Mattersburg", "Rust", "Schattendorf", "Schützen am Gebirge",
       "Siegendorf", "Sigleß", "Sankt Andrä am Zicksee",
       "Sankt Margarethen im Burgenland", "Steinbrunn", "Tadten",
       "Trausdorf an der Wulka", "Wallern im Burgenland", "Weiden am See", "Wiesen",
       "Wimpassing an der Leitha", "Winden am See", "Wulkaprodersdorf", "Zagersdorf",
       "Zemendorf-Stöttera", "Zillingtal", "Zurndorf"]
for nm in WLV:
    add(nm, "Groundwater", "low", WLV_EV,
        "Wasserleitungsverband Nördliches Burgenland", WLV_URL, "undated", WLV_NOTE)

# ---------------------------------------------------------------------------
# 3b. EVN Wasser (Niederösterreich) - per-district supply lists
# ---------------------------------------------------------------------------
EVN_EV = ("EVN Wasser supplies the municipality (listed under \"direkt versorgte "
          "Gemeinden - bis in den Haushalt\" / \"indirekt versorgte Gemeinden - bis zur "
          "Ortsgrenze\" in the EVN district list). EVN Wasser: \"Jährlich werden rund 32 "
          "Millionen m³ quellfrisches Trinkwasser aus 38 Brunnenfeldern mit 100 Brunnen "
          "gefördert\" - groundwater only.")
EVN_URL = "https://www.evn.at/home/wasser/informationen-trinkwasserverordnung"
EVN_NOTE = ("Utility-level attribution: EVN Wasser delivers to this municipality "
            "(district list in the regional press, EVN-sourced); EVN's own water comes "
            "from 38 well fields / 100 wells (groundwater). Municipal wells may add a "
            "share, so the municipal split is not published.")

for nm, kind, year in [
        # Bezirk Tulln
        ("Judenau-Baumgarten", "direkt", "2025"),
        ("Langenrohr", "direkt", "2025"),
        ("Michelhausen", "direkt", "2025"),
        ("Sieghartskirchen", "direkt", "2025"),
        ("Atzenbrugg", "indirekt", "2025"),
        ("Fels am Wagram", "indirekt", "2025"),
        ("Grafenwörth", "indirekt", "2025"),
        ("Großweikersdorf", "indirekt", "2025"),
        ("Königstetten", "indirekt", "2025"),
        ("Sankt Andrä-Wördern", "indirekt (Hintersdorf und Kirchbach)", "2025"),
        ("Würmla", "indirekt", "2025"),
        ("Zeiselmauer-Wolfpassing", "indirekt (Wolfpassing-Zeiselmauer)", "2025"),
        # Bezirk Waidhofen an der Thaya
        ("Gastern", "indirekt", "2025"),
        ("Groß-Siegharts", "indirekt", "2025"),
        ("Ludweis-Aigen", "indirekt", "2025"),
        ("Pfaffenschlag bei Waidhofen a.d.Thaya", "indirekt", "2025"),
        ("Vitis", "indirekt", "2025"),
        ("Windigsteig", "indirekt", "2025"),
        # Bezirk Gänserndorf - "mit EVN-Wasser vollversorgt"
        ("Aderklaa", "vollversorgt", "2020"),
        ("Andlersdorf", "vollversorgt", "2020"),
        ("Angern an der March", "vollversorgt", "2020"),
        ("Drösing", "vollversorgt", "2020"),
        ("Dürnkrut", "vollversorgt", "2020"),
        ("Ebenthal", "vollversorgt", "2020"),
        ("Glinzendorf", "vollversorgt", "2020"),
        ("Großhofen", "vollversorgt", "2020"),
        ("Hohenruppersdorf", "vollversorgt", "2020"),
        ("Jedenspeigen", "vollversorgt", "2020"),
        ("Lassee", "vollversorgt", "2020"),
        ("Leopoldsdorf im Marchfelde", "vollversorgt", "2020"),
        ("Markgrafneusiedl", "vollversorgt", "2020"),
        ("Obersiebenbrunn", "vollversorgt", "2020"),
        ("Palterndorf-Dobermannsdorf", "vollversorgt", "2020"),
        ("Parbasdorf", "vollversorgt", "2020"),
        ("Prottes", "vollversorgt", "2020"),
        ("Raasdorf", "vollversorgt", "2020"),
        ("Spannberg", "vollversorgt", "2020"),
        ("Strasshof an der Nordbahn", "vollversorgt", "2020"),
        ("Sulz im Weinviertel", "vollversorgt", "2020"),
        ("Untersiebenbrunn", "vollversorgt", "2020"),
        ("Velm-Götzendorf", "vollversorgt", "2020")]:
    add(nm, "Groundwater", "low", EVN_EV,
        "EVN Wasser GmbH (Niederösterreich)", EVN_URL, year,
        EVN_NOTE + f" District list: {kind}.")

# ---------------------------------------------------------------------------
# 3c. Wasserverband Leibnitzerfeld-Süd (5 member municipalities)
# ---------------------------------------------------------------------------
for nm in ["Ehrenhausen an der Weinstraße", "Gamlitz",
           "Leutschach an der Weinstraße", "Sankt Veit in der Südsteiermark",
           "Straß in Steiermark"]:
    add(nm, "Groundwater", "low",
        "Wasserverband Leibnitzerfeld-Süd, member municipality: \"Der Wasserverband "
        "Leibnitzerfeld-Süd bezieht sein Wasser aus drei Grundwasserbrunnen des Verbandes "
        "sowie aus Gemeindebrunnen\"; \"Grundwasser wird über Brunnen gewonnen\".",
        "Wasserverband Leibnitzerfeld-Süd", "https://lfsued.at/wasserverband/",
        "undated", "Utility-level attribution: member municipality; the association "
                   "supplies groundwater from three wells plus municipal wells.")

# ---------------------------------------------------------------------------
# 4. Wasserleitungsverband der Triestingtal- und Südbahngemeinden (29 members)
# ---------------------------------------------------------------------------
WLV_T_EV = ("Member of the Wasserleitungsverband der Triestingtal- und Südbahngemeinden "
            "(Verbandsgemeinde, listed by the association): \"Aus verschiedenen "
            "Brunnenanlagen in der Region wird Ihr Trinkwasser gewonnen, das zu 53 Prozent "
            "aus Grund- und zu 47 Prozent aus Quellwasser besteht.\"")
WLV_T_NOTE = ("Utility-level attribution: association member since the year given on the "
              "association's list; the 53% well / 47% spring split is for the whole "
              "association, not the single municipality. No surface water.")
for nm, since in [
        ("Bad Vöslau", "1929"), ("Hernstein", "1989"),
        ("Schönau an der Triesting", "1961"), ("Berndorf", "1929"),
        ("Hinterbrühl", "1929"), ("Sooß", "1957"), ("Blumau-Neurißhof", "1961"),
        ("Hirtenberg", "1956"), ("Tattendorf", "1961"),
        ("Breitenfurt bei Wien", "1929"), ("Kaltenleutgeben", "1936"),
        ("Teesdorf", "1961"), ("Enzesfeld-Lindabrunn", "1956"),
        ("Kottingbrunn", "1929"), ("Traiskirchen", "1929"),
        ("Furth an der Triesting", "1973"), ("Laxenburg", "1983"),
        ("Trumau", "1961"), ("Gaaden", "1993"), ("Leobersdorf", "1956"),
        ("Vösendorf", "1929"), ("Günselsdorf", "1961"),
        ("Oberwaltersdorf", "1961"), ("Weissenbach an der Triesting", "1929"),
        ("Guntramsdorf", "1929"), ("Pfaffstätten", "1983"),
        ("Wienerwald", "1991"), ("Hennersdorf", "1929"), ("Pottenstein", "1929")]:
    add(nm, "Groundwater", "medium", WLV_T_EV,
        "Wasserleitungsverband der Triestingtal- und Südbahngemeinden",
        "https://www.wlv-voeslau.at/ueber-uns/verband/verbands-vertragsgemeinden/",
        "undated", WLV_T_NOTE + f" Member since {since}.")

# municipalities that the association does not serve (ORF Burgenland) --------------
for nm in ["Mönchhof", "Stotzing", "Loretto", "Leithaprodersdorf"]:
    add(nm, "", "", "", "", "", "", status="no source found",
        note="Not supplied by the WLV Nördliches Burgenland (named as an exception by "
             "ORF Burgenland); no municipality-specific source of supply found.")

# ---------------------------------------------------------------------------
# 5. Second pass (2026-12-10): further utility and association statements
# ---------------------------------------------------------------------------
add("Amstetten", "Groundwater", "high",
    "Stadtwerke Amstetten: \"Voraussetzung für die Wasserversorgung sind einerseits drei "
    "regionale Trinkwasserfelder. Konkret das Werk Wasserring, die Doislau und das "
    "Wasserwerk Allersdorf. Etwa 85% des Gesamtwasserbedarfs werden aus diesen drei Werken "
    "gewonnen.\" The six works are \"vollautomatische Pumpwerkanlagen, die Quell- oder "
    "Grundwasser fördern\".",
    "Stadtwerke Amstetten GmbH",
    "https://stadtwerke.amstetten.at/versorgungssicherheit/wasser", "2026",
    "85% from three groundwater/spring works; both kinds are groundwater.")

add("Saalfelden am Steinernen Meer", "Groundwater", "high",
    "Wasserwerk Saalfelden: \"Die Trinkwasserversorgung der Stadtgemeinde Saalfelden ... "
    "bezieht das Wasser aus den Karstquellen des Steinernen Meeres. Es handelt sich dabei um "
    "die sogenannten 'Kalmbachquellen', 'Lärchbachquellen' und 'Öfenbachquellen'.\" The "
    "Friedlbrunn spring, added 1995-1997, is fed by a groundwater stream; 9 spring "
    "catchments.",
    "Stadtgemeinde Saalfelden", "https://www.saalfelden.at/Wasserwerk", "undated",
    "Karst springs plus one groundwater spring; no surface-water intake.")

add("Leoben", "Groundwater", "high",
    "Stadtwerke Leoben, Versorgung Wasser: the team runs the \"Wasserkreislauf\" \"von der "
    "Gewinnung des Grundwassers über die Versorgung in alle Ortsteile mit bestem "
    "Leitungswasser\"; the water is checked \"in den Brunneneinzugsgebieten\".",
    "Stadtwerke Leoben", "https://www.stadtwerke-leoben.at/wasserversorgung/", "2026",
    "Municipal supply from groundwater wells in the well catchment areas.")

add("Traun", "Groundwater", "medium",
    "Wasserwerk Traun: \"Vom Wasserwerk Traun werden drei Brunnen (Oedt, Traunau, Wagram) "
    "mit einer Gesamtförderleistung von 2.000.000 m³ pro Jahr betreut.\"",
    "Stadt Traun, Wasserwerk", "https://www.traun.at/Wasserwerk", "2025",
    "Three named wells; the page does not give the share of the supply they cover.")

add("Kapfenberg", "Groundwater", "medium",
    "Stadtwerke Kapfenberg: \"Die Brunnenanlagen Hafendorf und Schörgendorf decken zwei "
    "Drittel des Wasserbedarfs.\"",
    "Stadtwerke Kapfenberg GmbH",
    "https://www.stadtwerke-kapfenberg.at/wasser.html", "undated",
    "Two thirds from the Hafendorf and Schörgendorf wells; the remaining third is not named "
    "as surface water on the page.")

add("Bludenz", "Groundwater", "high",
    "Stadt Bludenz, Wasserwerk: \"Fast das gesamte Einzugsgebiet der Stadt Bludenz wird mit "
    "Wasser aus den Quellen am Muttersberg und der Furkla versorgt. 10% wird vom "
    "Grundwasserpumpwerk Brunnenfeld eingespeist.\"",
    "Stadt Bludenz", "https://www.bludenz.at/wasserwerk", "undated",
    "Springs plus 10% groundwater; no surface water. Four water cooperatives serve single "
    "parts of town.")

add("Hall in Tirol", "Groundwater", "high",
    "Hall AG: \"Die Hall AG versorgt rund 15.000 Menschen in Hall sowie in Teilen von Absam, "
    "Thaur und Mils\"; \"Nach einer rund 10-jährigen Reise durch das Gestein wird das "
    "naturbelassene Wasser im 950 Meter langen Trinkwasserstollen Halltal gefasst ... direkt "
    "im Wettersteinkalk\".",
    "HALLAG Kommunal GmbH",
    "https://www.hall.ag/de/Wasser/Wasserversorgung", "2026",
    "Karst spring water collected in the Halltal adit; also supplies parts of Absam, Thaur "
    "and Mils.")

add("Leibnitz", "Groundwater", "medium",
    "Leibnitzerfeld Wasserversorgung: \"Im Leibnitzer Feld wird das Wasser aus 12 Brunnen "
    "gewonnen\"; the drinking-water report for the Hochbehälter Leibnitz is \"gültig für alle "
    "nachstehenden Gemeinden: ... Leibnitz ...\", and the company supplies the \"Zentralraum "
    "Leibnitz: 5 Gemeinden ... bis zum Endverbraucher\".",
    "Leibnitzerfeld Wasserversorgung GmbH",
    "https://www.leibnitzerfeld.at/woher_kommt_das_wasser_leibnitz", "2026",
    "Utility-level attribution: the regional supplier delivers to the final consumer in the "
    "Zentralraum Leibnitz and its report covers Leibnitz; 12 wells in the Leibnitzer Feld.")

add("Judenburg", "Groundwater", "medium",
    "Stadtwerke Judenburg, Wasser: \"Unsere zertifizierten Wassermeister betreuen die "
    "Anlagen: 9 Quellen, 4 Hochbehälter, 2 Brunnenanlagen und 80 km Leitungen\".",
    "Stadtwerke Judenburg AG", "https://stadtwerke.co.at/versorgung/wasser/", "undated",
    "Nine springs and two well installations, both groundwater; no shares published.")

add("Langenlois", "Groundwater", "medium",
    "Städtisches Wasserwerk Langenlois: \"Hauptsächlich Grundwasser vom Grundbegleitstrom des "
    "Kampflusses, mittelhartes Wasser mit Eisen und Mangan versetzt, daher bedarf es einer "
    "Aufbereitung.\"",
    "Stadtgemeinde Langenlois",
    "https://www.langenlois.gv.at/Staedtisches_Wasserwerk", "2026",
    "\"Hauptsächlich\" = majority; groundwater beside the Kamp, not bank filtration of the "
    "river water.")

add("Bruck an der Mur", "Groundwater", "high",
    "Stadtgemeinde Bruck an der Mur, Wasser und Kanal: \"In Bruck stammt das Trinkwasser zu "
    "100 Prozent aus Grund- und Quellwasser. Der Wasserbetrieb betreibt heute elf "
    "Hochbehälter, drei Brunnen, 21 Quellen, rund 150 Kilometer Leitungsnetz und 321 "
    "Hydranten.\"",
    "Stadtgemeinde Bruck an der Mur",
    "https://www.bruckmur.at/wasser-und-kanal.html", "undated",
    "100% groundwater and spring water; 21 springs and 3 wells.")

add("Gmunden", "Groundwater", "high",
    "Stadtgemeinde Gmunden, Wasseruntersuchungsbericht: \"Das Gmundner Trinkwasser ... kommt "
    "aus dem Grundwasserbegleitstrom der Traun, aus dem Heiligen Bründl und aus dem "
    "Traunstein. Durch dessen gigantischen Kalkstock sickert es rund fünf Jahre lang, ehe es "
    "aus der Quelle Unterm Stein gefördert wird.\"",
    "Stadtgemeinde Gmunden",
    "https://www.gmunden.at/aktuell/wasseruntersuchungsbericht/", "2026",
    "Groundwater beside the Traun plus karst springs; no surface-water intake.")

add("Neunkirchen", "Groundwater", "high",
    "Stadtgemeinde Neunkirchen, Wasserwerk: \"Das Trinkwasser in Neunkirchen stammt aus der "
    "1. Wiener Hochquellenleitung (Wasserentnahme Stixenstein), zusätzlich kann für die Stadt "
    "Wasser über den Wasserleitungsverband Unteres Pitten- und Schwarzatal eingespeist "
    "werden.\"",
    "Stadtgemeinde Neunkirchen",
    "https://www.neunkirchen.gv.at/Leben/Bauen_und_Wohnen/Wasserbefund", "2025",
    "Spring water from the First Vienna Mountain Spring Main; the association water is also "
    "groundwater. Serves Neunkirchen, Peisching and Mollram.")

add("Völkermarkt", "Groundwater", "medium",
    "Städtisches Wasserwerk Völkermarkt: maintenance of the plants \"(Hochbehälter, "
    "Tiefbrunnen, Quellen, Druckverstärkungsanlagen,…)\"; the plant list gives \"Quellen: 5 "
    "Brunnen: 2 Hochbehälter: 8\".",
    "Stadtgemeinde Völkermarkt",
    "https://voelkermarkt.gv.at/unser-voelkermarkt/gemeindebetriebe", "undated",
    "Five springs and two deep wells, both groundwater; no shares published.")

# Wasserverband Südliches Burgenland (Oberwart) ------------------------------
WVSB_EV = ("Wasserverband Südliches Burgenland, member municipality: \"Unser Trinkwasser "
           "wird vom WVSB aus 20 Quellen und 25 Brunnen aus bis zu 300 Metern Tiefe "
           "gewonnen.\" The association runs the waterworks Pinkafeld, Oberwart, Kohfidisch "
           "and Güttenbach.")
WVSB_URL = "https://wvsb.at/unser-verband/"
WVSB_NOTE = ("Utility-level attribution: the municipality is listed under \"Vollversorgte "
             "Gemeinden\" on the association's page; springs and wells are both groundwater. "
             "No municipality-specific share published; local cooperations may add water.")
for nm in ["Badersdorf", "Bildein", "Deutsch Schützen-Eisenberg", "Eberau", "Güttenbach",
           "Jabing", "Kemeten", "Kohfidisch", "Mischendorf", "Moschendorf",
           "Oberdorf im Burgenland", "Oberwart", "Riedlingsdorf", "Rotenturm an der Pinka",
           "Schachendorf", "Schandorf", "Stadtschlaining", "Unterwart",
           "Weiden bei Rechnitz"]:
    add(nm, "Groundwater", "low", WVSB_EV,
        "Wasserverband Südliches Burgenland", WVSB_URL, "2026", WVSB_NOTE)
for nm in ["Bad Tatzmannsdorf", "Bernstein", "Großpetersdorf", "Mariasdorf",
           "Markt Neuhodis", "Neuberg im Burgenland", "Oberschützen", "Pinkafeld",
           "Rechnitz", "Strem", "Unterkohlstätten"]:
    add(nm, "", "", "", "", "", "", status="no source found",
        note="The Wasserverband Südliches Burgenland lists this municipality only under "
             "\"Teilversorgte Gemeinden\"; the share it covers is not published, so no "
             "municipality-level value.")

# Wasserverband Wasserversorgung Vulkanland (Fehring) ------------------------
WVL_EV = ("Wasserverband Wasserversorgung Vulkanland, member municipality: \"Die "
          "Wasseraufbringung erfolgt über 16 Brunnen in 9 Wassergewinnungsgebieten\", taken "
          "\"aus dem ergiebigen Porengrundwasservorkommen des Unteren Murtales\".")
WVL_URL = "https://wasserversorgung.at/anlagen/"
WVL_NOTE = ("Utility-level attribution: the association publishes the drinking-water report "
            "of this municipality's local network (https://wasserversorgung.at/"
            "wasserqualitaet/) and supplies it from its regional mains; no "
            "municipality-specific share published.")
for nm in ["Bad Gleichenberg", "Deutsch Goritz", "Halbenrain", "Klöch", "Mureck",
           "Sankt Anna am Aigen", "Straden", "Tieschen", "Gnas",
           "Sankt Peter am Ottersbach", "Hofstätten an der Raab", "Kirchberg an der Raab",
           "Nestelbach bei Graz", "Paldau", "Sankt Marein bei Graz",
           "St. Margarethen an der Raab", "Riegersburg", "Fehring", "Unterlamm",
           "Großwilfersdorf", "Ilz", "Ilztal", "Markt Hartmannsdorf",
           "Ottendorf an der Rittschein", "Pischelsdorf am Kulm", "Puch bei Weiz",
           "Sinabelkirchen", "Söchau", "Gersdorf an der Feistritz", "Hartl"]:
    add(nm, "Groundwater", "low", WVL_EV,
        "Wasserverband Wasserversorgung Vulkanland", WVL_URL, "2026", WVL_NOTE)


# ---------------------------------------------------------------------------
# 6. Third pass (2026-12-10): LINZ AG supply table, well/spring statements of
#    the largest remaining towns, and two well-field neighbourhoods.
# ---------------------------------------------------------------------------
# LINZ AG "Wasser-ABC": table "Zuordnung Wasserwerk - Umlandgemeinden".
# LINZ AG's own statement of the origin: "stammt zu 100 Prozent aus dem
# Grundwasserstrom der Donau sowie der Welser Heide" (press release 2025).
LINZ_URL = "https://www.linzag.at/portal/de/privatkunden/zuhause/wasser_1/wasser_abc"
LINZ_PK = "https://www.linz.at/medienservice/2025/files/PK20250320_Weltwassertag2025.pdf"
LINZ_NOTE = ("Utility-level attribution: LINZ AG's Wasser-ABC assigns the municipality to the "
             "waterworks {ww}; LINZ AG supplies Linz and 25 surrounding municipalities (\"Rund "
             "400.000 Menschen in Linz und 25 Umlandgemeinden versorgt die LINZ AG\", press "
             "release 2025) and states \"Das Wasser ... stammt zu 100 Prozent aus dem "
             "Grundwasserstrom der Donau sowie der Welser Heide\" (27 wells, "
             + LINZ_PK + "). No municipality-specific share is published.")
for nm, ww in [
        # WW Goldwörth
        ("Alkoven", "WW Goldwörth"), ("Ansfelden", "WW Goldwörth"),
        ("Pucking", "WW Goldwörth"), ("St. Marien", "WW Goldwörth"),
        ("Hörsching", "WW Goldwörth"), ("Kirchberg-Thening", "WW Goldwörth"),
        ("Leonding", "WW Goldwörth"), ("Marchtrenk", "WW Goldwörth"),
        ("Oftering", "WW Goldwörth"), ("Pasching", "WW Goldwörth"),
        ("St. Florian", "WW Goldwörth"), ("Wilhering", "WW Goldwörth"),
        ("Weißkirchen an der Traun", "WW Goldwörth"),
        ("Holzhausen", "WW Goldwörth"),
        # WW Scharlinz
        ("Asten", "WW Scharlinz"), ("Enns", "WW Scharlinz"),
        ("Ennsdorf", "WW Scharlinz"), ("St. Pantaleon-Erla", "WW Scharlinz"),
        # WW Plesching / WW Heilham
        ("Steyregg", "WW Plesching"), ("Gramastetten", "WW Heilham"),
        ("Puchenau", "WW Heilham")]:
    add(nm, "Groundwater", "low",
        "LINZ AG Wasser-ABC, table \"Zuordnung Wasserwerk - Umlandgemeinden\": the "
        "municipality is supplied by " + ww + "; LINZ AG states that its drinking water "
        "\"stammt zu 100 Prozent aus dem Grundwasserstrom der Donau sowie der Welser "
        "Heide\" and comes from 27 wells.",
        "LINZ AG Wasser", LINZ_URL, "2026", LINZ_NOTE.format(ww=ww))

# Stockerau wells in the Stockerauer Au, and the four municipalities it supplies.
STO_URL = ("https://www.noen.at/korneuburg/erhoehung-vier-gemeinden-muessen-fuers-"
           "stockerauer-wasser-mehr-bezahlen-a2520344")
STO_EV = ("NÖN, on the water price of the town's wells: \"Die Stadtgemeinde Stockerau "
          "liefert das Trinkwasser aus den Brunnen der Au an die Nachbargemeinden "
          "Spillern, Leitzersdorf, Niederhollabrunn und Sierndorf\"; the paper adds "
          "\"Spillern, Leitzersdorf, Niederhollabrunn und Sierndorf beziehen das "
          "Trinkwasser aus der Stockerauer Au\".")
add("Stockerau", "Groundwater", "high", STO_EV,
    "Stadtgemeinde Stockerau / NÖN", STO_URL, "2024",
    "The town draws from its wells in the Stockerauer Au (Danube floodplain); the wells "
    "are licensed as \"Brunnen - Trinkwasser\" with \"Gewässer: Grundwasser\" in the NÖ "
    "Wasserbuch. The same article names Stockerau as supplier of four neighbouring "
    "municipalities.")
for nm in ["Spillern", "Leitzersdorf", "Niederhollabrunn", "Sierndorf"]:
    add(nm, "Groundwater", "low", STO_EV,
        "Stadtgemeinde Stockerau / NÖN", STO_URL, "2024",
        "Utility-level attribution: the municipality buys its water from Stockerau, "
        "which delivers \"aus den Brunnen der Au\"; Stockerau's wells are licensed as "
        "groundwater. Local wells may add a share, so the municipal split is not "
        "published.")

# Gemeindewasserleitungsverband Ternitz und Umgebung (Ternitz, Wimpassing,
# Grafenbach-St. Valentin); Brunnenfeld St. Johann.
TER_URL = ("https://cdn.citiesapps.com/pages/ffff70800c0aac49a063b376/page-file-system/"
           "1759994170368_Energie-undUmweltstrategie.pdf")
TER_EV = ("Stadtgemeinde Ternitz, Energie- und Umweltstrategie 2016: the town is a "
          "shareholder of the Gemeindewasserleitungsverband Ternitz und Umgebung - "
          "\"Verbandsmitglieder sind neben Ternitz noch die Gemeinden Wimpassing und "
          "Grafenbach-St.Valentin\" - and \"Die Wassererschließung erfolgt im Brunnenfeld "
          "St. Johann auf dem insgesamt 6 Grundwasserbrunnen situiert sind\".")
add("Ternitz", "Groundwater", "high", TER_EV,
    "Stadtgemeinde Ternitz / GWLV Ternitz und Umgebung", TER_URL, "2016",
    "\"Praktisch 100 Prozent aller Haushalte werden über den "
    "Gemeindewasserleitungsverband mit einwandfreiem Trinkwasser versorgt\"; six "
    "groundwater wells in the Brunnenfeld St. Johann.")
for nm in ["Wimpassing im Schwarzatale", "Grafenbach-St. Valentin"]:
    add(nm, "Groundwater", "low", TER_EV,
        "Stadtgemeinde Ternitz / GWLV Ternitz und Umgebung", TER_URL, "2016",
        "Utility-level attribution: member municipality of the "
        "Gemeindewasserleitungsverband Ternitz und Umgebung, whose water comes from six "
        "groundwater wells in the Brunnenfeld St. Johann; no municipality-specific share "
        "published.")

# --- Towns with their own utility statement -------------------------------
add("Feldkirch", "Groundwater", "high",
    "Stadtwerke Feldkirch, Wassergewinnung: \"Feldkirch kann dabei auf die beiden Quellen "
    "im Saminatal sowie das Grundwasser im Frastanzer Ried zurückgreifen\"; \"Die "
    "Stadtwerke Feldkirch beziehen etwa die Hälfte des Feldkircher Wasserbedarfs aus dem "
    "Quellvorkommen im Saminatal.\" The rest comes from the Felsenau and Frastanzer Ried "
    "groundwater wells (three vertical filter wells; horizontal filter well).",
    "Stadtwerke Feldkirch",
    "https://www.stadtwerke-feldkirch.at/unsere-bereiche/wasser/woher-kommt-das-wasser-fuer-feldkirch",
    "2026", "Springs (Goppa, Falleck) plus groundwater wells; no surface-water intake.")

add("Mödling", "Groundwater", "high",
    "Stadtgemeinde Mödling, Wassergewinnung: \"Die Wassergewinnung der Stadt Mödling "
    "erfolgt aus folgenden Anlagen: Horizontalfilterbrunnen Moosbrunn "
    "(Aktivkohlefilteranlage), Pumpwerk Mödling (3 Brunnen), Tiefbrunnen Meiereiwiese "
    "(246 m), Schrägbohrung Anningerquellen\"; \"Die Wasserentnahme erfolgt aus einer "
    "Quelle und fünf Tiefbrunnen.\"",
    "Stadtgemeinde Mödling",
    "https://www.moedling.at/Wassergewinnung_-Bedarf_und_-Verteilung", "2026",
    "Five wells plus one spring (Anninger adit); the Moosbrunn well taps the "
    "Mitterndorfer Senke aquifer.")

add("Schwechat", "Groundwater", "high",
    "Stadtgemeinde Schwechat, Wasserwerte: \"Das Trinkwasser der Stadtgemeinde Schwechat "
    "stammt aus einem Horizontalfilterbrunnen und drei Tiefbrunnen in der Mannswörther "
    "Au, einem Natura 2000 Naturschutzgebiet bzw. dem Nationalpark Donauauen.\"",
    "Stadtgemeinde Schwechat", "https://www.schwechat.gv.at/Wasserwerte", "2026",
    "Wells in the Danube floodplain; the page does not call it bank filtration, so the "
    "row stays groundwater. The wells supply Schwechat and its cadastral communes "
    "Rannersdorf, Kledering and Mannswörth.")

add("Braunau am Inn", "Groundwater", "high",
    "Stadtgemeinde Braunau am Inn, Wasserversorgung: \"Das Braunauer Trinkwasser wird im "
    "Ranneybrunnen im Lachforst gefasst, in zwei Hochbehältern mit insgesamt ca. 5.000 m³ "
    "Speichervolumen gespeichert und von dort ins Netz abgegeben. Die Notversorgung wird "
    "durch den Brunnen III im Weilhartsforst und dem Brunnen Lach im Lachforst "
    "sichergestellt.\"",
    "Stadtgemeinde Braunau am Inn", "http://braunau.at/Wasserversorgung", "2026",
    "The intake is a Ranney (horizontal collector) well in the Lachforst; the page names "
    "no surface water and does not call it bank filtration. The second well is emergency "
    "supply only.")

add("Tulln an der Donau", "Groundwater", "high",
    "Stadtgemeinde Tulln, Wasserwerke: \"Das Tullner Trinkwasser wird aus drei "
    "Brunnenfeldern nördlich und südlich der Donau gewonnen und über zwei Wasserwerke in "
    "die Leitungen der gesamten Stadtgemeinde gespeist.\" The Trinkwasserbefund names the "
    "four horizontal filter wells (Brunnen 1-5) of the WVA Tulln.",
    "Stadtgemeinde Tulln an der Donau",
    "https://www.tulln.at/rathaus-buergerservice/staedtische-einrichtungen/wasserwerke",
    "2026", "Wells in and beside the Donauauen; the council's own inspection report "
            "describes horizontal filter wells, not river-water abstraction.")

add("Perchtoldsdorf", "Groundwater", "high",
    "Marktgemeinde Perchtoldsdorf: \"Schon seit 1907 verfügt Perchtoldsdorf über eine "
    "autarke Wasserversorgung mit derzeit acht Brunnen. Das hochwertige Wasser wird aus "
    "Tiefen bis zu 120 Meter gefördert und die örtlichen Haushalte werden so jährlich mit "
    "1,2 Millionen Kubikmetern hochqualitativem Tiefquellwasser versorgt.\"",
    "Marktgemeinde Perchtoldsdorf",
    "https://www.perchtoldsdorf.at/Neue_Brunnen_fuer_Zukunft_der_Trinkwasserversorgung",
    "2023", "Eight deep wells (Tiefquellwasser) plus springs in the Kaltenleutgebental; "
            "the town is not a member of any water association.")

add("Wörgl", "Groundwater", "high",
    "Stadtwerke Wörgl, Wörgler Wasserqualität: \"unser Trinkwasser wird zu 100 % aus "
    "Grund- und Quellwasser bezogen\". The town's own news page gives the split as 60 % "
    "groundwater and 40 % spring water.",
    "Stadtwerke Wörgl GmbH",
    "https://www.stww.at/wasser-abwasser/woergler-wasserqualitaet", "2026",
    "Springs (Sonnberg, Oberau, Pinnersdorf) plus the Lahntal deep wells; both are "
    "groundwater. Split from https://www.woergl.at/aktuelles/news/"
    "buergermeisterinnen_aus_ganz_tirol_tagten_in_woergl (2013).")

add("Bad Ischl", "Groundwater", "medium",
    "Oberösterreichische Nachrichten on the 2026 drought: \"Mitten im trockenen Sommer "
    "fiel eines der beiden Standbeine der Trinkwasserversorgung weg. Die Wildensteinquelle "
    "führte so wenig Wasser, dass sie aus Sorge um die Wasserqualität außer Betrieb "
    "genommen werden musste. Übrig blieb die Haidenquelle.\" A new deep well was added in "
    "2026.",
    "Stadtgemeinde Bad Ischl / OÖN",
    "https://www.nachrichten.at/oberoesterreich/die-hitze-ist-weg-aber-die-trockenheit-ist-geblieben;art4,4208796",
    "2026", "Two spring catchments supply the town; the additional intake opened in 2026 "
            "is a deep well. Springs count as groundwater. No municipal page gives a "
            "share.")

add("Feldkirchen in Kärnten", "Groundwater", "medium",
    "Fachartikel on the town's pipe renewal: \"Feldkirchen verfügt über ein großes Arsenal "
    "an Versorgungsquellen - mit 17 Pumpstationen, zehn Quellen und einem Tiefbrunnen "
    "sowie 15 Hochbehältern mit einem Volumen von 3.500 m³ werden 4.000 Hausanschlüsse "
    "über ein 230 km langes Leitungsnetz versorgt.\"",
    "Stadtgemeinde Feldkirchen in Kärnten (eadips)",
    "https://eadips.org/robuste-gussrohre-feldkirchens-trinkwassernetz", "2019",
    "Ten springs and one deep well, both groundwater. In October 2026 the town supplied "
    "all districts from its own springs after a contamination entered via a foreign "
    "feed (meinbezirk).")

add("Schwaz", "Groundwater", "high",
    "Stadtwerke Schwaz, Wasser: \"Die Trinkwasserversorgung in der Stadt Schwaz ist in "
    "fünf Zonen eingeteilt, die aus vier Trinkwasserbehältern (Kraken, Pertrach, Schmadl, "
    "Pirchanger) sowie bei Bedarf aus dem Tiefbrunnen gespeist werden\"; inspected are "
    "\"der Grundwasserbrunnen, alle Quellen, die Hochbehälter und die Netzausläufe\". The "
    "utility's magazine: \"Ein Großteil stammt aus naturnahen, hochgelegenen Quellen ... "
    "In den wasserärmeren Wintermonaten ergänzt unser eigener Tiefbrunnen in den Schwazer "
    "Feldern die Versorgung.\"",
    "Stadtwerke Schwaz GmbH", "https://www.stadtwerkeschwaz.at/wasser", "2026",
    "Springs (majority) plus one deep well in the Schwazer Felder; both groundwater.")

add("Hohenems", "Groundwater", "medium",
    "Rechnungshof Vorarlberg, Prüfbericht Stadt Hohenems: \"Die Wasserversorgungsanlage "
    "Hohenems bestand aus einem rd. 170 km langen Leitungsnetz, mehreren Quellfassungen, "
    "Hochbehältern und Pumpwerken ... Die Stadt Hohenems gehörte mit sieben weiteren "
    "Gemeinden dem 1968 gegründeten 'Trinkwasserverband Rheintal' an. Diese Mitgliedschaft "
    "diente - soweit eine Eigenversorgung nicht ausreichen sollte - der "
    "Zusatzwasserversorgung.\"",
    "Rechnungshof Vorarlberg",
    "https://agi-imc.de/VLR/vlr_gov.nsf/0/DB77031A8BFC73BBC12578CD0038CE4E/$FILE/942011.pdf",
    "2011", "Spring catchments plus supplementary Rhine-valley groundwater from the "
            "Trinkwasserverband Rheintal; both groundwater. The report gives no share.")

add("Wals-Siezenheim", "Groundwater", "high",
    "Rechnungshof, Prüfbericht Vöcklabruck und Wals-Siezenheim: \"In der Gemeinde "
    "Wals-Siezenheim stammte das Trinkwasser für die öffentliche Wasserversorgung zu 10 % "
    "von der auf Gemeindegebiet liegenden Kaserne des BMLVS (Militärisches Servicezentrum "
    "12)\"; the summary speaks of the \"Beimischung von rd. 10 % Brunnenwasser\", the rest "
    "coming from the Wasserverband Salzburger Becken, whose water is pumped from the "
    "Grundwasserwerk Taugl.",
    "Rechnungshof",
    "https://www.rechnungshof.gv.at/rh/home/home/Stadtgemeinde_Voecklabruck_und_Gemeinde_Wals_Siezenheim.pdf",
    "2016", "90 % association water from the Taugl groundwater works (Kuchl) and 10 % "
            "well water of the military service centre; both groundwater.")

add("Spittal an der Drau", "Groundwater", "medium",
    "MeinBezirk on the 2026 drought: \"Während es im Oktober noch 120 Liter waren, liefern "
    "die Quellen der Stadt Spittal derzeit nur mehr 58 Liter Wasser pro Sekunde.\"",
    "Stadtgemeinde Spittal an der Drau / MeinBezirk",
    "https://www.meinbezirk.at/spittal/c-lokales/buergermeister-ruft-zum-wassersparen-auf_a7980319",
    "2026", "The town's supply comes from its springs (Quellen); the 2016 örtliches "
            "Entwicklungskonzept also names groundwater and spring protection areas. No "
            "share published.")

add("Knittelfeld", "Groundwater", "high",
    "Stadtgemeinde Knittelfeld, Stadtmagazin: \"Die Stadtgemeinde bezieht zu je einem "
    "Drittel Grundwasser aus dem Tiefbrunnen in der Nähe der Uitz-Mühle und aus dem "
    "Wasserverbandsbrunnen in Großlobming-Murhof sowie Quellwasser aus der Graden.\"",
    "Stadtgemeinde Knittelfeld",
    "https://knittelfeld.gv.at/fileadmin/stadtmagazin/2022/StadtgemeindeKnittelfeld_Stadtmagazin_04-2022_WEB.pdf",
    "2022", "Two deep wells and one spring; all three are groundwater.")

add("Ried im Innkreis", "Groundwater", "high",
    "Energie Ried GmbH: \"Das Trinkwasser zur Versorgung der Einwohner der Stadt Ried wird "
    "zu 2/3 aus dem Förderbrunnen St. Thomas und zu 1/3 aus den 3 Brunnen in Mehrnbach "
    "gewonnen.\"",
    "Energie Ried GmbH", "https://www.energie-ried.at/start/wasser-privat/vorteile-wasser",
    "2026", "Wells only. The same company also supplies parts of Hohenzell, Neuhofen, "
            "Mehrnbach and Tumeltsham, which are not counted here because only part of "
            "each municipality is connected.")

add("Rankweil", "Groundwater", "high",
    "Wassergenossenschaft Rankweil: \"Mit ca. 90% wird der überwiegende Anteil Trinkwasser "
    "vom Hochwuhr bezogen. Bei störungs- und witterungsbedingten Ausfällen der "
    "Wassergewinnungsanlage Hochwuhr wird Trinkwasser aus den Brunnen ins Leitungsnetz "
    "eingespeist.\"",
    "Wassergenossenschaft Rankweil", "https://wasserwerk-rankweil.at/wasser", "2026",
    "90 % from the Hochwuhr spring catchment, the rest from the Tillis and Im Schlatt "
    "groundwater wells; all groundwater.")

add("Brunn am Gebirge", "Groundwater", "medium",
    "Eurofins-Inspektionsbericht for the WVA Brunn am Gebirge (November 2026): \"Die "
    "Quelle (Scheibenbrunnenquelle) bildet einen geringen Eigenversorgungsanteil von unter "
    "5 % des Gesamtbedarfes. Die Hauptversorgung erfolgt durch den Triestingtaler "
    "Wasserleitungsverband (ca. 80 %) und EVN Wasser (ca. 17 %).\"",
    "Marktgemeinde Brunn am Gebirge / Eurofins",
    "https://cdn.citiesapps.com/pages/7abf6a9ed6d8303acfb35a56/page-file-system/1795600652730_Inspektionsberichtv.24.11.2026.pdf",
    "2026", "Both bulk suppliers draw groundwater (WLV Triestingtal: 53 % wells / 47 % "
            "springs; EVN Wasser: 38 well fields); the town's own Scheibenbrunnen spring "
            "adds <5 %.")

add("Hollabrunn", "Groundwater", "high",
    "Stadtwerke Hollabrunn, Wasserwerk: \"Hollabrunn hat als eine der wenigen Gemeinden in "
    "Niederösterreich noch eine eigene Wasserversorgung. Das Trinkwasser wird aus den "
    "unterirdischen Ausläufern der Urdonau über 4 Pumpwerke und direkt in das "
    "Wasserleitungssystem der Gemeinde (ca. 164 km Leitungslänge) gepumpt.\"",
    "Stadtgemeinde Hollabrunn", "https://www.hollabrunn.gv.at/?kat=8305", "2023",
    "Six pump works with wells in the Urdonau gravels; the NÖ Wasserbuch extract for the "
    "town's WVA gives \"GR Grundwasser\". Six cadastral villages are supplied by EVN.")

add("Telfs", "Groundwater", "high",
    "Marktgemeinde Telfs / GemeindeWerke Telfs: \"Das Wasser stammt aus insgesamt 35 "
    "regionalen Quellen.\" A second GWT statement names \"35 Quellen sowie zwei "
    "Trinkwasser-Tiefbrunnen\"; all springs rise at the foot of the Hohe Munde.",
    "GemeindeWerke Telfs (GWT)",
    "https://www.telfs.at/Blauer_Tropfen_bestaetigt_Trinkwasserqualitaet_5", "2026",
    "35 springs plus two deep wells, both groundwater; six supply zones.")

add("Hard", "Groundwater", "medium",
    "Gemeindeverband Wasserwerk Hard-Fußach, Trinkwasserpumpwerk Mittelweiherburg: \"Die "
    "Gemeinden Hard und Fußach haben am 13. Juli 2018 nach langjährigen Arbeiten den "
    "Zugang zu einem neuen Grundwasservorkommen feierlich eröffnet. Aus einem Großbrunnen "
    "in der Nähe der historischen Mittelweiherburg werden bis zu 60 l/s Trinkwasser "
    "gefördert ... Von dort speisen es konstant regelnde Netzpumpen ins Ortsnetz von Hard "
    "ein. Dieses verteilt das Trinkwasser im gesamten Ortsgebiet und gibt im Bereich der "
    "Rheinbrücke das Wasser nach Fußach ab.\"",
    "Gemeindeverband Wasserwerk Hard-Fußach",
    "https://www.rgpzt.at/projekte/mittelweiherburg", "2018",
    "Utility-level attribution: the joint waterworks of Hard and Fußach; groundwater "
    "from a large-diameter well at the Mittelweiherburg. Hard also has spring catchments "
    "of its own, which are likewise groundwater.")

add("Fußach", "Groundwater", "low",
    "Gemeindeverband Wasserwerk Hard-Fußach: the new Mittelweiherburg works pumps \"aus "
    "einem Großbrunnen ... bis zu 60 l/s Trinkwasser\" from a \"Grundwasservorkommen\" and "
    "the Hard network \"gibt im Bereich der Rheinbrücke das Wasser nach Fußach ab\".",
    "Gemeindeverband Wasserwerk Hard-Fußach",
    "https://www.rgpzt.at/projekte/mittelweiherburg", "2018",
    "Utility-level attribution: Fußach is supplied from the joint Hard-Fußach groundwater "
    "works; no municipality-specific share published.")

add("Korneuburg", "Groundwater", "high",
    "NÖ Wasserbuch extract, \"WVA Korneuburg KO-1422\": \"Typ: Versorgungsanlage - "
    "Trinkwasser\"; the works draw from the wells Bernoldau (Brunnen 5, 5.1, 5.2) in the "
    "Hofau north of the Danube, \"Brunnboden\" and Brunnen III; \"Gewässer: GR "
    "Grundwasser\".",
    "Stadtgemeinde Korneuburg / WIS Niederösterreich (Wasserbuch)",
    "https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=N2564300R3", "2026",
    "Well field in the Hofau; the waterbook names groundwater as the water body. The BMLUK "
    "reports the works supply about 20,000 people including Leobendorf.")

add("Leobendorf", "Groundwater", "low",
    "BMLUK on the new Korneuburg reservoir: the works of the Stadtgemeinde Korneuburg "
    "supply \"rund 20.000 Personen, nicht nur die eigene Wohnbevölkerung von mehr als "
    "13.500 Einwohnern, sondern auch zahlreiche Gewerbebetriebe und die Marktgemeinde "
    "Leobendorf\"; the NÖ Wasserbuch extract shows the Korneuburg works \"liefert Wasser "
    "an WVA Leobendorf, Oberrohrbach\" and \"WVA Leobendorf, Unterrohrbach\".",
    "BMLUK / Stadtgemeinde Korneuburg",
    "https://www.bmluk.gv.at/themen/wasser/foerderungen/eroeffnung-hochbehaelter-trinkwasserversorgung-korneuburg.html",
    "2024", "Utility-level attribution: Leobendorf is supplied by Korneuburg's groundwater "
            "wells in the Hofau; no municipality-specific share published.")


# ---------------------------------------------------------------------------
# 4. Fourth pass, 2026-12-10: EVN Wasser district lists, the Salzburg and
#    Carinthian regional suppliers, and a few large towns' own waterworks
# ---------------------------------------------------------------------------
# EVN Wasser's district lists (NÖN / MeinBezirk, July 2025) name each
# municipality as directly, indirectly (to the municipal boundary) or partly
# supplied, and state that the water comes "vorwiegend" from named well fields.
# A well field is groundwater. Rows are utility-level and marked low.

EVN_HOLL_URL = ("https://www.noen.at/hollabrunn/evn-wasser-sicher-versorgt-so-kommt-das-"
                "trinkwasser-in-den-bezirk-hollabrunn-a376858")
EVN_HOLL_EV = ("EVN Wasser: \"Im Bezirk Hollabrunn versorgt EVN Wasser rund 46.300 Einwohner "
               "mit Trinkwasser. Dieses stammt vorwiegend aus den Brunnenfeldern Mollersdorf, "
               "Palt, Grunddorf-Donaudorf und Zwentendorf an der Zaya.\" The district list names "
               "the municipality as directly, indirectly (to the municipal boundary) or partly "
               "supplied.")
for nm, deg in [
        ("Göllersdorf", "directly supplied to the household"),
        ("Hadres", "directly supplied to the household"),
        ("Haugsdorf", "directly supplied to the household"),
        ("Retzbach", "directly supplied to the household"),
        ("Seefeld-Kadolz", "directly supplied to the household"),
        ("Alberndorf im Pulkautal", "indirectly supplied to the municipal boundary"),
        ("Grabern", "indirectly supplied to the municipal boundary"),
        ("Guntersdorf", "indirectly supplied to the municipal boundary"),
        ("Heldenberg", "indirectly supplied to the municipal boundary"),
        ("Hohenwarth-Mühlbach a.M.", "indirectly supplied to the municipal boundary"),
        ("Mailberg", "indirectly supplied to the municipal boundary"),
        ("Nappersdorf-Kammersdorf", "indirectly supplied to the municipal boundary"),
        ("Pernersdorf", "indirectly supplied to the municipal boundary"),
        ("Pulkau", "indirectly supplied to the municipal boundary"),
        ("Ravelsbach", "indirectly supplied to the municipal boundary"),
        ("Sitzendorf an der Schmida", "indirectly supplied to the municipal boundary"),
        ("Wullersdorf", "indirectly supplied to the municipal boundary"),
        ("Zellerndorf", "indirectly supplied to the municipal boundary"),
        ("Ziersdorf", "indirectly supplied to the municipal boundary"),
        ("Maissau", "partly supplied"),
        ("Retz", "partly supplied"),
        ("Schrattenthal", "partly supplied")]:
    add(nm, "Groundwater", "low", EVN_HOLL_EV,
        "EVN Wasser (NÖN district list)", EVN_HOLL_URL, "2025",
        "utility-level: EVN Wasser supplies the municipality from its well fields (%s); "
        "no municipality-specific share published." % deg)

EVN_MOED_URL = ("https://www.noen.at/moedling/lebensnotwendig-viele-raedchen-sichern-"
                "trinkwasser-im-bezirk-moedling-a384968")
EVN_MOED_EV = ("EVN Wasser: \"Im Bezirk Mödling versorgt EVN Wasser rund 65.700 Einwohnerinnen "
               "und Einwohner mit Trinkwasser; das stammt vorwiegend aus dem Brunnenfeld "
               "Wienerherberg.\" Gießhübl is supplied to the household; Achau, Biedermannsdorf, "
               "Maria Enzersdorf and Wiener Neudorf are listed as indirectly supplied, to the "
               "municipal boundary.")
add("Gießhübl", "Groundwater", "low", EVN_MOED_EV,
    "EVN Wasser (NÖN district list)", EVN_MOED_URL, "2025",
    "utility-level: EVN Wasser supplies the municipality directly from the Wienerherberg "
    "well field; no municipality-specific share published.")
for nm in ["Achau", "Biedermannsdorf", "Maria Enzersdorf", "Wiener Neudorf"]:
    add(nm, "Groundwater", "low", EVN_MOED_EV,
        "EVN Wasser (NÖN district list)", EVN_MOED_URL, "2025",
        "utility-level: EVN Wasser supplies the municipality indirectly, to the municipal "
        "boundary, from the Wienerherberg well field; no municipality-specific share published.")

EVN_HORN_URL = ("https://www.meinbezirk.at/horn/c-lokales/so-sieht-die-"
                "trinkwasserversorgung-im-bezirk-horn-aus_a7473778")
EVN_HORN_EV = ("EVN Wasser: \"Im Bezirk Horn versorgt EVN Wasser rund 10.800 Einwohnerinnen und "
               "Einwohner mit Trinkwasser. Das Trinkwasser stammt vorwiegend aus den "
               "Brunnenfeldern Mollersdorf, Palt und Grunddorf-Donaudorf.\" The district list "
               "names the municipality as directly, indirectly (to the municipal boundary) or "
               "partly supplied.")
for nm, deg in [
        ("Langau", "directly supplied to the household"),
        ("Drosendorf-Zissersdorf", "indirectly supplied to the municipal boundary, and partly supplied"),
        ("Eggenburg", "indirectly supplied to the municipal boundary, and partly supplied"),
        ("Röschitz", "indirectly supplied to the municipal boundary"),
        ("Sigmundsherberg", "indirectly supplied to the municipal boundary"),
        ("Straning-Grafenberg", "indirectly supplied to the municipal boundary, and partly supplied"),
        ("Weitersfeld", "indirectly supplied to the municipal boundary"),
        ("Geras", "partly supplied"),
        ("Meiseldorf", "partly supplied")]:
    add(nm, "Groundwater", "low", EVN_HORN_EV,
        "EVN Wasser (MeinBezirk district list)", EVN_HORN_URL, "2025",
        "utility-level: EVN Wasser supplies the municipality from its well fields (%s); "
        "no municipality-specific share published." % deg)

EVN_ZWETTL_URL = ("https://www.meinbezirk.at/zwettl/c-wirtschaft/wasserversorgung-im-bezirk-"
                  "zwettl_a7482013")
EVN_ZWETTL_EV = ("EVN Wasser: \"Im Bezirk Zwettl versorgt EVN Wasser rund 15.300 Einwohnerinnen "
                 "und Einwohner mit Trinkwasser. Das Trinkwasser stammt vorwiegend aus dem "
                 "Brunnenfeld Unterlembach.\" The district list names the municipality as "
                 "indirectly supplied, to the municipal boundary.")
for nm in ["Echsenbach", "Göpfritz an der Wild", "Schwarzenau", "Schweiggers"]:
    add(nm, "Groundwater", "low", EVN_ZWETTL_EV,
        "EVN Wasser (MeinBezirk district list)", EVN_ZWETTL_URL, "2025",
        "utility-level: EVN Wasser supplies the municipality indirectly, to the municipal "
        "boundary, from the Unterlembach well field; no municipality-specific share published.")
add("Zwettl-Niederösterreich", "Groundwater", "low", EVN_ZWETTL_EV,
    "EVN Wasser (MeinBezirk district list)", EVN_ZWETTL_URL, "2025",
    "utility-level: EVN Wasser supplies the municipality indirectly, to the municipal "
    "boundary; the list names Zwettl (Rieggers) as directly supplied to the household and "
    "Zwettl (Friedersbach) as supplied on demand. No municipality-specific share published.")

# Wasserverband Salzburger Becken: Land Salzburg's public water register lists the
# member municipalities and the water right behind the "Wasserschiene": the Taugl
# vertical filter well (groundwater). The register's "liefert Wasser an" list also
# names plants of municipalities that receive Taugl water.
WSB_URL = ("https://service.salzburg.gv.at/wisonline/wbo_wb_auszug.aspx?ANL_ID=A3581875")
WSB_MEMBER_EV = ("Land Salzburg Wasserbuch, Wasserverband Salzburger Becken: \"Brunnen Taugl "
                 "... Typ: Brunnen - Vertikalfilterbrunnen ... Teil von: TWA WV Salzburger "
                 "Becken\"; the plant's member list names the municipality, and the water right "
                 "is the Taugl well. The Wasserbuch describes the scheme as the Taugl "
                 "groundwater works and water main.")
for nm in ["Anthering", "Bergheim", "Bürmoos", "Elsbethen", "Seeham", "Sankt Koloman",
           "Obertrum am See"]:
    add(nm, "Groundwater", "medium", WSB_MEMBER_EV,
        "Land Salzburg Wasserbuch (Wasserverband Salzburger Becken)", WSB_URL, "2026",
        "utility-level: member municipality of the Wasserverband Salzburger Becken; water "
        "from the Taugl vertical filter well (groundwater). No municipality-specific share "
        "published.")
WSB_DELIVER_EV = ("Land Salzburg Wasserbuch, Wasserverband Salzburger Becken: the plant's "
                  "\"liefert Wasser an\" list names the municipality's water supply plant; "
                  "the scheme's water right is \"Brunnen Taugl ... Typ: Brunnen - "
                  "Vertikalfilterbrunnen\", the Taugl groundwater works and water main.")
for nm in ["Anif", "Oberalm", "Puch bei Hallein", "Grödig"]:
    add(nm, "Groundwater", "low", WSB_DELIVER_EV,
        "Land Salzburg Wasserbuch (Wasserverband Salzburger Becken)", WSB_URL, "2026",
        "utility-level: the municipality's plant receives water from the Wasserverband "
        "Salzburger Becken (Taugl well, groundwater); it may also have own sources. No "
        "municipality-specific share published.")

# Zentral-Wasserversorgung Hochschwab Süd GmbH (ZWHS): two vertical filter wells in
# the Thörl/St. Ilgen gravel body; the company's supply-area list in the Steirischer
# Wasserversorgungsverband register names the shareholder municipalities.
ZWHS_URL = "https://www.zwhs.at/trinkwasserversorgung/versorgungsanlage/"
ZWHS_LIST = ("https://www.stwv.at/verband/mitglieder/mitglieder-detail/"
             "52-zentral-wasserversorgung-hochschwab-sued-gmbh-bm")
ZWHS_EV = ("Zentral-Wasserversorgung Hochschwab Süd: \"Die Wassergewinnung erfolgt mittels "
           "zweier Vertikalfilterbrunnen\"; the wells stand in the Thörl/St. Ilgen gravel "
           "body, \"ein riesiger Grundwasserkörper\". The company's supply-area list names the "
           "municipality as a shareholder supplied through the ZWHS transport main.")
for nm in ["Frohnleiten", "Pernegg an der Mur", "Tragöß-Sankt Katharein", "Thörl", "Turnau"]:
    add(nm, "Groundwater", "low", ZWHS_EV,
        "Zentral-Wasserversorgung Hochschwab Süd GmbH", ZWHS_URL, "undated",
        "utility-level: shareholder municipality supplied through the ZWHS main; groundwater "
        "from the Thörl/St. Ilgen vertical filter wells. Supply-area list: %s" % ZWHS_LIST)

# Large towns with their own waterworks statement.
add("St. Veit an der Glan", "Groundwater", "high",
    "Stadtgemeinde St. Veit an der Glan, Wasserwerk, plants of the municipal supply: "
    "\"4 Übergabeschächte aus der Wasserschiene Klagenfurt - St. Veit; 2 Pumpwerke der GWVA "
    "St. Veit an der Glan (Tiefbrunnen); 1 Pumpwerk der GWVA Karnberg (Bohrbrunnen)\" - deep "
    "wells and a borehole plus water from the Klagenfurt-St. Veit main.",
    "Stadtgemeinde St. Veit an der Glan, Wasserwerk",
    "https://stveit.com/unser-rathaus/stadtverwaltung/wasserwerk", "undated",
    "Own deep wells (Tiefbrunnen) and a borehole (Bohrbrunnen); the rest comes from the "
    "Klagenfurt-St. Veit water main. All sources are groundwater.")

add("Lienz", "Groundwater", "high",
    "Waterworks anniversary publication of the Stadt Lienz: \"Über 70 Quellen, ein neuer "
    "Tiefbrunnen\"; the water is caught in three spring areas (Bannberg, Schlossberg, "
    "Quellen Thurn) and supplemented by the Lienz Süd deep well.",
    "Stadtwerke Lienz / Stadtgemeinde Lienz",
    "https://lienz.gv.at/images/pdf/Wasserwerk_Lienz_Festschrift.pdf", "2007",
    "Springs count as groundwater; a deep well supplements them.")

add("Grafenegg", "Groundwater", "low",
    "Wasserverband Wagram: \"Der Wasserverband Wagram besteht aus den drei Mitgliedsgemeinden "
    "Fels am Wagram, Grafenwörth und Grafenegg. Die Sitzgemeinde ist die Marktgemeinde Fels "
    "am Wagram. Der Wasserverband Wagram betreut ... das Transportleitungsnetz vom "
    "Brunnenfeld Grunddorf/Donaudorf bis jeweils zu den einzelnen Wohnorten in den drei "
    "Mitgliedsgemeinden.\"",
    "Wasserverband Wagram",
    "https://fels-wagram.at/gemeinde/aktuelles/Informationen/68ec8c2db2dd5df91d8fb4ac",
    "2025", "utility-level: member municipality supplied from the Grunddorf/Donaudorf well "
            "field; no municipality-specific share published.")

add("Altach", "Groundwater", "medium",
    "Gemeinde Altach: \"Die gesamte Versorgung der Gemeinde Altach erfolgt über den "
    "Trinkwasserverband Rheintal.\" The association's water is caught at the Rhine dam in "
    "Mäder (\"Quellfassung und Aufbereitung des Trinkwasserverbandes Rheintal befindet sich "
    "am Rheindamm in Mäder\"); Mäder's page names the three groundwater wells.",
    "Gemeinde Altach / Trinkwasserverband Rheintal",
    "https://altach.at/leben-in-altach/altach-entdecken/altach-damals-und-heute/"
    "58-trinkwasserverband-rheintal/", "2022",
    "Whole municipality supplied by the association; its water comes from the Rhine foreland "
    "wells at Mäder (groundwater).")

add("Mäder", "Groundwater", "high",
    "Gemeinde Mäder: \"Die Gemeinde Mäder bezieht das gesamte Trinkwasser vom "
    "Trinkwasserverband.\" The association's water is taken in the Rhine foreland in Mäder; "
    "samples are taken \"in den drei Grundwasserbrunnen\".",
    "Gemeinde Mäder / Trinkwasserverband Rheintal",
    "https://maeder.at/standort/netzwerke-kooperationen/trinkwasserverband-rheintal/",
    "2022", "Whole municipality supplied by the association's three groundwater wells.")


# ---------------------------------------------------------------------------
# 5. Fifth pass (2026-12-10): EVN Wasser's own pages for its nature-filter
#    plants, which name the municipalities each well field supplies, and one
#    utility statement for each of the largest remaining towns.
# ---------------------------------------------------------------------------
EVN_WELLS = ("EVN Wasser draws its water from wells: \"Jährlich werden rund 32 Millionen m³ "
             "quellfrisches Trinkwasser aus 38 Brunnenfeldern mit 100 Brunnen gefördert\" "
             "(https://www.evn.at/home/wasser/informationen-trinkwasserverordnung).")

EVN_NOTE = ("utility-level: EVN Wasser names the municipality as supplied from this well "
            "field; no municipality-specific share is published, and local wells may add a "
            "small share.")

add("Bockfließ", "Groundwater", "low",
    "EVN Wasser, Naturfilteranlage Obersiebenbrunn: \"Das weiche Wasser bietet also "
    "entscheidende Vorteile, von denen durch die Naturfilteranlage Obersiebenbrunn folgende "
    "Gemeinden profitieren\"; the list of \"direkt versorgte Gemeinden\" (supplied right into "
    "the household) includes \"Wendlingerhof (Bockfließ)\". The plant filters the water of the "
    "Obersiebenbrunn well field. " + EVN_WELLS,
    "EVN Wasser (Naturfilteranlagen)",
    "https://www.evn.at/home/presse/naturfilteranlage-obersiebenbrunn-feiert-10-geburtstag",
    "2025", EVN_NOTE + " Listed through its part Wendlingerhof.")

add("Groß-Enzersdorf", "Groundwater", "low",
    "EVN Wasser, Naturfilteranlage Obersiebenbrunn: the \"vollversorgte Gemeinden\" (fully "
    "supplied municipalities) of the plant include Groß-Enzersdorf. The plant filters the "
    "water of the Obersiebenbrunn well field. " + EVN_WELLS,
    "EVN Wasser (Naturfilteranlagen)",
    "https://www.evn.at/home/presse/naturfilteranlage-obersiebenbrunn-feiert-10-geburtstag",
    "2025", EVN_NOTE)

add("Gänserndorf", "Groundwater", "low",
    "EVN Wasser, Naturfilteranlage Obersiebenbrunn: Gänserndorf is one of the "
    "\"teilversorgte Gemeinden\" (partly supplied municipalities) of the plant, whose water "
    "comes from the Obersiebenbrunn well field. " + EVN_WELLS,
    "EVN Wasser (Naturfilteranlagen)",
    "https://www.evn.at/home/presse/naturfilteranlage-obersiebenbrunn-feiert-10-geburtstag",
    "2025", EVN_NOTE + " Only partly supplied; the rest of the town is not covered by this "
                       "statement.")

add("Schönkirchen-Reyersdorf", "Groundwater", "low",
    "EVN Wasser, Naturfilteranlage Obersiebenbrunn: Schönkirchen-Reyersdorf is one of the "
    "\"teilversorgte Gemeinden\" (partly supplied municipalities) of the plant, whose water "
    "comes from the Obersiebenbrunn well field. " + EVN_WELLS,
    "EVN Wasser (Naturfilteranlagen)",
    "https://www.evn.at/home/presse/naturfilteranlage-obersiebenbrunn-feiert-10-geburtstag",
    "2025", EVN_NOTE + " Only partly supplied; the rest of the municipality is not covered by "
                       "this statement.")

# EVN Wasser, Naturfilteranlage Drösing: "Von der Naturfilteranlage Drösing profitieren die
# Gemeinden Altlichtenwarth, Bernhardsthal, Drösing, Dürnkrut, Großkrut, Hausbrunn,
# Jedenspeigen, Neusiedl/Zaya, Palterndorf-Dobermannsdorf, Ringelsdorf-Niederabsdorf und
# Schrattenberg"; the plant softens "das kalkreiche Grundwasser des Weinviertels".
add("Altlichtenwarth", "Groundwater", "low",
    "EVN Wasser, 10 years of the Drösing nature-filter plant: \"Von der Naturfilteranlage "
    "Drösing profitieren die Gemeinden Altlichtenwarth, Bernhardsthal, Drösing, Dürnkrut, "
    "Großkrut, Hausbrunn, Jedenspeigen, Neusiedl/Zaya, Palterndorf-Dobermannsdorf, "
    "Ringelsdorf-Niederabsdorf und Schrattenberg\"; the plant treats \"das kalkreiche "
    "Grundwasser des Weinviertels\" (the calcareous groundwater of the Weinviertel).",
    "EVN Wasser (Naturfilteranlagen)",
    "https://www.evn.at/home/presse/uber-10-jahre-naturfilteranlage-drosing", "2026",
    EVN_NOTE)

for _n in ("Bernhardsthal", "Großkrut", "Hausbrunn", "Neusiedl an der Zaya",
           "Ringelsdorf-Niederabsdorf", "Schrattenberg"):
    add(_n, "Groundwater", "low",
        "EVN Wasser, 10 years of the Drösing nature-filter plant: \"Von der Naturfilteranlage "
        "Drösing profitieren die Gemeinden Altlichtenwarth, Bernhardsthal, Drösing, Dürnkrut, "
        "Großkrut, Hausbrunn, Jedenspeigen, Neusiedl/Zaya, Palterndorf-Dobermannsdorf, "
        "Ringelsdorf-Niederabsdorf und Schrattenberg\"; the plant treats \"das kalkreiche "
        "Grundwasser des Weinviertels\" (the calcareous groundwater of the Weinviertel).",
        "EVN Wasser (Naturfilteranlagen)",
        "https://www.evn.at/home/presse/uber-10-jahre-naturfilteranlage-drosing", "2026",
        EVN_NOTE)

# EVN Wasser, opening of the eighth nature-filter plant at the Reisenberg well field:
# "Rund 20.000 Einwohnerinnen und Einwohner in sieben Gemeinden werden ab sofort mit deutlich
# weicherem Wasser versorgt."
REISENBERG_EV = ("EVN Wasser, opening of the eighth nature-filter plant: \"Am Brunnenfeld "
                 "Reisenberg eröffnete die EVN ihre achte Naturfilteranlage ... Rund 20.000 "
                 "Einwohnerinnen und Einwohner in sieben Gemeinden werden ab sofort mit "
                 "deutlich weicherem Wasser versorgt\"; the seven municipalities listed are "
                 "Reisenberg, Enzersdorf an der Fischa, Götzendorf, Mitterndorf an der Fischa, "
                 "Seibersdorf, Sommerein and Trautmannsdorf an der Leitha. The plant filters "
                 "water from the Reisenberg well field. " + EVN_WELLS)

for _n in ("Reisenberg", "Seibersdorf", "Mitterndorf an der Fischa",
           "Götzendorf an der Leitha", "Enzersdorf an der Fischa",
           "Trautmannsdorf an der Leitha", "Sommerein"):
    add(_n, "Groundwater", "low", REISENBERG_EV,
        "EVN Wasser (Naturfilteranlagen)",
        "https://www.evn.at/home/presse/evn-eroffnet-achte-naturfilteranlage-in-reisenberg",
        "2026", EVN_NOTE)

# EVN Wasser, Naturfilteranlage Bisamberg (read on the archived copy; the live page now
# returns 404): "Folgende Gemeinden profitieren von der Inbetriebnahme der Naturfilteranlage
# Bisamberg"; the plant stands at the Bisamberg well field.
BISAMBERG_EV = ("EVN Wasser, Naturfilteranlage Bisamberg: \"Folgende Gemeinden profitieren "
                "von der Inbetriebnahme der Naturfilteranlage Bisamberg:\" - the list names the "
                "municipality; the plant was built \"am Brunnenfeld Bisamberg\" (at the "
                "Bisamberg well field) for the Rußbachtal supply system. " + EVN_WELLS)
BISAMBERG_NOTE = (EVN_NOTE + " Read on the Internet Archive copy of 2026-02-13; EVN's live "
                  "page /home/wasser/aktuelles/nfa-bisamberg returned 404 when re-checked on "
                  "2026-12-10.")

for _n in ("Bisamberg", "Enzersfeld im Weinviertel", "Ernstbrunn", "Großebersdorf",
           "Großmugl", "Großrußbach", "Hagenbrunn", "Harmannsdorf", "Hochleithen", "Kreuttal",
           "Kreuzstetten", "Ladendorf", "Niederleis", "Stetten",
           "Ulrichskirchen-Schleinbach", "Wolkersdorf im Weinviertel"):
    add(_n, "Groundwater", "low", BISAMBERG_EV,
        "EVN Wasser (Naturfilteranlagen)",
        "http://web.archive.org/web/20260213045618/https://www.evn.at/home/wasser/aktuelles/"
        "nfa-bisamberg", "2023", BISAMBERG_NOTE)

add("Feldbach", "Groundwater", "high",
    "Stadtgemeinde Feldbach, town newspaper September 2022: \"Die Wasserversorgung der "
    "Stadtgemeinde Feldbach wird derzeit aus vier Brunnen gespeist: 'Mühldorf 2' (Tiefe 55 m, "
    "Entnahme 5 l/sec), 'Mühldorf 3' (Tiefe 104 m), 'Sportplatz 4' (Tiefe 89 m) und "
    "Zehenthofer-Brunnen (Tiefe 110 m)\"; the outer villages Auersbach, Gossendorf, "
    "Leitersdorf and Mühldorf are supplied with \"Trinkwasser der Wasserversorgung "
    "Vulkanland\", which also draws groundwater.",
    "Stadtgemeinde Feldbach",
    "https://feldbach.gv.at/wp-content/uploads2022/FB-Zeitung-2022-September-DRUCK-Web1.pdf",
    "2022", "Four deep wells for the main town (Feldbach, Gniebing-Weißenbach, Raabau); the "
            "other village parts come from the Vulkanland water association, whose water is "
            "groundwater.")

add("Weiz", "Groundwater", "high",
    "Stadtgemeinde Weiz: \"Zusammen mit der 'Paarquelle' (20 l/s) verfügt das Wasserwerk der "
    "Stadt Weiz über eine behördlich genehmigte Konsensmenge von 125 l/s\"; the water is "
    "filtered \"aus dem Wasser der 'Baumühlquelle'\" (105 l/s) - two spring catchments supply "
    "the town. Springs count as groundwater.",
    "Stadtgemeinde Weiz",
    "https://kommunal-impuls.at/sites/default/files/2019-06/Pressemitteilung_Stadt_Weiz.pdf",
    "2019", "Two springs (Baumühlquelle, Paarquelle); springs count as groundwater. Weiz also "
            "passes water on to the Oberes Raabtal association.")

add("Gleisdorf", "Groundwater", "low",
    "Stadtgemeinde Weiz: the water of its two springs is used to supply \"die Stadt Weiz "
    "selbst sowie der Wasserverband Oberes Raabtal (Gleisdorf, Albersdorf-Prebuch, "
    "St.Ruprecht/R., Mitterdorf)\" with drinking water. Springs count as groundwater.",
    "Stadtgemeinde Weiz",
    "https://kommunal-impuls.at/sites/default/files/2019-06/Pressemitteilung_Stadt_Weiz.pdf",
    "2019", "utility-level: the municipality is named as a member of the Oberes Raabtal "
            "association supplied from Weiz's springs; the town may also run its own sources.")

add("Götzis", "Groundwater", "high",
    "Marktgemeinde Götzis, Wasserwerk: \"Heute wird der Großteil des Trinkwassers für die "
    "Marktgemeinde aus dem Grundwasser im Mösle gewonnen. Das Pumpwerk liefert täglich rd. "
    "1.250 m³ Wasser\"; the springs (Örfla, Götzner Moos, Stieg) add smaller volumes.",
    "Marktgemeinde Götzis", "https://goetzis.at/standort/bauen-sanieren/wasseranschluss",
    "2026", "Majority from the Mösle groundwater works (the source says \"der Großteil\"); "
            "the Trinkwasserverband Rheintal is kept for emergencies only.")

add("Deutschlandsberg", "Groundwater", "high",
    "Wasserbuch Steiermark, plant extract of the Stadtgemeinde Deutschlandsberg: \"Gewässer: "
    "Hauptgewässer: Quellwasser\"; the water \"kommt von Wasserverband Koralm 3/933, "
    "Wasserverband Stainztal 3/1395\", and the note reads \"Versorgung mit Trink- und "
    "Nutzwasser mit Wasserbezug aus dem Wassernetzwerk Weststeiermark (WV Koralm, WV "
    "Stainztal)\". Spring water counts as groundwater.",
    "Land Steiermark, Wasserbuch (WIS)",
    "https://wis.stmk.gv.at/wisonlineext/wbo_wb_auszug.aspx?ANL_ID=M10596602", "2026",
    "Spring water (Quellwasser) from the Koralm and Stainztal associations; the town's own "
    "Höllbachquelle on the Koralpe feeds the same system.")

add("Mistelbach", "Groundwater", "high",
    "AGES inspection report for the Mistelbach water supply (commissioned by the "
    "Stadtgemeinde): \"Anzahl und Art von Wassergewinnungsstellen: 7 Brunnen (neu Brunnen "
    "Hüttendorf, Brunnen Paasdorf)\" for \"Anzahl der versorgten Einwohner: 11 000\"; the "
    "report describes Bohrbrunnen at the town park, Hörersdorf and Hüttendorf.",
    "Stadtgemeinde Mistelbach / AGES",
    "https://www.mistelbach.at/fileadmin/bilder/vielservice/ARA__Kanal__Wasser/Ages_-_Bericht"
    "_fuer_Auftrag_25020508__WVA_Mistelbach_17.02.2025.pdf", "2025",
    "Seven wells (Bohrbrunnen) supply the municipal network; no surface-water intake.")

add("Zell am See", "Groundwater", "low",
    "Zell am See-Kaprun tourism board, \"Wasser\": \"In Zell am See-Kaprun wird es aus fünf "
    "Quellen aus den Bergen gewonnen\"; \"Die Quelle in Prielau speist sich aus einem "
    "artesischen Brunnen\". Five mountain springs plus an artesian well - both groundwater.",
    "Zell am See-Kaprun Tourismus",
    "https://www.zellamsee-kaprun.com/de/nachhaltigkeit/oekologie/wasser", "undated",
    "utility-level: the region's tourism board describes the supply of Zell am See-Kaprun "
    "(two municipalities); the town's own Stadtwerke page states no source, and the statement "
    "is not municipality-specific.")


add("Sankt Johann im Pongau", "Groundwater", "medium",
    "ORF Salzburg on the town's third drinking-water power station: \"Damit will die "
    "Stadtgemeinde Strom aus den Marbach- und Gemeindequellen gewinnen\" - the town's water "
    "comes from the Marbach spring of the Wasserverband Obere Enns and from its own municipal "
    "springs. Springs count as groundwater.",
    "Stadtgemeinde St. Johann im Pongau / ORF Salzburg",
    "https://salzburg.orf.at/stories/3319216", "2025",
    "Springs only (Marbach spring plus the town's own springs); the article does not give a "
    "share, and it is a news report of the municipality's plan.")

add("Flachau", "Groundwater", "low",
    "Wasserverband Obere Enns (member page): \"Der Wasserverband Obere Enns bezieht das für "
    "die Wasserversorgung benötigte Trinkwasser aus der Marbachquelle am Talausgang des "
    "gleichnamigen Tales\"; the members are listed as \"Eben im Pongau, St. Johann im Pongau, "
    "Flachau, Asfinag\". A spring, so groundwater.",
    "Wasserverband Obere Enns / Gemeinde Flachau",
    "https://www.flachau.salzburg.at/Startseite/Trinkwasser/Die_QuelleHerkunft_des_Wassers",
    "undated", "utility-level: the municipality is a member of the association supplied from "
                "the Marbach spring; the share it covers and any own sources are not stated.")

add("Eben im Pongau", "Groundwater", "low",
    "Wasserverband Obere Enns (member page): \"Der Wasserverband Obere Enns bezieht das für "
    "die Wasserversorgung benötigte Trinkwasser aus der Marbachquelle am Talausgang des "
    "gleichnamigen Tales\"; the members are listed as \"Eben im Pongau, St. Johann im Pongau, "
    "Flachau, Asfinag\". A spring, so groundwater.",
    "Wasserverband Obere Enns / Gemeinde Flachau",
    "https://www.flachau.salzburg.at/Startseite/Trinkwasser/Die_QuelleHerkunft_des_Wassers",
    "undated", "utility-level: the municipality is a member of the association supplied from "
                "the Marbach spring; the share it covers and any own sources are not stated.")


# ---------------------------------------------------------------------------
# 6. Sixth pass (2026-12-10): the towns named in the brief, and the
#    Fernwasserverband Mühlviertel's own member list, which names 36 supplied
#    municipalities and the groundwater well fields behind them.
# ---------------------------------------------------------------------------
add("Gratwein-Straßengel", "Groundwater", "medium",
    "Land Steiermark, Wasserbuch extract of the market town's public water supply plant "
    "(water right 6/827): name \"Marktgemeinde Gratwein-Straßengel\", type "
    "\"Versorgungsanlage - Trinkwasser und Nutzwasser\", sparte \"Trinkwasserversorgung von "
    "Gemeinden\"; the intake is a \"Quellgebiet am Nordrand des Frauenkogels, südöstlich der "
    "Kirche; Filterrohrbrunnen ca. 900 m nordwestlich der Kirche in Straßengel\", and the "
    "water body is \"Hauptgewässer: Grundwasser / Nebengewässer: Quellwasser\" (main water: "
    "groundwater, secondary: spring water), 30 l/s.",
    "Land Steiermark, Wasserbuch (WIS)",
    "https://wis.stmk.gv.at/wisonlineext/wbo_wb_auszug.aspx?ANL_ID=M3653731R0", "2026",
    "The extract documents the water right of the market town's supply plant for its "
    "cadastral village Judendorf-Straßengel (spring area on the Frauenkogel plus a filter "
    "tube well); springs and wells are both groundwater. The 2026 ÖEK Erläuterungsbericht is "
    "a scan without a text layer and could not be read, and the older PDF that the search "
    "index quotes returns 404.")

add("Seekirchen am Wallersee", "Groundwater", "medium",
    "Stadtgemeinde Seekirchen, Wasserversorgung: \"Derzeit wird in Seekirchen von drei "
    "unterschiedlichen Versorgungsnetzen Wasser eingespeist: vom Brunnen Riedlwald und den "
    "Quellen in Hipping und Reindlmühle.\" - \"Die Stadtgemeinde Seekirchen versorgt über "
    "einen Tiefbrunnen und ein Quellgebiet 7.500 Personen mit Trinkwasser. Der Rest wird über "
    "Wassergenossenschaften versorgt.\"",
    "Stadtgemeinde Seekirchen am Wallersee",
    "https://www.seekirchen.at/Service_Leistungen/Infrastruktur/Wasserversorgung", "2026",
    "The municipal network draws from a deep well (Brunnen Riedlwald) and the Hipping and "
    "Reindlmühle springs, both groundwater; about 7,500 of the 11,001 inhabitants are on it, "
    "the rest on water cooperatives whose sources are not published.")

add("Lauterach", "Groundwater", "high",
    "Marktgemeinde Lauterach, Wasserwerk: \"Die Marktgemeinde Lauterach bezieht ihr "
    "Trinkwasser aus dem Horizontalfilterbrunnen Unterfeld. Das Grundwasser wird durch "
    "verschiedene Schutzzonen, die besonders strengen Auflagen unterliegen, geschützt.\"",
    "Marktgemeinde Lauterach",
    "https://www.lauterach.at/amt-service/infrastruktur-entsorgung/wasserwerk", "2026",
    "One horizontal filter well in the Unterfeld; the page calls the water groundwater, not "
    "bank filtration, so the row stays groundwater.")

add("Wolfurt", "Groundwater", "high",
    "Marktgemeinde Wolfurt, Wasserwerk: \"Nacht für Nacht werden vom Pumpwerk am Gänsbühel "
    "aus die 5 Hochbehälter mit einem Gesamtfassungsvermögen von 2.400 m³ mit reinem "
    "Grundwasser gefüllt. Der Anschlussgrad der Objekte im Ortsgebiet liegt bei fast 100 %.\"",
    "Marktgemeinde Wolfurt",
    "https://www.wolfurt.at/Wasserwerk", "2026",
    "Pump works at the Gänsbühel fill five reservoirs with groundwater; two protection zones "
    "were bought for the wells.")

add("Laakirchen", "Groundwater", "medium",
    "Stadtgemeinde Laakirchen, Trinkwasserqualität: \"Die Laakirchner Gemeindebrunnen werden "
    "mehrmals jährlich von einer unabhängigen Untersuchungsanstalt ebenso wie das in Verkehr "
    "gebrachte Wasser geprüft.\" The published AGES report is for the \"WVA der Marktgemeinde "
    "Laakirchen\" and its sample point \"Probehahn Brunnen Wimberger\"; the lab records "
    "\"Rückschluss auf Grundwasserbeschaffenheit: ... lässt einen Rückschluss auf die "
    "Grundwasserbeschaffenheit zu\".",
    "Stadtgemeinde Laakirchen / AGES",
    "https://www.laakirchen.ooe.gv.at/Leben_in_Laakirchen/Natur_Umwelt/Trinkwasserqualitaet",
    "2026",
    "Municipal wells (Gemeindebrunnen) supply the town; the published report samples the "
    "Wimberger well of the municipal waterworks. No share of wells against other sources is "
    "published, and no surface-water intake is named.")

# Fernwasserverband Mühlviertel: 44 member municipalities, 36 of them supplied from
# the association's mains ("Vollmitglieder beziehen bereits Wasser aus den
# Verbandsanlagen"); the water comes from groundwater well fields and springs.
FWM_URL = "https://fernwasser-muehlviertel.at/verband/"
FWM_EV = ("Fernwasserverband Mühlviertel: \"Der Verband hat 44 Mitgliedsgemeinden, von denen "
          "aktuell bereits 36 mit hochqualitativem Trinkwasser aus den Verbandsanlagen "
          "versorgt werden.\" The association's water \"kommt aus verschiedenen "
          "grundwasserführenden Regionen des Mühlviertels\": the Zirking well field (four "
          "wells), the Schörgendorf deep wells in the Linzer Sande, the Rodl horizontal filter "
          "well and springs in the Böhmerwald (Jagerbrunn, Prälaten, Rosstauscher, Geyer).")
FWM_NOTE = ("utility-level: the municipality is named in the association's list of the 36 "
            "member municipalities supplied from the association's mains (delivery point is "
            "usually the municipal reservoir); the association's water is groundwater from "
            "wells and springs. No municipality-specific share is published, and local wells "
            "may add a share. Groundwater statement: "
            "https://fernwasser-muehlviertel.at/technik-betrieb/")
FWM = {
    "Betriebsabschnitt Aigen": [
        "Altenfelden", "Arnreit", "Auberg", "Hörbich", "Kirchberg ob der Donau",
        "Kleinzell im Mühlkreis", "Neufelden", "Niederwaldkirchen", "Oepping",
        "Rohrbach-Berg", "St. Martin im Mühlkreis", "St. Peter am Wimberg",
        "St. Ulrich im Mühlkreis"],
    "Betriebsabschnitt Hellmonsödt": [
        "Altenberg bei Linz", "Eidenberg", "Feldkirchen an der Donau",
        "Haibach im Mühlkreis", "Hellmonsödt", "Herzogsdorf", "Kirchschlag bei Linz",
        "Lichtenberg", "St. Gotthard im Mühlkreis", "Sonnberg im Mühlkreis", "Walding"],
    "Betriebsabschnitt Pregarten": [
        "Alberndorf in der Riedmark", "Hagenberg im Mühlkreis", "Katsdorf", "Kefermarkt",
        "Neumarkt im Mühlkreis", "Pregarten", "Ried in der Riedmark", "Schwertberg",
        "Tragwein", "Wartberg ob der Aist", "Unterweitersdorf"],
}
for _abschnitt, _names in FWM.items():
    for _n in _names:
        add(_n, "Groundwater", "low", FWM_EV, "Fernwasserverband Mühlviertel",
            FWM_URL, "undated", FWM_NOTE + " Listed under \"%s\"." % _abschnitt)

# Wasserverband Kurbezirk Bad Hall: operates the water supply of five municipalities;
# its published drinking-water report samples the spring Brodingmühle and the lab
# records a groundwater inference.
WBH_URL = "https://www.wavbadhall.at/"
WBH_EV = ("Wasserverband Kurbezirk Bad Hall: \"Der Wasserverband Kurbezirk Bad Hall betreut "
          "die Wasser- und Abwasseranlagen in Adlwang, Bad Hall, Pfarrkirchen bei Bad Hall "
          "und Waldneukirchen sowie die Wasserversorgung in Rohr im Kremstal.\" The "
          "association's drinking-water report for Bad Hall names the sample point \"Quelle "
          "Brodingmühle\" of the \"WV Bad Hall\" and records the lab's note \"Rückschluß auf "
          "Grundwasser: JA\" (inference of groundwater: yes).")
WBH_NOTE = ("utility-level: the association operates the water supply of this municipality; "
            "its water comes from spring water (the report samples the Brodingmühle spring "
            "and infers groundwater). No municipality-specific share is published.")
for _n in ["Adlwang", "Bad Hall", "Pfarrkirchen bei Bad Hall", "Waldneukirchen",
           "Rohr im Kremstal"]:
    add(_n, "Groundwater", "low", WBH_EV, "Wasserverband Kurbezirk Bad Hall",
        WBH_URL, "2026", WBH_NOTE)


# ---------------------------------------------------------------------------
# 7. Seventh pass (2026-12-10): the towns still named in the brief, and four
#    Styrian water associations whose own pages state where their water comes
#    from and which municipalities they serve. The Steirische
#    Wasserversorgungsverband register was read again for this: the member
#    detail pages carry a "Versorgungsgebiete" field, so members can be read
#    from the register and the origin from each association's own site.
# ---------------------------------------------------------------------------

add("Gerasdorf bei Wien", "Groundwater", "low",
    "Stadtgemeinde Gerasdorf bei Wien, \"Wasser\": \"Die Wasserzufuhr für die Stadtgemeinde "
    "Gerasdorf bei Wien erfolgt durch EVN-Wasser.\" EVN Wasser states for Niederösterreich: "
    "\"Jährlich werden rund 32 Millionen m³ quellfrisches Trinkwasser aus 38 Brunnenfeldern mit "
    "100 Brunnen gefördert\" - wells, so groundwater.",
    "Stadtgemeinde Gerasdorf bei Wien / EVN Wasser",
    "https://www.gerasdorf-wien.gv.at/Wasser", "2026",
    "utility-level: the municipality names EVN Wasser as its supplier and links to EVN; the "
    "supplier's own statement (100 wells in 38 well fields) is groundwater. No "
    "municipality-specific share. Origin statement: "
    "https://www.evn.at/home/wasser/informationen-trinkwasserverordnung")

add("Waidhofen an der Ybbs", "Groundwater", "high",
    "Interreg CENTRAL EUROPE, pilot area Waidhofen/Ybbs (BoDEREC-CE, BOKU): \"5 different "
    "springs originating from the Main Dolomite are exploited by the local water works for the "
    "municipal drinking water supply of Waidhofen a.d. Ybbs, namely the Kerschbaum, Mitterlug, "
    "Hinterlug, Glashütten and Hieslwirt spring. The Kerschbaum spring has the highest mean "
    "discharge, 34 l/s, and represents the main source of freshwater. Moreover, a pumping well "
    "(Forster well) is activated during droughts to sustain the water demand.\"",
    "Interreg CENTRAL EUROPE (BoDEREC-CE) / BOKU",
    "https://programme2014-20.interreg-central.eu/Content.Node/BoderecCE/AUS-Waidhfofen.html",
    "undated",
    "The springs are karst springs in the Main Dolomite (groundwater); the Forster well is a "
    "drought reserve. waidhofen.at still refuses connections from this host, so the project "
    "page is used instead of the town's own Wasser page.")

add("Imst", "Groundwater", "high",
    "Stadtwerke Imst, Daten & Fakten: \"Imst wird ausschließlich mit Quellwasser versorgt. ... "
    "Das Imster Trinkwasser stammt aus 42 Quellfassungen und sammelt sich in 27 Quellstuben\"; "
    "the 2024 plant figures list \"42 Quellfassungen 27 Quellstuben\" and 11,984 people served.",
    "Stadtwerke Imst", "https://www.stwimst.at/wasser/daten-fakten", "2024",
    "\"Ausschließlich\" (exclusively) spring water: a majority statement. The Alpeil springs in "
    "Tarrenz feed the same network; the town also supplies Arzl, Karres and Imsterberg.")

add("Bischofshofen", "Groundwater", "high",
    "Stadtgemeinde Bischofshofen, \"Bischofshofen informiert\" 1/2021: \"Das Bischofshofener "
    "Trinkwasser stammt aus dem Hochköniggebiet. Der Niederschlag versickert im Karst und "
    "entspringt im Bereich der Höllnquellen.\" The same issue: \"Anfang der 60er Jahre wurden "
    "im Höllntal zwei Quellstollen errichtet, um das Trinkwasser für die Gemeinden "
    "Bischofshofen, Werfen und Pfarrwerfen zu sichern.\"",
    "Stadtgemeinde Bischofshofen",
    "https://www.bischofshofen.at/system/web/GetDocument.ashx?cts=1617811258&fileId=1470848",
    "2021",
    "Municipal magazine, pages 7-9 (\"Der Weg des Wassers\", \"Quellwasser vom "
    "Hochkönigmassiv\"): the town's water is caught in two spring adits in the Höllntal; the "
    "Moosberg springs are the emergency supply. Springs count as groundwater.")

add("Liezen", "Groundwater", "high",
    "AGES/AGROLAB inspection report (gem. TWV) for the municipal supply plant \"WVA "
    "Stadtgemeinde Liezen - Frühjahr\", 1,800 m³/d and 8,000 persons served: \"Die WVA "
    "Liezen-Weißenbach besteht aus den Anlagenteilen: 1 Quellfassungen (QF), 1 Brunnen, ... 7 "
    "Hochbehälter (HB), keine Aufbereitungsanlagen (AB) und 5 Versorgungszonen (VZ)\"; the "
    "well is a \"Bohrbrunnen | Tiefbrunnen, Tiefe 72 m\", the spring the \"Quellfassung "
    "Rothkogelquelle\".",
    "Stadtgemeinde Liezen / AGROLAB (AGES)",
    "https://www.liezen.at/filedb/acf08c5f-ae3a-c358-e7ca-895e816e6b01/gutachten.pdf", "2025",
    "The report covers the town's whole public supply plant (8,000 people): one spring "
    "catchment plus one 72 m deep bore well, both groundwater. The town archive's older "
    "description (Röth, Grünriesen and Rotkogel springs plus the deep well) is no longer "
    "online at the URL the search index quotes.")

add("Köflach", "Groundwater", "medium",
    "Land Steiermark press folder on the Salla-Maria Lankowitz transport main: \"Die "
    "Stadtwerke Köflach (Wasserwerk) betreiben in Salla 6 Quellen zur Trinkwasserversorgung "
    "des Großraumes Köflach, inklusive Versorgungsverpflichtung nach Söding, Voitsberg und "
    "Maria Lankowitz.\" The plant list gives \"Quellfassungen Salla: 6 Stück\" (Almbrücke, Plos "
    "I, Stindljörg, Buchwald, Plos II, Sallaquelle) and \"Versorgungsgebiet: Gemeinde Köflach "
    "u. Rosental\".",
    "Land Steiermark / Stadtwerke Köflach",
    "https://www.news.steiermark.at/cms/dokumente/12477907_29771102/42bf65a3/Pressemappe_Er%C3%B6ffnungsfeier.pdf",
    "2016",
    "Intake list rather than a share: six springs feed the network, no surface-water intake is "
    "named, so groundwater. stadtwerke-koeflach.at now shows only a \"Website wird "
    "überarbeitet\" placeholder (its Fair-Info magazine PDFs return that HTML page), so the "
    "state press folder is cited instead; it also notes groundwater wells for emergencies.")

add("Trofaiach", "Groundwater", "high",
    "Stadtwerke Trofaiach, \"Weiterführende Informationen lt. Trinkwasserverordnung\" 2025: "
    "\"Trofaiach: die Wassergewinnung wird durch 6 Quellfassungen sichergestellt. Dabei dient "
    "eine Quelle als Notversorgung und ist derzeit nicht am Netz angeschlossen.\" The "
    "inspection report adds: \"Die WVA besteht aus den Anlagenteilen: 11 Quellfassungen (QF), "
    "2 Brunnen, ...\" - the two wells belong to St. Peter-Freienstein.",
    "Stadtwerke Trofaiach GmbH",
    "https://stadtwerke-trofaiach.at/wp-content/uploads/2025/01/Weiterfuehrende-Informationen-lt.-TWV-Ges-u.Geschw.pdf",
    "2025",
    "The municipal network is fed by six spring catchments (one of them a standby). The two "
    "wells in the plant list are St. Peter-Freienstein's (\"die Wasserversorgung wird durch "
    "zwei Brunnen ... sichergestellt\"), not Trofaiach's.")

add("Kindberg", "Groundwater", "high",
    "Stadtgemeinde Kindberg, Gemeindezeitung 3/2026, \"Der Bürgermeister informiert\": \"Mit "
    "zwei Tiefbrunnen und 8 Quellfassungen ist die Stadtgemeinde Kindberg gut aufgestellt.\" "
    "The 2026 drinking-water results list \"WVA Kindberg - Kindberg (Mischwasser)\" with the "
    "sources Quellwasser Möstlinggraben, Grundwasser Kindtal, Quellwasser Hartergraben, "
    "Grundwasser Allerheiligen and Grundwasser Mürzhofen.",
    "Stadtgemeinde Kindberg",
    "https://cdn.citiesapps.com/pages/60988125e429ed48584d6a96/page-file-system/1795183145254_Gemeindezeitung_3-2026_HP.pdf",
    "2026",
    "Two deep wells and eight spring catchments; the AGES test results for the same year name "
    "spring and groundwater sources only, so groundwater. No surface-water intake is named.")

# Wasserverband Steinberg: three member municipalities (Steirischer
# Wasserversorgungsverband register) and four deep artesian wells (own site).
WVS_URL = "https://www.wv-steinberg.at/"
WVS_EV = ("Wasserverband Steinberg, \"Unsere Anlagen\": \"4 Artesische Brunnen - Sichere "
          "Wasserversorgung durch vier Tiefbrunnen mit bis zu 350 m Tiefe und hoher "
          "Förderleistung.\" The Steirische Wasserversorgungsverband register lists the "
          "members: \"Den Wasserverband Steinberg bilden: Marktgemeinde Hitzendorf, Gemeinde "
          "St. Oswald bei Plankenwarth, Marktgemeinde Thal\".")
WVS_NOTE = ("utility-level: the association's own site states four deep artesian wells (up to "
            "350 m) and 6,000 people supplied; the member list is the Styrian water "
            "association register. No municipality-specific share is published. Member list: "
            "https://www.stwv.at/verband/mitglieder/mitglieder-detail/415-wasserverband-steinberg-gu")
for _n in ["Thal", "Sankt Oswald bei Plankenwarth"]:
    add(_n, "Groundwater", "low", WVS_EV, "Wasserverband Steinberg", WVS_URL, "2026", WVS_NOTE)

# Wasserverband Feistritztal: 45 spring catchments and 6 deep wells; six member
# municipalities, read from its own member page.
WFT_URL = "https://www.wasserverband-feistritztal.at/verbandsanlagen.2991.html"
WFT_EV = ("Wasserverband Feistritztal, \"Verbandsanlagen\": \"45 Quellfassungen ... 6 "
          "Tiefbrunnen (Arteser) Hartl, Kaindorf & West, Amhof I, Amhof II, Hirnsdorf II, "
          "Hirnsdorf IV\". Its \"Mitgliedsgemeinden\" page names the member municipalities "
          "with their cadastral villages: Feistritztal, Hartl, Kaindorf, Pischelsdorf am Kulm, "
          "Pöllau and Stubenberg am See.")
WFT_NOTE = ("utility-level: member municipality of the association, which supplies it from 45 "
            "spring catchments and six deep wells - both groundwater. No municipality-specific "
            "share is published, and local wells may add a share. Member list: "
            "https://www.wasserverband-feistritztal.at/mitgliedsgemeinden.2992.html")
for _n in ["Feistritztal", "Kaindorf", "Pöllau", "Stubenberg"]:
    add(_n, "Groundwater", "low", WFT_EV, "Wasserverband Feistritztal", WFT_URL, "2026",
        WFT_NOTE)

# Wasserverband Söding-Lieboch: springs and deep wells; seven member
# municipalities, with the part of each municipality it supplies.
WSL_URL = "https://www.wv-soeding-lieboch.at/ueber-uns/mitgliedsgemeinden"
WSL_EV = ("Wasserverband Söding-Lieboch, Mitgliedsgemeinden: \"Gemeinde Söding-Sankt Johann - "
          "Versorgungsgebiet: Das gesamte Gemeindegebiet\", \"Gemeinde Haselsdorf-Tobelbad - "
          "Das gesamte Gemeindegebiet\", \"Marktgemeinde Lieboch - Das gesamte "
          "Gemeindegebiet\"; its home page: \"Mit einem weitverzweigten Leitungsnetz, eigenen "
          "Quellen und Tiefbrunnen, Hochbehältern sowie regionalen Versorgungskooperationen "
          "gewährleisten wir eine zuverlässige Trinkwasserversorgung\" (26,000 people in seven "
          "member municipalities).")
WSL_NOTE = ("utility-level: the association's own member page names the municipality (and, "
            "where it is not the whole municipality, the Ortsteile it supplies); its water "
            "comes from its own springs and deep wells, both groundwater. No "
            "municipality-specific share is published. Origin statement: "
            "https://www.wv-soeding-lieboch.at/")
for _n in ["Söding-Sankt Johann", "Haselsdorf-Tobelbad", "Lieboch", "Hitzendorf",
           "Krottendorf-Gaisfeld", "Ligist"]:
    add(_n, "Groundwater", "low", WSL_EV, "Wasserverband Söding-Lieboch", WSL_URL, "2026",
        WSL_NOTE + (" Supplies the whole municipality." if _n in
                    ("Söding-Sankt Johann", "Haselsdorf-Tobelbad", "Lieboch") else
                    " Supplies part of the municipality only (Ortsteile named on the page)."))
# Stallhofen is listed with "Teile von Kalchberg" only and stays open.

# Wasserverband Schöckl Alpenquell: four member municipalities, water from
# spring catchments only (its own history page).
WSA_URL = "https://wv-schoeckl.at/"
WSA_EV = ("Wasserverband Schöckl Alpenquell: \"Unser Versorgungsgebiet umfasst die Gemeinden St. "
          "Radegund, Weinitzen, Kumberg und Eggersdorf bei Graz.\" Its history page records "
          "spring catchments only: \"Fassung einer Quelle\", \"Erschließungen der "
          "Klammquellen\", \"die Schusterquelle, Margarethenquelle, Bankackerquelle, "
          "Klammerquelle und die Rabnitzbergquellen\".")
WSA_NOTE = ("utility-level: the association names the four municipalities it supplies; its "
            "history page lists spring catchments only (Klammquellen, Schuster-, Margarethen-, "
            "Bankacker-, Klammerquelle, Rabnitzbergquellen), i.e. groundwater. No "
            "municipality-specific share is published. History: "
            "https://wv-schoeckl.at/geschichte-des-wasserverbandes/")
for _n in ["Eggersdorf bei Graz", "Kumberg", "Sankt Radegund bei Graz", "Weinitzen"]:
    add(_n, "Groundwater", "low", WSA_EV, "Wasserverband Schöckl Alpenquell", WSA_URL, "2026",
        WSA_NOTE)


# ---------------------------------------------------------------------------
# 8. Eighth pass (2026-12-10): the open cases of the brief and the Styrian
#    water associations whose own page (or the Land Steiermark water-supply
#    plan) states where their water comes from, read together with the
#    member list of the Styrian water association register.
# ---------------------------------------------------------------------------

# Wasserverband Eibiswald-Wies: 100 % spring water on its own "Wasser" page
# (2024 figures). The one groundwater well is a standby source.
EWW_URL = "https://wasserverband.com/wasser/wasser"
EWW_EV = ("Wasserverband Eibiswald-Wies, \"Wasser\": \"Der Wasserverband Eibiswald-Wies "
          "lieferte 2024 an seine Endkunden ca. 891.000 m3 Trinkwasser. Dieses Trinkwasser "
          "wird zu 100% aus Quellwasser gewonnen. Der Wasserverband Eibiswald-Wies ist "
          "Eigentümer von insgesamt 92 Trinkwasserquellen.\" Its \"Technik\" page lists \"92 "
          "Quellfassungen ... 1 Grundwasserbrunnen (nur Notversorgung)\".")
EWW_NOTE = ("utility-level: the association names its four member municipalities and states "
            "that all of its water is spring water; the single well is explicitly a standby "
            "source and does not count. Its current page counts properties \"in drei von vier "
            "Mitgliedsgemeinden\" without saying which, so no municipality-specific share is "
            "published. Member list: the Styrian water association register "
            "(https://www.stwv.at/verband/mitglieder/mitglieder-detail/402-wasserverband-eibiswald-wies-dl); "
            "the 2018 anniversary article names all four member municipalities as supplied "
            "(https://www.meinbezirk.at/deutschlandsberg/c-lokales/60-jahre-wasserverband-eibiswald-wies_a2705795). "
            "Standby well: https://wasserverband.com/technik")
for _n in ["Eibiswald", "Wies", "Sankt Martin im Sulmtal", "Gleinstätten"]:
    add(_n, "Groundwater", "low", EWW_EV, "Wasserverband Eibiswald-Wies", EWW_URL, "2024",
        EWW_NOTE)

# Wasserverband Stainztal: 62 spring catchments, no well, on its own site.
WST_URL = "https://www.wv-stainztal.at/der-wasserverband/ueber-uns"
WST_EV = ("Wasserverband Stainztal, \"Über uns\": \"Der Wasserverband Stainztal wurde im Jahr "
          "1965 gegründet und liefert der Marktgemeinde Groß Sankt Florian, Ortsteile der "
          "Marktgemeinde Stainz, sowie Ortsteile der Stadtgemeinde Deutschlandsberg, "
          "einwandfreies Trink- und Nutzwasser\"; \"Betriebsdaten: 62 Quellfassungen ... 2 "
          "Pumpwerke\".")
WST_NOTE = ("utility-level: the association's own operating data list 62 spring catchments "
            "and no well, so groundwater. It names Groß St. Florian as a whole municipality "
            "and Stainz and Deutschlandsberg only in part (Ortsteile); Deutschlandsberg is "
            "already typed from its own Wasserbuch plant extract. No municipality-specific "
            "share is published. Members: "
            "https://www.wv-stainztal.at/der-wasserverband/mitgliedsgemeinden")
for _n in ["Groß Sankt Florian", "Stainz"]:
    add(_n, "Groundwater", "low", WST_EV, "Wasserverband Stainztal", WST_URL, "2026", WST_NOTE)

# Wasserverband Lannach-St. Josef: five wells with protection zones (own site).
WLJ_URL = "https://www.wv-lannach.at/page/2/ueber-uns"
WLJ_EV = ("Wasserverband Lannach - St. Josef, \"Über uns\", \"Der Wasserverband im "
          "Überblick\": \"Der derzeitige Ausbaustand umfasst: 5 Brunnen mit Schutzgebieten, "
          "... 3 Hochbehälteranlagen mit Drucksteigerungsanlagen\"; \"Unsere Brunnenleistung "
          "beträgt rund 330.000 m3 jährlich\" of the roughly 400.000 m3 fed into the network "
          "each year.")
WLJ_NOTE = ("utility-level: five wells with protection zones supply about 330,000 of the "
            "400,000 m3 fed into the network each year; the rest is bought from the "
            "neighbouring Wasserverband Umland Graz, which also draws from wells. Members per "
            "the association: Lannach, St. Josef (Weststeiermark) and the Stainztal part of "
            "Stainz (https://www.wv-lannach.at/page/8/mitgliedsgemeinden). No "
            "municipality-specific share is published.")
for _n in ["Lannach", "Sankt Josef (Weststeiermark)"]:
    add(_n, "Groundwater", "low", WLJ_EV, "Wasserverband Lannach - St. Josef", WLJ_URL, "2022",
        WLJ_NOTE)

# Marktgemeinde Frauental an der Laßnitz: its own newsletter names the Koralm
# spring catchments in the Bärental and its share in the Wasserverband Koralm.
KOR_URL = "https://www.gde-frauental.at/uploads/documents/6a1590032165b_2011.pdf"
KOR_EV = ("Marktgemeinde Frauental an der Laßnitz, Gemeindenachrichten (Dezember 2011), "
          "\"Wasserversorgung/Abwasserbeseitigung\": \"Das Trinkwasser wird über "
          "Transportleitungen von den Quellfassungen auf der Koralm (Bärental) nach "
          "Deutschlandsberg und Frauental und weiter über die Ortsleitungsnetze zu den "
          "Liegenschaften gefördert.\" The same article: \"Die Marktgemeinde Frauental ist im "
          "Wasserverband 'Koralm' mit knapp 26 % beteiligt!\"")
add("Frauental an der Laßnitz", "Groundwater", "medium", KOR_EV,
    "Marktgemeinde Frauental an der Laßnitz", KOR_URL, "2011",
    "The municipality's own newsletter names the spring catchments on the Koralm (Bärental) "
    "as the source of its tap water; springs count as groundwater. The member list is the "
    "Styrian association register (only Deutschlandsberg and Frauental): "
    "https://www.stwv.at/verband/mitglieder/mitglieder-detail/407-wasserverband-koralm-dl. "
    "The Land Steiermark water-supply plan 2002 describes the same association: \"Der "
    "Wasserverband gewinnt sein Trinkwasser aus 28 Quellen auf der Koralpe am Fuße der "
    "Brandhöhe bzw. des Großen Speikkogels\"")

# Land Steiermark, Wasserversorgungsplan 2002 (Kurzfassung): the sections on the
# individual associations name their abstraction plants.
WVP_URL = ("https://www.wasserwirtschaft.steiermark.at/cms/dokumente/12971295_4660005/"
           "e5f28edf/Wasserversorgungsplan_2002.pdf")
WVP_NOTE = ("utility-level: statement from the Land Steiermark water-supply plan (Kurzfassung, "
            "2002), section on this association; the member municipalities are the current "
            "list in the Styrian water association register. No municipality-specific share is "
            "published, and a local well or cooperative may add a share.")

# Floing-Puch: 60 % from its own wells and springs, the rest bought.
add("Anger", "Groundwater", "low",
    "Land Steiermark, Wasserversorgungsplan 2002, Wasserverband Floing-Puch: \"60 % des "
    "Jahresbedarfes des Wasserverbandes werden aus den verbandseigenen Brunnen und Quellen "
    "gewonnen, der Rest wird von den Naintscher Talkumwerken bezogen.\" The plant table lists "
    "14 springs and one artesian well; the association's members are Anger, Floing and Puch "
    "bei Weiz.",
    "Land Steiermark (Wasserversorgungsplan) / Wasserverband Floing-Puch", WVP_URL, "2002",
    WVP_NOTE + " 60 % of the annual demand comes from the association's own wells and springs "
    "(both groundwater), which is a majority; the remaining 40 % from the Naintsch talc works "
    "has no published source type. Mitglieder: "
    "https://www.stwv.at/verband/mitglieder/mitglieder-detail/418-wasserverband-floing-puch-wz")
add("Floing", "Groundwater", "low",
    "Land Steiermark, Wasserversorgungsplan 2002, Wasserverband Floing-Puch: \"60 % des "
    "Jahresbedarfes des Wasserverbandes werden aus den verbandseigenen Brunnen und Quellen "
    "gewonnen, der Rest wird von den Naintscher Talkumwerken bezogen.\" The plant table lists "
    "14 springs and one artesian well; the association's members are Anger, Floing and Puch "
    "bei Weiz.",
    "Land Steiermark (Wasserversorgungsplan) / Wasserverband Floing-Puch", WVP_URL, "2002",
    WVP_NOTE + " 60 % of the annual demand comes from the association's own wells and springs "
    "(both groundwater), which is a majority; the remaining 40 % from the Naintsch talc works "
    "has no published source type. Mitglieder: "
    "https://www.stwv.at/verband/mitglieder/mitglieder-detail/418-wasserverband-floing-puch-wz")

# Oberes Raabtal: the association owns no source and buys all water from Weiz,
# whose springs in the Weizbachklamm are already documented in this file.
ORA_EV = ("Land Steiermark, Wasserversorgungsplan 2002, Wasserverband Oberes Raabtal: \"Im "
          "Besitz des Wasserverbandes liegen weder eigene Quellen und Brunnen noch "
          "Speicheranlagen. Das gesamte Wasser wird von der Stadt Weiz (Quellen in der "
          "Weizbachklamm) bezogen und an die 6 Mitgliedsgemeinden über eine ca. 12,5 km lange "
          "Transportleitung (DN 250) verteilt.\"")
ORA_NOTE = (WVP_NOTE + " Every drop comes from the town of Weiz's springs in the "
            "Weizbachklamm (springs = groundwater); Weiz itself is typed from its own press "
            "release. Mitglieder: "
            "https://www.stwv.at/verband/mitglieder/mitglieder-detail/421-wasserverband-oberes-raabtal-wz")
for _n in ["Albersdorf-Prebuch", "Mitterdorf an der Raab", "Sankt Ruprecht an der Raab"]:
    add(_n, "Groundwater", "low", ORA_EV,
        "Land Steiermark (Wasserversorgungsplan) / Wasserverband Oberes Raabtal", WVP_URL,
        "2002", ORA_NOTE)

# Wasserverband Wasserversorgung Vulkanland: the member municipalities still
# open. Origin as in the second pass ("16 Brunnen in 9 Wassergewinnungsgebieten").
VUL_URL = "https://wasserversorgung.at/anlagen/"
VUL_EV = ("Wasserverband Wasserversorgung Vulkanland, \"Anlagen\": \"Die Wasseraufbringung "
          "erfolgt über 16 Brunnen in 9 Wassergewinnungsgebieten\", taken \"aus dem ergiebigen "
          "Porengrundwasservorkommen des Unteren Murtales\".")
VUL_NOTE = ("utility-level: member municipality of the association (Styrian water association "
            "register and the association's own \"Wasserqualität\" list of supply zones: "
            "https://wasserversorgung.at/wasserqualitaet/); its water comes from 16 wells in 9 "
            "well fields, i.e. groundwater. No municipality-specific share is published.")
for _n in ["Bad Radkersburg", "Mettersdorf am Saßbach"]:
    add(_n, "Groundwater", "low", VUL_EV, "Wasserverband Wasserversorgung Vulkanland", VUL_URL,
        "2026", VUL_NOTE)

# Stadtgemeinde Fürstenfeld: its own waterworks and wells, named in the
# district press; it is also a member of the Vulkanland association.
add("Fürstenfeld", "Groundwater", "medium",
    "MeinBezirk Hartberg-Fürstenfeld on the town's water supply: \"Seit 1905 gibt es in "
    "Fürstenfeld eine moderne öffentliche Wasserversorgung, von drei Brunnen damals sind noch "
    "zwei aktiv. Erweitert wurde ab 1994 in Altenmarkt und Übersbach. Die Anlage Söchau wird "
    "seit 2001 betrieben.\" The article describes the waterworks on the B 319 and the falling "
    "groundwater level; the Land Steiermark's 2026 water-right notices for the town concern "
    "new \"artesische Filterrohrbrunnen\" (Brunnen Fürstenfeld XIV, Übersbach III).",
    "Stadtgemeinde Fürstenfeld / MeinBezirk Hartberg-Fürstenfeld",
    "https://meinbezirk.at/hartberg-fuerstenfeld/c-lokales/wichtiges-lebenselixier-aus-den-tiefen_a8793876",
    "2026",
    "The town runs its own waterworks and is supplied from wells (Brunnen) only: two historic "
    "wells, the Altenmarkt and Übersbach wells and the Söchau plant; no spring or surface "
    "intake is named. No share is published. Fürstenfeld is also a member of the "
    "Wasserverband Vulkanland (https://www.stwv.at/verband/mitglieder/mitglieder-detail/405-wasserverband-vulkanland-so), "
    "whose water is groundwater as well.")

# Stadtgemeinde Ebreichsdorf: the NÖ water-right record of EVN Wasser's
# Industrieviertel plant lists Ebreichsdorf's supply plant among the plants it
# feeds, and gives its well fields and "GR Grundwasser".
EBR_URL = "https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=N1220465R3"
EBR_EV = ("NÖ Wasserbuch extract for \"WVA EVN Wasser, An der Leitha BL-837\" (EVN Wasser "
          "GmbH): \"Typ: Versorgungsanlage - Trinkwasser\", \"Gewässer: GR Grundwasser\"; the "
          "plant description names the well fields Petronell, Mitterndorf, Moosbrunn and "
          "Reisenberg (\"Brunnenfeld Petronell: 2 Brunnen ... BRUNNENFELD MITTERNDORF: Brunnen "
          "I und II\"), and under \"liefert Wasser an\" it lists \"WVA Ebreichsdorf "
          "(Triestingtaler WLV) BN-2530\".")
add("Ebreichsdorf", "Groundwater", "low", EBR_EV,
    "Amt der Niederösterreichischen Landesregierung, Wasserbuch (WIS Niederösterreich)",
    EBR_URL, "2026",
    "utility-level: the water-right record documents that EVN Wasser's Industrieviertel well "
    "fields (groundwater) feed the Ebreichsdorf supply plant, and the 2018-2022 \"Anschluss "
    "Ebreichsdorf\" construction appears in the same record. The town publishes only measured "
    "values (https://www.ebreichsdorf.at/Trinkwasserqualitaet) and no intake of its own; it is "
    "a contract customer of the Wasserleitungsverband der Triestingtal- und Südbahngemeinden "
    "(water on demand only, https://www.traiskirchen.gv.at/suche/beste-wasserguete-fuer-ihre-gesundheit), "
    "so that association's 53/47 split is not applied. Every source named for the town "
    "(EVN wells, the association's wells and springs) is groundwater.")

# Wasserverband Eferding und Umgebung: two well fields, seven municipalities.
WEF_URL = "https://wasserverband-eferding.at/wasserverband/"
WEF_EV = ("Wasserverband Eferding und Umgebung, \"Verbandsanlagen\": \"Kräftige Pumpen ... "
          "fördern das Wasser aus 21 Metern Tiefe aus den Brunnen in der Schaunburgleiten und "
          "dem Brunnen Deinham.\" The same page: \"Neben den sechs Mitgliedsgemeinden - "
          "Eferding, Fraham, Hinzenbach, Pupping, Scharten und Stroheim wird auch die Gemeinde "
          "Hartkirchen mit unserem frischen Trinkwasser beliefert.\"")
WEF_NOTE = ("utility-level: the association names the municipalities it supplies and states "
            "that its water is pumped from two well fields 21 m deep, i.e. groundwater. No "
            "municipality-specific share is published.")
for _n in ["Eferding", "Fraham", "Hinzenbach", "Pupping", "Scharten", "Stroheim",
           "Hartkirchen"]:
    add(_n, "Groundwater", "low", WEF_EV, "Wasserverband Eferding und Umgebung", WEF_URL,
        "2026", WEF_NOTE)

# Stadtwerke Voitsberg: five groundwater wells (own site).
add("Voitsberg", "Groundwater", "high",
    "Stadtwerke Voitsberg, \"Wasser\": \"Wir versorgen Voitsberg und Randgebiete von Bärnbach "
    "und Rosental mit frischem, klarem, naturbelassenem Trinkwasser.\" \"Unsere zertifizierten "
    "Wassermeister betreuen die Anlagen: 8 Hochbehälter, 5 Grundwasserbrunnen und 120 km "
    "Leitungen\"; the facts box: \"5 Grundwasserbrunnen sind das Herzstück.\"",
    "Stadtwerke Voitsberg GmbH", "https://www.stadtwerke-voitsberg.at/versorgung/wasser",
    "2026",
    "The town's own utility for Voitsberg (and the edge areas of Bärnbach and Rosental) names "
    "five groundwater wells as its only abstraction plants. The 2026 drinking-water values are "
    "published per well (Voitsberg, Lobming, Gößnitz, GKB).")

# Stadtgemeinde St. Andrä: 74 spring catchments (own site).
add("Sankt Andrä", "Groundwater", "high",
    "Stadtgemeinde St. Andrä, \"Wasser & Kanal\": \"Die Wasserversorgungsanlage der "
    "Stadtgemeinde St. Andrä umfasst derzeit 74 Quellfassungen, 14 Hochbehälter mit einem "
    "Fassungsvermögen von zirka 2.400 m3 und ca. 158 km Hauptleitungen. Durch die öffentliche "
    "Wasserversorgungsanlage werden derzeit ca. 78 % der Bevölkerung mit Trinkwasser "
    "versorgt.\" Its 2026 municipal magazine: the mains are \"überwiegend aus Bergquellen "
    "gespeist\".",
    "Stadtgemeinde St. Andrä", "https://st-andrae.gv.at/buergerservice/wasser-kanal", "2026",
    "74 spring catchments and no well in the plant list; springs count as groundwater. The "
    "municipality added a deep well for peak demand in 2023, which changes no category. 78 % of "
    "the population is on the public network, the rest on cooperatives or single supplies.")

# Stadtgemeinde Purkersdorf: the regional press reports that the whole region,
# Purkersdorf included, was switched from Vienna's high-spring water to EVN.
add("Purkersdorf", "Groundwater", "low",
    "NÖN, \"Region Purkersdorf kämpft mit Dürre und steigender Waldbrandgefahr\" (12 August "
    "2026): \"Vergangene Woche wurde die Wasserversorgung in allen Gemeinden der Region vom "
    "Wiener Hochquellwasser auf die EVN umgestellt.\"",
    "Stadtgemeinde Purkersdorf / NÖN", 
    "https://www.noen.at/wienerwald/buergermeister-berichten-region-purkersdorf-kaempft-mit-duerre-und-steigender-waldbrandgefahr-a4419460",
    "2026",
    "utility-level: a regional statement covering \"all municipalities of the region\", not a "
    "municipality-specific one - it is applied to Purkersdorf alone, the town that names the "
    "region. Both named sources are groundwater: Vienna's Hochquellleitungen are karst springs "
    "and EVN delivers well water. The town publishes no intake of its own.")


# ---------------------------------------------------------------------------
# 9. Ninth pass (2026-12-10): a regional supplier that publishes the list of
#    municipalities it serves (Leibnitzerfeld Wasserversorgung), a Lower
#    Austrian and an Upper Austrian water association with their own origin
#    pages, and the remaining Styrian associations whose plants the Land's
#    2002 water-supply plan describes.
# ---------------------------------------------------------------------------

# Leibnitzerfeld Wasserversorgung GmbH (LFWV): 12 wells in four well fields;
# the site names the five municipalities it supplies to the end consumer and
# the 24 it supplies as a bulk supplier. Style of the seventh pass
# (Leibnitz row), now applied to every other municipality of the list.
LFV_URL = "https://www.leibnitzerfeld.at/betriebsanlagen"
LFV_EV = ("Leibnitzerfeld Wasserversorgung GmbH, \"Betriebsanlagen\": \"Unsere "
          "Jahrestrinkwasserförderung beträgt rund 3,7 Mio. m3, wobei 29 Gemeinden, davon drei "
          "Gesellschaftergemeinden ... versorgt werden\"; \"12 Brunnenanlagen (200 l/s)\"; the "
          "well fields are \"Brunnenfeld Leibnitz-Kaindorf mit 5 Brunnenanlagen\", "
          "\"Brunnenfeld Leitring mit 1 Brunnenanlage\", \"Brunnenfeld St. Georgen an der "
          "Stiefing mit 2 Brunnenanlagen\" and \"Brunnenfeld Haslach mit 4 Brunnenanlagen\".")
LFV_CENTRAL_NOTE = ("utility-level: the company names this municipality among the \"5 Gemeinden "
                    "im Zentralraum Leibnitz, LFWV-GmbH versorgt bis zum Endverbraucher\" and "
                    "draws all of its water from 12 wells; no municipality-specific share is "
                    "published. Leibnitz itself is typed from the same company's own "
                    "\"Woher kommt das Wasser\" page.")
LFV_TRANS_NOTE = ("utility-level: the company names this municipality in its list of \"24 "
                  "Gemeinden im Transportsystem, LFWV-GmbH liefert das Trinkwasser als "
                  "Fernwasserversorger\"; its water comes from 12 wells in four well fields "
                  "(groundwater). Delivery stops at the municipal reservoir and a local well or "
                  "cooperative may add a share; parts of some municipalities are named in "
                  "brackets. No municipality-specific share is published.")
for _n in ["Gralla", "Wagna", "Tillmitsch", "Gabersdorf"]:
    add(_n, "Groundwater", "medium", LFV_EV, "Leibnitzerfeld Wasserversorgung GmbH",
        LFV_URL, "undated", LFV_CENTRAL_NOTE)
for _n in ["Allerheiligen bei Wildon", "Empersdorf", "Heiligenkreuz am Waasen", "Heimschuh",
           "Hengsberg", "Kitzeck im Sausal", "Kirchbach-Zerlach", "Pirching am Traubenberg",
           "Preding", "Ragnitz", "Schwarzautal", "Wildon", "Wettmannstätten",
           "Sankt Andrä-Höch", "Sankt Georgen an der Stiefing", "Sankt Nikolai im Sausal",
           "Sankt Stefan im Rosental"]:
    add(_n, "Groundwater", "low", LFV_EV, "Leibnitzerfeld Wasserversorgung GmbH",
        LFV_URL, "undated", LFV_TRANS_NOTE)

# Gemeindeverband Wasserversorgung Schneebergland (NÖ): five member
# municipalities; the network is fed by wells and springs of the region.
SBL_URL = "https://www.wasser-gv.at/verband/versorgungsgebiet"
SBL_EV = ("Gemeindeverband Wasserversorgung Schneebergland, \"Versorgungsgebiet\": \"Das "
          "Versorgungsgebiet umfasst 5 Verbandsgemeinden (Würflach, Willendorf, Hohe Wand, St. "
          "Egyden, Winzendorf) ... Unser Netz erstreckt sich über ca. 170 Kilometer und wird "
          "durch Brunnen- und Quellwasser aus der Region gespeist.\" Its \"Wasserqualität\" "
          "page: \"Der Badbrunnen in Würflach und der Wiesbrunnen in St. Egyden liefern unser "
          "bestes Trinkwasser, da sie direkt auf der Thermenlinie einliegen und aus einer großen "
          "Tiefe kommen.\"")
SBL_NOTE = ("utility-level: the association names its five member municipalities and states "
            "that its network is fed by well and spring water, both groundwater. It supplied "
            "about 10,452 people per day when the page was written; no municipality-specific "
            "share is published. Members and their Ortsteile: "
            "https://www.wasser-gv.at/verband/mitgliedsgemeinden. Schrattenbach is \"mitbetreut\" "
            "but not a member, so it is not typed.")
for _n in ["Würflach", "Willendorf", "Hohe Wand", "St. Egyden am Steinfeld",
           "Winzendorf-Muthmannsdorf"]:
    add(_n, "Groundwater", "low", SBL_EV,
        "Gemeindeverband Wasserversorgung Schneebergland", SBL_URL, "undated", SBL_NOTE)

# Wasserverband Grieskirchen und Umgebung (OÖ): one spring and four wells, with
# the share of each in the total output, and the three member municipalities.
WVG_URL = "https://www.wvgrieskirchen.at/versorgungssystem"
WVG_EV = ("Wasserverband Grieskirchen und Umgebung, \"Versorgungssystem\", \"Wassergewinnung\": "
          "\"Das Versorgungssystem des Wasserverbandes Grieskirchen und Umgebung wird von einer "
          "Quelle, drei Eigenbrunnenanlagen und einer Fremdbrunnenanlage gespeist.\" The plant "
          "list gives the shares of the total output: Quellen Steindlberg 26 %, Brunnen "
          "Pfarrhofberg 40 %, Brunnen Winkeln 20 %, Brunnen Schwabegg 12 %, Fremdbrunnenanlage "
          "Gallspach 1 %; the connection degrees are Grieskirchen 96.27 %, St. Georgen 62.35 %, "
          "Tollet 70.38 %.")
WVG_NOTE = ("utility-level: the association names its three member municipalities "
            "(https://www.wvgrieskirchen.at/verbandsorganisation: \"mit den drei "
            "Mitgliedsgemeinden Grieskirchen, St. Georgen bei Grieskirchen und Tollet\") and "
            "states that 99 % of its output comes from one spring and four wells, i.e. "
            "groundwater. The connection degree says how much of each municipality is on the "
            "association's network; the rest is on local cooperatives, whose origin is not "
            "published.")
for _n in ["Grieskirchen", "St. Georgen bei Grieskirchen", "Tollet"]:
    add(_n, "Groundwater", "low", WVG_EV, "Wasserverband Grieskirchen und Umgebung", WVG_URL,
        "2022", WVG_NOTE)

# Wasserverband Safental (HF): three artesian wells and two wells, no spring
# (Land Steiermark water-supply plan 2002). Members from the Styrian register.
SAF_EV = ("Land Steiermark, Wasserversorgungsplan 2002, Wasserverband Safental: the plant "
          "table lists no spring, \"Arteser 3 ... ΣQk = 7,5 l/s\" and \"Brunnen 2 ... ΣQk = 1,3 "
          "l/s\" for 2,580 supplied inhabitants; the same table gives the Stadtwerke Hartberg "
          "\"Quellen 18\", \"Arteser 6\" and \"Brunnen 4\".")
SAF_NOTE = (WVP_NOTE + " The association's plants are artesian and pumped wells only (both "
            "groundwater); the member municipalities are the current list in the Styrian water "
            "association register (Bad Waltersdorf and Hartberg): "
            "https://www.stwv.at/verband/mitglieder/mitglieder-detail/411-wasserverband-safental-hf")
for _n in ["Bad Waltersdorf", "Hartberg"]:
    add(_n, "Groundwater", "low", SAF_EV,
        "Land Steiermark (Wasserversorgungsplan) / Wasserverband Safental", WVP_URL, "2002",
        SAF_NOTE)

# Wasserverband Köflach-Voitsberg: four springs and four wells, four named
# member municipalities.
KVL_EV = ("Land Steiermark, Wasserversorgungsplan 2002, Wasserverband Köflach - Voitsberg: "
          "\"Der Wasserverband beliefert über rund 10.000 Hausanschlüsse etwa 25.000 Einwohner "
          "in den Gemeinden Köflach, Voitsberg, Maria Lankowitz und Rosental.\" The plant table "
          "lists \"Quellen 4\" and \"Brunnen 4\".")
KVL_NOTE = (WVP_NOTE + " Wells and springs are both groundwater. Köflach and Voitsberg are "
            "typed from their own utilities; Maria Lankowitz and Rosental rest on the "
            "association's member list.")
for _n in ["Maria Lankowitz", "Rosental an der Kainach"]:
    add(_n, "Groundwater", "low", KVL_EV,
        "Land Steiermark (Wasserversorgungsplan) / Wasserverband Köflach - Voitsberg", WVP_URL,
        "2002", KVL_NOTE)

# Wasserverband Weizberg-Jaritzberg: nine springs and one well; the plan names
# the municipalities it supplies.
WZJ_EV = ("Land Steiermark, Wasserversorgungsplan 2002, Wasserverband Weizberg-Jaritzberg: "
          "\"Der Wasserverband versorgt die Gemeinden Stiwoll und St. Bartholomä sowie einen "
          "Teil der Gemeinde St. Oswald b. Plankenwarth.\" The plant table lists \"Quellen 9\" "
          "and \"Brunnen 1\".")
WZJ_NOTE = ("utility-level: statement from the Land Steiermark water-supply plan (Kurzfassung, "
            "2002); the plan itself names the two municipalities, and its plant table contains "
            "springs and one well only (both groundwater). No municipality-specific share is "
            "published, and a local well or cooperative may add a share. St. Oswald bei "
            "Plankenwarth is supplied only in part and is already typed from the Söding-Lieboch "
            "list.")
for _n in ["Stiwoll", "Sankt Bartholomä"]:
    add(_n, "Groundwater", "low", WZJ_EV,
        "Land Steiermark (Wasserversorgungsplan) / Wasserverband Weizberg-Jaritzberg", WVP_URL,
        "2002", WZJ_NOTE)

# Sankt Stefan ob Stainz (the municipality of Greisdorf): four of its suppliers
# are documented, every one of them from springs; no well, river or lake intake
# is named for the municipality anywhere.
STS_URL = ("https://www.wasserwirtschaft.steiermark.at/cms/dokumente/12903821_173836314/"
           "908c5c9c/TW_Interview_Ausgabe18_Gundersdorf2.pdf")
STS_EV = ("Sankt Stefan ob Stainz buys its water from six suppliers, and the published "
          "descriptions name spring intakes only: the Wassergenossenschaft Gundersdorf has "
          "\"Anlagen: 6 Quellen; Quellsammelschacht Stierhämmer (25 m³)\" and a \"10 % Anteil "
          "am WV Raum Reinischkogel\" (Land Steiermark, Newsletter für kleine Wasserversorger "
          "18/2021); the Wassergenossenschaft Stierhämmer \"verfügt über drei Quellen, wobei "
          "eine Quelle etwa zur Hälfte von der Gemeinde St. Stefan genutzt wird\" (H. Tröster, "
          "Diplomarbeit TU Graz 2002); and the Wasserverband Raum Reinischkogel \"gewinnt "
          "jährlich ca. 140.000 m3 Wasser aus den Quellen beim Aibelwirt am Westhang des "
          "Schusterkogels\" and gives 50 % of it to the municipality (Land Steiermark, "
          "Wasserversorgungsplan 2002). The municipality's own water page names the same six "
          "suppliers.")
add("Sankt Stefan ob Stainz", "Groundwater", "low", STS_EV,
    "Land Steiermark / Wassergenossenschaft Gundersdorf / TU Graz", STS_URL, "2021",
    "The municipality has six suppliers (its own plant, Wasserverband Greisdorf with "
    "Wassergenossenschaft Greisdorf Zone 1 and Langegg, and the cooperatives Schlieb, "
    "Stierhaemmer and Gundersdorf - https://www.st-stefan-stainz.gv.at/wasserversorgung). Four "
    "are documented and all four draw from springs: the municipal plant takes half of one of "
    "the three Stierhämmer springs, Gundersdorf has six springs, and the Raum Reinischkogel "
    "springs serve it with 50 % of that association's water. For the Greisdorf association and "
    "the Schlieb cooperative no intake is published, but no well, river or lake intake is "
    "documented for any supplier of the municipality, so the row is typed groundwater with "
    "`low`. Springs count as groundwater. Stierhämmer: "
    "https://www.tugraz.at/fileadmin/user_upload/Institute/SWW/3_Unterseite_Lehre/4_Masterarbeiten/DA_Troester.pdf; "
    "2002 plan: " + WVP_URL)

# NÖ Wasserbuch: EVN Wasser's "An der Leitha" plant extract ("Gewässer: GR
# Grundwasser", well fields Petronell, Hof/Leithagebirge, Reisenberg,
# Mitterndorf, Moosbrunn) lists the municipal supply plants it feeds. Same
# route as the Ebreichsdorf row of the eighth pass, applied to the ten
# municipalities of that list that were still open.
NOE_URL = "https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=N1220465R3"
NOE_EV = ("NÖ Wasserbuch extract for \"WVA EVN Wasser, An der Leitha BL-837\" (EVN Wasser "
          "GmbH): \"Typ: Versorgungsanlage - Trinkwasser\", \"Gewässer: GR Grundwasser\"; the "
          "plant description names the well fields Petronell, Hof/Leithagebirge, Reisenberg and "
          "Mitterndorf (\"Brunnenfeld Petronell: 2 Brunnen ... BRUNNENFELD MITTERNDORF: Brunnen "
          "I und II\"), and under \"liefert Wasser an\" it lists this municipality's supply "
          "plant.")
NOE_NOTE = ("utility-level: the water-right record shows EVN Wasser's groundwater well fields "
            "feeding the municipality's supply plant; it does not give the share EVN covers, and "
            "a local well may add to it (both kinds are groundwater). The municipality's own "
            "pages publish no intake. EVN's own figure: \"32 Millionen m3 ... aus 38 "
            "Brunnenfeldern mit 100 Brunnen\" "
            "(https://www.evn.at/home/wasser/informationen-trinkwasserverordnung).")
for _n in ["Bad Deutsch-Altenburg", "Bruck an der Leitha", "Göttlesbrunn-Arbesthal",
           "Haslau-Maria Ellend", "Höflein", "Hundsheim", "Petronell-Carnuntum",
           "Prellenkirchen", "Rohrau", "Scharndorf"]:
    add(_n, "Groundwater", "low", NOE_EV,
        "Amt der Niederösterreichischen Landesregierung, Wasserbuch (WIS Niederösterreich)",
        NOE_URL, "2026", NOE_NOTE)


# ---------------------------------------------------------------------------
# 10. Tenth pass (2026-12-11): the Plattform WASSER Burgenland publishes one
#     data sheet per member association - its served municipalities and the
#     number of wells and springs; the associations' own pages add the
#     municipality lists and the origin of the water. Plus Horn's inspection
#     report (a text PDF at last) and the springs of Velden-Schiefling.
# ---------------------------------------------------------------------------

# Wasserverband Mittleres Burgenland: two deep-groundwater well fields and the
# Sieggraben spring; its "Messdaten unserer Brunnen" page names the places
# each well field supplies.
WVMB_URL = "https://www.wvmb.at/trinkwasser/messdaten-unserer-brunnen.html"
WVMB_EV = ("Wasserverband Mittleres Burgenland, \"Messdaten unserer Brunnen\": the table's "
           "\"Versorgte Orte\" row names each place per water source - \"Brunnenfeld "
           "Lackendorf: Lackendorf, Unterfrauenhaid, Lackenbach, Weppersdorf, Kobersdorf, "
           "Oberpetersdorf, Kalkgruben, Neutal, Stoob, Stoob-Süd, LKH Oberpullend., Ritzing, "
           "Helenenschacht, Tschurndorf, Markt St. Martin, Neudorf, Landsee, Lindgraben\"; "
           "\"Brunnenfeld Neckenmarkt: Deutschkreutz, Unterpetersdorf, Haschendorf, Horitschon, "
           "Neckenmarkt, Großwarasdorf, Kleinwarasdorf, Raiding, Frankenau, Unterpullendorf, "
           "Großmutschen, Kleinmutschen, Langental, Nebersdorf, Lutzmannsburg, Strebersdorf, "
           "Kr. Geresdorf, Nikitsch, Kr. Minihof\"; \"In Spitzenzeiten kann es dazu kommen, dass "
           "die Wässer der verschiedenen Brunnen zur Aufrechterhaltung der Wasserversorgung "
           "gemischt werden.\" Its member page at the Plattform WASSER Burgenland gives "
           "\"Brunnen und Quellen (Anz.) 11\" and 18 member municipalities.")
WVMB_NOTE = ("utility-level: the association names this municipality (or its Ortsteile) among "
             "the places its well fields supply and draws its water from the deep-groundwater "
             "well fields Neckenmarkt and Lackendorf plus the Sieggraben spring - all "
             "groundwater. It does not publish the share it covers, and a local well or "
             "cooperative may add to it. Association sheet: "
             "https://wasser-burgenland.at/ueber-uns/mitglieder/wv-mittleres-burgenland.html "
             "(\"Versorgungsgebiet 2/3 des Bezirkes Oberpullendorf\", 18 member municipalities). "
             "Well-field details: https://www.meinbezirk.at/oberpullendorf/c-lokales/mittelburgenlands-wasserversorgung-stabil_a8630388 "
             "(\"Tiefengrundwasser ... aus zwei Brunnenfeldern in Neckenmarkt und Lackendorf ... "
             "zehn Brunnen\").")
for _n, _f in [
        ("Lackendorf", "Lackendorf"), ("Unterfrauenhaid", "Lackendorf"),
        ("Lackenbach", "Lackendorf"), ("Weppersdorf", "Lackendorf"),
        ("Kobersdorf", "Lackendorf"), ("Neutal", "Lackendorf"), ("Stoob", "Lackendorf"),
        ("Ritzing", "Lackendorf"), ("Markt Sankt Martin", "Lackendorf"),
        ("Deutschkreutz", "Neckenmarkt"), ("Horitschon", "Neckenmarkt"),
        ("Neckenmarkt", "Neckenmarkt"), ("Großwarasdorf", "Neckenmarkt"),
        ("Raiding", "Neckenmarkt"), ("Frankenau-Unterpullendorf", "Neckenmarkt"),
        ("Lutzmannsburg", "Neckenmarkt"), ("Nikitsch", "Neckenmarkt")]:
    add(_n, "Groundwater", "low", WVMB_EV, "Wasserverband Mittleres Burgenland", WVMB_URL,
        "2026", WVMB_NOTE + " This municipality appears in the \"Brunnenfeld " + _f +
        "\" list of the table.")

# Wasser- und Abwasserverband Lockenhaus & Umgebung: eight member
# municipalities, four springs.
WAVL_URL = "https://wasser-burgenland.at/ueber-uns/mitglieder/wav-lockenhaus-umgebung.html"
WAVL_EV = ("Wasser- und Abwasserverband Lockenhaus & Umgebung, data sheet at the Plattform "
           "WASSER Burgenland: \"Versorgungsgebiet Lockenhaus, Mannersdorf, Oberloisdorf, "
           "Draßmarkt, Steinberg-Dörfl, Piringsdorf, Unterrabnitz-Schwendgraben, "
           "Kaisersdorf\"; \"Anzahl der Mitgliedsgemeinden 8\"; \"Brunnen und Quellen (Anz.) 4 "
           "Quellen\"; \"Versorgte Bevölkerung 10.000\".")
WAVL_NOTE = ("utility-level: the association names its eight member municipalities and states "
             "that its water comes from four springs only, i.e. groundwater. It does not give a "
             "municipality-specific share, and the 2026 ORF survey of Burgenland's suppliers adds "
             "that some Ortsteile (Pilgersdorf, Langeck, Glashütten) use their own springs as "
             "well. Source: https://burgenland.orf.at/stories/3347530")
for _n in ["Lockenhaus", "Mannersdorf an der Rabnitz", "Oberloisdorf", "Draßmarkt",
           "Steinberg-Dörfl", "Piringsdorf", "Unterrabnitz-Schwendgraben", "Kaisersdorf"]:
    add(_n, "Groundwater", "low", WAVL_EV,
        "Wasser- und Abwasserverband Lockenhaus & Umgebung", WAVL_URL, "2026", WAVL_NOTE)

# Wasserverband Thermenland: eight named municipalities, 14 wells and springs.
WVTH_URL = "https://wasser-burgenland.at/ueber-uns/mitglieder/wv-thermenland.html"
WVTH_EV = ("Wasserverband Thermenland, data sheet at the Plattform WASSER Burgenland: "
           "\"Versorgungsgebiet Stegersbach, Bocksdorf, Burgauberg/Neudauberg, Rohr i. Bgld., "
           "Dt. Kaltenbrunn/Rohrbrunn, Stinatz, Ollersdorf, Burgau (Stmk.)\"; \"Anzahl / "
           "Mitgliedsgemeinden 8\"; \"Versorgte Bevölkerung Ca. 11.000\"; \"Brunnen und Quellen "
           "(Anz.) 14\"; \"Leistung WAB I: 2 Straßen mit je 20 l/s, WAB II: 1 Straße mit 18 "
           "l/s\" (WAB = well field).")
WVTH_NOTE = ("utility-level: the association lists this municipality in its served area and "
             "feeds the network from wells and springs only (14 in total) - all groundwater. No "
             "municipality-specific share is published and a local cooperative may add to it. "
             "The sheet's \"Dt. Kaltenbrunn/Rohrbrunn\" is read as Deutsch Kaltenbrunn, whose "
             "Ortsteil Rohrbrunn lies next to Rohr im Burgenland.")
for _n in ["Stegersbach", "Bocksdorf", "Burgauberg-Neudauberg", "Rohr im Burgenland",
           "Deutsch Kaltenbrunn", "Stinatz", "Ollersdorf im Burgenland", "Burgau"]:
    add(_n, "Groundwater", "low", WVTH_EV, "Wasserverband Thermenland", WVTH_URL, "2026",
        WVTH_NOTE)

# Wasserverband Stögersbachtal: five supply areas, seven wells and one spring.
WVST_URL = "https://wasser-burgenland.at/ueber-uns/mitglieder/wv-stoegersbachtal-1.html"
WVST_EV = ("Wasserverband Stögersbachtal, data sheet at the Plattform WASSER Burgenland: "
           "\"Versorgungsgebiet: Loipersdorf mit Kitzladen, Markt Allhau mit Buchschachen, "
           "Wolfau, Wörterberg, Stinatz Nord\"; \"Anzahl / Mitgliedsgemeinden 5\"; \"Versorgte "
           "Bevölkerung 5.300\"; \"Brunnen und Quellen (Anz.) 7 Brunnen 1 Quelle\"; "
           "\"Geförderte Wassermengen 369.427 m3\".")
WVST_NOTE = ("utility-level: the association lists this municipality (or its Ortsteile) in its "
             "served area and draws its water from seven wells and one spring - all "
             "groundwater. No municipality-specific share is published and a local cooperative "
             "may add to it. \"Stinatz Nord\" is only the northern part of Stinatz, which is "
             "already typed from the Thermenland association, so Stinatz is not counted here.")
for _n in ["Loipersdorf-Kitzladen", "Markt Allhau", "Wolfau", "Wörterberg"]:
    add(_n, "Groundwater", "low", WVST_EV, "Wasserverband Stögersbachtal", WVST_URL, "2026",
        WVST_NOTE)

# Wasserverband Unteres Lafnitztal: the 2025 Satzung lists the 18 member
# municipalities; the association's "Über uns" page names its origin.
WVUL_URL = "https://www.wasserverband-ul.at/ueber-uns"
WVUL_SAT = "https://www.wasserverband-ul.at/downloads/wvul_satzungen.pdf"
WVUL_EV = ("Wasserverband Unteres Lafnitztal, \"Über uns\": \"Wassergewinnung: Förderung von "
           "Grundwasser aus zahlreichen eigenen Brunnenanlagen - darunter der tiefste "
           "Trinkwasserbrunnen des Burgenlandes (292 m in Dobersdorf)\"; \"Der Wasserverband "
           "Unteres Lafnitztal ... versorgt 18 Mitgliedsgemeinden in den Bezirken Jennersdorf "
           "und Güssing mit Trinkwasser\". Its Satzungen (2025), § 3: \"Mitglieder des Verbandes "
           "sind die Gemeinden Eltendorf, Gerersdorf-Sulz, Großmürbisch, Güssing, Heiligenbrunn, "
           "Heiligenkreuz im Lafnitztal, Heugraben, Inzenhof, Kleinmürbisch, Königsdorf, "
           "Kukmirn, Neustift bei Güssing, Olbendorf, Rauchwart, Rudersdorf, Strem (nur mit den "
           "Ortsteilen Strem und Sumetendorf), Tobaj und Tschanigraben\".")
WVUL_NOTE = ("utility-level: the association names this municipality as a member and states "
             "that it pumps groundwater from its own wells only (two waterworks, Heiligenkreuz "
             "and Krottendorf); no municipality-specific share is published and the 2026 ORF "
             "survey notes cooperatives alongside it (Kukmirn has seven). Satzung: " + WVUL_SAT +
             ". Members page: https://wasser-burgenland.at/ueber-uns/mitglieder/wv-unteres-lafnitztal-1.html "
             "(18 member municipalities, ca. 30,000 people).")
for _n in ["Eltendorf", "Gerersdorf-Sulz", "Großmürbisch", "Güssing", "Heiligenbrunn",
           "Heiligenkreuz im Lafnitztal", "Heugraben", "Inzenhof", "Kleinmürbisch",
           "Königsdorf", "Kukmirn", "Neustift bei Güssing", "Olbendorf", "Rauchwart",
           "Rudersdorf", "Strem", "Tobaj", "Tschanigraben"]:
    add(_n, "Groundwater", "low", WVUL_EV, "Wasserverband Unteres Lafnitztal", WVUL_URL, "2025",
        WVUL_NOTE + (" Strem is a member only with its Ortsteile Strem and Sumetendorf."
                     if _n == "Strem" else ""))

# Gemeindeverband Horn für Wasserversorgung: the Eurofins inspection report of
# October 2025 is a text PDF and names the intakes.
HORN_URL = ("https://cdn.citiesapps.com/pages/665520c0e306b26e1627e156/page-file-system/"
            "1775043947153_InspektionsberichtTrinkwasseruntersuchungderWVAHorn10.2025.pdf")
HORN_EV = ("Inspektionsbericht gemäß ÖNORM M 5874 for \"WVA Horn, GS2-WL-725/120-2019\" "
           "(Eurofins Umwelt Österreich, 31.10.2025), Ortsbefund: \"Die Wasserversorgung der "
           "Stadtgemeinde Horn erfolgt über den Gemeindeverband Horn für Wasserversorgung. "
           "Wasserspender sind bis zu elf Bohrbrunnen, deren Wässer vor der Aufbereitung im "
           "Wasserwerk gemischt werden.\"")
add("Horn", "Groundwater", "medium", HORN_EV, "Stadtgemeinde Horn / Eurofins (AGES-Bericht)",
    HORN_URL, "2025",
    "The inspection report of the supply plant names bore wells only (up to eleven, 11-75 m "
    "deep, per the town's 2026 press report), so groundwater; the water is deacidified and "
    "filtered, not taken from a river. The file is served from the town's CITIES file page; "
    "horn.gv.at/de/einrichtungen/wasserwerk links it as \"Inspektionsbericht "
    "Trinkwasseruntersuchung der WVA Horn 10.2025\", while the /media/downloads path of the "
    "same file returned 404 on 2026-12-11.")

HORNGV_URL = ("https://www.meinbezirk.at/horn/c-lokales/"
              "690000-kubikmeter-fliessen-durchs-leitungsnetz-der-gemeinde_a8938266")
HORNGV_EV = ("MeinBezirk Horn, \"Wasser aus Horns Tiefbrunnen\" (7 October 2026): \"Heute "
             "sichern elf Tiefbrunnen mit Tiefen zwischen 11 und 75 Metern die Versorgung der "
             "Verbandsgemeinden Altenburg, Horn und St. Bernhard-Frauenhofen.\"")
HORNGV_NOTE = ("utility-level: the article names the three municipalities of the Gemeindeverband "
               "Horn für Wasserversorgung and states that eleven deep wells supply them; a deep "
               "well is groundwater. No share per municipality is published. The Verband's "
               "inspection report for the WVA Horn says the same: "
               "\"Wasserspender sind bis zu elf Bohrbrunnen\" ("
               + HORN_URL + ").")
for _n in ["Altenburg", "St. Bernhard-Frauenhofen"]:
    add(_n, "Groundwater", "low", HORNGV_EV,
        "Gemeindeverband Horn für Wasserversorgung / MeinBezirk Horn", HORNGV_URL, "2026",
        HORNGV_NOTE)

# Marktgemeinde Velden am Wörther See: both suppliers of the municipality draw
# from springs. The 2026 report names the Penkenquellen feeding the
# Velden-Schiefling network (which serves "der Großteil der Gemeinde" per the
# 2019 ÖEK), the association serves the west from Karstquellen.
VEL_URL = ("https://www.meinbezirk.at/villach/c-lokales/"
           "velden-und-schiefling-investieren-in-die-infrastruktur_a8959470")
VEL_EV = ("MeinBezirk Villach, \"Trinkwasserversorgung wird sicherer: Velden und Schiefling "
          "investieren in die Infrastruktur\" (21 October 2026): \"Künftig kann Wasser aus den "
          "Penkenquellen über das Pumpwerk Auen in weitere Teile des verbundenen "
          "Trinkwassernetzes geleitet werden. Davon profitieren insbesondere Auen, Augsdorf und "
          "Selpritsch.\" The municipality's 2019 ÖEK: \"Der Großteil der Gemeinde wird über das "
          "Wasserwerk Velden - Schiefling versorgt\"; the west (Lind, Bach, Rajach, Duel, "
          "Sternberg, Sonnental, Weinzierl, Fahrendorf) comes from the Wasserversorgungsverband "
          "Faaker-See-Gebiet, whose water is \"hauptsächlich aus Karstquellen in den Karawanken\" "
          "gewonnen.")
add("Velden am Wörther See", "Groundwater", "low", VEL_EV,
    "Marktgemeinde Velden am Wörther See / MeinBezirk Villach", VEL_URL, "2026",
    "Every supplier the sources name for the municipality is a spring source: the "
    "Penkenquellen of the Wasserwerk Velden-Schiefling (plus the Auenquelle and Schlossquelle "
    "named in the 2018 council protocol), and the Karstquellen of the Faaker-See association in "
    "the west. No well field, river or lake intake is named, so springs (groundwater) supply the "
    "municipality. The waterworks' own intake page is still unpublished, hence `low`. ÖEK: "
    "https://velden.gv.at/fileadmin/velden_am_woerther_see/03-Buergerservice/Bauen/OEEK-Bericht.pdf; "
    "association: https://www.wasserversorgungsverband.at/wassergewinnung")

# ---------------------------------------------------------------------------
# 11. Tenth pass, part two: municipality-level statements found while working
#     the largest remaining places - a Tyrolean town's own share table, an
#     Upper Austrian audit report with a percentage, the Lower Austrian
#     water-right record, four Carinthian district towns and the springs of
#     Mooskirchen and St. Stefan ob Stainz.
# ---------------------------------------------------------------------------

# Stadtwerke Kitzbühel: 90 % springs, 10 % groundwater.
KITZ_URL = "https://www.stadtwerke-kitzbuehel.at/de/geschichte.html"
KITZ_EV = ("Stadtwerke Kitzbühel, \"Geschichte\", Geschäftsbereich Wasserwerk: \"Das Wasserwerk "
           "besorgt die Wasserversorgung im Gemeindegebiet der Stadtgemeinde Kitzbühel sowie "
           "einzelnen Gebieten der Gemeinden Kirchberg in Tirol, Jochberg und Oberndorf in Tirol "
           "im Gesamtausmaß von 48 km² ... Das Trinkwasser wird zu 90 % aus Quellen und zu 10 % "
           "aus dem Grundwasser gewonnen.\" The utility's magazine \"Kitzbüheler Wasserwelten\" "
           "(2025) splits it as \"87 % Quellwasser\" (Sonnberg 95 %, Schattberg 2 %, Hahnenkamm "
           "3 %) and \"13 % Grundwasser\" (Pumpwerk Langau 63 %, Pumpwerk Oberndorf 37 %).")
add("Kitzbühel", "Groundwater", "high", KITZ_EV, "Stadtwerke Kitzbühel", KITZ_URL, "2026",
    "Springs and pumped groundwater are both groundwater, so the whole supply is groundwater. "
    "The town's works also serve parts of Kirchberg in Tirol, Jochberg and Oberndorf in Tirol, "
    "which are therefore not typed from it. Magazine: "
    "https://stadtwerke-kitzbuehel.at/media/wasser/Kitzbueheler-Wasserwelten-2025.pdf")

# Stadtgemeinde Attnang-Puchheim: 90-95 % own deep wells (OÖ Landesrechnungshof).
AP_URL = ("https://www.land-oberoesterreich.gv.at/Mediendateien/Formulare/Dokumente%20IKD/"
          "Attnang_Puchheim_Gutachten.pdf")
AP_EV = ("Oberösterreichischer Landesrechnungshof, Gutachten Attnang-Puchheim (2017), "
         "\"Wasserversorgung und Abwasserbeseitigung\": \"Die öffentliche Wasserversorgung in "
         "Attnang-Puchheim erfolgt zu 90 bis 95 Prozent aus zwei gemeindeeigenen Tiefbrunnen "
         "(Oberstraß und Steinhübl). Lediglich zur Abdeckung von Spitzen (sowie für die "
         "Versorgung der Freizeitanlage am Spitzberg, insbesondere Freibad) wird Wasser vom "
         "Wasserleitungsverband Vöckla-Ager bezogen.\" The town's 2025 magazine: \"Der Brunnen "
         "Steinhübl ist die Hauptquelle unserer städtischen Wasserversorgung\".")
add("Attnang-Puchheim", "Groundwater", "high", AP_EV,
    "Oberösterreichischer Landesrechnungshof / Stadtgemeinde Attnang-Puchheim", AP_URL, "2017",
    "90-95 % of the public supply comes from two municipal deep wells, i.e. groundwater; the "
    "peak-supply water of the Wasserleitungsverband Vöckla-Ager comes from its Brunnenfeld "
    "Grafenbuch well (https://www.wlv.at/?page_id=441), also groundwater. Magazine 06/2025: "
    "https://www.attnang-puchheim.at/cdn/2025/05/FINAL_AP_Juni25_komprimiert.pdf")

# Stadtgemeinde St. Valentin: its own well in Au and the Erla well field.
STV_URL = "https://www.sanktvalentin.at/index.php/buergerservice/234-wasser-und-kanal"
STV_EV = ("Stadtgemeinde Sankt Valentin, \"Wasser und Kanal\": \"Die öffentliche "
          "Wasserversorgung der Stadtgemeinde St. Valentin ist durch einen gemeindeeigenen "
          "Brunnen in Au (Gemeinde Sankt Pantaleon) sichergestellt.\" The NÖ water-right record "
          "of \"WVA St. Valentin, St. Valentin, (zus. Ernsthofen) AM-2416\" lists the plant parts "
          "\"BRUNNEN WVA St. Valentin, Brunnen Erla 1 ... Erla 4\" and \"Brunnen IX "
          "Remserstraße\", each with \"Gewässer: Grundwasser\" and \"Motorische "
          "Grundwasserentnahme\".")
add("St. Valentin", "Groundwater", "medium", STV_EV,
    "Stadtgemeinde Sankt Valentin (NÖ Wasserbuch)", STV_URL, "2026",
    "The town names one municipal well as its supply and the water-right record lists the "
    "wells of its plant (Erla 1-4, Remserstraße IX) with \"Gewässer: Grundwasser\". Record: "
    "https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=N18995404")

# The four district towns of Bezirk St. Veit an der Glan: one regional article
# names the intake of each.
SV_URL = ("https://www.meinbezirk.at/st-veit/c-lokales/"
          "woher-stammt-eigentlich-unser-trinkwasser_a1789309")
add("Althofen", "Groundwater", "medium",
    "MeinBezirk St. Veit, \"Woher stammt eigentlich unser Trinkwasser?\" (5 July 2016), "
    "Althofen: \"Ebenfalls aus der Tiefbrunnenanlage in Kappel am Krappfeld stammt der "
    "Großteil des Althofener Wassers. 'Zwei Drittel unseres Trinkwassers kommen von dort', "
    "weiß Hubert Madrian, Amtsleiter in Althofen und meint weiter: 'Das restliche Drittel kommt "
    "von diversen Quellen am Guttaringberg.'\"",
    "Stadtgemeinde Althofen / MeinBezirk St. Veit", SV_URL, "2016",
    "Two thirds from a deep well, one third from springs - both groundwater, so the whole "
    "supply is groundwater. The statement is from the town's office manager; no newer "
    "municipal page names the intake.")
add("Friesach", "Groundwater", "medium",
    "MeinBezirk St. Veit, \"Woher stammt eigentlich unser Trinkwasser?\" (5 July 2016), "
    "Friesach: \"Von zwei Tiefbrunnen am Dominikanerfeld gleich in der Nähe des Bauhofes stammt "
    "der Großteil des Friesacher Wassers.\" ('Wir haben zwei Hochbehälter mit einer Kapazität "
    "von je 600 Kubikmeter', Wassermeister Peter Stocklauser.)",
    "Stadtgemeinde Friesach / MeinBezirk St. Veit", SV_URL, "2016",
    "The majority of the town's water comes from two deep wells (groundwater); the statement "
    "is qualitative ('der Großteil'), not a percentage. The surrounding villages St. Salvator "
    "and Zeltschach have their own supply.")
add("Straßburg", "Groundwater", "medium",
    "MeinBezirk St. Veit, \"Woher stammt eigentlich unser Trinkwasser?\" (5 July 2016), "
    "Straßburg: \"Die Straßburger beziehen ihr Trinkwasser von fünf Quellen auf der Sonnseite "
    "sowie 13 Quellen von der Schattseite. 'Das gesamte Trinkwasser bei uns ist also "
    "Quellwasser. Von 818 Gemeindehaushalten beziehen etwa zwei Drittel ihr Wasser von diesen "
    "Quellen', schildert Amtsleiter Helmut Hoi.\"",
    "Stadtgemeinde Straßburg / MeinBezirk St. Veit", SV_URL, "2016",
    "18 springs and no well: 'das gesamte Trinkwasser ... ist also Quellwasser' (groundwater). "
    "Two thirds of the households are on the public network, the rest on their own sources.")

# Marktgemeinde Mooskirchen: all five suppliers draw from springs (TU Graz thesis
# that describes each of them).
MOOS_URL = ("https://www.tugraz.at/fileadmin/user_upload/Institute/SWW/3_Unterseite_Lehre/"
            "4_Masterarbeiten/DA_Troester.pdf")
MOOS_EV = ("H. Tröster, \"Der kostendeckende Wasserpreis\" (Diplomarbeit TU Graz, 2002), "
           "chapter 4 on the water suppliers of Mooskirchen: \"Das gesamte Gemeindegebiet wird "
           "von den Wasserversorgungsunternehmen mit Trink- und teilweise mit Löschwasser "
           "beliefert\"; each of the five is described - WG Mooskirchen \"Das Trinkwasser wird "
           "aus sechs Quellen gewonnen\", WG Stögersdorf \"von sieben Quellen\", WG Stierhämmer "
           "\"über drei Quellen\", WG Rosenberg \"von zwei Quellen\", Wassergemeinschaft "
           "Rauchegg \"aus fünf Quellen\".")
add("Mooskirchen", "Groundwater", "medium", MOOS_EV,
    "Marktgemeinde Mooskirchen (TU Graz, Diplomarbeit Tröster 2002)", MOOS_URL, "2002",
    "The five suppliers of the municipality are described one by one and all of them draw from "
    "springs only (6, 7, 3, 2 and 5 springs; no well is named), so groundwater. The statement "
    "is from 2002, hence `medium`; the municipality's own page repeats that the supply is shared "
    "by the four cooperatives and the Wassergemeinschaft Rauchegg "
    "(https://www.mooskirchen.at/wassergenossenschaft-rosenberg-2).")

# Marktgemeinde Rosegg: the Faaker-See association supplies "den Großteil" of it
# and draws 97 % of its water from four springs.
ROSE_URL = "https://www.wasserversorgungsverband.at/der-verband/geschichte"
ROSE_EV = ("Wasserversorgungsverband Faaker-See-Gebiet, \"Geschichte\": the served area covers "
           "\"den Großteil der Marktgemeinde Rosegg\"; the association's intake page: \"Das "
           "Trinkwasser wird hauptsächlich aus Karstquellen in den Karawanken gewonnen\", and "
           "the 2026 press report on the association: \"97 Prozent des benötigten Trink- und "
           "Löschwassers werden aus vier Quellen im Quellgebiet Mallenitzen ... gewonnen. Im "
           "Notfall kann Wasser aus dem Horizontalfilterbrunnen Winkl gewonnen werden.\"")
add("Rosegg", "Groundwater", "low", ROSE_EV,
    "Wasserversorgungsverband Faaker-See-Gebiet", ROSE_URL, "2026",
    "utility-level: the association supplies the majority of the municipality and takes 97 % of "
    "its water from four karst springs (groundwater); the horizontal filter well at Winkl is "
    "explicitly an emergency source. The rest of the municipality is on local cooperatives whose "
    "intake is not published. Intake page: "
    "https://www.wasserversorgungsverband.at/wassergewinnung; 2026 report: "
    "https://www.meinbezirk.at/villach/c-lokales/die-wasserversorgung-im-bezirk-villach-ist-blackoutsicher_a8516905")

# Zwei weitere Gemeinden des EVN-Bezirksartikels Waidhofen/Thaya, die offen
# geblieben waren (dieselbe Quelle wie die sechs bereits getippten).
EVN_WT_URL = "https://www.evn.at/home/wasser/informationen-trinkwasserverordnung"
EVN_WT_EV = ("EVN Wasser supplies the municipality (listed under \"indirekt versorgte Gemeinden "
             "- bis zur Ortsgrenze\" in EVN's district list for Waidhofen an der Thaya, "
             "meinbezirk.at, 31 July 2025: \"Thaya ... Waidhofen-Land\"). EVN Wasser: \"Jährlich "
             "werden rund 32 Millionen m3 quellfrisches Trinkwasser aus 38 Brunnenfeldern mit 100 "
             "Brunnen gefördert\" - groundwater only.")
EVN_WT_NOTE = ("utility-level: EVN Wasser delivers to this municipality (EVN's district list in "
               "the regional press lists it as indirectly supplied up to the municipal "
               "boundary); EVN's own water comes from well fields and wells, i.e. groundwater. "
               "Municipal wells may add a share, so no municipal split is published. District "
               "list: https://www.meinbezirk.at/waidhofenthaya/c-wirtschaft/so-versorgt-evn-wasser-den-bezirk-waidhofenthaya_a7487497")
for _n in ["Thaya", "Waidhofen an der Thaya-Land"]:
    add(_n, "Groundwater", "low", EVN_WT_EV, "EVN Wasser GmbH (Niederösterreich)", EVN_WT_URL,
        "2025", EVN_WT_NOTE)

# Stadtgemeinde Zirl: two spring sources and a third for the two hamlets.
ZIRL_URL = "https://www.zirl.gv.at/Service/Aktuelles/Beratungen"
ZIRL_EV = ("Marktgemeinde Zirl, \"Trinkwasserversorgung und Wasserqualität\": \"Die Marktgemeinde "
           "Zirl wird mit natürlichem Quellwasser versorgt.\" \"Das Wasser stammt aus den "
           "Schlossbachquellen und der Sprengmittelstollenquelle ... Den Großteil des Wassers "
           "liefern die Schlossbachquellen.\" \"Eigenhofen und Dirschenbach werden aus der "
           "Niederbachquelle versorgt.\"")
add("Zirl", "Groundwater", "high", ZIRL_EV, "Marktgemeinde Zirl", ZIRL_URL, "2026",
    "All three supply areas of the municipality are fed by named springs (Schlossbachquellen, "
    "Sprengmittelstollenquelle, Niederbachquelle), so groundwater; no well or surface intake is "
    "named. The 2026 boil-water notice concerned distribution, not the source: "
    "https://www.zirl.gv.at/ABKOCHGEBOT_AUFGEHOBEN_-_Trinkwasserqualitaet_wieder_gegeben")

# Marktgemeinde Sierning: wells and springs, no surface water (OÖ LRH + own plant list).
SIE_URL = ("https://www.land-oberoesterreich.gv.at/Mediendateien/Formulare/Dokumente%20IKD/"
           "Sierning_Pruefbericht.pdf")
SIE_EV = ("Oberösterreichischer Landesrechnungshof, Prüfbericht Marktgemeinde Sierning (2012), "
          "\"Wasserversorgung\": \"Das Gemeindegebiet ist mit einem rd. 100 Kilometer langen "
          "Wasserleitungsnetz versorgt ... Das Wasser wird aus 4 Quellen in die Wasserleitung "
          "eingespeist.\" The municipality's own plant list (2026) names \"Brunnen Paichberg\", "
          "\"Brunnen Neuzeug\", den \"Brunnen Tinsting\" (Wasserverband Region Steyr) und die "
          "\"Weiderlquelle\".")
add("Sierning", "Groundwater", "medium", SIE_EV,
    "Oberösterreichischer Landesrechnungshof / Marktgemeinde Sierning", SIE_URL, "2012",
    "Springs and wells, all groundwater; no river or lake intake is named. The 2012 report "
    "counts four springs, the current plant list two wells, the well of the Wasserverband Region "
    "Steyr and one spring, so the mix has changed but not the kind. Plant list: "
    "http://www.sierning.at/Verwaltung_Politik/Gemeinde_Service/Wasser")

# Wasserverband Gruppenwasserversorgung Perg und Umgebung: three well plants
# for five municipalities.
PERG_URL = "https://www.wasserverbandperg.at/wp-content/uploads/2025/10/Satzungen-24.03.2021.pdf"
PERG_EV = ("Satzungen des Wasserverbandes Gruppenwasserversorgung Perg und Umgebung (24 March "
           "2021), § 1: \"Zweck und Aufgabe des Wasserverbandes ist die Sicherung des Trink- und "
           "Nutzwasserbedarfes in den Gemeindegebieten Allerheiligen im Mühlkreis, Arbing, "
           "Mitterkirchen im Machland, Naarn im Machland und Perg und die Versorgung dieser "
           "Gebiete\"; § 5: \"dürfen maximal aus der Gesamtanlage (aller drei Brunnenanlagen) "
           "3.840 m3 pro Tag ... gefördert werden\". OÖNachrichten on the association's plant: "
           "\"unsere Brunnen oberflächennahes Grundwasser aus etwa 20 bis 30 Metern Tiefe "
           "fördern\" (Brunnen Au/Donau und Dirnwagram), plus a 190 m deep well at the Naarn.")
add("Perg", "Groundwater", "medium", PERG_EV,
    "Wasserverband Gruppenwasserversorgung Perg und Umgebung", PERG_URL, "2021",
    "The town's own network is 98 % connected and buys all its water from the association "
    "(OÖ Landesrechnungshof: \"Das benötigte Wasser wird vom Gruppenwasserverband Perg und "
    "Umgebung bezogen\", https://www.land-oberoesterreich.gv.at/Mediendateien/Formulare/Dokumente%20IKD_Gebarungspr%c3%bcfungen/Perg.pdf), "
    "which draws from three well plants only, so groundwater. Deep well: "
    "http://www.nachrichten.at/oberoesterreich/muehlviertel/Neuer-Tiefbrunnen-Qualitaetssprung-bei-Trinkwasser;art69,1672082")
PERG_NOTE = ("utility-level: the association's Satzung names this municipality as one of the five "
             "it supplies and states that its whole output comes from three well plants (Brunnen "
             "Au/Donau, Dirnwagram, Naarn), i.e. groundwater - a deep well and near-surface "
             "groundwater, no spring, river or lake. It does not publish the share it covers, and "
             "a local well may add to it. Plant details: "
             "http://www.nachrichten.at/oberoesterreich/muehlviertel/Neuer-Tiefbrunnen-Qualitaetssprung-bei-Trinkwasser;art69,1672082")
for _n in ["Naarn im Machlande", "Arbing", "Allerheiligen im Mühlkreis",
           "Mitterkirchen im Machland"]:
    add(_n, "Groundwater", "low", PERG_EV,
        "Wasserverband Gruppenwasserversorgung Perg und Umgebung", PERG_URL, "2021", PERG_NOTE)


# ---------------------------------------------------------------------------
# 11. Eleventh pass (2026-12-11): the open cases named at the end of the tenth
#     pass, then the largest remaining towns. Finkenstein and St. Jakob i. R.
#     are the Faaker-See case: the association's own pages name the kinds of
#     the two parts it supplies, and two of the eight suppliers of Finkenstein
#     publish their intakes. Unteres Raabtal buys from Unteres Lafnitztal; the
#     Tatzmannsdorf association has no data sheet either, but its one published
#     description of the water is spring water.
# ---------------------------------------------------------------------------

# Finkenstein am Faaker See: the Faaker-See association is one of its eight
# suppliers ("hauptsächlich Karstquellen"), and two of the seven cooperatives
# publish their intakes - both spring-only.
FINK_URL = "https://finkenstein.gv.at/buergerservice/wasser-kanal"
FINK_AFS = ("https://finkenstein.gv.at/fileadmin/finkenstein/01-Unsere-Gemeinde/"
            "Mitteilungsblaetter/2021-09-MB.pdf")
FINK_AFS_SITE = "http://www.aichwald-faakersee-sued.at/quellen.html"
FINK_FUERNITZ = "https://www.wgfuernitz.at/quellen"
FINK_EV = ("The municipality's \"Wasser & Kanal\" page lists its eight suppliers: "
           "seven water cooperatives (Korpitsch, St. Job, Fürnitz u. Umgebung, Gödersdorf, "
           "Mallestig, St. Stefan, Aichwald-Faakersee-Süd) and the Wasserversorgungsverband "
           "Faaker-See-Gebiet. Of these, three publish their intakes, all of them springs. "
           "The village sheet reports: \"Das Trinkwasser der Wassergenossenschaft "
           "Aichwald-FaakerSee-Süd wird in den Karawanken am Fuße des Mittagskogels aus fünf "
           "Quellen gesammelt und in das Netz der Wassergenossenschaft eingespeist. Es ist "
           "reines Quellwasser\" (the cooperative names the five springs Trpinjak, Ulbing, "
           "Ischnig, Aschem and Makusce). The Wassergenossenschaft Fürnitz u. Umgebung: \"Mit "
           "dem Dargebot der wasserrechtlich genehmigten Quellen wird die Wasserversorgung des "
           "Versorgungsgebietes sichergestellt\" (Trunk-, Ustintsch-, Niemetz-, Orasch-, "
           "Ferlitsch- and Hasslerquelle); its one deep well is only \"Trinkwassernotversorgung\". "
           "The association states: \"Das Trinkwasser wird hauptsächlich aus Karstquellen in den "
           "Karawanken gewonnen\" and names Finkenstein among its five member municipalities.")
FINK_NOTE = ("utility-level: three of the eight suppliers are documented and all three take "
             "spring water (springs count as groundwater); the other five cooperatives "
             "(Korpitsch, St. Job, Gödersdorf, Mallestig, St. Stefan) publish no intake, and no "
             "well field, river or lake intake is documented for any supplier of the "
             "municipality. No per-supplier share is published, so the row is `low`. "
             "Association: https://www.wasserversorgungsverband.at/wassergewinnung and "
             "https://www.wasserversorgungsverband.at/der-verband/versorgungsgebiet. "
             "Cooperative pages: " + FINK_AFS_SITE + " , " + FINK_FUERNITZ)
add("Finkenstein am Faaker See", "Groundwater", "low", FINK_EV,
    "Marktgemeinde Finkenstein am Faaker See / Wassergenossenschaften / WVV Faaker-See-Gebiet",
    FINK_URL, "2026", FINK_NOTE)

# St. Jakob im Rosental: its own water cooperative's Wasserbuch extract records
# spring catchments, and the association's page names the second supplier's kind.
SJ_EV = ("The Wasserbuch extract of the \"WG St. Jakob im Rosental 207/1644\" (\"Typ: "
         "Versorgungsanlage - Trinkwasser\", \"Sparte: Trinkwasserversorgung durch eine "
         "Genossenschaft\") records \"Fassung der Quelle\" and \"Quellfassung Rosenbachquellen\" "
         "for the cooperative's plant, and the cooperative publishes its spring yields "
         "(\"Quellschüttung - Wasserleistung l/s\", \"Quellmessungen 2023 Rosenbach + Strelz\"). "
         "The municipality's own notice for the \"Versorgungsbereich der Wassergenossenschaft "
         "St. Jakob i. Ros.\" speaks of \"einer der beiden Transportleitungen von der Quelle zum "
         "Hochbehälter\". The second supplier, the Wasserversorgungsverband Faaker-See-Gebiet "
         "(which names St. Jakob im Rosental as a member municipality), states: \"Das "
         "Trinkwasser wird hauptsächlich aus Karstquellen in den Karawanken gewonnen.\"")
SJ_NOTE = ("utility-level: the municipality's own cooperative and the Faaker-See association "
           "are the two documented suppliers, both springs; the association serves only the "
           "western part of the municipality and no share per supplier is published, so `low`. "
           "Wasserbuch extract: https://wgstjakob.at/WB-Auszug/ ; association: "
           "https://www.wasserversorgungsverband.at/wassergewinnung ; municipal notice: "
           "http://st-jakob-rosental.gv.at/DRINGENDER_AUFRUF_ZUM_WASSERSPAREN_Versorgung_in_kritischer_Lage_")
add("St. Jakob im Rosental", "Groundwater", "low", SJ_EV,
    "Wassergenossenschaft St. Jakob im Rosental / Marktgemeinde St. Jakob im Rosental",
    "https://wgstjakob.at/WB-Auszug/", "2026", SJ_NOTE)

# Rum and Aldrans: IKB supplies both indirectly, and IKB's water is the
# Mühlauer Quelle (karst spring).
IKB_URL = "https://www.ikb.at/wasser"
IKB_EV = ("Innsbrucker Kommunalbetriebe (IKB), \"Wasser\", table of the persons supplied: "
          "\"davon indirekt (Haupt- und Nebenwohnsitze sowie Übernachtungen in Rum und Aldrans)\"; "
          "the same page describes the origin: \"... mehrere Jahre braucht ein Regentropfen, bis "
          "er die Gesteinsschichten im Berg durchwandert hat und als Trinkwasser bei der Mühlauer "
          "Quelle austritt\".")
IKB_NOTE = ("utility-level: IKB counts the inhabitants of this municipality among those it "
            "supplies indirectly, and IKB's water is the Mühlauer Quelle, a karst spring (springs "
            "count as groundwater). No share for this municipality is published, and local wells "
            "may add to it. IKB's own waterworks description: " + IKB_URL)
for _n in ["Rum", "Aldrans"]:
    add(_n, "Groundwater", "low", IKB_EV, "Innsbrucker Kommunalbetriebe (IKB)", IKB_URL,
        "2026", IKB_NOTE)

# Wasserverband Unteres Raabtal: the three member municipalities buy all their
# water from the Unteres Lafnitztal association, whose wells are documented.
RAAB_URL = "https://burgenland.orf.at/stories/3323989"
RAAB_EV = ("ORF Burgenland, 2 October 2025: \"Seit über 20 Jahren werden die Gemeinden "
           "Jennersdorf, Weichselbaum und Mogersdorf als Wasserverband Unteres Raabtal vom "
           "Verband Unteres Lafnitztal mit Leitungswasser versorgt.\" \"Der Wasserverband "
           "Unteres Lafnitztal betreibt fast 20 Brunnenanlagen in den Bezirken Jennersdorf und "
           "Güssing und versorgt knapp 30.000 Einwohner mit aufbereitetem Wasser.\" The "
           "association's own description: \"Wassergewinnung: Förderung von Grundwasser aus "
           "zahlreichen eigenen Brunnenanlagen\".")
RAAB_NOTE = ("utility-level: the three municipalities form the Wasserverband Unteres Raabtal, "
             "which owns no source of its own and takes its water from the Unteres Lafnitztal "
             "association (well plants only, groundwater). No share per municipality is "
             "published, and local cooperatives may add to it. Lafnitztal: "
             "https://www.wasserverband-ul.at/ueber-uns ; members of the Raabtal association: "
             "https://www.austrianwater.at/mitglieder/wasserverband-unteres-raabtal/")
for _n in ["Jennersdorf", "Weichselbaum", "Mogersdorf"]:
    add(_n, "Groundwater", "low", RAAB_EV,
        "ORF Burgenland / Wasserverband Unteres Lafnitztal", RAAB_URL, "2025", RAAB_NOTE)

# Wasserverband Bad Tatzmannsdorf-Oberschützen-Mariasdorf: no data sheet, but
# the association's one published description of its water is spring water, and
# its three Verbandsgemeinden are exactly the three open municipalities.
TATZ_URL = ("https://www.meinbezirk.at/oberwart/c-lokales/"
            "sanierung-des-hochbehaelters-sulzriegel-sichert-wasserversorgung-fuer-bad-tatzmannsdorf_a2707724")
TATZ_LETTER = ("https://bad-tatzmannsdorf.at/fileadmin/user_upload/"
               "Wasserversorgung_2026_-_Information_.pdf")
TATZ_EV = ("MeinBezirk Oberwart, 25 June 2018, on the association's Sulzriegel reservoir: "
           "\"Täglich wird zwischen 300 und 600m³ Quellwasser eingespeist, weiß Obmann Manfred "
           "Ostermann.\" The association's 2026 information sheet is addressed to \"Liebe "
           "Bürgerinnen, liebe Bürger der Verbandsgemeinden\" and is signed by its Obmann and by "
           "the mayors of Oberschützen, Bad Tatzmannsdorf and Mariasdorf.")
TATZ_NOTE = ("utility-level: the association serves these three municipalities and the only "
             "published description of its water is spring water fed into its reservoirs (springs "
             "count as groundwater); it publishes no per-municipality share, so `low`. The "
             "Wasserverband Südliches Burgenland lists the municipality only among its "
             "\"Teilversorgte Gemeinden\", i.e. \"Wasserversorgung nur bei Bedarf über den WVSB\" "
             "(https://wvsb.at/teilversorgt), so it is not the main supplier. No data sheet on "
             "https://wasser-burgenland.at/ueber-uns.html (the link points to the general member "
             "page). Letter: " + TATZ_LETTER)
for _n in ["Bad Tatzmannsdorf", "Oberschützen", "Mariasdorf"]:
    add(_n, "Groundwater", "low", TATZ_EV,
        "Wasserverband Bad Tatzmannsdorf-Oberschützen-Mariasdorf / MeinBezirk Oberwart",
        TATZ_URL, "2018", TATZ_NOTE)

# Deutsch-Wagram: the public water-right extract of the town's own supply plant
# names a well field and two wells, nothing else.
DW_URL = "https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=N232530R3"
DW_EV = ("NÖ Wasserbuch extract \"SCHUTZGEBIET WVA Deutsch Wagram, Brunnenfeld Fabrikstraße "
         "GF-3575\": \"WVA Deutsch-Wagram GF-3575 - BRUNNEN Deutsch-Wagram, Brunnenfeld "
         "Fabrikstraße, Brunnen I ... Brunnen II\", \"Typ: Brunnen - Trinkwasser\", "
         "Berechtigter \"Stadtgemeinde Deutsch-Wagram\"; the record's purpose is the "
         "\"Erweiterung der zentralen WVA durch Errichtung eines Brunnens auf dem Grundstück "
         "Nr. 72, KG Helmahof, und einer Verbindungsleitung zum bestehenden Wasserwerk\".")
add("Deutsch-Wagram", "Groundwater", "medium", DW_EV,
    "Amt der Niederösterreichischen Landesregierung, Wasserbuch (WIS Niederösterreich)",
    DW_URL, "2026",
    "The town's own supply plant is a well field with two wells in the Marchfeld; the record "
    "names no spring, river or lake intake. It does not publish how much of the municipality it "
    "covers.")

# Vorchdorf: the OÖ Landesrechnungshof names the municipal well, and the rest of
# the municipality is on cooperatives and house wells (both groundwater).
VOR_URL = ("https://land-oberoesterreich.gv.at/Mediendateien/Formulare/Dokumente%20IKD/"
           "Vorchdorf_Pruefbericht.pdf")
VOR_EV = ("Oberösterreichischer Landesrechnungshof, Prüfbericht Marktgemeinde Vorchdorf, "
          "\"Wasserversorgung\": \"Das Wasser wird vom Brunnen im Theuerwanger Forst bezogen. "
          "Zur Sicherstellung der Wasserversorgung mussten zwei Drucksteigerungsanlagen in "
          "Betrieb genommen werden.\" The same chapter gives the connection degree: the "
          "municipal plant supplies \"rund 47 % (3.681 Einwohner)\", \"954 Personen beziehen das "
          "Wasser über Wassergenossenschaften\", \"1.085 Objekte beziehen ihr Wasser aus einem "
          "eigenen\" Brunnen.")
add("Vorchdorf", "Groundwater", "medium", VOR_EV,
    "Oberösterreichischer Landesrechnungshof", VOR_URL, "2016",
    "The municipal supply is a well in the Theuerwanger Forst; the rest of the municipality is "
    "on water cooperatives and house wells, all groundwater. The report names no spring, river "
    "or lake intake.")

# Ebensee am Traunsee: the OÖ Landesrechnungshof reports the public plant's water
# as drawn from springs.
EBE_URL = ("https://land-oberoesterreich.gv.at/Mediendateien/Formulare/Dokumente%20IKD_"
           "Gebarungspr%C3%BCfungen/Ebensee%20am%20Traunsee.pdf")
EBE_EV = ("Oberösterreichischer Landesrechnungshof, Gebarungsprüfung Marktgemeinde Ebensee am "
          "Traunsee, \"Wasserversorgung\": \"Lt. einem von der Gemeinde aufgestellten Vergleich "
          "reduzierten sich die aus Quellen geförderten Wassermengen in den letzten 25 Jahren "
          "deutlich\"; \"An die öffentliche Wasserversorgung sind 7.445 Personen angeschlossen, "
          "was einem Versorgungsgrad von 99,39 % entspricht.\"")
add("Ebensee am Traunsee", "Groundwater", "medium", EBE_EV,
    "Oberösterreichischer Landesrechnungshof", EBE_URL, "2025",
    "The public plant's water is drawn from springs (springs count as groundwater); 99.4 % of "
    "the population is connected. The report names no well field, river or lake intake.")


# Langenzersdorf and Herzogenburg: the same NÖ Wasserbuch route as
# Deutsch-Wagram - the public extract of the municipality's own supply plant
# names a well field or wells.
LAN_URL = "https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=N7545094R3"
LAN_EV = ("NÖ Wasserbuch extract \"WVA Langenzersdorf (EVN Wasser GesmbH) KO-1385\", \"Typ: "
          "Versorgungsanlage - Trinkwasser\", Berechtigter Marktgemeinde Langenzersdorf: "
          "\"Wasserversorgungsanlage (Ortsnetz) für das Gemeindegebiet Langenzersdorf, wobei die "
          "Anspeisung durch die WVA 'Bisamberg-Langenzersdorf' (Brunnenfeld Bisamberg), PostZ "
          "KO-1162, der NÖSIWAG erfolgt\"; the record also states \"bezieht Wasser von WVA EVN "
          "Wasser GesmbH, Rußbachtal KO-1162\".")
add("Langenzersdorf", "Groundwater", "medium", LAN_EV,
    "Amt der Niederösterreichischen Landesregierung, Wasserbuch (WIS Niederösterreich)",
    LAN_URL, "2026",
    "The town's supply plant is fed from the Bisamberg well field (and from EVN Wasser's "
    "Rußbachtal plant); the record names no spring, river or lake intake.")

HRZ_URL = "https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=N236160R3"
HRZ_EV = ("NÖ Wasserbuch extract \"SCHUTZGEBIET Brunnen Oberndorf Ost und West PL-2060\" (Gde "
          "31912 Herzogenburg, KG Oberndorf in der Ebene): \"Gewässer: Grundwasser\"; it covers "
          "\"WVA Herzogenburg PL-2060 - BRUNNEN Herzogenburg, Brunnen Oberndorf Ost PL-2060\" "
          "and \"... Brunnen Oberndorf West PL-2060\".")
add("Herzogenburg", "Groundwater", "medium", HRZ_EV,
    "Amt der Niederösterreichischen Landesregierung, Wasserbuch (WIS Niederösterreich)",
    HRZ_URL, "2026",
    "The town's supply plant draws from the two Oberndorf wells; the record names no spring, "
    "river or lake intake.")


HIM_URL = "https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=N8911321R3"
HIM_EV = ("NÖ Wasserbuch extract \"WVA EVN Wasser GesmbH, Nördliches Wienerfeld BL-1907\" "
          "(Alternativname \"WVA Industrieviertel\"), \"Typ: Versorgungsanlage - Trinkwasser\", "
          "with plant parts in Gde 30732 Himberg, KG Gutenhof: \"Gewässer: I. "
          "Wiener Hochquellenleitung ... GR Grundwasser\", and wells (\"BRUNNEN EVN W...\"). The "
          "earlier pass already used this plant's \"liefert Wasser an\" list to type ten "
          "neighbouring municipalities.")
add("Himberg", "Groundwater", "low", HIM_EV,
    "Amt der Niederösterreichischen Landesregierung, Wasserbuch (WIS Niederösterreich)",
    HIM_URL, "2026",
    "utility-level: the water-right record of EVN's plant names spring water of the I. Wiener "
    "Hochquellenleitung and groundwater wells (both groundwater); the plant serves Himberg "
    "among others and the municipality publishes no intake. No share is given and a local well "
    "may add to it.")

POT_URL = "https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=N1438094R3"
POT_EV = ("NÖ Wasserbuch extract \"WVA GWVV Ebenfurth-Pottendorf BN-2529\", \"Typ: "
          "Versorgungsanlage - Trinkwasser\", Berechtigter Gemeindewasserversorgungsverband "
          "Ebenfurth-Pottendorf: \"Gewässer: SO Wasserversorgungsanlage Pottendorf-Landegg "
          "(PostZ BN-1412) Grundwasser\"; the record lists \"1 Brunnen Pottendorf III\" and "
          "further wells in the KG Landegg, Pottendorf and Siegersdorf.")
add("Pottendorf", "Groundwater", "medium", POT_EV,
    "Amt der Niederösterreichischen Landesregierung, Wasserbuch (WIS Niederösterreich)",
    POT_URL, "2026",
    "The joint municipal supply association of Ebenfurth and Pottendorf draws groundwater from "
    "wells in the Pottendorf basin; the record names no spring, river or lake intake.")


# ---------------------------------------------------------------------------
# 12. Twelfth pass (2026-12-11): the largest remaining towns. This pass began
#     with the NÖ Wasserbuch extract-by-search route, but every web search
#     engine was unavailable from this host for most of the session (see
#     AT/leads.md), so the towns were worked through their own sites, their
#     published inspection reports and one town's waterworks history PDF.
# ---------------------------------------------------------------------------

# Stadtgemeinde Landeck (Tirol): the waterworks' own account of the supply.
LAND_URL = "https://www.landeck.gv.at/gemeindeamt/download/219078098_1.pdf"
LAND_EV = ("Die Wasserversorgung der Stadtgemeinde Landeck (account of the municipal "
           "waterworks): \"Die Stadtgemeinde Landeck bezieht ihr Trinkwasser aus 14 "
           "Hochquellen mit einer Jahresschüttmenge von ca. 500.000 m3 und dem "
           "Horizontalfilterbrunnen Perfuchsbergerau mit einer jährlichen Fördermenge von ca. "
           "300.000 m3.\" The three old deep wells at Perjen were \"vom Netz getrennt und "
           "dienen seither als Lösch-, Nutzwasser- und Notversorgungsbrunnen\".")
add("Landeck", "Groundwater", "high", LAND_EV, "Stadtgemeinde Landeck", LAND_URL, "undated",
    "The two kinds are both groundwater (14 karst springs and one horizontal filter well in "
    "the Perfuchsbergerau), so the category does not depend on the split; the springs carry "
    "about 500,000 of the 800,000 m3 per year (roughly 62 %). The deep wells at Perjen are "
    "utility and emergency water only and do not count. The PDF is linked as "
    "\"Wasserversorgungsanlage\" from https://www.landeck.gv.at/Einrichtungen/Infrastruktur/Wasserwerk")

# Marktgemeinde Gratkorn (Steiermark): the drinking-water test report of the
# municipal plant names the wells and the plant part.
GRAT_URL = "http://www.gratkorn.com/app/download/11178994297/PB263477.pdf?t=1790745302"
GRAT_EV = ("Prüfbericht PB263477 of the Marktgemeinde Gratkorn's drinking-water supply "
           "(sample of 23 September 2026): \"Probenbezeichnung: Monitoring Brunnen I-III vor "
           "UV; Anlagenteil: Pumpenhaus Murlager\"; the second sample is \"Monitoring Brunnen "
           "I-III nach UV\" with \"Vorbehandlung: UV-Desinfektion\".")
add("Gratkorn", "Groundwater", "medium", GRAT_EV, "Marktgemeinde Gratkorn", GRAT_URL, "2026",
    "The report covers the municipal plant's three wells (Brunnen I-III) at the Pumpenhaus "
    "Murlager, which are disinfected with UV; wells count as groundwater. The report gives no "
    "share and the town's \"Wasser\" page "
    "(http://www.gratkorn.com/umwelt/wasser/) names no intake of its own, so the row is "
    "`medium`.")

# Marktgemeinde Jenbach (Tirol): the inspection report of the municipal supply
# plant lists its spring sources.
JEN_URL = "https://www.jenbach.at/system/web/getDocument.ashx?cts=1754042846&fileid=2723939"
JEN_EV = ("Prüfbericht PB251108 (inaq - Institut für Analytik und Qualität GmbH, 7 May 2025), "
          "commissioned by the Marktgemeinde Jenbach, sample 4: \"Probenbezeichnung: "
          "Moosbachquelle (Großvertikalbrunnen), Quellstube (Mühlbacherquelle), Tauchprobe "
          "Einlaufbecken\"; the other sample points are the network and the Laufbrunnen at the "
          "Tenniszentrum.")
add("Jenbach", "Groundwater", "medium", JEN_EV, "Marktgemeinde Jenbach / inaq", JEN_URL,
    "2025",
    "The municipal supply's inspection report samples two spring sources by name (the "
    "Moosbachquelle and the Mühlbacherquelle) and the network; no well field, river or lake "
    "intake is named. Springs count as groundwater. The report gives no share, so the row is "
    "`medium`; it is linked as \"Bericht Trinkwasseruntersuchung\" from "
    "http://www.jenbach.at/Wasserversorgungsanlage_2")

# Marktgemeinde Hörbranz (Vorarlberg): its "Wasserversorgung" page describes
# the water as spring and groundwater.
HOER_URL = "https://www.hoerbranz.at/Buergerservice/Informationen/Wasserversorgung"
HOER_EV = ("Marktgemeinde Hörbranz, \"Wasserversorgung\": \"Die nunmehr eingelangten "
           "Prüfberichte bescheinigen dem untersuchten Quell-, Grund- und Netzwasser ein "
           "positives Ergebnis.\" \"Wir können uns glücklich schätzen, mit ausreichend und "
           "sauberem Quell- bzw. Grundwasser versorgt zu sein.\"")
add("Hörbranz", "Groundwater", "medium", HOER_EV, "Marktgemeinde Hörbranz", HOER_URL, "2026",
    "The municipality describes its water as spring water and groundwater, both of which are "
    "groundwater, so the category does not depend on the split. The page gives no share and "
    "names no individual spring or well.")

# Marktgemeinde St. Johann in Tirol: the 2026 press report names one spring of
# the municipal supply (Quelle 5 in the Reintal) but no share.
SJT_URL = ("https://www.meinbezirk.at/kitzbuehel/c-lokales/"
           "wasser-in-st-johann-quellneufassung-und-auszeichnung_a8034367")
SJT_EV = ("MeinBezirk Kitzbühel, 5 February 2026: \"Ein wichtiger Beitrag für die "
          "Trinkwasserversorgung und Nachhaltigkeit ist die Neufassung der Quelle 5 im Reintal, "
          "die erfolgreich und planmäßig abgeschlossen wurde.\" \"Bereits im August hatten "
          "Mitarbeiter der Wasserabteilung die rund 270 Meter lange Quellableitung verlegt.\"")
add("St. Johann in Tirol", "", "", SJT_EV, "Marktgemeinde St. Johann in Tirol / MeinBezirk "
    "Kitzbühel", SJT_URL, "2026", status="needs check",
    note="The town's water department re-opened \"Quelle 5 im Reintal\", a spring at about "
         "1,350 m, and laid its 270 m spring main, so the municipal supply draws on springs. "
         "The article names that one spring but neither a share nor the other sources, and the "
         "town's own pages (https://www.st.johann.tirol/gemeindeamt/zustaendigkeiten/t/"
         "trinkwasserversorgung) give contact data only, so the row stays `needs check` "
         "instead of being typed groundwater.")


# Stadtgemeinde Mattighofen (OÖ): the audit report's water chapter names the
# spring area and its three well plants.
MAT_URL = ("https://www.land-oberoesterreich.gv.at/Mediendateien/Formulare/Dokumente%20IKD/"
           "Mattighofen_Pruefbericht.pdf")
MAT_EV = ("Prüfungsbericht der Direktion Inneres und Kommunales des Amtes der "
          "Oberösterreichischen Landesregierung über die Einschau in die Gebarung der "
          "Stadtgemeinde Mattighofen, \"Wasserversorgung\": \"Die Wasserversorgung erfolgt aus "
          "dem Quellgebiet im Bereich des Siedlbergs über drei Brunnenanlagen. Das "
          "Gemeindegebiet ist mit insgesamt 1.620 Anschlüssen weitestgehend erschlossen. ... ist "
          "mit einem Anschlussgrad von 99,75 % praktisch Vollversorgung erreicht.\"")
add("Mattighofen", "Groundwater", "medium", MAT_EV,
    "Amt der OÖ Landesregierung, Direktion Inneres und Kommunales", MAT_URL,
    "2011",
    "The town's water comes from the spring area at the Siedlberg through three well "
    "installations; springs and wells are both groundwater. 99.75 % of the municipality is "
    "connected. The report does not give a share of springs against wells, which does not "
    "change the category.")

# Marktgemeinde Garsten (OÖ): member of the Wasserverband Region Steyr, whose
# well lies in Garsten.
GAR_URL = ("https://www.land-oberoesterreich.gv.at/Mediendateien/Formulare/Dokumente%20IKD/"
           "Garsten_Pruefbericht.pdf")
GAR_EV = ("Prüfungsbericht der Bezirkshauptmannschaft Steyr-Land über die Einschau in die "
          "Gebarung der Marktgemeinde Garsten: \"Die Gemeinde ist Mitglied des Wasserverbandes "
          "Region Steyr und bezieht ihr Wasser aus einem verbandseigenen Brunnen.\" The water "
          "chapter adds: \"Der Großteil des Wassers wird aus einem Brunnen gefördert, der sich "
          "im Gemeindegebiet von Garsten befindet, jedoch Eigentum des Wasserverbandes Region "
          "Steyr ist.\"")
add("Garsten", "Groundwater", "low", GAR_EV,
    "Bezirkshauptmannschaft Steyr-Land (Amt der OÖ Landesregierung)", GAR_URL,
    "2013",
    "utility-level: the municipality buys its water from the Wasserverband Region Steyr "
    "(members Steyr, St. Ulrich and Garsten) and the majority of that water is pumped from a "
    "well in Garsten owned by the association - a well, so groundwater. About 60 % of the "
    "population is on the public network; the rest is on water cooperatives or its own wells, "
    "all groundwater. The association's share per municipality is not published.")


# ---------------------------------------------------------------------------
# 13. Thirteenth pass (2026-12-11): the towns named in the brief, worked
#     through their own sites (no search engine was reachable from this host,
#     see AT/leads.md), and a second mining of the NÖ Wasserbuch extracts whose
#     "liefert Wasser an" lists name the supply plants of further municipalities.
# ---------------------------------------------------------------------------

# Marktgemeinde Ebenthal in Kärnten: the "Gemeindebetriebe" page states how the
# municipal water is won.
EBE_URL = "https://ebenthal-kaernten.gv.at/unser-ebenthal/gemeindebetriebe"
EBE_EV = ("Marktgemeinde Ebenthal in Kärnten, \"Gemeindebetriebe\", section "
          "\"Wasserversorgung\": \"Wassergewinnung: mehrere Tiefenbrunnen. Maximale "
          "Wassermenge: 42 Liter / Sek. Durchschnittsbedarf: 14 Liter / Sek.\"; the town serves "
          "\"2.350 Einzelabnehmer sowie mehrere Wassergenossenschaften (diese verteilen das "
          "Wasser an die Haushalte in ihrem Versorgungsbereich)\".")
add("Ebenthal in Kärnten", "Groundwater", "high", EBE_EV,
    "Marktgemeinde Ebenthal in Kärnten", EBE_URL, "undated",
    "The municipality's own statement: several deep wells (Tiefenbrunnen) feed the municipal "
    "network; wells count as groundwater. A part of the population is served by water "
    "cooperatives whose sources the town does not name, so their share is not typed from this "
    "page.")

# Stadtgemeinde Ferlach (Kärnten): "Daten & Fakten" of the Wasserwerk count the
# springs and the two supply plants.
FER_URL = ("https://www.ferlach.at/system/web/abteilung.aspx?detailonr=225031678&"
           "menuonr=225032172")
FER_EV = ("Stadtgemeinde Ferlach, Wasserwerk, \"Ferlachs Trinkwasser - Daten & Fakten\": "
          "\"2 Wasserversorgungsanlagen (Ferlach und Windisch Bleiberg) ... 4 Hochbehälter ... "
          "16 Quellen ... 1 Trinkwasserkraftwerk (HB Unterbergen)\", 164 km of mains and 7,132 "
          "inhabitants.")
add("Ferlach", "Groundwater", "medium", FER_EV, "Stadtgemeinde Ferlach, Wasserwerk", FER_URL,
    "undated",
    "The plant list counts 16 spring catchments and no well, river or lake intake, so the "
    "municipal water is spring water (groundwater). The page gives no share between the two "
    "supply plants (Ferlach and Windisch Bleiberg) and no yield per source, hence `medium`.")

# Stadtgemeinde Zeltweg (Steiermark): the published drinking-water test report
# samples the two wells of the municipal plant at the source.
ZEL_URL = "https://www.zeltweg.at/daten/umwelt/Trinkwasseruntersuchung_2026.pdf"
ZEL_EV = ("Trinkwasseruntersuchung 2026 of the Stadtgemeinde Zeltweg (AGROLAB Austria): "
          "\"Bezeichnung Anlage Stadtgemeinde Zeltweg 8/330\", sample \"P1 Brunnen Farrach\" "
          "(Auslaufhahn) and sample \"P2 Brunnen Pfaffendorf\", each with \"Rückschluß auf "
          "Grundwasser JA\"; the other samples are network points (kindergartens).")
add("Zeltweg", "Groundwater", "medium", ZEL_EV, "Stadtgemeinde Zeltweg / AGROLAB Austria",
    ZEL_URL, "2026",
    "The two sources of the municipal supply named in the report are wells (Brunnen Farrach and "
    "Brunnen Pfaffendorf), both with a positive groundwater inference; wells count as "
    "groundwater. The report names no spring, river or lake intake and gives no share. It is "
    "linked as \"Trinkwasseruntersuchung 2026\" from "
    "https://www.zeltweg.at/de/umwelt_und_energie/Wasserguete.asp")

# Stadtgemeinde Pressbaum (NÖ): the town publishes EVN Wasser's drinking-water
# report, whose "Brunnenfeld" column names the sources of each supply point.
PRE_URL = "https://www.pressbaum.at/Aktuelle_Wasserbefunde_22"
PRE_EV = ("Stadtgemeinde Pressbaum, \"Aktuelle Wasserbefunde\", publishes EVN Wasser's report "
          "(\"EVN Wasser - Befund Oktober 2026\", sample of 12 May 2026). Its table gives, per "
          "\"Abgabestelle\" in Pressbaum, the \"Brunnenfeld\": \"Rekawinkel Kaiserspitz ... MA31 "
          "Wiener Wasser / Brunnenfelder Pottenbrunn und Böheimkirchen\", \"Preßbaum-Sanatorium "
          "... Brunnenfelder Pottenbrunn und Böheimkirchen\", \"Altenheim Haitzawinkel ... "
          "Brunnenfelder Pottenbrunn und Böheimkirchen\".")
add("Pressbaum", "Groundwater", "low", PRE_EV, "Stadtgemeinde Pressbaum / EVN Wasser", PRE_URL,
    "2026",
    "utility-level: the town buys its water from EVN Wasser, and the supply points in Pressbaum "
    "are fed from EVN's well fields Pottenbrunn and Böheimkirchen and, at Rekawinkel, from "
    "Vienna's high-spring main (MA31 Wiener Wasser) - wells and karst springs, both groundwater. "
    "The report gives two possible results per supply point and no share, and a local plant may "
    "add; hence `low`.")

# NÖ Wasserbuch, "WVA EVN Wasser GesmbH, Nördliches Wienerfeld BL-1907": the
# "liefert Wasser an" list names the supply plants of nine further municipalities
# of the Bruck an der Leitha and Mödling districts that were still open. The
# plant's water is the I. Wiener Hochquellenleitung and groundwater wells.
EVN2_URL = "https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=N8911321R3"
EVN2_HEAD = ("NÖ Wasserbuch extract \"WVA EVN Wasser GesmbH, Nördliches Wienerfeld BL-1907\" "
             "(Alternativname \"WVA Industrieviertel\"), \"Typ: Versorgungsanlage - "
             "Trinkwasser\": \"Gewässer: I. Wiener Hochquellenleitung (Postzahl NK-1000); GR "
             "Grundwasser\", with wells in Moosbrunn, Wienerherberg and Maria Enzersdorf. Its "
             "\"liefert Wasser an\" list names ")
EVN2_NOTE = ("utility-level: the water-right record of EVN Wasser's plant names the "
             "municipality's supply plant among its recipients; that water is spring water of "
             "the I. Wiener Hochquellenleitung and groundwater from EVN's wells, both "
             "groundwater. The municipality publishes no intake of its own and the record gives "
             "no share; local wells or cooperatives may add, so the row is `low`.")
for _name, _plant in [
        ("Ebergassing", "\"WVA Ebergassing (zus. EVN Wasser GesmbH) BL-2182\" and \"WVA "
                        "Ebergassing, Wienerherberg (zus. EVN Wasser GesmbH) BL-1875\""),
        ("Lanzendorf", "\"WVA EVN Wasser GesmbH, Lanzendorf BL-1981\""),
        ("Maria-Lanzendorf", "\"WVA EVN Wasser GesmbH, Maria-Lanzendorf BL-1917\""),
        ("Schwadorf", "\"WVA EVN Wasser GesmbH, Schwadorf BL-1905\""),
        ("Gramatneusiedl", "\"WVA Gramatneusiedl (EVN Wasser GesmbH) BL-2071\""),
        ("Leopoldsdorf", "\"WVA Leopoldsdorf (EVN Wasser GesmbH) BL-2028\""),
        ("Moosbrunn", "\"WVA Moosbrunn (EVN Wasser GesmbH) BL-1908\""),
        ("Rauchenwarth", "\"WVA Rauchenwarth (EVN Wasser GesmbH) BL-1783\""),
        ("Zwölfaxing", "\"WVA Zwölfaxing (EVN Wasser GmbH) BL-1899\"")]:
    add(_name, "Groundwater", "low", EVN2_HEAD + _plant + ".", 
        "Amt der Niederösterreichischen Landesregierung, Wasserbuch (WIS Niederösterreich)",
        EVN2_URL, "2026", EVN2_NOTE)

# Klein-Neusiedl: the same route through EVN Wasser's "An der Leitha" plant,
# whose extract names the Klein-Neusiedl supply plant among its recipients.
KN_URL = "https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=N1220465R3"
KN_EV = ("NÖ Wasserbuch extract \"WVA EVN Wasser, An der Leitha BL-837\", \"Typ: "
         "Versorgungsanlage - Trinkwasser\": \"Gewässer: GR Grundwasser\", well fields Petronell, "
         "Hof/Leithagebirge, Reisenberg and Mitterndorf; its \"liefert Wasser an\" list names "
         "\"WVA EVN Wasser GesmbH, Klein-Neusiedl BL-1968\".")
add("Klein-Neusiedl", "Groundwater", "low", KN_EV,
    "Amt der Niederösterreichischen Landesregierung, Wasserbuch (WIS Niederösterreich)",
    KN_URL, "2026",
    "utility-level: the water-right record of EVN Wasser's \"An der Leitha\" plant lists the "
    "municipality's supply plant as a recipient and gives groundwater (\"GR Grundwasser\") as the "
    "water body, so the row is groundwater. The municipality publishes no intake of its own and "
    "the record gives no share, so the row is `low`.")


# ---------------------------------------------------------------------------
# 14. Fourteenth pass (2026-12-11): the Niederösterreich Wasserbuch crawled
#     through its related-plant links. Every public plant extract
#     (wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=…) hyperlinks all related plants
#     under "bezieht Wasser von" and "liefert Wasser an", so AT/noe_crawl.py
#     walks the register breadth-first from seven known seeds and
#     AT/noe_rows.py turns the unambiguous plants into the rows in
#     AT/noe_evidence.py. A municipality is typed only when every plant of it
#     in the register resolves to one kind; a delivery-list row (the plant of
#     the municipality named as a recipient of a groundwater plant) is
#     `low` and marked utility-level. Municipalities that already have a row
#     are never overwritten.
# ---------------------------------------------------------------------------
sys.path.insert(0, HERE)
from noe_evidence import ROWS as _NOE_ROWS  # noqa: E402
from noe_evidence import SRC as _NOE_SRC  # noqa: E402
from noe_evidence import YEAR as _NOE_YEAR  # noqa: E402

for _r in _NOE_ROWS:
    if _r["muni"] not in ENAME:
        add(_r["muni"], _r["cat"], _r["conf"], _r["ev"], _NOE_SRC, _r["url"],
            _NOE_YEAR, _r["note"], lau_id=_r["lau_id"])


# ---------------------------------------------------------------------------
# 15. Sixteenth pass (2026-12-14): the Salzburg and Tirol Wasserbuch.
#     Salzburg, Tirol and Steiermark serve the same public plant extract as
#     Niederösterreich, and the Tirol open-data layer "Wasserinformationen"
#     (data.tiris) lists every water-right plant with its ANL_ID and GEMNR.
#     AT/wis_crawl.py walks the Salzburg register from the Wasserverband
#     Salzburger Becken seed; AT/tirol_harvest.py fetches, for every open
#     Tyrolean municipality, the extracts of its candidate supply plants;
#     AT/wis_rows.py keeps the plants whose water right names a "WVA" and
#     whose inline intake plants (Quelle, Brunnen, Grundwasseranlage) all
#     resolve to one kind. Rows are never written over an existing value.
# ---------------------------------------------------------------------------
from wis_evidence import ROWS as _WIS_ROWS  # noqa: E402

for _r in _WIS_ROWS:
    if _r["muni"] not in ENAME:
        add(_r["muni"], _r["cat"], _r["conf"], _r["ev"], _r["src"], _r["url"],
            "2026", _r["note"], lau_id=_r["lau_id"])


# ---------------------------------------------------------------------------
# 17. Seventeenth pass (2026-12-14): Salzburg's open supply-area layer.
#     The Land Salzburg publishes every drinking-water supply area as open
#     data ("Wasserversorgungsgebiete Land Salzburg", CC BY 4.0, OGD portal).
#     Each polygon carries the WIS plant id (ANL_ID) and the plant's annual
#     output to the network, so a polygon can be read with the public WIS
#     extract of that plant (type, operator category "Sparte", intake plants)
#     and weighted by its share of the municipality's published volume.
#     AT/sb_rows.py applies the reading rules (public supply plants only,
#     one kind per plant, more than 50 % of the volume) and writes
#     AT/sb_evidence.py. Rows are never written over an existing value.
# ---------------------------------------------------------------------------
from sb_evidence import ROWS as _SB_ROWS  # noqa: E402

for _r in _SB_ROWS:
    if _r["muni"] not in ENAME:
        add(_r["muni"], _r["cat"], _r["conf"], _r["ev"], _r["src"], _r["url"],
            "2026", _r["note"], lau_id=_r["lau_id"])


# ---------------------------------------------------------------------------
# 19. Eighteenth pass (2026-12-14): Kärnten's Wasserbuch through KAGIS.
#     The Land Kärnten publishes its water-right register as a queryable ArcGIS
#     layer set (gis.ktn.gv.at, "WebGIS/Wasserbuch"): layer 31 holds every
#     Versorgungsanlage with its operator category ("Sparte"), layer 34 every
#     plant with the municipality of its property and the public WIS extract
#     URL (info.ktn.gv.at/wbonline/wbo_wb_auszug.aspx?ANL_ID=…). The extract
#     prints the plant tree with every intake plant and its type, so
#     AT/ktn_rows.py reads the public supply plants of each open municipality,
#     requires spring/well/groundwater intakes only, and writes
#     AT/ktn_evidence.py. Rows are never written over an existing value.
# ---------------------------------------------------------------------------
from ktn_evidence import ROWS as _KTN_ROWS  # noqa: E402

for _r in _KTN_ROWS:
    if _r["muni"] not in ENAME:
        add(_r["muni"], _r["cat"], _r["conf"], _r["ev"], _r["src"], _r["url"],
            "2026", _r["note"], status=_r.get("status", "found"),
            lau_id=_r["lau_id"])


# ---------------------------------------------------------------------------
# 21. Nineteenth pass (2026-12-14): Oberösterreich and Burgenland through their
#     provincial water-book registers, and the Oberösterreich water cooperatives.
#     (a) OÖ: DORIS serves the water-right register through the same webgis-cloud
#         API as Burgenland's map; the layer "Trinkwasseranlagen (Wasserbuch)"
#         returns every drinking-water plant as a point with its WIS id, and the
#         public extract (e-gov.ooe.gv.at/wiswb2/wbo_wb_auszug.aspx?ANL_ID=…)
#         prints the plant tree, the holder and the "Lage: Gde" municipality.
#         AT/ooe_rows.py applies the reading rules (public holder, plant stands in
#         the municipality, springs/wells only) and writes AT/ooe_evidence.py.
#     (b) Burgenland: the "Geodaten Burgenland" map answers the layer query
#         wis@geodaten:versorgungsanlagen with every supply plant and its public
#         extract (wis.bgld.gv.at/WISOnline/…); AT/bgld_rows.py applies the same
#         rules as the Kärnten pass (Sparte = public supply, springs/wells only)
#         and writes AT/bgld_evidence.py.
#     (c) OÖ: the water cooperatives' own "Anlagenbeschreibung" on ooewasser.at,
#         one page per cooperative, read by AT/ooe_wg_rows.py into
#         AT/ooe_wg_evidence.py for the municipalities the register does not
#         cover. Utility-level, `low`.
#     Rows are never written over an existing value.
# ---------------------------------------------------------------------------
from ooe_evidence import ROWS as _OOE_ROWS  # noqa: E402

for _r in _OOE_ROWS:
    if _r["muni"] not in ENAME:
        add(_r["muni"], _r["cat"], _r["conf"], _r["ev"], _r["src"], _r["url"],
            "2026", _r["note"], status=_r.get("status", "found"),
            lau_id=_r["lau_id"])

from bgld_evidence import ROWS as _BGLD_ROWS  # noqa: E402

for _r in _BGLD_ROWS:
    if _r["muni"] not in ENAME:
        add(_r["muni"], _r["cat"], _r["conf"], _r["ev"], _r["src"], _r["url"],
            "2026", _r["note"], status=_r.get("status", "found"),
            lau_id=_r["lau_id"])

from ooe_wg_evidence import ROWS as _OOEWG_ROWS  # noqa: E402

for _r in _OOEWG_ROWS:
    if _r["muni"] not in ENAME:
        add(_r["muni"], _r["cat"], _r["conf"], _r["ev"], _r["src"], _r["url"],
            "2026", _r["note"], status=_r.get("status", "found"),
            lau_id=_r["lau_id"])


# ---------------------------------------------------------------------------
# 18. Direct pages of the largest remaining towns (2026-12-14).
# ---------------------------------------------------------------------------
add("Fohnsdorf", "Groundwater", "medium",
    "Gemeindezeitung Fohnsdorf 06/2026, foreword of the mayor: \"Ein weiterer "
    "Schwerpunkt ist derzeit die nachhaltige Sicherung der Fohnsdorfer "
    "Wasserversorgung mit wertvollem Quellwasser. Hier laufen aktuell die "
    "Vorarbeiten zum geplanten Wiederanschluss der Flaisenquelle in Sillweg an das "
    "örtliche Wasserversorgungsnetz.\" Spring water is groundwater.",
    "Marktgemeinde Fohnsdorf, Gemeindezeitung 06/2026",
    "https://fohnsdorf.at/de/gemeindezeitung/index.asp?file_id=2407&id=7270", "2026",
    "The foreword calls the supply spring water and names the Flaisenquelle; no share "
    "is given, so `medium`. The supply is run by the municipality's KWM Fohnsdorf "
    "Versorgungsbetriebe GmbH.")


# ---------------------------------------------------------------------------
# 20. Eighteenth pass (2026-12-14): three more open towns read directly.
#     Two Niederösterreich towns are typed from the public Wasserbuch extract of
#     their own supply plant (the plant tree lists the wells); Engerwitzdorf
#     from the mayor's statement in the regional press that the municipality's
#     own deep wells cover the whole supply. Rows are never written over an
#     existing value.
# ---------------------------------------------------------------------------
add("Melk", "Groundwater", "medium",
    "NÖ Wasserbuch extract \"WVA StGde Melk ME-445\" (\"Typ: Versorgungsanlage - "
    "Trinkwasser\", Berechtigter \"Stadtgemeinde Melk\"; \"Gewässer: Grundwasser, "
    "Pielach\"): its \"Baum\" lists \"BRUNNEN StGde Melk, Brunnen Kolomaniau ME-445\" "
    "and \"BRUNNEN StGde Melk, Brunnen Spielberg ME-445\", both \"Typ: Brunnen - "
    "Trinkwasser\" with \"Gewässer: Grundwasser\". The two wells on the Pielach supply "
    "the town; no river intake is recorded.",
    "Amt der Niederösterreichischen Landesregierung, Wasserbuch (WIS Niederösterreich)",
    "https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=N3391865R3", "2026",
    "The plant's own \"Gewässer\" field also names the Pielach, the river the two "
    "wells stand beside; the plant tree lists wells only, and a bare river name is not "
    "read as a surface-water intake (same rule as the fourteenth pass). The record "
    "gives no share, so `medium`.")

add("Ybbs an der Donau", "Groundwater", "medium",
    "NÖ Wasserbuch extract \"SCHUTZGEBIET Brunnen 2-4, WVA Ybbs/Donau, ME-176\" "
    "(\"Gewässer: Grundwasser\"): it \"besteht aus\" the three plants of the town's "
    "waterworks, \"WVA Ybbs an der Donau ME-176 - BRUNNEN WVA Ybbs/Donau, Brunnen 2 / "
    "Brunnen 3 / Brunnen 4, ME-176\", the last with the alternative name \"WVA "
    "Ybbs/Donau, Brunnenfeld Göttsbach, HF-Brunnen\".",
    "Amt der Niederösterreichischen Landesregierung, Wasserbuch (WIS Niederösterreich)",
    "https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=N236989R3", "2026",
    "The extract is the protection-zone record of the town's well field; it names the "
    "three wells of the WVA and gives groundwater as the water body. No share is "
    "published, so `medium`.")

add("Engerwitzdorf", "Groundwater", "medium",
    "MeinBezirk Urfahr-Umgebung, 3 November 2022: \"Wir sind in der glücklichen Lage, "
    "dass wir durch unsere eigenen Tiefbrunnen die gesamte Wasserversorgung in der "
    "Gemeinde abdecken können\", sagt Bürgermeister Herbert Fürst; the article reports "
    "the new deep well at Weidenweg in Schweinbach (5 l/s) and the earlier deep wells.",
    "Gemeinde Engerwitzdorf / MeinBezirk Urfahr-Umgebung",
    "https://www.meinbezirk.at/urfahr-umgebung/c-lokales/neuer-tiefbrunnen-in-schweinbach-errichtet_a5677195",
    "2022",
    "The mayor states that the municipality's own deep wells cover the whole supply; "
    "the OÖ Landesrechnungshof report of 2025 (GA_Gemeinde_Engerwitzdorf) confirms "
    "\"gemeindeeigenen Brunnenanlagen\" for the municipal network, which serves 75 % of "
    "the inhabitants, while water cooperatives supply the rest. No share of the wells "
    "in the total is published, so `medium`.")


def norm(s):
    s = s.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        s = s.replace(a, b)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s)


NO_SOURCE_NOTE = ("No municipality-specific source found. Austria's public supply is "
                  "almost entirely ground and spring water (BMLUK); the national "
                  "groundwater average applies.")


def main():
    rows = list(csv.DictReader(open(MUNI)))
    byname = {}
    for r in rows:
        byname.setdefault(norm(r["LAU_NAME"]), []).append(r)

    pinned = set(LID.values())          # names resolved by lau_id instead
    unresolved = [n for n in ENAME if n not in pinned
                  and (norm(n) not in byname or len(byname[norm(n)]) != 1)]
    if unresolved:
        print("UNRESOLVED NAMES:", unresolved, file=sys.stderr)

    out, used = [], set()
    for r in rows:
        cand = byname.get(norm(r["LAU_NAME"]), [])
        e = None
        if r["LAU_ID"] in LID:                 # name shared by two LAU units
            e = ENAME[LID[r["LAU_ID"]]]
            used.add(LID[r["LAU_ID"]])
        elif len(cand) == 1:
            for nm, v in ENAME.items():
                if norm(nm) == norm(r["LAU_NAME"]):
                    e = v
                    used.add(nm)
                    break
        if e is None:
            out.append(["AT", r["LAU_ID"], r["LAU_NAME"], r["POP_2021"], "", "",
                        "", "", "", "", "", "", "no source found", NO_SOURCE_NOTE,
                        "", "", ""])
            continue
        # Every AT value is groundwater, so the three water-body columns stay blank.
        out.append(["AT", r["LAU_ID"], r["LAU_NAME"], r["POP_2021"], "", "",
                    e["cat"], e["conf"], e["ev"], e["src"], e["url"], e["year"],
                    e["status"], e["note"], "", "", ""])

    with open(OUT, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        w.writerows(out)

    unused = [n for n in ENAME if n not in used]
    if unused:
        print("UNUSED ENTRIES:", unused, file=sys.stderr)
    print("rows", len(out), "found", sum(1 for x in out if x[12] == "found"))


if __name__ == "__main__":
    main()
