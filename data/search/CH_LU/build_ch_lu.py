#!/usr/bin/env python3
"""Build data/search/CH_LU.csv (Kanton Luzern, CH-LU).

Run from anywhere:  python3 data/search/CH_LU/build_ch_lu.py

Inputs
  - data/search/CH_LU/municipalities.csv   (spatial join, build_municipalities.py)
  - data/places_ch_communes.csv            (existing trinkwasser.ch values, not re-researched)

Rules applied (CONTRIBUTING.md / BRIEF.md):
  - every `found` row has an opened URL and a quote;
  - spring water counts as groundwater; a kind above 50 % wins;
  - utility-level rows carry confidence low/medium and "utility-level" in notes;
  - the 30 municipalities that already have a trinkwasser.ch value are not re-researched:
    current_category/current_value_type record that value and the row stays out of the
    merge (status `no source found`, explained in notes).
"""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
SEARCH = BASE.parent
ROOT = SEARCH.parent.parent
OUT = SEARCH / "CH_LU.csv"

# --- findings -------------------------------------------------------------------------
# key = LAU_ID; value = dict with found_category/status, confidence, evidence, source_name,
# source_url, year, notes.
F = {}

TW = "trinkwasser.ch (SVGW) — aquaregio ag, supply area {}"
TW_NOTE = ("The utility publishes its 2026 reading on trinkwasser.ch and buys all of its water from the "
           "regional supplier aquaregio ag (aquaregio.ch: 'Die aquaregio AG ist ein regionaler Primärversorger, "
           "der seine Verbundgemeinden mit Trink- und Brauchwasser versorgt'). ")

F["CH1103"] = dict(  # Sursee
    found_category="Groundwater", confidence="high",
    evidence="Wasserversorgung Sursee on trinkwasser.ch: “Im Jahr 2026 hat die Wasserversorgung Sursee Ihr "
             "Wasser zu 95 % aus den Grundwasserpumpwerken Zellguet, Zellfeld und Hofstetterfeld bezogen. Rund "
             "5 % stammten aus Quellen im Tannberg.” (95 % from groundwater pump works, about 5 % from springs.)",
    source_name=TW.format("Sursee"),
    source_url="https://trinkwasser.ch/de/versorger/809/aquaregio-ag/3793/sursee", year="2026",
    notes=TW_NOTE + "Groundwater and springs are both groundwater, 100 % together.")
F["CH1099"] = dict(  # Schenkon
    found_category="Groundwater", confidence="high",
    evidence="Wasserversorgung Schenkon on trinkwasser.ch: “Im Jahr 2026 hat die Wasserversorgung Schenkon Ihr "
             "Wasser zu 95 % aus den Grundwasserpumpwerken Zellguet, Zellfeld und Hofstetterfeld bezogen. Rund "
             "5 % stammten aus Quellen im Tannberg.”",
    source_name=TW.format("Schenkon"),
    source_url="https://trinkwasser.ch/de/versorger/809/aquaregio-ag/3794/schenkon", year="2026",
    notes=TW_NOTE + "Groundwater and springs are both groundwater, 100 % together.")
F["CH1095"] = dict(  # Oberkirch
    found_category="Groundwater", confidence="high",
    evidence="Wasserversorgung Oberkirch on trinkwasser.ch: “Im Jahr 2026 hat die Wasserversorgung Oberkirch Ihr "
             "Wasser zu 76% von der Wasserversorgung Emmen (Grundwasser) und 7% von der Wasserversorgung Sursee "
             "(Grundwasser) bezogen. Rund 17% stammten aus Quellen in Oberkirch.”",
    source_name=TW.format("Oberkirch"),
    source_url="https://trinkwasser.ch/de/versorger/809/aquaregio-ag/3795/oberkirch", year="2026",
    notes=TW_NOTE + "76 % + 7 % groundwater and 17 % springs: 100 % groundwater.")
F["CH1094"] = dict(  # Nottwil
    found_category="Groundwater", confidence="high",
    evidence="Wasserversorgung Nottwil on trinkwasser.ch, two pressure zones: “Im Jahr 2026 hat die "
             "Wasserversorgung Nottwil Ihr Wasser für die Hochzone zu 33% von der Wasserversorgung Emmen "
             "(Grundwasser) und 67% von Grundwasserpumpwerken aus Nottwil bezogen.” and for the low zone “zu 99% "
             "von der Wasserversorgung Emmen (Grundwasser) … Rund 1% stammten aus Quellen in Nottwil.”",
    source_name=TW.format("Nottwil (Hochzone and Tiefzone)"),
    source_url="https://trinkwasser.ch/de/versorger/809/aquaregio-ag/3796/nottwil-hochzone", year="2026",
    notes=TW_NOTE + "Both zones are groundwater plus springs (springs count as groundwater). Second zone: "
                    "https://trinkwasser.ch/de/versorger/809/aquaregio-ag/3797/nottwil-tiefzone")
F["CH1088"] = dict(  # Hildisrieden
    found_category="Groundwater", confidence="medium",
    evidence="Wasserversorgung Hildisrieden on trinkwasser.ch: “Im Jahr 2026 hat die Wasserversorgung "
             "Hildisrieden Ihr Wasser zu 52% von der Wasserversorgung Neudorf (Grundwasser) und 48% von der "
             "Wasserversorgung Sempach (aufbereitetes Seewasser) bezogen.”",
    source_name=TW.format("Hildisrieden"),
    source_url="https://trinkwasser.ch/de/versorger/809/aquaregio-ag/3824/hildisrieden", year="2026",
    notes=TW_NOTE + "Groundwater 52 %, treated lake water 48 %: a narrow majority, hence medium confidence.")
