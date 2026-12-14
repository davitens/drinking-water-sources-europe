#!/usr/bin/env python3
"""Build data/search/CH_UR.csv (Kanton Uri) from the rows checked by hand.

Every source_url in ROWS was opened on 2026-12-10 (see check.py) and the quoted sentence was read on it.
The six rows that already exist in data/places_ch_communes.csv are recorded, not re-researched: their
current_category/current_value_type is copied and the notes start with "region-wide:".

    python3 data/search/CH_UR/build_csv.py
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "CH_UR.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]

TW = "trinkwasser.ch (SVGW) — Uri supplier pages"
TW_NOTE = ("region-wide: trinkwasser.ch (SVGW) supplier description, already the value in "
           "data/places_ch_communes.csv; not re-researched in this pass, only recorded. The platform's "
           "per-reading URL for this area (…/versorger/<id>/<slug>/<reading-id>, as stored in "
           "places_ch_communes.csv) answers 404 since the site changed its URL scheme; this is the supplier "
           "page, which carries the same text.")

ROWS = [
    dict(lau_id="CH1201", municipality="Altdorf (UR)", population=9537,
         found_category="Groundwater", confidence="medium",
         evidence=("“Das Altdorfer Trinkwasser stammt aus 3 Quellfassungen (Kapuzinertal Hauptquelle, obere "
                   "Kapuzinerquelle, untere Nössliquelle) … Bei Trübungen des Quellwassers … wird die "
                   "Wasserversorgung über den Wasserverbund Unteres Reusstal (Grundwasserpumpwerk Schachen und "
                   "Zwyermatt) sichergestellt.” (Altdorf's drinking water comes from three spring catchments; when "
                   "the spring water is turbid, the supply is secured from the Unteres Reusstal water "
                   "association's groundwater pumping works.) Springs and groundwater are both groundwater. The "
                   "supplier also gives “Versorgte Einwohner: 10567” and “Versorgungsgebiete: 1”."),
         source_name=TW, source_url="https://trinkwasser.ch/de/versorger/1017/wasserversorgung-altdorf",
         year="undated",
         notes=("municipality-level: the supplier's own description of the Altdorf network. Not taken from "
                "places_ch_communes.csv because the platform's point for this area sits at 46.525/8.384, in "
                "Valais, so build_ch.py placed its reading in Obergoms (VS) — see the README, merge warnings. A "
                "second statement with shares is on the canton's magazine (image 32, 2020): “In Altdorf stammt es "
                "zu 85 % aus den Quellen im Bannwald und zu 15 % aus den Grundwasseranlagen des Wasserverbunds "
                "Unteres Reusstal”.")),

    dict(lau_id="CH1213", municipality="Schattdorf", population=5413,
         current_category="Groundwater", current_value_type="original",
         found_category="Groundwater", confidence="medium",
         evidence=("“Die Wassergewinnung erfolgt aus insgesamt 15 Quellen im Teiftal oberhalb Schattdorf. Die "
                   "Quellen können den grössten Teil des Bedarfs abdecken. Zur Abdeckung von Verbrauchsspitzen und "
                   "bei Ausfall der Quellen kann die WVS den Bedarf aus den regionalen Grundwasser-Pumpwerken im "
                   "Schachen Schattdorf und in der Zwyermatte in Altdorf abdecken.” (15 springs in the Teiftal cover "
                   "most of the demand; peaks and spring failures are covered from regional groundwater pumping "
                   "works.)"),
         source_name=TW, source_url="https://trinkwasser.ch/de/versorger/642/wasserversorgung-schattdorf",
         year="undated",
         notes=TW_NOTE + " The WVS supplies the municipality without the Haldi area."),

    dict(lau_id="CH1205", municipality="Bürglen (UR)", population=3995,
         found_category="Groundwater", confidence="medium",
         evidence=("“Solche Ereignisse können die Trinkwasserquellen der Dorfbrunnen Bürglen im Gebiet Ey im "
                   "Riedertal stark gefährden.” (Such events can severely endanger the drinking-water springs of the "
                   "Bürglen village waterworks in the Ey area of the Riedertal.) The canton's flood-protection notice "
                   "treats those springs as the village's drinking-water source; the operator states that it "
                   "supplies every inhabitant of Bürglen outside the mountain area with Riedertal water."),
         source_name="Kanton Uri — Medienmitteilung «Bürglen: der Hochwasserschutz im Gebiet Ey im Riedertal wird erhöht»",
         source_url="https://www.ur.ch/newsarchiv/105796",
         year=2023,
         notes=("municipality-level, valley area: the Dorfbrunnen Bürglen, a private-law cooperative, runs the "
                "supply (“Somit werden alle Einwohner von Bürglen ausser dem Berggebiet mit Riedertaler Wasser "
                "versorgt”, https://www.buerglen.ch/dorfbrunnen). The mountain hamlets outside its network are not "
                "covered by that statement.")),

    dict(lau_id="CH1206", municipality="Erstfeld", population=3845,
         current_category="Groundwater", current_value_type="original",
         found_category="Groundwater", confidence="medium",
         evidence=("“Das Erstfelder Trinkwasser stammt hauptsächlich aus Quellen im Erstfeldertal. … Gleiches gilt "
                   "auch für das nur bei Bedarf zusätzlich geförderte Grundwasser aus dem Pumpwerk Jagdmatt.” "
                   "(Erstfeld's drinking water comes mainly from springs in the Erstfeldertal; the groundwater from "
                   "the Jagdmatt pumping works is pumped only when needed.) “hauptsächlich” (mainly) is a majority; "
                   "springs and groundwater are both groundwater."),
         source_name=TW, source_url="https://trinkwasser.ch/de/versorger/683/gemeindewerke-erstfeld",
         year="undated", notes=TW_NOTE),

    dict(lau_id="CH1207", municipality="Flüelen", population=1961,
         current_category="Groundwater", current_value_type="original",
         found_category="Groundwater", confidence="high",
         evidence=("“Die Wassergewinnung erfolgt aus verschiedenen Quellen im Gruontal. Zudem ist die "
                   "Wasserversorgung auch Mitglied des Wasserverbundes Unteres Reusstal (WUR) und hat somit die "
                   "Möglichkeit, Wasser aus den regionalen Grundwasser-Pumpwerken Schachen in Schattdorf oder "
                   "Zwyermatte in Altdorf zu beziehen.” (Water is taken from springs in the Gruontal; the utility can "
                   "also buy groundwater from the regional pumping works.) Every intake named is groundwater, so no "
                   "share is needed."),
         source_name=TW, source_url="https://trinkwasser.ch/de/versorger/1124/wasserversorgung-gemeinde-fluelen",
         year="undated", notes=TW_NOTE),

    dict(lau_id="CH1216", municipality="Silenen", population=1957,
         found_category="Groundwater", confidence="medium",
         evidence=("“Das Quellwasser für die Versorgungen Silenerboden stammt neu aus dem Gebiet Chatzensternen in "
                   "Gurtnellen.” (The spring water for the Silenerboden supplies now comes from the Chatzensternen "
                   "area in Gurtnellen.) The engineering office's report on the replacement supply built after the "
                   "Gotthard base tunnel dried up the Kirchbach and Schipfenbach springs; a groundwater pumping "
                   "works at Schützenschachen is the second leg. Springs and groundwater are both groundwater."),
         source_name="gp-bauing.ch — Ersatzwasserbeschaffung Silenerboden; Massnahmen Chatzensternen",
         source_url=("https://gp-bauing.ch/referenzen-detailseite/82-ersatzwasserbeschaffung-silenerboden-"
                     "massnahmen-chatzensternen"),
         year=2017,
         notes=("municipality-level but partial: the report describes the replacement supply that the "
                "Einwohnergemeinde took over on 1.1.2020 and now runs as “Wasserversorgung Silenen” (its Verordnung "
                "of 24.6.2020, art. 4, names the seven water cooperatives whose areas it serves; "
                "https://silenen.ch/uploads/pdf/40.21-Verordnung-%EF%BF%BDber-die-Wasserversorgung-Silenen.pdf). "
                "About 15 independent water cooperatives still exist in the municipality (Urner Zeitung, "
                "23.5.2017) and their own springs supply the rest.")),

    dict(lau_id="CH1214", municipality="Seedorf (UR)", population=1886,
         current_category="Groundwater", current_value_type="original",
         found_category="Groundwater", confidence="high",
         evidence=("“Seedorf bezieht sein Trinkwasser von der eigenen Chuchibachquelle, die am Bärenstock "
                   "entspringt. Bei Trübungen des Quellwassers … wird die Wasserversorgung über den Wasserverbund "
                   "Unteres Reusstal (WUR) sichergestellt. … Bauen bezieht sein Trinkwasser von den Quellen "
                   "Vorderbergli und Spicherstett.” (Seedorf takes its water from its own Chuchibach spring, with the "
                   "Unteres Reusstal association as backup; Bauen from the Vorderbergli and Spicherstett springs.) "
                   "Every intake named is groundwater."),
         source_name=TW, source_url="https://trinkwasser.ch/de/versorger/798/wasserversorgung-seedorf",
         year="undated",
         notes=TW_NOTE + " The supplier page covers both Ortsteile, Seedorf and Bauen."),

    dict(lau_id="CH1203", municipality="Attinghausen", population=1750,
         found_category="Groundwater", confidence="high",
         evidence=("“Die Wassergewinnung erfolgt aus insgesamt 12 Quellen im Glöcheret und 6 Quellen aus dem "
                   "Grosstal, sowie aus dem Grundwasser-Pumpwerk Eyelen. … Die Quellen können den grössten Teil des "
                   "Bedarfs abdecken.” (Water comes from 12 springs in the Glöcheret and 6 in the Grosstal plus the "
                   "Eyelen groundwater pumping works; the springs cover the largest part of the demand.) Springs and "
                   "groundwater are both groundwater. The municipality's own page says the same in words "
                   "(“zwölf Quellen im Glöcheret und sechs Quellen aus dem Grosstal”, "
                   "https://www.attinghausen.ch/index.php/infrastrukturen/wasser-aus-attinghausen)."),
         source_name=TW, source_url="https://trinkwasser.ch/de/versorger/1110/wasserversorgung-attinghausen",
         year="undated",
         notes="municipality-level: the supplier supplies the municipality except the Brüsti area."),

    dict(lau_id="CH1202", municipality="Andermatt", population=1433,
         found_category="Groundwater", confidence="high",
         evidence=("“Herkunft des Wassers 95 % des Trinkwassers wird von Quellwasser bezogen. 5 % des "
                   "Trinkwassers wird von Grundwasser bezogen.” (Origin of the water: 95% of the drinking water is "
                   "taken from spring water, 5% from groundwater.) Both kinds are groundwater."),
         source_name="Gemeinde Andermatt — Trinkwasserqualität 2025",
         source_url=("https://www.gemeinde-andermatt.ch/verwaltung/trinkwasserversorgung/"
                     "trinkwasserqualitaet.html/75"),
         year=2025,
         notes=("municipality-level: the yearly consumer information of the Einwohnergemeinde Andermatt "
                "(“Versorgte Einwohner: 1'595 (im eigenen Versorgungsgebiet)”). The groundwater share is the March "
                "pumping works in the Reuss valley gravel; the springs are Gfell/Gigen, Nasse Kehle and "
                "Verbrannt Bord.")),

    dict(lau_id="CH1218", municipality="Spiringen", population=830,
         found_category="Groundwater", confidence="high",
         evidence=("“Die Wassergewinnung erfolgt aus verschiedenen Quellen im FK Butzen, Schweigmatt und Obheg.” "
                   "(Water is taken from several springs in the Butzen, Schweigmatt and Obheg areas.) No other "
                   "intake is named."),
         source_name="Gemeinde Spiringen — Wasserversorgung Spiringen",
         source_url="https://spiringen.ch/infrastruktur/wasser/wasserversorgung-spiringen",
         year="undated",
         notes=("municipality-level: the “Wasserversorgung Spiringen, exkl. Urnerboden” supplies the settlement "
                "area. The Urnerboden part has its own supply, also from springs in the Wildenboden area "
                "(https://spiringen.ch/infrastruktur/wasserversorgung/wasserversorgung-urnerboden).")),

    dict(lau_id="CH1219", municipality="Unterschächen", population=702,
         found_category="Groundwater", confidence="medium",
         evidence=("“Es umfasst mehrere Quellfassungen, Reservoire in unterschiedlichen Höhenlagen sowie diverse "
                   "Druckreduzierschächte.” (The municipal network comprises several spring catchments, reservoirs at "
                   "different altitudes and pressure-reducing chambers.) The same message says what the supply "
                   "depends on: “Trockenperioden führen dazu, dass Quellschüttungen frühzeitig stark zurückgehen” "
                   "(dry spells make spring yields fall sharply)."),
         source_name="Gemeinde Unterschächen — Botschaft zur Gemeindeversammlung vom 5. November 2026 (GWP)",
         source_url=("https://www.unterschaechen.ch/files/bilder/Botschaftsbrosch%C3%BCre-"
                     "Gemeindeversammlung-5.-November-2026.pdf"),
         year=2026,
         notes=("municipality-level: about 90% of the population and farms take their water from the municipal "
                "supply (Gemeinderechnung 2025); a water cooperative (Ribi) serves individual buildings inside a "
                "building zone. Every intake the documents name is a spring catchment (Quellfassung).")),

    dict(lau_id="CH1215", municipality="Seelisberg", population=678,
         found_category="Groundwater", confidence="high",
         evidence=("“Herkunft des Wassers: 2.0% Grundwasser (Stalden); 48.9% Quellwasser (Egglen); 49.1% "
                   "Quellwasser (Nassplatten / Egglental)” (the three table lines, flattened) — 98% spring water and 2% "
                   "groundwater, i.e. groundwater "
                   "in both of this dataset's senses."),
         source_name="Wasserversorgung Seelisberg — Information zur Trinkwasserqualität 2025",
         source_url="https://www.seelisberg.ch/files/pdf/Trinkwasserqualit%C3%A4t-2025.pdf",
         year=2025,
         notes=("municipality-level: the yearly consumer information of the Wasserversorgung Seelisberg (“Versorgte "
                "Einwohner /-innen ca. 600 Personen”). The water is UV-disinfected (groundwater and spring water).")),

    dict(lau_id="CH1209", municipality="Gurtnellen", population=528,
         found_category="Groundwater", confidence="medium",
         evidence=("“Neben den Einlauf- und Entnahmearmaturen wurden im neuen Reservoir Nadelhus auch die gesamte "
                   "Qualitätssicherung (UV-Desinfektionsanlage, Verwurf und Trübungsüberwachung) für die Quellen "
                   "Nadelhus eingebaut” and, for the Sunnigwiler reservoir, “Zuflussregulierung aus den über 500 m "
                   "höher gelegenen Quellen”, and “Gespeist wird das Reservoir durch die gleichnamigen Quellen "
                   "Schwinächerli”. (Each of the municipality's reservoirs is fed by springs; no other intake is "
                   "named.)"),
         source_name="gp-bauing.ch — Wasserversorgung Gurtnellen, Neubau Reservoir Nadelhus (Bauherr: Einwohnergemeinde Gurtnellen)",
         source_url=("https://gp-bauing.ch/referenzen-detailseite/64-wasserversorgung-gurtnellen-neubau-"
                     "reservoir-nadelhus"),
         year=2019,
         notes=("municipality-level but assembled from the engineering office's project pages for the "
                "municipality's three reservoirs: Nadelhus for Gurtnellen-Dorf, Sunnigwiler for Gurtnellen-Wiler "
                "(https://www.gp-bauing.ch/referenzen-detailseite/65-wasserversorgung-gurtnellen-sanierung-"
                "reservoir-sunnigwiler) and Schwinächerli for the area below the church (https://gp-bauing.ch/"
                "referenzen-detailseite/91-sanierung-reservoir-schwinaecherli). Every intake named is a spring. The "
                "municipality's own site has no water page (only the Wasserkommission and the Brunnenmeister).")),

    dict(lau_id="CH1208", municipality="Göschenen", population=431,
         current_category="Groundwater", current_value_type="original",
         found_category="Groundwater", confidence="high",
         evidence=("“Göschenen bezieht sein Trinkwasser seit 1895 vom Sagibach, der auf 1383 m ü. M. aus mehreren "
                   "Quellen entspringt.” (Göschenen has taken its drinking water from the Sagibach since 1895, where "
                   "it rises from several springs at 1383 m.)"),
         source_name=TW, source_url="https://trinkwasser.ch/de/versorger/1135/wasserversorgung-goschenen",
         year="undated", notes=TW_NOTE),

    dict(lau_id="CH1220", municipality="Wassen", population=405,
         found_category="Groundwater", confidence="medium",
         evidence=("“Zudem verfügt die Gemeinde Wassen zurzeit noch lediglich über eine einzige Quellfassung im "
                   "Bereich Kohlbrunn. Von einst drei Quellen sind zwei versiegt. … braucht es daher eine zweite "
                   "Quellfassung im Bereich Wannisfluh.” (The municipality has only one spring catchment left, at "
                   "Kohlbrunn; two of its three springs have dried up, so a second spring catchment is needed at "
                   "Wannisfluh.) Every intake is a spring catchment."),
         source_name="bote.ch — «Wassner Wasserversorgung soll für über 900'000 Franken verbessert werden» (22.06.2020)",
         source_url=("https://www.bote.ch/nachrichten/zentralschweiz/wassner-wasserversorgung-soll-fuer-"
                     "ueber-900000-franken-verbessert-werden-art-1248147"),
         year=2020,
         notes=("municipality-level: the article reports the municipality's own project for the Wasserversorgung "
                "Wassen. The cantonal protection-zone decree for the Wannisfluh and Biel springs confirms both as "
                "Quellwasserfassungen owned by or granted to the Einwohnergemeinde Wassen (webgis.lisag.ch/PDF/"
                "Grundwasserschutz/1220_SZR_Wannisfluh_Biel_20071030.pdf). State of 2020; the Wannisfluh catchment "
                "was planned then.")),

    dict(lau_id="CH1217", municipality="Sisikon", population=383,
         found_category="Groundwater", confidence="high",
         evidence=("“Die Wasserversorgung Sisikon ist in der glücklichen Lage, über drei Quellen zu verfügen. Sie "
                   "liefern qualitativ hochwertiges Wasser, das ohne jegliche Aufbereitung ins Versorgungsnetz "
                   "eingespeist werden kann. … Die Aegerliquelle ist die Hauptquelle, welche bei der Erstellung der "
                   "Wasserversorgung 1905 gefasst und ausgebaut wurde.” (Sisikon has three springs; the Aegerli spring "
                   "is the main one.)"),
         source_name="Gemeinde Sisikon — Wasser und Abwasser",
         source_url="https://www.sisikon.ch/dienstleistungendf/115312",
         year="undated",
         notes=("municipality-level: the municipality's own page (section “Wasserversorgung Sisikon 1905 – 2005”). "
                "The other two are the Schacht spring (tapped 1963) and the Hang spring (private, used under a "
                "20-year contract).")),

    dict(lau_id="CH1210", municipality="Hospental", population=180,
         found_category="Groundwater", confidence="high",
         evidence=("“Die Wasserversorgung Hospental beliefert rund 200 Bezüger mit Trinkwasser. Das Wasser stammt "
                   "aus den Quellgebieten „Bann“ und „Schafboden“ und wird über UV-Anlagen zu Trinkwasser "
                   "aufbereitet.” (The water comes from the Bann and Schafboden spring areas.)"),
         source_name="Einwohnergemeinde Hospental — Trinkwasserqualität 2025",
         source_url="https://www.hospental.ch/public/upload/assets/510/Trinkwasserqualit%C3%A4t%202025.pdf?fp=1",
         year=2025,
         notes=("municipality-level: the yearly consumer information. Hospental is joined with Andermatt in the "
                "Wasserverbund Hospental-Andermatt; the Schafboden water normally goes straight into Andermatt's "
                "network and can be used for Hospental if needed (Trinkwasserqualität 2021). Every intake is a "
                "spring area.")),

    dict(lau_id="CH1204", municipality="Bauen", population=165,
         current_category="Groundwater", current_value_type="original",
         found_category="Groundwater", confidence="high",
         evidence=("“Bauen bezieht sein Trinkwasser von den Quellen Vorderbergli und Spicherstett. Gefasst wird das "
                   "Trinkwasser im Reservoir Spicherstett, welches im Jahr 2019 neu erstellt wurde.” (Bauen takes its "
                   "drinking water from the Vorderbergli and Spicherstett springs.)"),
         source_name=TW, source_url="https://trinkwasser.ch/de/versorger/798/wasserversorgung-seedorf",
         year="undated", notes=TW_NOTE + " Bauen is the second Ortsteil of the Wasserversorgung Seedorf."),

    dict(lau_id="CH1212", municipality="Realp", population=150,
         found_category="Groundwater", confidence="high",
         evidence=("“Oberhalb des Reservoirs im Bereich \"in den Stauden\" werden verschiedene Quellen gefasst und im "
                   "Reservoir zusammengeführt. … Als Notreservoir dient die Trinkwasserfassung oberhalb des Dorfes im "
                   "Waldi.” (Several springs are tapped above the reservoir in the Stauden area and led together into "
                   "it; the Waldi drinking-water intake serves as an emergency reservoir.)"),
         source_name="Gemeinde Realp — Wasser",
         source_url="https://realp.ch/infrastruktur/wasser",
         year="undated",
         notes=("municipality-level: the municipality's own page. The spring catchments were being renovated and the "
                "network renewed (“Aktuell werden die Quellfassungen saniert”); the 2022 building credit was for the "
                "spring catchments (Urner Zeitung, 13.2.2022).")),

    dict(lau_id="CH1211", municipality="Isenthal", population=474,
         status="no source found",
         notes=("not searched (time box) beyond the obvious pages: isenthal.ch has no water page (only the list of "
                "the seven water cooperatives: Dorfwassergenossenschaft Isenthal, Wassergenossenschaft Gitschenen, "
                "Wasserversorgung Sonnenhalb, Wassergenossenschaft St. Jakob, Wasserversorgung Biwaldalp, "
                "Wasserversorgung Musenalp, Wassergenossenschaft Gitschenen-Horlachen); trinkwasser.ch has no supply "
                "area for Isenthal; the cantonal pages give no per-municipality origin. The cooperative statutes "
                "name springs (Geissboden for Gitschenen-Horlachen) but nothing states the origin of the village "
                "supply as a whole.")),
]

# The six current_category/current_value_type values above are copied from data/places_ch_communes.csv
# (Bauen, Erstfeld, Flüelen, Göschenen, Schattdorf, Seedorf (UR) — all Groundwater/original).


def main():
    rows = []
    for r in ROWS:
        row = {c: "" for c in COLS}
        row.update(country="CH", found_category="", confidence="", evidence="", source_name="", source_url="",
                   year="", status="found")
        row.update(r)
        rows.append(row)
    d = pd.DataFrame(rows, columns=COLS)
    d["population"] = d["population"].astype(int)
    d = d.sort_values(["population", "municipality"], ascending=[False, True])
    d.to_csv(OUT, index=False)
    print(f"wrote {OUT} ({len(d)} rows)")
    print(d[["lau_id", "municipality", "population", "found_category", "confidence", "status"]].to_string(index=False))
    print("\nfound:", (d["status"] == "found").sum(), "| needs check:", (d["status"] == "needs check").sum(),
          "| no source found:", (d["status"] == "no source found").sum())
    print("population with found:", d.loc[d["status"] == "found", "population"].sum(), "of", d["population"].sum())


if __name__ == "__main__":
    main()
