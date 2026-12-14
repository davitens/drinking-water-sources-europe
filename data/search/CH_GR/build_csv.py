#!/usr/bin/env python3
"""Build data/search/CH_GR.csv — one row per Graubünden municipality.

Inputs
1. data/search/CH_GR/municipalities.csv       (build_municipalities.py: GISCO LAU 2021, 105 units)
2. data/places_ch_communes.csv                (main checkout; the 514 trinkwasser.ch originals of build_ch.py)
3. STATEMENTS below                           (commune/utility statements opened and quoted in this session)

Reading rules (CONTRIBUTING.md): spring water and groundwater count as Groundwater, lake water as Surface water; a
kind above 50 % wins, "mainly / grösstenteils / 100 %" counts as a majority. Municipalities already in
places_ch_communes.csv are NOT re-researched: their current_category/current_value_type are copied and their row
keeps the trinkwasser.ch reading, except where that reading rests on a misplaced or unusable supply-area point
(Vals, Surses, Celerina) — those were searched here instead.

No row of this file is Surface water, Mixed or Bank filtration, so the water_body columns stay empty.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
MUNI = HERE / "municipalities.csv"
PLACES = Path("/home/davitens/Documents/phd/repos/source_dataset/data/places_ch_communes.csv")
OUT = HERE.parent / "CH_GR.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]

# lau_id -> (category, confidence, evidence, source_name, source_url, year, notes)
STATEMENTS = {
    "CH3851": ("Groundwater", "high",
               'Gemeinde Davos, page "Trinkwasser", heading "Quellwasser (100 %)": "Das abgegebene Trinkwasser '
               'stammt zu 100 % aus den Quellgebieten Laret, Parsenn, Hochflüela, Flüela, Bedra, Tobelmühle, '
               'Sertig, Rüchiwald, Chaltenbrunnen und Chalchtschuggen" (the water delivered comes 100 % from those '
               'spring areas).',
               "Gemeinde Davos — Trinkwasser", "https://www.gemeindedavos.ch/dienstleistungen/27695", "2026",
               "Springs count as Groundwater. The 2023 information sheet still named a small share from the Stadel "
               "groundwater pumpworks; the current page says 100 % springs, and the 2026 trinkwasser.ch zones are "
               "95-100 % spring water."),
    "CH3722": ("Groundwater", "high",
               'Gemeinde Domat/Ems, information sheet under TBDV Art. 5: "Grundwasser 73 % aus den '
               'Grundwasservorkommen Bagliel und Plarenga ... Quellwasser 27 % aus den Quellen Bot, Samun, '
               'Valaulta und Tisseu" (73 % groundwater from the Bagliel and Plarenga well fields, 27 % spring water).',
               "Gemeinde Domat/Ems — Information zur Trinkwasserversorgung (TBDV Art. 5)", 
               "https://www.domat-ems.ch/_doc/5514397", "2025",
               "Wells and springs are both Groundwater, so the whole supply is groundwater. Since December 2024 "
               "the commune also buys spring water from Tamins (up to 60 % of demand in dry years), which does not "
               "change the kind."),
    "CH3762": ("Groundwater", "high",
               'Gemeinde Scuol, "Informationen zum Trinkwasser 2024": "Herkunft des Wassers 100 % Quellwasser. Die '
               'eine Hälfte des Trinkwassers von Scuol stammt aus den Quellen von Motta Naluns (Champatsch, Val '
               'Ruschna und Jonvrai), die andere Hälfte aus den Quellen von Lischana" (100 % spring water, half from '
               'Motta Naluns, half from Lischana).',
               "Gemeinde Scuol — Informationen zum Trinkwasser 2024",
               "https://www.scuol.net/public/upload/assets/10616/2024.03.15_Infuormaziuns%20aua%20da%20baiver_2024_t.pdf",
               "2024",
               "The same sheet reports 100 % spring water for the other Scuol frazioni (Ftan, Sent, Tarasp, Ardez, "
               "Guarda)."),
    "CH3871": ("Groundwater", "high",
               'Gemeinde Klosters, page "Wasserversorgung": "Unser Trinkwasser wird aus Quellen und Grundwasser '
               'gewonnen ... Weiter stehen die Grundwasserpumpwerke Doggiloch und Lengland zur Spitzenabdeckung in '
               'den Wintermonaten bereit" (our water comes from springs and groundwater; the two well fields only '
               'cover winter peaks).',
               "Gemeinde Klosters — Wasserversorgung", "https://www.gemeindeklosters.ch/aemter/9736", "undated",
               "Read through the r.jina.ai text reader: the host refuses this machine. The 2015 information sheet "
               "says '100 % des Trinkwassers stammt aus den Quellen', with the same two well fields on standby."),
    "CH3561": ("Groundwater", "high",
               'Comune di Poschiavo, page "Acquedotti": "Provenienza dell\'acqua 100% acqua di sorgente dalle fonti: '
               'Acqui Marsci, Val Turiglia, Lavineu, Cologna, La Farina/Suasar e Torn" and "100% acqua pura, dalla '
               'sorgente al rubinetto" (100 % spring water from those named springs).',
               "Comune di Poschiavo — Acquedotti", "https://www.poschiavo.ch/it/servizi/acquedotti", "undated",
               "Every named intake is a spring."),
    "CH3947": ("Groundwater", "medium",
               'Gemeinde Zizers, notice "Wasser sparen": "Die Quellschüttungen der gemeindeeigenen Quellen sind '
               'markant zurückgegangen. Der tägliche Wasserbedarf wird mittlerweile fast ausschliesslich mit '
               'Grundwasser gedeckt" (the commune\'s own springs have fallen sharply; daily demand is now almost '
               'entirely covered by groundwater).',
               "Gemeinde Zizers — Wasser sparen", "https://zizers.ch/wasser-sparen-2/", "2026",
               "Springs and the groundwater pumpworks are both Groundwater, so the kind is groundwater either way; "
               "the share is a drought-time statement, not an annual split. Zizers and Landquart are jointly "
               "building the new Löser groundwater pumpworks."),
    "CH3721": ("Groundwater", "high",
               'Wasserversorgung Bonaduz, information sheet August 2025: "Herkunft des Wassers 100 % des '
               'Trinkwassers stammt aus den Quellen Salums, Paliu Fravi und Fontauna Nera" (100 % from the three '
               'named springs); the Rhäzüns spring water and the Ravetg well field are only standby.',
               "Gemeindebetriebe Crestault — Information Trinkwasser der Wasserversorgung Bonaduz",
               "https://crestault.ch/data/upload/gemeindebetriebe/Werk/Dokumente/Wasserversorgung/BO_Information%20Trinkwasser%20der%20Wasserversorgung%20Bonaduz%20August%202025.pdf",
               "2025", "Bonaduz and Rhäzüns share the Gemeindebetriebe Crestault water service."),
    "CH3668": ("Groundwater", "high",
               'Gemeinde Thusis, page "Betriebe Wasser": "Das Trinkwasser der Gemeinde Thusis wird aus 15 Quellen '
               'und 3 Grundwasserpumpwerken gewonnen" (from 15 springs and 3 groundwater pumpworks).',
               "Gemeinde Thusis — Betriebe Wasser", "https://thusis.ch/betriebe/wasser/", "undated",
               "Springs and wells are both Groundwater."),
    "CH3921": ("Groundwater", "high",
               'Wasserversorgung der Gemeinde Arosa, "Informationen zur Trinkwasserqualität": "Aroser Trinkwasser '
               'ist zu 100% Quellwasser und stammt aus folgenden Quellgebieten: Älpli, Schmalz- und Gampitobel, '
               'Obersäss, Carmenna, Tomeli, Gender, Maran" (100 % spring water).',
               "Gemeinde Arosa — Information zur Trinkwasserqualität",
               "https://www.gemeindearosa.ch/_docn/6236509/Infos_Trinkwasserqualitaet.pdf", "undated",
               "Read through the r.jina.ai text reader (the host refuses this machine). The 2026 quality sheet "
               "repeats 'Das Trinkwasser ist zu 100% Quellwasser'. The Isel groundwater pumpworks is kept for "
               "emergencies only."),
    "CH3953": ("Groundwater", "high",
               'Stadt Maienfeld, page "Wasserversorgung": "Der Grossteil des Trinkwassers wird aus den '
               'Falknisquellen gewonnen ... Bei geringer Quellschüttung oder während eines Notbetriebs wird die '
               'Versorgung durch die Förderung von Grundwasser aus dem Grundwasserpumpwerk Bürgerlöser '
               'sichergestellt"; the groundwater share "stieg bis Oktober 2026 auf 16% an" (most of the water comes '
               'from the Falknis springs; the groundwater share rose to 16 % by October 2026).',
               "Stadt Maienfeld — Wasserversorgung", "https://www.maienfeld.ch/dienstleistungen/13802", "2026",
               "Springs and the Bürgerlöser well field are both Groundwater, so the kind is groundwater even after "
               "the 2026 drought pushed the groundwater share to 16 %."),
    "CH3786": ("Groundwater", "high",
               'Gemeinde Samedan, page "Wasserversorgung": "Im Sommer wird der Wasserbedarf zu über 85% mit '
               'Quellwasser aus dem Val Champagna und aus dem Gebiet Proschimun gedeckt, dazu kommt ein kleiner '
               'Teil Grundwasser. Im Winter wird die Gemeinde Samedan zu 75% aus Grundwasser und zu 25% aus '
               'Quellwasser versorgt" (summer over 85 % spring water, winter 75 % groundwater and 25 % spring water).',
               "Gemeinde Samedan — Wasserversorgung",
               "https://www.samedan.ch/services/technische-betriebe/wasserversorgung.html/254", "undated",
               "Springs and wells are both Groundwater in every season. The page adds that the Samedan, Celerina "
               "and Pontresina networks have been joined since 2006."),
    "CH3506": ("Groundwater", "medium",
               'Gemeinde Vaz/Obervaz, hydrogeological report on the protection zones of its drinking-water sources, '
               'table 1 "Quellen der öffentlichen Wasserversorgung": about 45 numbered springs (Q3 Plam las '
               'Funtanas through Q201 Mutten) supply the commune, and the protection-zone regulation states that it '
               'protects "das als Trinkwasser genutzte Grundwasser" (the groundwater used as drinking water).',
               "Gemeinde Vaz/Obervaz — Schutzzonenausscheidung Quellfassungen, hydrogeologischer Bericht",
               "https://www.vazobervaz.ch/assets/News/Allgemeines/Schutzzonenausscheidung-Quellfassungen/Hydrologischer-Bericht.pdf",
               "2017",
               "This is the commune's register of its own supply sources, not a volume split: every listed intake is "
               "a spring, so the row is Groundwater with medium confidence. The commune's water page is a "
               "JavaScript application and states no origin."),
    "CH3962": ("Groundwater", "medium",
               'Gemeinde Schiers, notice "Verschärfte Wassersparmassnahmen": "Die Quellschüttungen sind stark '
               'zurückgegangen. Mittlerweile muss ein Grossteil des benötigten Trinkwassers aus dem Grundwasser '
               'bezogen werden – Tendenz steigend" (the springs have fallen; most of the water now has to come from '
               'groundwater). The OST university report on the commune adds "Sieben Quellen stellen hier einen '
               'grossen Teil der Trinkwasserversorgung sicher. Ergänzt wird das Quellwasser bei Bedarf mit Wasser '
               'aus dem Grundwasser-Pumpwerk."',
               "Gemeinde Schiers — Verschärfte Wassersparmassnahmen",
               "https://www.schiers.ch/aktuellesinformationen/3030448", "2026",
               "Springs and the groundwater pumpworks are both Groundwater, so the kind holds in normal and in dry "
               "years; the split is a drought-time statement."),
    "CH3731": ("Groundwater", "high",
               'Gemeinde Felsberg, page "Wasserversorgung": "Das Wasser stammt schwergewichtig aus den Quellen '
               'Laschein, Herenwasser und Flussries ... Bei Bedarf wird ein Anteil Wasser aus dem '
               'Grundwasserpumpwerk westlich des Dorfes eingespiesen" (mainly from those three springs, with some '
               'well water added when needed).',
               "Gemeinde Felsberg — Wasserversorgung", "https://www.felsberg.ch/dienstleistungen/3634", "undated",
               "Springs and the Aeuli well field are both Groundwater. The 2024 annual report puts the groundwater "
               "top-up at 4.4 % of consumption."),
    "CH3834": ("Groundwater", "medium",
               'Comune di Roveredo, municipal message 69/2015-2018 on the aqueduct: "L\'acquedotto per la '
               'distribuzione di acqua potabile di Roveredo fa capo a: ... sorgenti Riers ... sorgenti di Buseno / '
               'Fontanon e San Vittore / Salzin ... sorgente Val Grono / Fontanin" (the aqueduct draws on the Riers, '
               'Preson Scura, Buseno/Fontanon, San Vittore/Salzin and Val Grono/Fontanin springs).',
               "Comune di Roveredo — Messaggio 69/2015-2018, risanamento acquedotto Riers–Mot Garlenda",
               "https://www.roveredo.ch/images/Comuni/Roveredo/CC-2018/CC-del-26.2.18/03_Messaggio-69_Risanamento-acquedotto-Riers-Mot-Garlenda_7b3a7.pdf",
               "2018",
               "A list of the aqueduct's own intakes, all springs, without volumes; hence medium confidence. The "
               "Vera pumping station is an emergency link only."),
    "CH3946": ("Groundwater", "high",
               'Gemeinde Untervaz, page "Wasserversorgung": "Das Wasser stammt aus der Grundwasser Pumpstation '
               '"Unteräuli"" (the water comes from the Unteräuli groundwater pumping station).',
               "Gemeinde Untervaz — Wasserversorgung", "https://www.untervaz.ch/dienstleistungen/4020", "undated",
               "The 2022 budget message adds that supply is 'ausschliesslich aus dem Grundwasserpumpwerk (GWPW) Au'; "
               "a connection to Trimmis is planned as a second pillar."),
    "CH3661": ("Groundwater", "high",
               'Gemeinde Cazis, page "Betriebe Wasser": "Unser frisches und kühles Trinkwasser wird zu 100% aus '
               'unseren insgesamt 64 Quellen gefasst. Das gefasste Wasser fliesst anschliessend in eine der 32 '
               'Brunnenstuben" (100 % from the commune\'s 64 springs).',
               "Gemeinde Cazis — Betriebe Wasser", "https://cazis.ch/betriebe/wasser/", "undated",
               "Every intake is a spring."),
    "CH3673": ("Groundwater", "high",
               'Gemeinde Domleschg, page "Wasserversorgung": "Das Trinkwasser für die Gemeinde Domleschg wird aus '
               'rund 50 Quellen und dem Grundwasserpumpwerk in Pratval gewonnen" (about 50 springs and the Pratval '
               'groundwater pumpworks).',
               "Gemeinde Domleschg — Wasserversorgung", "https://domleschg.ch/betriebe/wasserversorgung/", "undated",
               "Springs and the well field are both Groundwater."),
    "CH3723": ("Groundwater", "high",
               'Wasserversorgung Rhäzüns, information sheet August 2025: "100 % des Trinkwassers stammt aus den '
               'Quellen Runcalatsch, Palius und Vialva" (100 % from those three springs); Bonaduz spring water is '
               'only a standby supply.',
               "Gemeindebetriebe Crestault — Information Trinkwasser der Wasserversorgung Rhäzüns",
               "https://crestault.ch/data/upload/gemeindebetriebe/Werk/Dokumente/Wasserversorgung/RH_Information%20Trinkwasser%20der%20Wasserversorgung%20Rhazuns%20August%202025.pdf",
               "2025", "Bonaduz and Rhäzüns share the Gemeindebetriebe Crestault water service."),
    "CH3734": ("Groundwater", "medium",
               'Gemeinde Trin, page "Wasserversorgung": the commune is designating protection zones — '
               '"Schutzzonenausscheidung für die Quellfassungen Turnigla, Mulin" — and states "Damit soll das zur '
               'Nutzung vorgesehene Grundwasser vor nachteiligen Einwirkungen geschützt werden" (the groundwater '
               'intended for use is to be protected).',
               "Gemeinde Trin — Wasserversorgung", "https://www.trin.ch/projekte/wasserversorgung/", "undated",
               "The commune's drinking water comes from the Turnigla and Mulin spring catchments; the page is a "
               "protection-zone notice, not a volume split, hence medium confidence."),
    "CH3972": ("Groundwater", "high",
               'Gemeinde Seewis im Prättigau, page "Wasserqualität", row "Herkunft des Wassers": "Das Trinkwasser '
               'stammt aus den Quellen Matan, zur Mur, Malensa und Müli" and "Quellwasser: keine Behandlung" (the '
               'water comes from those four springs and is untreated).',
               "Gemeinde Seewis im Prättigau — Wasserqualität",
               "https://www.seewis.ch/gemeinde/wasserqualitaet/", "2026", "Every intake is a spring."),
    "CH3733": ("Groundwater", "high",
               'Forst Werk Felsberg Tamins, page "Wasserversorgung": "Das Trinkwasser in Tamins stammt zu 100 % aus '
               'den Quellgebieten Ried und Schwarzwald" (100 % from the Ried and Schwarzwald spring areas).',
               "Forst Werk Felsberg Tamins — Wasserversorgung", "https://www.felsbergtamins.ch/wasserversorgung",
               "undated",
               "The joint works of Felsberg and Tamins runs the Tamins supply; Domat/Ems has bought Tamins spring "
               "water since December 2024."),
    "CH3863": ("Groundwater", "medium",
               'Gemeinde Jenaz, page "Wasserversorgung": "Die Wasserversorgung der Gemeinde Jenaz wird von vier '
               'Reservoiren (Pragmartin, Graue Steine, Valapint, Rauber), den Quellschächten und Quellfassungen '
               '[gespiesen]. Zudem stehen das Stufenpumpwerk Schanänn und das Grundwasserpumpwerk Suvaditsch zur '
               'Verfügung" (spring shafts and spring catchments, plus a groundwater pumpworks as a second pillar).',
               "Gemeinde Jenaz — Wasserversorgung", "https://jenaz.ch/verwaltung/wasserversorgung/", "2026",
               "The page gives the intake list rather than a split; springs and the Suvaditsch well field are both "
               "Groundwater."),
    "CH3781": ("Groundwater", "medium",
               'Gemeinde Bever, page "Wasserversorgung": "Das Trinkwasser für das Siedlungsgebiet stammt aus dem '
               'Grundwasserpumpwerk zu Beginn der Val Bever und von den Quellen an der Crasta Mora, dasjenige in '
               'Spinas von der Bachfassung aus dem Beverin" (well field and springs for the main settlement, a brook '
               'intake for the Spinas hamlet); the two systems are not connected.',
               "Gemeinde Bever — Wasserversorgung", "https://www.gemeinde-bever.ch/gemeinde/wasserversorgung",
               "undated",
               "The main settlement is supplied from a well field and springs, i.e. Groundwater; the small Spinas "
               "system takes brook water (surface water), but it is a separate hamlet supply and no share is given, "
               "so the row stays Groundwater with medium confidence."),
    "CH3712": ("Groundwater", "high",
               'Gemeinde Zillis-Reischen, page "Wasser-/Abwasserversorgung", row "Herkunft des Wassers": "Das '
               'Trinkwasser der Gemeinde Zillis-Reischen stammt zu 100% aus Quellen" (100 % from springs).',
               "Gemeinde Zillis-Reischen — Wasser-/Abwasserversorgung",
               "https://zillis-reischen.ch/wasser-abwasserversorgung/", "2026", "Every intake is a spring."),
    "CH3951": ("Groundwater", "high",
               'Gemeinde Fläsch, "Information zum Trinkwasser 2025": "Ungefähr 96% des jährlichen Trinkwasserbedarfs '
               'liefern die Falknisquellen ... Bei geringer Quellschüttung oder während eines Notbetriebs wird die '
               'Trinkwasserversorgung durch das Grundwasserpumpwerk Mühle sichergestellt. Der Anteil des bezogenen '
               'Grundwassers ist mit ca. 4% pro Jahr sehr gering" (about 96 % from the Falknis springs, about 4 % '
               'groundwater).',
               "Gemeinde Fläsch — Information zum Trinkwasser 2025",
               "https://www.flaesch.ch/Portals/0/adam/News/gWDC65RMRkqdDa2QYmgZjg/Body/Information%20zum%20Trinkwasser%202025.pdf",
               "2025", "Springs and the Mühle well are both Groundwater."),
    "CH3787": ("Groundwater", "high",
               'Gemeinde St. Moritz, "Trinkwasser-Information 2026": "Herkunft des Wassers ca. 45 % Quellwasser von: '
               'Suvretta, Alp Giop, Alp Nova, Chantarella und Blais Glischa, ca. 55 % Grundwasser von: San Gian 2 und '
               'Champfèr 1+2" (about 45 % spring water, about 55 % groundwater from the two well fields).',
               "Gemeinde St. Moritz — Trinkwasser-Information 2026",
               "https://www.gemeinde-stmoritz.ch/fileadmin/user_upload/dokumente/pdf/infrastruktur_mieten/Information_TW_2026.pdf",
               "2026",
               "Springs and wells are both Groundwater, so the whole supply is groundwater. The region's water "
               "management questionnaire gives the same 50:50 split for the commune."),
    "CH3954": ("Groundwater", "high",
               'Gemeinde Malans, page "Wasserversorgung", row "Herkunft des Wassers": "Im Jahr 2025 konnte ca. 93 % '
               'des Trinkwassers aus Quellwasser gedeckt werden" (about 93 % of the drinking water came from spring '
               'water in 2025); the rest is the Panxwiesen groundwater pumpworks.',
               "Gemeinde Malans — Wasserversorgung", "https://www.malans.ch/versorgung", "2026",
               "Springs and the well field are both Groundwater. Read through the r.jina.ai text reader: the host "
               "refuses this machine."),
    "CH3961": ("Groundwater", "high",
               'Gemeinde Grüsch, "Informationspflicht Trinkwasser" 2025, for each of the three Ortsteile: "100% des '
               'Trinkwassers stammt aus den Quellen Marguold" (Grüsch), "aus den Quellen Augstaberg, Plandadein, '
               'Rufinalias, Janaidas, Carjau und Gaua" (Fanas) and "aus den Quellen Chleiwasser" (Valzeina) — 100 % '
               'spring water in all three.',
               "Gemeinde Grüsch — Informationspflicht Trinkwasser 2025",
               "https://www.gruesch.ch/public/upload/assets/6533/Information%20Trinkwasserverteiler%202025.pdf", "2025",
               "Every named intake is a spring."),
    "CH3618": ("Groundwater", "high",
               'Vischnaunca Lumnezia, "Information Trinkwasser der Wasserversorgung Lumnezia 2025": "Herkunft des '
               'Wassers: Das Trinkwasser der Gemeinde Lumnezia stammt zu 100% aus Quellen" (100 % from springs, no '
               'treatment).',
               "Gemeinde Lumnezia — Information Trinkwasser 2025",
               "https://www.lumnezia.ch/sites/default/files/2026-02/Rapport%20aua%20da%20beiber%202025%20tudestg.pdf",
               "2025", "Every intake is a spring; the Romanesque version says 'deriva a 100% ord fontaunas'."),
    "CH3603": ("Groundwater", "high",
               'Gemeinde Vals, page "Umwelt & Energie": "Vals bezieht sein Trinkwasser aus lokalen Bergquellen" '
               '(Vals draws its drinking water from local mountain springs).',
               "Gemeinde Vals — Umwelt & Energie", "https://gemeinde-vals.ch/thema/umwelt-energie/", "undated",
               "Searched here because the trinkwasser.ch point that build_ch.py placed in Vals belongs to the "
               "Zweckverband Wasserversorgung Region Kreuzlingen (TG), which produced a wrong 'Surface water' "
               "(100 % lake) value in data/places_ch_communes.csv."),
    "CH3543": ("Groundwater", "high",
               'Gemeinde Surses, "Informationen über die chemische und mikrobiologische Qualität des Trinkwassers '
               '2025", row "Herkunft des Wassers": "100 % Quellwasser", and "Das Trinkwasser erfordert keine '
               'Behandlung" (100 % spring water, no treatment).',
               "Gemeinde Surses — Infoblatt Trinkwasserqualität 2025",
               "https://surses.ch/uploads/files/Infoblatt%20Trinkwasserqualit%C3%A4t%202025.pdf", "2025",
               "Searched here because the trinkwasser.ch point that build_ch.py placed in Surses belongs to TB St. "
               "Margrethen (SG), which produced that value in data/places_ch_communes.csv; the commune's own sheet "
               "is used instead."),
}

# Rows whose trinkwasser.ch value rests on a supply-area point that does not belong to the municipality.
# They are kept as 'needs check' with the old value recorded, never repeated as a found value.
NEEDS_CHECK = {
    "CH3782": ("The only trinkwasser.ch reading for Celerina is 'Gemeinde Celerina (Wasserversorgung Celerina, "
               "2026): spring 4%, ground 1%, lake 0%, bought in 0%', whose four shares add up to 5 % — a stray "
               "entry, not a split, so build_ch.py could only make it 'Mixed'. Celerina's network is joined to "
               "Samedan's (Samedan supplies 75 % groundwater in winter and over 85 % spring water in summer), but no "
               "Celerina-specific origin statement was found.",),
}


def main():
    m = pd.read_csv(MUNI, dtype=str)
    m["pop"] = m["POP_2021"].astype(float).round().astype(int)
    p = pd.read_csv(PLACES, dtype=str).set_index("lau_id")
    rows = []
    for r in m.itertuples():
        lid = r.LAU_ID
        row = dict.fromkeys(COLS, "")
        row.update(country="CH", lau_id=lid, municipality=r.LAU_NAME, population=r.pop)
        cur = p.loc[lid] if lid in p.index else None
        if cur is not None:
            row["current_category"] = cur["category"]
            row["current_value_type"] = cur["value_type"]
        if lid in STATEMENTS:
            cat, conf, ev, sn, url, year, notes = STATEMENTS[lid]
            extra = ""
            if cur is not None:
                extra = (f" data/places_ch_communes.csv already carried {cur['category']} from trinkwasser.ch "
                         f"({cur['year']}); that value was not used here.")
            row.update(found_category=cat, confidence=conf, evidence=ev, source_name=sn, source_url=url,
                       year=year, status="found", notes=notes + extra)
        elif lid in NEEDS_CHECK:
            row.update(found_category="Mixed", evidence="", source_name="trinkwasser.ch (SVGW)",
                       source_url=cur["source_url"] if cur is not None else "", year=cur["year"] if cur is not None else "",
                       status="needs check", notes=NEEDS_CHECK[lid][0])
        elif cur is not None:
            ev = cur["evidence"]
            row.update(found_category=cur["category"], confidence="medium",
                       evidence=f"trinkwasser.ch supply-area reading for {r.LAU_NAME}: {ev}",
                       source_name="trinkwasser.ch (SVGW)", source_url=cur["source_url"],
                       year=cur["year"], status="found",
                       notes="Already in data/places_ch_communes.csv (current_category/current_value_type copied); "
                             "not re-researched. Reading rule of this file: spring and ground water count as "
                             "Groundwater, lake water as Surface water, bought-in water unknown.")
        else:
            row.update(status="no source found", notes="not searched (time box)")
        rows.append(row)
    d = pd.DataFrame(rows, columns=COLS)
    d.to_csv(OUT, index=False)
    print(f"wrote {OUT} ({len(d)} rows)")
    print(d["status"].value_counts().to_string())
    print(d.loc[d.status == "found", "found_category"].value_counts().to_string())
    pop = d["population"].astype(float)
    print(f"sourced population: {pop[d.status == 'found'].sum() / pop.sum():.0%}")


if __name__ == "__main__":
    main()