F["CH1102"] = dict(  # Sempach
    found_category="Surface water", confidence="high",
    evidence="Wasserversorgung Sempach on trinkwasser.ch: “Seit der Gründung des Trinkwasserverbunds aquaregio "
             "ag bezieht die Wasserversorgung Sempach das Trink- und Brauchwasser vollumfänglich von diesem "
             "Verbund und bestehet aus 100 % aufbereitetem Seewasser.”",
    source_name=TW.format("Sempach"),
    source_url="https://trinkwasser.ch/de/versorger/809/aquaregio-ag/3822/sempach", year="2026",
    notes=TW_NOTE + "The page says 'Seewasser' (lake water) without naming the lake; water_body left blank "
                    "because the source does not name it.")
F["CH1084"] = dict(  # Eich
    found_category="Surface water", confidence="high",
    evidence="Wasserversorgung Eich on trinkwasser.ch: “Seit der Gründung des Trinkwasserverbunds aquaregio ag "
             "bezieht die Wasserversorgung Eich das Trink- und Brauchwasser vollumfänglich von diesem Verbund "
             "und bestehet aus 100 % aufbereitetem Seewasser.”",
    source_name=TW.format("Eich"),
    source_url="https://trinkwasser.ch/de/versorger/809/aquaregio-ag/3823/eich", year="2026",
    notes=TW_NOTE + "Lake water, but the page does not name the lake; water_body left blank.")

F["CH1052"] = dict(  # Buchrain
    found_category="Groundwater", confidence="high",
    evidence="Wasserversorgung Buchrain Genossenschaft, “Unser Wasser”: “Wir beziehen das Trinkwasser über 5 "
             "Messschächte von der Wasserversorgung Ebikon. Diese gewinnt es aus dem Grundwasser im Schiltwald "
             "auf dem Gemeindegebiet Buchrain.” (The water comes from Ebikon's works, which draw groundwater in "
             "the Schiltwald.)",
    source_name="Wasserversorgung Buchrain Genossenschaft (WVBG) — Unser Wasser",
    source_url="https://www.wasser-buchrain.ch/unser-wasser", year="2026",
    notes="Own utility; the same page publishes the 2026 drinking-water quality values (7,000 people supplied).")
F["CH1053"] = dict(  # Dierikon
    found_category="Groundwater", confidence="low",
    evidence="trinkwasser.ch supply area of Gemeinde Ebikon, “Einzugsgebiet: Adligenswil, Buchrain, Dierikon, "
             "Ebikon” (PLZ 6030, 6033, 6036): the utility reports “Grundwasser (100%)”.",
    source_name="trinkwasser.ch (SVGW) — Gemeinde Ebikon, supply area Adligenswil/Buchrain/Dierikon/Ebikon",
    source_url="https://trinkwasser.ch/de/versorger/1083/gemeinde-ebikon/624/adligenswil-buchrain-dierikon-ebikon",
    year="2026",
    notes="utility-level: the area (and its postcode list) covers Dierikon, which has no own supply statement; "
          "the municipality may also have local sources, which the page does not describe.")
F["CH1033"] = dict(  # Inwil
    found_category="Groundwater", confidence="low",
    evidence="Gemeinde Inwil, “Informationen zum Trinkwasser – Wasserversorgungsgenossenschaft Inwil.Dorf”: "
             "“Das Trinkwasser der WVG INWIL.DORF wird aus dem Grundwasserstrom im Gebiet Schiltwald "
             "gewonnen.” (The Inwil-Dorf cooperative draws its water from the Schiltwald groundwater body.)",
    source_name="Wasserversorgungsgenossenschaft Inwil-Dorf (Gemeinde Inwil)",
    source_url="https://www.inwil.ch/Portrait/Wasserversorgung", year="2025",
    notes="utility-level: covers the Inwil-Dorf cooperative; the page also lists a second cooperative "
          "(Wasserversorgungsgenossenschaft Reussboden) for another part of the municipality, whose origin is "
          "not stated.")
F["CH1128"] = dict(  # Ettiswil
    found_category="Groundwater", confidence="high",
    evidence="Gemeinde Ettiswil, Wasserversorgung Ettiswil: “Zusammensetzung Trinkwasser: 85% Grundwasser | "
             "15% Quellwasser” (composition of the drinking water: 85 % groundwater, 15 % spring water).",
    source_name="Wasserversorgung Ettiswil (Gemeinde Ettiswil)",
    source_url="https://ettiswil.ch/infrastruktur-sicherheit/wasserversorgung-ettiswil/", year="2026",
    notes="Own utility; spring water counts as groundwater, so 100 % groundwater.")
F["CH1004"] = dict(  # Flühli
    found_category="Groundwater", confidence="low",
    evidence="Wasserversorgung Flühli-Dorf, “Information über die Qualität des Trinkwassers”: “Die "
             "Wasserversorgung Flühl-Dorf bezieht das Wasser ausschliesslich aus eigenen Quellen von den "
             "Gebieten Schlund, Schwändili und Seuschachen.” (Water comes exclusively from its own springs.)",
    source_name="Wasserversorgung Flühli-Dorf (Gemeinde Flühli)",
    source_url="https://fluehli.ch/files/Files/Dokumente/Merkblatt_Wasserversorgung_Fluehli-Dorf_Information_Qualitaet.pdf",
    year="2024",
    notes="utility-level: covers the Flühli-Dorf supply; the Sörenberg cooperative (WV Sörenberg) supplies the "
          "other part of the municipality and its notice names no origin. See also "
          "https://fluehli.ch/politik-verwaltung/abteilung/wasserversorgung/ (page lists both utilities).")
