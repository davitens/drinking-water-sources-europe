#!/usr/bin/env python3
"""Municipality findings for Kanton Bern, one row per municipality searched by hand (not by the trinkwasser.ch pass).

Each row carries the page that was opened and the sentence it rests on. `scope=utility` means the statement is the
supplier's for its whole network and the municipality is one it names as served (CONTRIBUTING.md: confidence=low,
"utility-level" in notes).

Output: findings.csv
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent

# (municipality as in the LAU list, category, confidence, evidence, source_name, source_url, year, notes, scope)
FINDINGS = [
    ("Bern", "Groundwater", "high",
     "Energie Wasser Bern publishes the origin of the water it distributes as \"Aus Quellen 0%\" and \"Aus Grundwasser "
     "100%\" [from springs 0%, from groundwater 100%]; the groundwater is drawn from the Emmental and Aaretal well "
     "fields (Aeschau, Kiesen, Belpau) and needs no treatment. All properties in the city are connected to this network.",
     "Energie Wasser Bern (ewb) — Beste Wasserqualität in Bern",
     "https://www.ewb.ch/angebot/aues-fuer-baern/wasserversorgung/wasserqualitaet.php", "2026",
     "Utility and municipality coincide (ewb distributes only in the city of Bern; production is the WVRB's).", "municipality"),
    ("Thun", "Groundwater", "high",
     "Energie Thun: \"Das Thuner Trinkwasser stammt zu rund 25 Prozent aus Quellen und zu 75 Prozent aus Grundwasser\" "
     "[about 25% from springs and 75% from groundwater].",
     "Energie Thun AG — Wasser", "https://energiethun.ch/privatkunden/wasser", "2025",
     "Distribution area is Thun (the municipal water service); production is by the regional WARET AG.", "municipality"),
    ("Münsingen", "Groundwater", "medium",
     "\"Das Wasser in Münsingen stammt aus Quell- und Grundwasser\" [comes from spring and groundwater]: the spring "
     "water from the Holz/Toppwald area in Niederhünigen, the groundwater from two well shafts near the Schützenfahr.",
     "InfraWerke Münsingen — Wasserversorgung",
     "https://www.inframuensingen.ch/versorgung/wasserversorgung", "undated",
     "Both kinds are groundwater under the project's categories (springs count as groundwater). The WVRB also delivers "
     "to Münsingen as a supplement.", "municipality"),
    ("Urtenen-Schönbühl", "Groundwater", "medium",
     "\"Das Trinkwasser stammt aus regionalem Quellwasser, Pumpwerken und dem Fassungsgebiet Emmental (Aeschau)\" "
     "[regional spring water, pump works and the Emmental (Aeschau) well field] — springs and groundwater only.",
     "Gemeinde Urtenen-Schönbühl — Wasserversorgung",
     "https://www.urtenen-schoenbuehl.ch/wasserversorgung", "undated",
     "The page loaded when read and returned a connection timeout when re-checked the same day; the quote is from the "
     "loaded copy.", "municipality"),
    ("Saanen", "Groundwater", "medium",
     "In the 2025 drinking-water quality notice \"Davon entfielen 80,98 % auf Quellwasser und 19,02 % auf Grundwasser\" "
     "[80.98% of it came from spring water and 19.02% from groundwater].",
     "Gemeinde Saanen — Information über die Qualität des öffentlichen Trinkwassers 2025",
     "https://www.saanen.ch/de/aktuelles/meldungen/Information-Trinkwasser-2025.php", "2025",
     "The notice loaded when read (via the municipality's own site) and its server reset the connection when "
     "re-checked the same day; the quote is from the loaded copy.", "municipality"),
    ("Schwarzenburg", "Groundwater", "medium",
     "\"Die Trinkwasserversorgung wird aus Quellen und Grundwasser sichergestellt\" [the drinking-water supply is "
     "secured from springs and groundwater].",
     "Gemeinde Schwarzenburg — Zahlen und Fakten, Wasser",
     "https://www.schwarzenburg.ch/portraet/zahlen-und-fakten/wasser/", "undated",
     "Springs and groundwater only; no share given, but both count as Groundwater.", "municipality"),
    ("Sumiswald", "Groundwater", "low",
     "Energie AG Sumiswald, on the drought: \"Die Menge ist nun wieder ausreichend, damit die Wasserbezüger ... mit "
     "Quellwasser versorgt werden können und kein Wasser mehr aus dem Grundwasser im Pumpwerk gefördert werden muss\" "
     "[the spring yield suffices again, so no groundwater has to be pumped] — springs normally, a groundwater pump "
     "works as the reserve.",
     "Gemeinde Sumiswald — Meldung 'Wasser sparen'", "https://www.sumiswald.ch/de/aktuelles/meldungen/Wasser-sparen.php",
     "2026", "Standby groundwater does not change the kind: springs are groundwater anyway. The page loaded when "
     "read and returned a connection reset when re-checked the same day; the quote is from the loaded copy.",
     "municipality"),
    ("Port", "Groundwater", "medium",
     "\"Das Trinkwasser ist Grundwasser und stammt aus den Fassungen Gimmiz (Walperswil)\" [the drinking water is "
     "groundwater from the Gimmiz well field in Walperswil].",
     "Einwohnergemeinde Port — EWV Port, Wasserqualität", "https://www.ewvport.ch/wasserqualit%C3%A4t-dev/", "undated",
     "Port buys from the Wasserverbund Seeland AG (Gimmiz).", "municipality"),
    ("Ins", "Groundwater", "low",
     "WAGROM reports \"Quellwasser pro Jahr 620'000 m3, Grundwasser pro Jahr 1'540'000 m3\" [620,000 m³ of spring water "
     "and 1,540,000 m³ of groundwater a year], i.e. about 71% groundwater; it feeds \"Quell- und Grundwasser\" into "
     "the network from 11 pump stations.",
     "WAGROM Wasserversorgung — geförderte Wassermenge", "https://www.wagrom.ch/system/gefoerderte-wassermenge/",
     "undated", "utility-level: WAGROM is the supply of Ins (AWA supply list) and serves several municipalities of the "
     "Grosses Moos; the volumes are the utility's total.", "utility"),
    ("Konolfingen", "Groundwater", "medium",
     "The Wasserverbund Kiesental (WAKI), Konolfingen's supply, produces with \"2 Grundwasserfassungen, 4 Quellgebiete\" "
     "[2 groundwater well fields and 4 spring areas] plus 6 pump works and 12 reservoirs — no lake or river intake.",
     "Wasserverbund Kiesental (WAKI)", "https://www.waki.ch/", "undated",
     "utility-level: WAKI supplies Konolfingen and neighbouring Kiesental municipalities.", "utility"),
    ("Unterseen", "Groundwater", "high",
     "\"Es stammt zu rund 98 % aus Quellen im Saxettal, die restlichen Mengen werden im Grundwasserpumpwerk Matten "
     "gefördert\" [about 98% comes from springs in the Saxettal, the rest is pumped from groundwater at Matten]; the "
     "IBI supplies Unterseen, Interlaken and Matten with drinking water.",
     "Industrielle Betriebe Interlaken AG (IBI) — Trinkwasserqualität",
     "https://www.ibi.ch/angebote-produkte/wasser/trinkwasserqualitaet", "2026",
     "Springs count as groundwater, so 98% of the water is groundwater.", "municipality"),
    ("Matten bei Interlaken", "Groundwater", "high",
     "\"Es stammt zu rund 98 % aus Quellen im Saxettal, die restlichen Mengen werden im Grundwasserpumpwerk Matten "
     "gefördert\" [about 98% springs in the Saxettal, the rest groundwater from the Matten pump works]; the IBI "
     "supplies Unterseen, Interlaken and Matten.",
     "Industrielle Betriebe Interlaken AG (IBI) — Trinkwasserqualität",
     "https://www.ibi.ch/angebote-produkte/wasser/trinkwasserqualitaet", "2026",
     "The groundwater pump works is in this municipality; springs count as groundwater.", "municipality"),

    ("Steffisburg", "Groundwater", "high",
     "NetZulg, the municipal water service: \"Steffisburger Trinkwasser stammt aus den Grundwasserpumpwerken Burgergut "
     "und Amerikaegge\" [Steffisburg's drinking water comes from the Burgergut and Amerikaegge groundwater pump works].",
     "NetZulg AG — Wasserversorgung Steffisburg", "https://www.netzulg.ch/wasser", "2026",
     "Municipality-level: both sources are groundwater pump works.", "municipality"),
    ("Adelboden", "Groundwater", "low",
     "The Licht- und Wasserwerk Adelboden (LWA) supplies Adelboden from its own spring catchment: \"Ein Geschenk der "
     "Natur — Das LWA ist verantwortlich für die Wasserversorgung in Adelboden\" and \"Unser Quellgebiet im Überblick\" "
     "[our spring catchment area]; no lake or river intake is named.",
     "Licht- und Wasserwerk Adelboden AG (LWA) — Wasser", "https://www.lwa.ch/de/Info/Wasser", "undated",
     "Springs count as groundwater; the page names the spring catchment but no share.", "municipality"),
]

# Wasserverbund Kiesental AG (WAKI): founding municipalities (1999) plus Häutligen (2006); produces from 2 groundwater
# well fields and 4 spring areas, no surface water.
WAKI = ["Konolfingen", "Grosshöchstetten", "Bowil", "Zäziwil", "Häutligen", "Freimettigen", "Mirchel", "Oberhünigen",
        "Oberthal"]
for m in WAKI:
    FINDINGS.append((
        m, "Groundwater", "low",
        "The Wasserverbund Kiesental (WAKI) lists this municipality among its member municipalities and produces its "
        "water from \"2 Grundwasserfassungen, 4 Quellgebiete\" [2 groundwater well fields, 4 spring areas] — no lake or "
        "river intake.",
        "Wasserverbund Kiesental (WAKI) — Wasserproduktion / Geschichte", "https://www.waki.ch/", "undated",
        "utility-level: WAKI supplies the municipality's network; member list on waki.ch/geschichte/. Springs count as "
        "groundwater.", "utility"))

# Wasserverbund Region Bern AG (WVRB): the municipalities it names as shareholders it supplies, and its own statement
# that it draws on groundwater well fields only.
WVRB = ["Zollikofen", "Münchenbuchsee", "Bolligen", "Vechigen", "Wichtrach", "Kehrsatz", "Kirchlindach", "Stettlen",
        "Rubigen", "Bremgarten bei Bern", "Mattstetten", "Bäriswil", "Frauenkappelen"]
for m in WVRB:
    FINDINGS.append((
        m, "Groundwater", "low",
        "The Wasserverbund Region Bern AG names this municipality among its shareholders and states \"Die WVRB AG kann "
        "auf fünf leistungsfähige Grundwasserfassungen im Aare- und Emmental zurückgreifen\" [five high-capacity "
        "groundwater well fields in the Aare and Emmental valleys]; it lists no lake or river intake.",
        "Wasserverbund Region Bern AG (WVRB) — Versorgungsgebiet",
        "https://www.wvrb.ch/ueber-uns/versorgungsgebiet", "undated",
        "utility-level: WVRB supplies the municipality's network (shareholder municipality); the groundwater statement "
        "is on wvrb.ch/unser-wasser/dargebot-und-nachfrage. A municipality served through a contract delivery instead "
        "(Köniz, Münsingen, Belp, Mühleberg) is not filled this way.", "utility"))

rows = []
for name, cat, conf, ev, src, url, year, notes, scope in FINDINGS:
    rows.append({"municipality": name, "found_category": cat, "confidence": conf, "evidence": ev,
                 "source_name": src, "source_url": url, "year": year, "notes": notes, "scope": scope})

pd.DataFrame(rows).drop_duplicates("municipality", keep="first").to_csv(HERE / "findings.csv", index=False)
print(len(rows), "findings")