F["CH1151"] = dict(  # Willisau
    found_category="Groundwater", confidence="high",
    evidence="Stadt Willisau, “Information zum Trinkwasser in Willisau” (2026): “Wasserverhältnis: Quellenwasser "
             "ca. 15 %, Grundwasser ca. 85 %” (water mix: about 15 % spring water, about 85 % groundwater).",
    source_name="Stadt Willisau — Information zum Trinkwasser 2026",
    source_url="https://willisau.ch/files/Files/Bilder/Inhalt/Leben_Wohnen/Wasserversorgung/Information_zum_Trinkwasser_in_Willisau_Homepageversion_2026.pdf",
    year="2026",
    notes="The municipality's annual drinking-water notice (sample of 19 October 2026); spring water counts as "
          "groundwater.")

# --- second pass (2026-12-14): the municipalities left unsourced in the first pass ---------
F["CH1143"] = dict(  # Schötz
    found_category="Groundwater", confidence="medium",
    evidence="Wasserversorgungsgenossenschaft Schötz (WVGS), “Laborbericht 06.05.2026”: “Wasserherkunft: 75% "
             "Grundwasser / 25 % Quellwasser von Alberswil und Quelle Bachmatte, Ohmstal”.",
    source_name="Wasserversorgungsgenossenschaft Schötz (WVGS) — Laborbericht 06.05.2026",
    source_url="https://www.wvgs.ch/index.php/qs-laborberichte/53-laborbericht-06-05-2026", year="2026",
    notes="The report covers the WVGS supply area, which it describes as “Die Trinkwasserversorgung der Gemeinde "
          "Schötz (ohne Gebiet Ohmstal)”; the Ohmstal area has its own supply, whose origin the report does not "
          "state. Groundwater and spring water are both groundwater, 100 % together.")
F["CH1026"] = dict(  # Eschenbach (LU)
    found_category="Groundwater", confidence="high",
    evidence="Wasserversorgung Eschenbach AG, “Unser Wasser”: “Unser Wasser ist ausschliesslich Grundwasser. Es "
             "sind Niederschläge die versickern und die Hohlräume im Untergrund zusammenhängend ausfüllen.”",
    source_name="Wasserversorgung Eschenbach AG — Unser Wasser",
    source_url="https://www.wasser-eschenbach.ch/de/unser-wasser.html", year="2026",
    notes="The AG is the water utility of the municipality (it also delivers to Inwil, Ballwil and Hochdorf); its "
          "“Herkunft” page describes the Ballwil–Eschenbach–Hochdorf gravel trough that feeds its wells.")
F["CH1086"] = dict(  # Grosswangen
    found_category="Groundwater", confidence="medium",
    evidence="Wasserversorgung Grosswangen AG, “Informationen zum Trinkwasser / Trinkwasserqualität in der Gemeinde "
             "Grosswangen” (Dezember 2026), “Herkunft des Wassers 2025”: “24.5 % aus 21 Quellen im Müsschwendiwald "
             "… 45.7 % aus Grundwasser Müslen … 11.2 % aus Grundwasser Trautheim 1 … 18.6 % aus Grundwasser "
             "Trautheim 2”.",
    source_name="Wasserversorgung Grosswangen AG — Information Trinkwasserqualität Dezember 2026",
    source_url="https://wv-grosswangen.ch/files/pdf1/info-tw-wasserqualitt-dezember-2026.pdf", year="2026",
    notes="utility-level: the shares are those of the WVAG, which serves “ca. 2560 (im eigenen Versorgungsgebiet)” "
          "of the municipality and delivers about 41 % of its water to the Korporation Buttisholz; the rest of the "
          "municipality is served by other supplies whose origin is not stated. Springs and wells are all "
          "groundwater, 100 % together.")
F["CH1002"] = dict(  # Entlebuch
    found_category="Groundwater", confidence="low",
    evidence="Genossenschaft Wasserversorgung Dorf Entlebuch, “Informationsblatt 2026”: “Unsere beiden Reservoirs "
             "werden von Quellwasser aus dem Gebiet Russachergraben (Reservoir Feld / Trübungsüberwachung + UV - "
             "Behandlung) und dem Gebiet Schluechtberg (Reservoir Veeboden / UV - Behandlung) angefüllt.”",
    source_name="Genossenschaft Wasserversorgung Dorf Entlebuch (WVDE) — Informationsblatt 2026",
    source_url="https://www.wventlebuch.ch/content/Infoblatt2026.pdf", year="2026",
    notes="utility-level: covers the Dorf Entlebuch cooperative only. The municipality lists ten further supplies "
          "(Bramegg, Ebnet, Feld, Finsterwald-Gfellen, Lustenberg, Metteli-Erlengraben, Rengg, Rotmoos, Schwändi …) "
          "whose origin is not published; all are spring-based mountain supplies. Springs count as groundwater.")
F["CH1137"] = dict(  # Nebikon
    found_category="Groundwater", confidence="high",
    evidence="Wasserversorgung Nebikon, “Information zum Trinkwasser Nebikon 2023”, “Herkunft des Wassers”: “16.71 "
             "% (17.3 %) des Trinkwassers aus dem Quellgebiet Flüeggen, 22.01 % (21.57 %) des Trinkwassers aus dem "
             "Quellgebiet Graben und 61.26 % (61.13 %) des Trinkwassers aus dem Grundwasserpumpwerk Mösli.”",
    source_name="Wasserversorgung Nebikon — Information zum Trinkwasser 2023",
    source_url="https://nebikon.ch/public/upload/assets/1204/Informationen%20zum%20Trinkwasser%202023.pdf",
    year="2023",
    notes="“Versorgte Einwohner ca. 2'840 im eigenen Versorgungsgebiet” — the utility supplies the whole "
          "municipality. Springs and the Mösli well are both groundwater, 100 % together.")
F["CH1037"] = dict(  # Rain
    found_category="Mixed", confidence="low",
    evidence="Wasserversorgung Rain, “Wasserversorgung”: “Herkunft des Trinkwassers: Das Trinkwasser unserer "
             "Gemeinde setzt sich zusammen aus Quellwasser (Rain-Römerswil), Grundwasser (Hochdorf) und "
             "aufbereitetem Seewasser (Sempach)”.",
    source_name="Wasserversorgung Rain (Einwohnergemeinde Rain) — Wasserversorgung",
    source_url="https://www.rain.ch/abteilungen/1872", year="2026",
    notes="Three sources with no shares published: springs of Rain/Römerswil, groundwater from Hochdorf and treated "
          "lake water from Sempach. Treated surface water excludes a pure groundwater type, but which kind "
          "dominates is not published. The upper pressure zone of Rothenburg is fed from the same Rain water.",
    water_body="Sempachersee")
F["CH1150"] = dict(  # Zell (LU)
    found_category="Groundwater", confidence="high",
    evidence="Wasserversorgungsgenossenschaft Zell, Jahresbericht 2025 (dated 21.3.2025): “Die Messungen der "
             "Quellzufluss zeigten ähnliche Werte wie im vorangegangenen Jahr. Der Anteil Quellwasser an der "
             "gesamten verbrauchten Wassermenge liegt wiederum bei rund 20%.”",
    source_name="Wasserversorgungsgenossenschaft Zell — Jahresbericht 2025",
    source_url="https://wasserversorgung-zell.ch/_files/ugd/d615c5_d461ec3275a24947bdeb6e1960986355.pdf",
    year="2025",
    notes="The remaining ~80 % comes from the utility's own groundwater pump works Lehn and Stoos (see its “Anlagen” "
          "page). Springs and wells are both groundwater.")
F["CH1147"] = dict(  # Wikon
    found_category="Groundwater", confidence="high",
    evidence="Korporation Wikon, “Information zum Trinkwasser von Wikon”: “Das Wikoner Trinkwasser, welches "
             "mehrheitlich aus Quellen in den Wikoner Wäldern entspringt, erfüllt die gesetzlichen Vorschriften "
             "bestens.” and “Herkunft des Wassers: Quellgebiet Säubode, Quellgebiet Howacht + Marienburg, Quellgebiet "
             "Bachtele”.",
    source_name="Korporation Wikon — Wasserqualität / Information zum Trinkwasser",
    source_url="https://korporation-wikon.ch/wasserversorgung/wasserqualitaet.html", year="2026",
    notes="The Korporation is the water supplier of Wikon (“ca. 1‘550 (im eigenen Versorgungsgebiet)”). At peak "
          "demand “geringe Wassermengen” are bought from Reiden and Brittnau and the hamlet Hintermoos is supplied "
          "through the WV Wiliberg; those volumes are small and their origin is not stated.")
F["CH1132"] = dict(  # Hergiswil bei Willisau
    found_category="Groundwater", confidence="low",
    evidence="Bote der Urschweiz, 30.07.2026, quoting the Gemeinderat Hergiswil: “Hergiswil dürfe sich normalerweise "
             "auf ergiebige Quellen und Trinkwasser in bester Qualität verlassen. … Das natürliche Angebot an "
             "Quellwasser nimmt kontinuierlich ab”.",
    source_name="Bote der Urschweiz — “Hergiswil ruft zum Wassersparen auf” (30.07.2026)",
    source_url="https://www.bote.ch/nachrichten/zentralschweiz/hergiswil-ruft-wegen-knapper-quellen-zum-wassersparen-auf-art-1714838",
    year="2026",
    notes="utility-level: the municipality's own supply (“Wasserversorgung Hübeli”) is spring-fed; in the 2026 "
          "drought it activated purchases from neighbouring municipalities. No share table was found, hence low "
          "confidence. Springs count as groundwater.")
F["CH1066"] = dict(  # Schwarzenberg
    found_category="Groundwater", confidence="high",
    evidence="Gemeinde Schwarzenberg, drinking-water notice for 2021, reported by nau.ch on 15.06.2022: “Die "
             "Wasserversorgung der Gemeinde Schwarzenberg bezieht ihr Trinkwasser einerseits über die eigenen Quellen "
             "Duft (3 Quellen), Quelle Arnen, Quelle Bach, Quelle Hinterbach und der Quelle Kirchgemeinde und "
             "anderseits für das Versorgungsgebiet Eigenthal von den Quellwasserfassungen der ewl (energie wasser "
             "luzern).”",
    source_name="Gemeinde Schwarzenberg — Trinkwasserinformation 2021 (via nau.ch)",
    source_url="https://www.nau.ch/ort/kriens/schwarzenberg-verfugt-uber-einwandfreies-trinkwasser-66200836",
    year="2022",
    notes="Every source named is a spring (own springs and ewl's Eigenthal springs); the LuzernPlus supply plan "
          "lists the same spring groups (QG Duft 1/3/4, Arnen, Hinterbach, Kirchgemeinde, Pumpenhaus) with a small "
          "purchase from ewl. Springs count as groundwater.")
F["CH1055"] = dict(  # Gisikon
    found_category="Groundwater", confidence="high",
    evidence="Wasserversorgung unteres Rontal (Gemeinde Root), “Untersuchungsergebnisse per Januar 2026 – "
             "Versorgungsgebiet Gisikon”, “Herkunft des Wassers”: “Quellwasser (50%) und Grundwasser (50%)”.",
    source_name="Wasserversorgung unteres Rontal — Wasserqualität (Versorgungsgebiet Gisikon)",
    source_url="https://www.gemeinde-root.ch/wasserversorgung", year="2026",
    notes="The joint utility of Root, Gisikon and Honau publishes one origin line per supply area; springs and "
          "groundwater are both groundwater, 100 % together. The hamlets Gumpelsfahr, Neuheim and Wannematt are "
          "served by the WVG Reussboden (springs plus water from the Inwil-Dorf cooperative).")
F["CH1135"] = dict(  # Luthern
    found_category="Groundwater", confidence="high",
    evidence="Gemeinde Luthern, “Versorgung mit Energie, Wasser und Telekommunikation”: “Wir versorgen Sie mit "
             "frischem Trinkwasser. Das Wasser in Luthern stammt grösstenteils aus Quellwasser.”",
    source_name="Gemeinde Luthern — Versorgung",
    source_url="https://luthern.ch/umwelt/versorgung/", year="2026",
    notes="“grösstenteils” (mostly) springs; the municipality's water page names no other kind. Two cooperatives "
          "(Hofstatt, Buchwald-Birchbühl) supply outlying hamlets.")
F["CH1130"] = dict(  # Gettnau
    found_category="Groundwater", confidence="high",
    evidence="Wasserversorgungs-Genossenschaft Gettnau, “Informationsblatt über die Wasserqualität von Gettnau” "
             "(analyses of 19 March 2026): “Bedingt durch die letztjährigen guten Niederschläge, reichen unsere "
             "Quelleinläufe momentan immer noch aus.” and “Unsere Wasserfassungen befinden sich im Waldgebiet "
             "«Howald».”",
    source_name="Wasserversorgungs-Genossenschaft Gettnau — Informationsblatt Wasserqualität",
    source_url="https://gettnau.ch/files/Files/Bilder/Inhalt/Leben_Wohnen/Wasserversorgung/Wasserversorgung_Gettnau/Info_Qualitaetsblatt.pdf",
    year="2026",
    notes="Spring-fed; the sheet adds that in dry years the cooperative falls back on groundwater (“wir wieder auf "
          "Grundwasser angewiesen sein werden”), which is groundwater as well. Gettnau is an Ortsteil of Willisau "
          "with its own cooperative.")
F["CH1122"] = dict(  # Altbüron
    found_category="Groundwater", confidence="high",
    evidence="Personalkorporation Altbüron, “Wasserversorgung Altbüron Jahresbericht/Untersuchungsbericht vom 29. "
             "November 2022”: “Das Wasser stammt zu 70% aus dem Reservoir Tunnel und 30% aus den Fältschequellen.”",
    source_name="Personalkorporation Altbüron — Jahres-/Untersuchungsbericht 2022",
    source_url="https://altbueron.ch/files/Files/Dokumente_PDFs/Diverses/Jahres-Untersuchungsbericht_2022.pdf",
    year="2022",
    notes="The reservoir Tunnel holds spring water from the Stalten railway tunnel; both sources are spring water, "
          "hence groundwater. A connection with Grossdietwil serves emergencies.")
F["CH1001"] = dict(  # Doppleschwand
    found_category="Groundwater", confidence="high",
    evidence="Gemeinde Doppleschwand, “Wasserversorgung”: “Die Wasserversorgung Doppleschwand bezieht das "
             "Trinkwasser aus 15 Quellen. Die Quellgebiete liegen im Hochfuhrenwald, Goberwald, Ebnetwald und "
             "Pfarrpfrund.”",
    source_name="Gemeinde Doppleschwand — Wasserversorgung",
    source_url="https://www.doppleschwand.ch/wirtschaft-umwelt/umwelt-energie/wasserversorgung/", year="2026",
    notes="Own springs only.")
F["CH1129"] = dict(  # Fischbach
    found_category="Groundwater", confidence="high",
    evidence="Wasserversorgungsgenossenschaft Zell, Jahresbericht 2025 (21.3.2025): “Die Wasserversorgungen "
             "Fischbach, Grossdietwil und Altbüron speisen ihr Wassernetz ausschliesslich mit Quellwasser, sie können "
             "aktuell nicht auf Grundwasser zurückgreifen.”",
    source_name="Wasserversorgungsgenossenschaft Zell — Jahresbericht 2025",
    source_url="https://wasserversorgung-zell.ch/_files/ugd/d615c5_d461ec3275a24947bdeb6e1960986355.pdf",
    year="2025",
    notes="Statement by the neighbouring utility in its annual report, naming Fischbach explicitly; the same report "
          "records the failed groundwater exploration bore of the WV Fischbach.")
F["CH1131"] = dict(  # Grossdietwil
    found_category="Groundwater", confidence="high",
    evidence="Wasserversorgungsgenossenschaft Zell, Jahresbericht 2025 (21.3.2025): “Die Wasserversorgungen "
             "Fischbach, Grossdietwil und Altbüron speisen ihr Wassernetz ausschliesslich mit Quellwasser, sie können "
             "aktuell nicht auf Grundwasser zurückgreifen.”",
    source_name="Wasserversorgungsgenossenschaft Zell — Jahresbericht 2025",
    source_url="https://wasserversorgung-zell.ch/_files/ugd/d615c5_d461ec3275a24947bdeb6e1960986355.pdf",
    year="2025",
    notes="Statement by the neighbouring utility in its annual report, naming Grossdietwil explicitly; the same "
          "report describes the joint spring-water supply of the Zelle 5+ group.")
F["CH1057"] = dict(  # Honau
    found_category="Groundwater", confidence="high",
    evidence="Wasserversorgung unteres Rontal (Gemeinde Root), “Untersuchungsergebnisse per Januar 2026 – "
             "Versorgungsgebiet Honau”, “Herkunft des Wassers”: “Quellwasser (90%) und Grundwasser (10%)”.",
    source_name="Wasserversorgung unteres Rontal — Wasserqualität (Versorgungsgebiet Honau)",
    source_url="https://www.gemeinde-root.ch/wasserversorgung", year="2026",
    notes="The joint utility of Root, Gisikon and Honau publishes one origin line per supply area; springs and "
          "groundwater are both groundwater, 100 % together.")
F["CH1125"] = dict(  # Dagmersellen
    found_category="Groundwater", confidence="medium",
    evidence="Dorfbrunnengenossenschaft Dagmersellen, “Wasserqualität – Ergebnis der aktuellsten Kontrollen”, "
             "“Herkunft und Behandlung des Trinkwassers (September 2022)”: “6% Quellen Griffental … 10% Quellen "
             "Rengsberg … 10% Quelle Rötler … 8% Quelle Sunneberg … 1% Quelle Juliusbrunnen … 7% Quelle "
             "Oberweidwald … 2% Quelle Chrüzberg … 56% Grundwasser”.",
    source_name="Dorfbrunnengenossenschaft Dagmersellen (DBG) — Wasserqualität",
    source_url="https://www.dbg-dagmersellen.ch/qualitaet", year="2022",
    notes="utility-level: the shares are those of the DBG, which supplies the Ortsteile Dagmersellen and Uffikon; "
          "the small Ortsteil Buchs is supplied by the Brunnengenossenschaft Buchs, whose origin the page does not "
          "state. Springs and wells are all groundwater, 100 % together; the 2025 general assembly reports a spring "
          "share of about 62 %.")
F["CH1083"] = dict(  # Buttisholz
    found_category="Groundwater", confidence="high",
    evidence="Korporation Buttisholz, “Information Trinkwasserqualität” (02.04.2026): “Das Wasser in Buttisholz "
             "stammt zu rund 80% aus gemeinsam betriebenen Förderanlagen in Grosswangen.”",
    source_name="Korporation Buttisholz — Information Trinkwasserqualität 2026",
    source_url="https://www.korporation-buttisholz.ch/presse/information-trinkwasserqualit%C3%A4t", year="2026",
    notes="The rest comes from the corporation's own Quellwasserreservoir Rotisacher and the Grundwasserpumpwerk "
          "Fürti. The Grosswangen water is 100 % groundwater (2025: 24.5 % springs, 75.5 % wells), so the "
          "municipality is groundwater-fed throughout.")
F["CH1051"] = dict(  # Adligenswil
    found_category="Groundwater", confidence="medium",
    evidence="Genossenschaft Wasserversorgung Adligenswil, “Trinkwasser”: “Das Trinkwasser wird von den umliegenden "
             "Gemeinden eingekauft: Ebikon (hauptsächlich Reuss-Grundwasser aus dem Schiltwald), Luzern "
             "(hauptsächlich Seewasser), Meggen (Quellwasser aus dem Rigi-Nordhang oberhalb von Lauerz).” The same "
             "site publishes the 2022 purchase volumes: Ebikon 197'260 m³, ewl Luzern 209'962 m³, Meggen 54'622 m³.",
    source_name="Genossenschaft Wasserversorgung Adligenswil — Trinkwasser",
    source_url="https://wv-adligenswil.ch/trinkwasser", year="2026",
    notes="Adligenswil has no sources of its own; it buys everything. Weighted by the published 2022 volumes "
          "(461'844 m³) 54.5 % is groundwater (Ebikon + Meggen) and 45.5 % lake water (ewl), a narrow majority, "
          "hence medium confidence. ewl's own mix also contains spring and groundwater, which would raise the "
          "groundwater share. Volumes: "
          "https://wv-adligenswil.ch/archiv/ausgezeichnetes-trinkwasser-in-adligenswil")
F["CH1059"] = dict(  # Kriens — upgraded from needs check
    found_category="Groundwater", confidence="medium",
    evidence="Stadt Kriens, “Wissenswertes zum Wasser in Kriens”: “Das Trinkwasser stammt zu rund 40% aus "
             "Quellwasser der Rodel-, Schwand- und Stampfeliquellen und 60% von der ewl Luzern …”; ewl for its part: "
             "“Das Luzerner Trinkwasser setzt sich aus 51 Prozent Quellwasser, 44 Prozent Seewasser aus dem "
             "Vierwaldstättersee und 5 Prozent Grundwasser zusammen.”",
    source_name="Stadt Kriens — Wasserinformationen",
    source_url="https://www.stadt-kriens.ch/stadtbuero/dienstleistungen/wasserinformation--trinkwasserqulitaet--wasserhaerte.page/660",
    year="2026",
    notes="40 % own springs (groundwater) plus 60 % from ewl, whose 2026 mix is 51 % spring, 5 % groundwater and "
          "44 % lake water — about 74 % groundwater for Kriens. ewl's published mix varies by year (45 / 1 / 54 on "
          "its “Wasseraufbereitung” page), which keeps the row at medium confidence. ewl mix: "
          "https://www.ewl-luzern.ch/wissen/qualitaetsproben-trinkwasser")
F["CH1030"] = dict(  # Hitzkirch
    found_category="Groundwater", confidence="low",
    evidence="Wasserversorgung Hitzkirch AG, “Wasserwerte”: “Herkunft Total: Aus Grundwasser 70.7 %, Aus "
             "Quellwasser 29.0 %, Zugekauftes Wasser 0.3 %”.",
    source_name="Wasserversorgung Hitzkirch AG — Wasserwerte",
    source_url="https://wv-hitzkirch.ch/wasser/wasserwerte/", year="2026",
    notes="utility-level: the WV Hitzkirch AG supplies the Ortsteil Hitzkirch (about 2,500 of the municipality's "
          "inhabitants); the municipality counts nine water supplies of its own (including Schloss Heidegg), whose "
          "origins are not published. Springs and wells are both groundwater.")

# --- needs check ----------------------------------------------------------------------
F["CH1008"] = dict(  # Schüpfheim
    status="needs check",
    evidence="Wasserversorgung AG Schüpfheim, “Geschichte”: the utility was founded in 1888 to capture “die "
             "Brunnenquelle im Lochmoos”; its milestones are the “Neubau Grundwasserpumpwerk Gärbi” (2001) and the "
             "“Neubau des Grundwasserpumpwerkes Sagewäldli”, and the Trinkwasserkraftwerk Pfrundweid uses “die "
             "obersten neun Quellen”.",
    source_name="Wasserversorgung AG Schüpfheim — Geschichte",
    source_url="https://wvschuepfheim.ch/geschichte/", year="2024",
    notes="The utility's own history names only springs and groundwater pump works but publishes no share; the "
          "hamlets Boumatte-Chluse-Staufe and Sonnsite have their own cooperatives.")
F["CH1067"] = dict(  # Udligenswil
    status="needs check",
    evidence="Wasserversorgung Gemeinde Udligenswil on trinkwasser.ch, “Herkunft und Aufbereitung des Wassers”: "
             "“Grundwasser (30%) / Zugekauft (70%)”, the bought-in water coming from “Wasserversorgung Küssnacht am "
             "Rigi” and “Genossenschaft Wasserversorgung Adligenswil”.",
    source_name="trinkwasser.ch (SVGW) — Wasserversorgung Gemeinde Udligenswil",
    source_url="https://trinkwasser.ch/de/versorger/997/wasserversorgung-gemeinde-udligenswil/2936/versorgungsgebiet-gemeinde-udligenswil",
    year="2024",
    notes="Own well in the Bunnig area 30 %; 70 % is bought from Küssnacht (spring and lake water) and Adligenswil "
          "(groundwater/lake mix), so the majority kind depends on shares that are not published.")
F["CH1081"] = dict(  # Beromünster
    status="needs check",
    evidence="aquaregio ag publishes one supply area per Ortsteil on trinkwasser.ch: Beromünster “zu 24% von "
             "der Wasserversorgung Neudorf (Grundwasser), 23% von der Wasserversorgung Sempach (aufbereitetes "
             "Seewasser), 34% Quellwasserpumpwerk Beromünster und 19% Grundwasserpumpwerk Beromünster”; Gunzwil "
             "“100 % aufbereitetem Seewasser”; Neudorf “100% von Grundwasserpumpwerken aus Neudorf”; "
             "Schwarzenbach “100% von der Wasserversorgung Mosen”. No population or volume weights are given for "
             "the four parts, so the municipality's overall majority cannot be shown.",
    source_name="trinkwasser.ch (SVGW) — aquaregio ag, supply areas of Beromünster",
    source_url="https://trinkwasser.ch/de/versorger/809/aquaregio-ag/3827/beromuenster", year="2026",
    notes="utility-level: four zones with very different origins (Gunzwil 100 % lake water, Neudorf 100 % "
          "groundwater, Schwarzenbach from Mosen, town 77 % groundwater); weights unknown. Other areas: "
          "…/3828/gunzwil, …/3826/neudorf, …/3829/schwarzenbach")
F["CH1040"] = dict(  # Rothenburg
    status="needs check",
    evidence="Korporation Rothenburg on trinkwasser.ch: the residential/trade/industrial zone reports “Grundwasser "
             "(100%)”, the agricultural zone reports “Quellwasser (25%) / Grundwasser (25%) / Seewasser (25%) / "
             "Zugekauft (50%)”. The share of the population in each zone is not published, so the municipality as "
             "a whole cannot be typed.",
    source_name="trinkwasser.ch (SVGW) — Korporation Rothenburg, supply areas",
    source_url="https://trinkwasser.ch/de/versorger/665/korporation-rothenburg/3524/rothenburg-wohngebiet-gewerbe-und-industriegebiet",
    year="2026",
    notes="Two zones; the village zone is groundwater, the agricultural zone is mixed with 50 % bought-in water "
          "of unknown origin. Agricultural zone: https://trinkwasser.ch/de/versorger/665/korporation-rothenburg/3523/rothenburg-landwirtschaftszone")
F["CH1140"] = dict(  # Reiden
    status="needs check",
    evidence="Gemeinde Reiden publishes the annual “Trinkwasserqualität Langnau-Richenthal 2026”: it gives the "
             "sample points (“Wasserentnahme: Brunnen Schulhaus” for Langnau, “Hafner, Reckenberg” for "
             "Richenthal) and the chemical values, but names no kind of water and no share.",
    source_name="Gemeinde Reiden — Trinkwasserqualität Langnau-Richenthal 2026",
    source_url="https://www.reiden.ch/public/upload/assets/7016/Trinkwasserqualit%C3%A4t%20Langnau-Richenthal%202026.pdf",
    year="2026", notes="Quality sheet only; the third Ortsteil (Reiden) is not covered by this sheet.")

# --- rows that are already in data/places_ch_communes.csv (trinkwasser.ch) --------------
EXISTING_NOTE = ("Not re-researched: already has an original trinkwasser.ch value in data/places_ch_communes.csv "
                 "(see current_category/current_value_type).")

F["CH1064"] = dict(  # Meierskappel
    status="needs check",
    evidence="Bote der Urschweiz, 13.08.2018, on the Luzern region's supplies: “Knapp die Hälfte des Trinkwassers "
             "bezieht Meierskappel aus Quellen – diese bringen laut Wassermeister Urs Portmann im Moment wenig "
             "Wasser. Deshalb musste Meierskappel kürzlich auf die Verbundleitung mit Küssnacht am Rigi "
             "zurückgreifen, um die Reservoire zu füllen.”",
    source_name="Bote der Urschweiz — “Woher unser Trinkwasser kommt” (13.08.2018)",
    source_url="https://www.bote.ch/nachrichten/zentralschweiz/woher-unser-trinkwasser-kommt-und-woher-immer-weniger-die-grosse-uebersicht-art-1116695",
    year="2018",
    notes="About half from own springs, the rest from the municipality's own groundwater and, in dry spells, from "
          "Küssnacht am Rigi (spring and lake water); no shares are published. The municipal newsletter of 2018 "
          "describes both spring water and a falling groundwater level: "
          "https://www.meierskappel.ch/public/upload/assets/475/Gemeinde-INFO_2018_5%20September%20+%20Oktober.pdf")

# --- searched, but the municipality publishes no origin ---------------------------------
SEARCHED_EMPTY = {
    "CH1021": "Aesch (LU): the municipality's “Wasserversorgung” service page "
              "(https://www.aesch-lu.ch/dienstleistungen/1930) describes the cooperative and its tariffs and names "
              "no source; no annual drinking-water notice was found on the site.",
    "CH1123": "Altishofen: the municipal site (altishofen.ch) carries the water regulations and the fee schedule but "
              "no page or notice on where the water comes from.",
    "CH1005": "Hasle (LU): the municipal site (hasle-lu.ch) has no water-supply page with an origin; the utility list "
              "of the canton names three supplies for the municipality.",
    "CH1056": "Greppen: the municipal site (greppen.ch) carries only meter-reading notices; the LuzernPlus supply "
              "plan notes that no data were submitted by the Greppen utility.",
    "CH1041": "Schongau: the municipal site carries a leaflet on water demand but no statement of origin.",
    "CH1121": "Alberswil: the municipal “Versorgung” page names the Brunnengenossenschaft Alberswil and no source.",
    "CH1007": "Romoos: the municipal “Wasserversorgung” page has no text on the origin of the water.",
    "CH1145": "Ufhusen: the municipal water page and the WVG Ufhusen site publish the regulations, the tariff and the "
              "hardness but no origin.",
    "CH1142": "Roggliswil: only the municipal home page could be opened; no water page with an origin.",
    "CH1025": "Ermensee: only the municipal home page could be opened; no water page with an origin.",
}

LAKE_IDS = {"CH9157", "CH9163", "CH9173", "CH9176", "CH9180"}


def main():
    m = pd.read_csv(BASE / "municipalities.csv", dtype={"lau_id": str})
    old = pd.read_csv(ROOT / "data" / "places_ch_communes.csv", dtype=str)
    old = old[old["country"] == "CH"]
    old = old.set_index("lau_id")

    rows = []
    for r in m.itertuples():
        row = dict(country="CH", lau_id=r.lau_id, municipality=r.name, population=int(r.population),
                   current_category="", current_value_type="", found_category="", confidence="",
                   evidence="", source_name="", source_url="", year="", status="no source found",
                   notes="", water_body="", water_body_lat="", water_body_lon="")
        if r.lau_id in LAKE_IDS or r.is_lake_area == 1:
            row["notes"] = ("Lake LAU unit (no political municipality, population 0); kept so the file covers the "
                            "LAU list exactly.")
        elif r.lau_id in old.index:
            o = old.loc[r.lau_id]
            row["current_category"] = o["category"]
            row["current_value_type"] = o["value_type"]
            row["notes"] = EXISTING_NOTE
        elif r.lau_id in F:
            f = F[r.lau_id]
            row["status"] = f.get("status", "found")
            row["found_category"] = f.get("found_category", "")
            row["confidence"] = f.get("confidence", "")
            row["evidence"] = f["evidence"]
            row["source_name"] = f["source_name"]
            row["source_url"] = f["source_url"]
            row["year"] = f["year"]
            row["notes"] = f["notes"]
            row["water_body"] = f.get("water_body", "")
            row["water_body_lat"] = f.get("water_body_lat", "")
            row["water_body_lon"] = f.get("water_body_lon", "")
        elif r.lau_id in SEARCHED_EMPTY:
            row["notes"] = "searched 2026-12-14: " + SEARCHED_EMPTY[r.lau_id]
        else:
            row["notes"] = "not searched (time box)"
        rows.append(row)

    out = pd.DataFrame(rows)
    cols = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
            "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
            "water_body", "water_body_lat", "water_body_lon"]
    out = out[cols]
    out.to_csv(OUT, index=False)
    print(out["status"].value_counts().to_string())
    print("rows:", len(out), "| found:", (out.status == "found").sum())
    print("found population:", out.loc[out.status == "found", "population"].sum(),
          "of", out.population.sum())


if __name__ == "__main__":
    main()
