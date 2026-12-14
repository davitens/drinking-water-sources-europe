# Austria (AT) — main drinking-water source per municipality

Output: `data/search/AT.csv` — one row per LAU unit, 2,095 rows.
List: `data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp`, `CNTR_CODE == 'AT'`, `LAU_ID` /
`LAU_NAME` / `POP_2021` (2021). Copy in `AT/municipalities.csv`.

Built with `AT/build_at.py` (curated evidence table + the LAU list, plus
`AT/noe_evidence.py`, the rows generated from the Niederösterreich Wasserbuch crawl by
`AT/noe_rows.py`, `AT/wis_evidence.py` and `AT/sb_evidence.py` from the Tirol, Salzburg and
Steiermark registers, `AT/ktn_evidence.py` from the Kärnten KAGIS Wasserbuch by
`AT/ktn_rows.py`, and `AT/ooe_evidence.py`, `AT/ooe_wg_evidence.py` and `AT/bgld_evidence.py`
from the Oberösterreich and Burgenland registers and the Oberösterreich cooperatives by
`AT/ooe_rows.py`, `AT/ooe_wg_rows.py` and `AT/bgld_rows.py`). Re-run with
`python3 AT/build_at.py` from `data/search`; the three new scripts read the frozen open list
`AT/open_before_pass19.txt`, so they can be re-run after the CSV has been rebuilt.

## Result in one line

Austria's public drinking water is groundwater or spring water everywhere. 65 rows are
`high` (a statement for the municipality itself, often with a share), 648 `medium` (a utility
or association statement without a municipality-specific share, an older source, the
municipality's own supply plant in a provincial Wasserbuch, or a plant record read from an
open layer) and 684 `low` (a supplier's or association's list of the municipalities it serves,
or a cooperative's plant). 692 municipalities have **no municipality-specific source**; there
is no open Austrian register that types the supply of every municipality, and the ones that
come closest — the Wasserbuch registers of Niederösterreich, Tirol, Salzburg, Kärnten,
Oberösterreich and Burgenland — are plant registers that have to be walked per municipality.
Six rows are `needs check` (St. Johann in Tirol, twelfth pass; Hermagor-Pressegger See,
eighteenth pass; Unterweißenbach, Altmünster, Ulrichsberg and Bad Leonfelden, nineteenth pass).

| status | rows |
|---|---|
| found | 1,397 |
| needs check | 6 |
| no source found | 692 |

| found_category | rows |
|---|---|
| Groundwater | 1,397 |
| Surface water | 0 |
| Mixed | 0 |

| confidence | rows |
|---|---|
| high | 65 |
| medium | 648 |
| low | 684 |

Population: 7.55 M of 8.93 M (84.5 %) sit in a municipality with a sourced value.
Median population of a `found` municipality: ~1,991.

By province (found rows): Niederösterreich 329, Oberösterreich 295, Tirol 240, Burgenland 160,
Steiermark 137, Kärnten 112, Salzburg 106, Vorarlberg 17, Wien 1. The second
pass of 2026-12-10 added 63 rows: Steiermark 35, Burgenland 19, Niederösterreich 3,
Oberösterreich 2, Salzburg 1, Tirol 1, Vorarlberg 1, Kärnten 1; the third pass 52, the
fourth 62, the fifth 44, the sixth 45, the seventh 24, the eighth 28, the ninth 45, the
tenth 77, the eleventh 17, the twelfth 6, the thirteenth 14, the fourteenth 111, the
sixteenth 165, the seventeenth 146 and the eighteenth 98 more (plus one `needs check`), and
the nineteenth 217 more (203 Oberösterreich, 14 Burgenland; plus four `needs check`) — see
below.

## Dataset-first pass — what exists and what does not

| Source | Unit | What it contains | Verdict |
|---|---|---|---|
| [WISA — Wasserinformationssystem Austria](https://umweltbundesamt.at/wasser/daten-karten/wisa), [data access](https://www.bmluk.gv.at/themen/wasser/wisa/daten/daten.html) | water body / measuring point | H2O water-quality database, national river-basin-management maps, eHYD hydrography, emissions register | No public per-municipality or per-supply-area source-type table. |
| Provincial WIS (Wasserversorgungsanlagen) — one shared platform for Kärnten, Salzburg, Vorarlberg, Tirol, Steiermark, Burgenland, Niederösterreich, Wien ([overview](https://www.bmluk.gv.at/themen/wasser/wisa/datenverbund/wis-bl.html), [Kärnten description](https://www.ktn.gv.at/Themen-AZ/Details?thema=32&subthema=37&detail=611)) | water supply plant (WVA) | plant register with spring/well intakes and sampling points | Access is password-protected for laboratories and authorities; the WVA/sampling-point download is inside the extranet. Not open data. Individual NÖ plants are public as [Wasserbuch extracts](https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=N5158196R3), but they cannot be enumerated per municipality. |
| [Österreichischer Trinkwasserbericht 2024](https://www.verbrauchergesundheit.gv.at/dam/jcr:8e1daac1-87b6-40b6-bb19-093525142d3f/%C3%96sterreichischer+Trinkwasserbericht+2024.pdf) | province × size class | number of WVA and population served (295 large WVA = 69 % of the population; ~4,700 WVA >10 m³/d) | Aggregate only: no plant names, no municipality, no source type. |
| [BMLUK, Wasser in Zahlen — Grundwasser](https://www.bmluk.gv.at/themen/wasser/wasser-oesterreich/zahlen/grundwasser.html) | country | "Das österreichische Trinkwasser wird fast zu 100 % aus Grund- und Quellwasser gewonnen." | National statement; already the national average in `scripts/build_national_average.py`. |
| [BML Trinkwassersicherungsplan](https://www.topagrar.com/dl/4/0/7/7/2/5/9/BML_Trinkwassersicherungsplan.pdf) | country / province | 55 % wells, 45 % springs; provincial variation, "Tirol über 90 %" springs; 93 % of the population on public networks, 7 % on house wells | Both wells and springs are groundwater, so the provincial split never changes the category. |
| [WIS Tirol open data "Wasserinformationen"](https://data-tiris.opendata.arcgis.com/datasets/tiris::wasserinformationen-1) (ArcGIS FeatureServer, 60,905 points) | water-right point, with `GEMNR` and `ANL_TYPE` | every water right in Tirol: Quelle, Grundwasseranlage, Fließgewässeranlage, … | Abstraction rights, not supply: includes irrigation, snowmaking and heat pumps. Could only be used as a low-confidence abstraction layer, so it was not used. |
| Kärnten "Wasserrechte" on data.gv.at ([dataset](https://www.data.gv.at/datasets/a926374c-fe1e-4f7a-bda9-95bbe2e8c3a7)) | water right | rights on surface waters and groundwater | Same limitation as Tirol. |
| [trinkwasserinfo.at](https://www.trinkwasserinfo.at/datenbank) | postcode / supplier | voluntary water-quality results | No source type. |
| [unsertrinkwasser.at — Wasserversorger in Österreich](https://unsertrinkwasser.at/wasserversorger-in-oesterreich) | supplier | directory of Austrian water suppliers with postcodes and website | Gives the supplier per postcode, not the source type; useful as a linking list for a future pass. |
| data.gv.at catalogue | — | ~40 water datasets from BMLUK (river network, gauges, treatment plants, flood maps) | Catalogue is a JavaScript app with no working CKAN/DCAT endpoint; searched by hand. No supply-source dataset. |

Conclusion: Austria has no national, open, per-municipality (or per-supply-area)
register of the origin of drinking water. The registers that exist (WIS) are
authority/laboratory extranets. The work therefore rests on utility and water-association
statements.

## What the first 245 rows rest on (passes 1 and 2)

**Municipality-specific utility statements (high, 17).**
Wien, Graz, Linz, Salzburg, Innsbruck, Klagenfurt, Villach, St. Pölten, Wels,
Vöcklabruck, Dornbirn, Bregenz, Wiener Neustadt, Klosterneuburg (99 % own wells),
Krems (97 % groundwater), Lustenau (100 % own groundwater field), Kufstein
(spring + deep well).

**Utility statements without a municipality share (medium, 40).**
Steyr, Baden, Sieggraben, Pyhra and Gerersdorf (delivered by St. Pölten's groundwater
works), Lochau (supplied by Bregenz), Wolfsberg (83 springs), Mürzzuschlag (57 springs),
Freistadt (spring area + well field + deep well), Höchst (groundwater field
Bruggerhorn), Hallein (deep wells in Gamp), and the 29 member municipalities of the
[Wasserleitungsverband der Triestingtal- und Südbahngemeinden](https://www.wlv-voeslau.at/ueber-uns/verband/verbands-vertragsgemeinden/)
("53 Prozent aus Grund- und 47 Prozent aus Quellwasser", both groundwater).

**Supplier and association lists (low, 125).**
* [Wasserleitungsverband Nördliches Burgenland](https://www.wasserleitungsverband.at/service-infos/information-gemaess-6-trinkwasserverordnung.html)
  — 65 member municipalities, "Das Trinkwasser zu 100% aus dem Grundwasser"; supplies
  96 % of the districts Eisenstadt, Mattersburg and Neusiedl. **66 rows.** Mönchhof,
  Stotzing, Loretto and Leithaprodersdorf are named as exceptions by
  [ORF Burgenland](https://burgenland.orf.at/stories/3347530) and stay `no source found`.
* [Wasserverband Grazerfeld Südost und Umland Graz](https://wasserverband.at/wasserqualitaet)
  — 13 member municipalities, water "aus Grundwasserfeldern". **13 rows.**
* [EVN Wasser](https://www.evn.at/home/wasser/informationen-trinkwasserverordnung)
  — 640,000 people in 219 municipalities; "32 Millionen m³ quellfrisches Trinkwasser aus
  38 Brunnenfeldern mit 100 Brunnen" (groundwater). The list below the top level is only
  published district by district in the regional press, so **41 of the 219** are mapped:
  Bezirk Tulln (12, [meinbezirk](https://www.meinbezirk.at/tulln/c-wirtschaft/die-evn-ist-der-groesster-trinkwasserversorger-noes_a7476157)),
  Bezirk Waidhofen an der Thaya (6, [meinbezirk](https://meinbezirk.at/waidhofenthaya/c-wirtschaft/so-versorgt-evn-wasser-den-bezirk-waidhofenthaya_a7487497)),
  Bezirk Gänserndorf (23 "vollversorgt", [NÖN](https://www.noen.at/gaenserndorf/bezirk-gaenserndorf-wasserversorgung-hart-oder-weich-das-ist-die-frage-bezirk-gaenserndorf-darueber-spricht-noe-wasserversorgung-trinkwasserversorgung-evn-210436667)).
  Municipalities only "teilweise" or "bei Bedarf" supplied are not counted.
* [Wasserverband Leibnitzerfeld-Süd](https://lfsued.at/wasserverband/) — 5 member
  municipalities, "bezieht sein Wasser aus drei Grundwasserbrunnen des Verbandes sowie
  aus Gemeindebrunnen". **5 rows.**

Rows built from a membership or delivery list are marked `low` and say so in `notes`:
the supplier's source is not a per-municipality measurement, and a municipality may also
run its own wells.

## Second pass, 2026-12-10 (63 more rows)

Same two evidence types, searched largest population first, and the leads in `AT/leads.md`.

**Own utility statement (14 rows).**

| Municipality | What the utility says | Conf. |
|---|---|---|
| Amstetten | "drei regionale Trinkwasserfelder ... Etwa 85% des Gesamtwasserbedarfs werden aus diesen drei Werken gewonnen"; six works pumping spring or groundwater | high |
| Saalfelden am Steinernen Meer | water "aus den Karstquellen des Steinernen Meeres" (Kalmbach, Lärchbach, Öfenbach), plus the Friedlbrunn spring | high |
| Leoben | supply chain "von der Gewinnung des Grundwassers", checked "in den Brunneneinzugsgebieten" | high |
| Traun | "drei Brunnen (Oedt, Traunau, Wagram) mit einer Gesamtförderleistung von 2.000.000 m³ pro Jahr" | medium |
| Kapfenberg | "Die Brunnenanlagen Hafendorf und Schörgendorf decken zwei Drittel des Wasserbedarfs" | medium |
| Bludenz | springs on the Muttersberg and Furkla, "10% wird vom Grundwasserpumpwerk Brunnenfeld eingespeist" | high |
| Hall in Tirol | water caught in the "950 Meter langen Trinkwasserstollen Halltal ... direkt im Wettersteinkalk" | high |
| Bruck an der Mur | "In Bruck stammt das Trinkwasser zu 100 Prozent aus Grund- und Quellwasser"; 21 springs, 3 wells | high |
| Neunkirchen | "Das Trinkwasser in Neunkirchen stammt aus der 1. Wiener Hochquellenleitung (Wasserentnahme Stixenstein)" | high |
| Gmunden | "aus dem Grundwasserbegleitstrom der Traun, aus dem Heiligen Bründl und aus dem Traunstein ... Quelle Unterm Stein" | high |
| Leibnitz | "Im Leibnitzer Feld wird das Wasser aus 12 Brunnen gewonnen"; the HB Leibnitz report is valid for Leibnitz | medium |
| Judenburg | "9 Quellen, 4 Hochbehälter, 2 Brunnenanlagen und 80 km Leitungen" | medium |
| Langenlois | "Hauptsächlich Grundwasser vom Grundbegleitstrom des Kampflusses" | medium |
| Völkermarkt | plants list "Quellen: 5 Brunnen: 2"; both kinds groundwater | medium |

**Association member lists (49 rows).**

* [Wasserverband Südliches Burgenland](https://wvsb.at/unser-verband/) — "Unser Trinkwasser
  wird vom WVSB aus 20 Quellen und 25 Brunnen aus bis zu 300 Metern Tiefe gewonnen";
  19 municipalities are listed as "Vollversorgte Gemeinden" and get the value. **19 rows.**
  The 11 municipalities under "Teilversorgte Gemeinden" stay `no source found` (the share
  the association covers is not published).
* [Wasserverband Wasserversorgung Vulkanland](https://wasserversorgung.at/wasserqualitaet/)
  — "Die Wasseraufbringung erfolgt über 16 Brunnen in 9 Wassergewinnungsgebieten", from the
  Porengrundwasser of the Lower Mur valley; the association publishes the drinking-water
  report of each member municipality's local network. **30 rows.**

## Third pass, 2026-12-10 (52 more rows)

Largest remaining towns first, then two supplier lists that name whole groups of
municipalities.

**Utility groups (31 rows, `low`).**

* [LINZ AG Wasser-ABC](https://www.linzag.at/portal/de/privatkunden/zuhause/wasser_1/wasser_abc),
  table "Zuordnung Wasserwerk – Umlandgemeinden": each municipality is assigned to one of
  the waterworks Goldwörth, Scharlinz, Plesching or Heilham. LINZ AG: "Das Wasser ...
  stammt zu 100 Prozent aus dem Grundwasserstrom der Donau sowie der Welser Heide"
  ([press release 2025](https://www.linz.at/medienservice/2025/files/PK20250320_Weltwassertag2025.pdf),
  27 wells). **21 rows** (Leonding, Ansfelden, Marchtrenk, Enns, Asten, Pasching, …).
  "St. Florian – Wambacher Berg" and "St. Florian – Betriebsgebiet Taunleiten" appear as
  parts of the municipality, so St. Florian is marked `low` like the rest. The list says
  only "Weißkirchen"; it is read as Weißkirchen an der Traun (Wels-Land), the only
  Weißkirchen in the list's area.
* [Stockerau's wells in the Stockerauer Au](https://www.noen.at/korneuburg/erhoehung-vier-gemeinden-muessen-fuers-stockerauer-wasser-mehr-bezahlen-a2520344):
  "Die Stadtgemeinde Stockerau liefert das Trinkwasser aus den Brunnen der Au an die
  Nachbargemeinden Spillern, Leitzersdorf, Niederhollabrunn und Sierndorf." Stockerau
  `high`, the four neighbours `low`. **5 rows.**
* [Gemeindewasserleitungsverband Ternitz und Umgebung](https://cdn.citiesapps.com/pages/ffff70800c0aac49a063b376/page-file-system/1759994170368_Energie-undUmweltstrategie.pdf)
  (Energie- und Umweltstrategie der Stadt Ternitz): "Verbandsmitglieder sind neben Ternitz
  noch die Gemeinden Wimpassing und Grafenbach-St.Valentin"; "Die Wassererschließung
  erfolgt im Brunnenfeld St. Johann auf dem insgesamt 6 Grundwasserbrunnen situiert sind."
  **3 rows** (Ternitz `high`, the two others `low`).
* Hard and Fußach share the
  [Wasserwerk Mittelweiherburg](https://www.rgpzt.at/projekte/mittelweiherburg):
  "Aus einem Großbrunnen ... werden bis zu 60 l/s Trinkwasser gefördert" from a
  "Grundwasservorkommen"; the Hard network "gibt im Bereich der Rheinbrücke das Wasser
  nach Fußach ab". **2 rows.**

**Own utility statement (21 rows).**

| Municipality | What the utility says | Conf. |
|---|---|---|
| Feldkirch | "Feldkirch kann dabei auf die beiden Quellen im Saminatal sowie das Grundwasser im Frastanzer Ried zurückgreifen"; about half from the Saminatal springs | high |
| Mödling | "Die Wassergewinnung ... erfolgt aus folgenden Anlagen: Horizontalfilterbrunnen Moosbrunn, Pumpwerk Mödling (3 Brunnen), Tiefbrunnen Meiereiwiese (246 m), Schrägbohrung Anningerquellen" | high |
| Schwechat | "stammt aus einem Horizontalfilterbrunnen und drei Tiefbrunnen in der Mannswörther Au" | high |
| Braunau am Inn | "Das Braunauer Trinkwasser wird im Ranneybrunnen im Lachforst gefasst" | high |
| Tulln an der Donau | "wird aus drei Brunnenfeldern nördlich und südlich der Donau gewonnen"; four horizontal filter wells | high |
| Perchtoldsdorf | "autarke Wasserversorgung mit derzeit acht Brunnen ... Tiefen bis zu 120 Meter ... Tiefquellwasser" | high |
| Wörgl | "unser Trinkwasser wird zu 100 % aus Grund- und Quellwasser bezogen"; 60 % groundwater, 40 % springs | high |
| Schwaz | four reservoirs fed by springs, "bei Bedarf aus dem Tiefbrunnen"; "Ein Großteil stammt aus naturnahen, hochgelegenen Quellen" | high |
| Hohenems | "mehreren Quellfassungen" plus the Trinkwasserverband Rheintal "der Zusatzwasserversorgung" (Rechnungshof Vorarlberg) | medium |
| Wals-Siezenheim | 10 % well water of the military service centre, the rest from the Wasserverband Salzburger Becken (Grundwasserwerk Taugl) (Rechnungshof) | high |
| Spittal an der Drau | "liefern die Quellen der Stadt Spittal derzeit nur mehr 58 Liter Wasser pro Sekunde" | medium |
| Knittelfeld | "zu je einem Drittel Grundwasser aus dem Tiefbrunnen ... und aus dem Wasserverbandsbrunnen in Großlobming-Murhof sowie Quellwasser aus der Graden" | high |
| Ried im Innkreis | "zu 2/3 aus dem Förderbrunnen St. Thomas und zu 1/3 aus den 3 Brunnen in Mehrnbach" | high |
| Rankweil | "Mit ca. 90% wird der überwiegende Anteil Trinkwasser vom Hochwuhr bezogen" | high |
| Brunn am Gebirge | inspection report: "Die Hauptversorgung erfolgt durch den Triestingtaler Wasserleitungsverband (ca. 80 %) und EVN Wasser (ca. 17 %)", own spring <5 % | medium |
| Hollabrunn | "Das Trinkwasser wird aus den unterirdischen Ausläufern der Urdonau über 4 Pumpwerke ... gepumpt" | high |
| Telfs | "Das Wasser stammt aus insgesamt 35 regionalen Quellen" plus two deep wells | high |
| Bad Ischl | two spring catchments (Wildenstein, Haiden) and a new deep well (2026) | medium |
| Feldkirchen in Kärnten | "17 Pumpstationen, zehn Quellen und einem Tiefbrunnen" | medium |
| Korneuburg | NÖ Wasserbuch: wells Bernoldau, Brunnboden, Brunnen III, "Gewässer: GR Grundwasser" | high |
| Leobendorf | Korneuburg's works supply "auch ... die Marktgemeinde Leobendorf" (BMLUK) | low |

Sources not yet usable for rows (checked in this pass): the
[Wasserschatz Österreichs study](https://www.bmluk.gv.at/dam/jcr:23a0a2fe-3b8c-4964-b398-01c3b184debf/Wasserschatz_%C3%96sterreichs_Hintergrunddokument.pdf)
built a per-municipality "Wasserherkunft" list but states that much of it had to be
estimated from consented volumes; springs and wells are both groundwater there, so it adds
no category. Details in `AT/leads.md`.

## Fourth pass, 2026-12-10 (62 more rows)

Largest remaining towns first, then the district lists and regional registers that name
whole groups of municipalities.

**EVN Wasser district lists (42 rows, `low`).** In July 2025 NÖN and MeinBezirk published
one article per district, naming every municipality as directly supplied to the household,
indirectly supplied to the municipal boundary, or partly supplied, and stating that the
water comes "vorwiegend" from named well fields (groundwater). Read:
[Hollabrunn](https://www.noen.at/hollabrunn/evn-wasser-sicher-versorgt-so-kommt-das-trinkwasser-in-den-bezirk-hollabrunn-a376858)
(22 new; Hollabrunn itself already found),
[Horn](https://www.meinbezirk.at/horn/c-lokales/so-sieht-die-trinkwasserversorgung-im-bezirk-horn-aus_a7473778) (9),
[Zwettl](https://www.meinbezirk.at/zwettl/c-wirtschaft/wasserversorgung-im-bezirk-zwettl_a7482013) (5) and
[Mödling](https://www.noen.at/moedling/lebensnotwendig-viele-raedchen-sichern-trinkwasser-im-bezirk-moedling-a384968) (5).
Municipalities listed only as "bei Bedarf" (on demand) were not typed.

**Wasserverband Salzburger Becken (11 rows).** The
[Land Salzburg Wasserbuch extract](https://service.salzburg.gv.at/wisonline/wbo_wb_auszug.aspx?ANL_ID=A3581875)
lists the member municipalities, the water right "Brunnen Taugl — Vertikalfilterbrunnen"
(a well, so groundwater) and the plants that receive the water. Seven members get
`medium`; Anif, Oberalm, Puch bei Hallein and Grödig are only in the "liefert Wasser an"
list, so they get `low` and say they may have own sources.

**Zentral-Wasserversorgung Hochschwab Süd (5 rows).** The company's
[plant page](https://www.zwhs.at/trinkwasserversorgung/versorgungsanlage/) says "Die
Wassergewinnung erfolgt mittels zweier Vertikalfilterbrunnen" in a gravel body it calls
"ein riesiger Grundwasserkörper". The shareholder municipalities are listed in the
[Steirischer Wasserversorgungsverband register](https://www.stwv.at/verband/mitglieder/mitglieder-detail/52-zentral-wasserversorgung-hochschwab-sued-gmbh-bm).
Frohnleiten, Pernegg an der Mur, Tragöß-Sankt Katharein, Thörl and Turnau were new.

**Own utility statements (3 rows).**

| Municipality | What the utility says | Conf. |
|---|---|---|
| St. Veit an der Glan | plants: "4 Übergabeschächte aus der Wasserschiene Klagenfurt - St. Veit; 2 Pumpwerke der GWVA St. Veit an der Glan (Tiefbrunnen); 1 Pumpwerk der GWVA Karnberg (Bohrbrunnen)" | high |
| Lienz | "Über 70 Quellen, ein neuer Tiefbrunnen"; three spring areas (Bannberg, Schlossberg, Thurn) plus the Lienz Süd deep well | high |
| Grafenegg | Wasserband Wagram: three member municipalities; transport main "vom Brunnenfeld Grunddorf/Donaudorf bis ... zu den einzelnen Wohnorten" | low |

**Trinkwasserverband Rheintal (2 rows).** Altach: "Die gesamte Versorgung der Gemeinde
Altach erfolgt über den Trinkwasserverband Rheintal" (medium). Mäder: "Die Gemeinde Mäder
bezieht das gesamte Trinkwasser vom Trinkwasserverband"; the association's three
groundwater wells are in the Rhine foreland at Mäder (high). Götzis is a member but uses
the association only for emergencies, so it was not typed.

## Fifth pass, 2026-12-10 (44 more rows)

Largest remaining towns first, then EVN Wasser's own pages for its nature-filter plants,
which name the municipalities each well field supplies. This is the district-list route of
the fourth pass done from EVN's own site instead of the regional press: one plant page
covers 4 to 17 municipalities.

**EVN Wasser nature-filter plants (34 rows, `low`).** Each page lists the municipalities
"die von der Naturfilteranlage profitieren" and names the well field the plant treats; all
EVN water comes from wells ("32 Millionen m³ ... aus 38 Brunnenfeldern mit 100 Brunnen").

* [Obersiebenbrunn, 10 years](https://www.evn.at/home/presse/naturfilteranlage-obersiebenbrunn-feiert-10-geburtstag)
  (2025): direct, fully and partly supplied lists. **4 new** — Groß-Enzersdorf (fully
  supplied), Gänserndorf and Schönkirchen-Reyersdorf (partly), Bockfließ (through its part
  Wendlingerhof). The other municipalities of the list were already found.
* [Drösing, 10 years](https://www.evn.at/home/presse/uber-10-jahre-naturfilteranlage-drosing)
  (2026): "Von der Naturfilteranlage Drösing profitieren die Gemeinden ..." **7 new** —
  Altlichtenwarth, Bernhardsthal, Großkrut, Hausbrunn, Neusiedl an der Zaya,
  Ringelsdorf-Niederabsdorf, Schrattenberg.
* [Reisenberg, opening](https://www.evn.at/home/presse/evn-eroffnet-achte-naturfilteranlage-in-reisenberg)
  (2026): seven named municipalities. **7 new** — Reisenberg, Seibersdorf, Mitterndorf an
  der Fischa, Götzendorf an der Leitha, Enzersdorf an der Fischa, Trautmannsdorf an der
  Leitha, Sommerein.
* [Bisamberg](http://web.archive.org/web/20260213045618/https://www.evn.at/home/wasser/aktuelles/nfa-bisamberg)
  (17 municipalities, archived copy): **16 new** — Bisamberg, Enzersfeld im Weinviertel,
  Ernstbrunn, Großebersdorf, Großmugl, Großrußbach, Hagenbrunn, Harmannsdorf, Hochleithen,
  Kreuttal, Kreuzstetten, Ladendorf, Niederleis, Stetten, Ulrichskirchen-Schleinbach,
  Wolkersdorf im Weinviertel. EVN's live page now returns **404**; the Internet Archive copy
  of 2026-02-13 is cited in `source_url` and named in `notes`.

**Own utility or official statement (7 rows).**

| Municipality | What the source says | Conf. |
|---|---|---|
| Feldbach | "Die Wasserversorgung der Stadtgemeinde Feldbach wird derzeit aus vier Brunnen gespeist" (Mühldorf 2 and 3, Sportplatz 4, Zehenthofer); the outer villages come from the Vulkanland association | high |
| Weiz | "Zusammen mit der 'Paarquelle' (20 l/s) ... Konsensmenge von 125 l/s"; the water is filtered "aus dem Wasser der 'Baumühlquelle'" — two springs | high |
| Gleisdorf | Weiz supplies "die Stadt Weiz selbst sowie der Wasserverband Oberes Raabtal (Gleisdorf, ...)" from its springs | low |
| Götzis | "Heute wird der Großteil des Trinkwassers für die Marktgemeinde aus dem Grundwasser im Mösle gewonnen" (1.250 m³/d) | high |
| Deutschlandsberg | Wasserbuch: "Gewässer: Hauptgewässer: Quellwasser", water from the Koralm and Stainztal associations | high |
| Mistelbach | AGES inspection report: "Anzahl und Art von Wassergewinnungsstellen: 7 Brunnen" for 11,000 inhabitants | high |
| Zell am See | Tourism board: "In Zell am See-Kaprun wird es aus fünf Quellen aus den Bergen gewonnen", plus the artesian well at Prielau | low |

**Salzburg, Pongau (3 rows).** St. Johann im Pongau takes its water from the Marbach spring of
the Wasserverband Obere Enns plus its own "Gemeindequellen"
([ORF Salzburg](https://salzburg.orf.at/stories/3319216), medium). The same association's
member page names its four members and the spring ("Der Wasserverband Obere Enns bezieht
das ... Trinkwasser aus der Marbachquelle"), which types Flachau and Eben im Pongau at
utility level (`low`).

Tried and not usable in this pass (documented in `AT/leads.md`): Ebreichsdorf (water-quality
page only; the town is a "Vertragsgemeinde" of the Triestingtal association, so the
association's 53/47 split does not apply), Gerasdorf bei Wien (the Rechnungshof report only
says the supply was transferred to a private company), and Gratwein-Straßengel (the 2026
ÖEK PDF is a scan without a text layer; the older PDF that names the municipal deep well
now returns 404).

## Sixth pass, 2026-12-10 (45 more rows)

The towns named in the brief first, then one water association whose own member list and
origin page name 36 municipalities.

**Fernwasserverband Mühlviertel (35 rows, `low`).** The association's
[member page](https://fernwasser-muehlviertel.at/verband/) states: "Der Verband hat 44
Mitgliedsgemeinden, von denen aktuell bereits 36 mit hochqualitativem Trinkwasser aus den
Verbandsanlagen versorgt werden", and lists the 36 under its three Betriebsabschnitte
(Aigen 13, Hellmonsödt 12, Pregarten 11). Its
[origin page](https://fernwasser-muehlviertel.at/technik-betrieb/) says "Unser Wasser kommt
aus verschiedenen grundwasserführenden Regionen des Mühlviertels": Brunnenfeld Zirking
(four wells), the Schörgendorf deep wells in the Linzer Sande, the Rodl horizontal filter
well, and the Jagerbrunn, Prälaten, Rosstauscher and Geyer springs in the Böhmerwald — all
groundwater. 35 municipalities were new; Gramastetten already had a LINZ AG value and was
not touched. The association's own contamination notice of 2026 names 14 of them as the
municipalities fed by the Rodl well, which matches the list. The eight Teilmitglieder are
not supplied and are not named, so they stay open. Delivery stops at the municipal
reservoir, and local wells may add a share, hence `low` and utility-level.

**Own utility statement (5 rows).**

| Municipality | What the utility says | Conf. |
|---|---|---|
| Gratwein-Straßengel | Wasserbuch extract of the market town's supply plant (6/827): "Quellgebiet am Nordrand des Frauenkogels ... Filterrohrbrunnen ca. 900 m nordwestlich der Kirche in Straßengel", "Hauptgewässer: Grundwasser / Nebengewässer: Quellwasser", 30 l/s | medium |
| Seekirchen am Wallersee | "Derzeit wird in Seekirchen ... Wasser eingespeist: vom Brunnen Riedlwald und den Quellen in Hipping und Reindlmühle"; the municipal network covers 7,500 of 11,001 people | medium |
| Lauterach | "Die Marktgemeinde Lauterach bezieht ihr Trinkwasser aus dem Horizontalfilterbrunnen Unterfeld. Das Grundwasser wird durch verschiedene Schutzzonen ... geschützt." | high |
| Wolfurt | "Nacht für Nacht werden vom Pumpwerk am Gänsbühel aus die 5 Hochbehälter ... mit reinem Grundwasser gefüllt" | high |
| Laakirchen | "Die Laakirchner Gemeindebrunnen werden mehrmals jährlich ... geprüft"; the AGES report is for the "WVA der Marktgemeinde Laakirchen", sample "Probehahn Brunnen Wimberger", with "Rückschluss auf Grundwasserbeschaffenheit" | medium |

**Wasserverband Kurbezirk Bad Hall (5 rows, `low`).** "Der Wasserverband Kurbezirk Bad
Hall betreut die Wasser- und Abwasseranlagen in Adlwang, Bad Hall, Pfarrkirchen bei Bad
Hall und Waldneukirchen sowie die Wasserversorgung in Rohr im Kremstal"; its published
drinking-water report samples the "Quelle Brodingmühle" of the "WV Bad Hall" and the lab
records "Rückschluß auf Grundwasser: JA".

Checked and left open in this pass (details in `AT/leads.md`): Gerasdorf bei Wien,
Ebreichsdorf, Waidhofen an der Ybbs, Imst, Bischofshofen, Liezen, Köflach, Trofaiach,
Kindberg, Velden, the Steirischer Wasserversorgungsverband member register (88 pages read,
no origin statements), Wasserverband Steinberg (3 members not named), Wasserverband
Eferding (no origin text), and the WIS Wasserbuch search forms of Steiermark and Salzburg
(event validation blocks any query; only single plant extracts by id are readable).

## Seventh pass, 2026-12-10 (24 more rows)

The towns the brief named first, then four Styrian water associations whose own pages state
both the member municipalities and where the water comes from.

**Own utility or official statement (8 rows).**

| Municipality | What the source says | Conf. |
|---|---|---|
| Waidhofen an der Ybbs | Interreg BoDEREC-CE pilot page: "5 different springs ... are exploited by the local water works for the municipal drinking water supply of Waidhofen a.d. Ybbs"; "The Kerschbaum spring ... represents the main source of freshwater"; the Forster well is a drought reserve | high |
| Imst | Stadtwerke Imst: "Imst wird ausschließlich mit Quellwasser versorgt ... Das Imster Trinkwasser stammt aus 42 Quellfassungen und sammelt sich in 27 Quellstuben" | high |
| Bischofshofen | "Bischofshofen informiert" 1/2021: "Das Bischofshofener Trinkwasser stammt aus dem Hochköniggebiet ... entspringt im Bereich der Höllnquellen"; two spring adits in the Höllntal, Moosberg springs as the emergency supply | high |
| Liezen | AGES/AGROLAB report for "WVA Stadtgemeinde Liezen – Frühjahr" (8,000 people): "1 Quellfassungen (QF), 1 Brunnen" — the Rothkogel spring and a 72 m bore well | high |
| Köflach | Land Steiermark press folder: "Die Stadtwerke Köflach (Wasserwerk) betreiben in Salla 6 Quellen zur Trinkwasserversorgung des Großraumes Köflach"; six named springs, 50 l/s consent | medium |
| Trofaiach | Stadtwerke Trofaiach, Trinkwasserverordnung 2025: "Trofaiach: die Wassergewinnung wird durch 6 Quellfassungen sichergestellt. Dabei dient eine Quelle als Notversorgung" | high |
| Kindberg | Gemeindezeitung 3/2026: "Mit zwei Tiefbrunnen und 8 Quellfassungen ist die Stadtgemeinde Kindberg gut aufgestellt"; the 2026 AGES results name spring and groundwater sources only | high |
| Gerasdorf bei Wien | "Die Wasserzufuhr für die Stadtgemeinde Gerasdorf bei Wien erfolgt durch EVN-Wasser"; EVN: "32 Millionen m³ ... aus 38 Brunnenfeldern mit 100 Brunnen" | low (utility-level) |

**Water associations (16 rows, `low`).** Each rests on the association's own member list
plus its own origin statement.

* [Wasserverband Steinberg](https://www.wv-steinberg.at/) — "4 Artesische Brunnen …
  vier Tiefbrunnen mit bis zu 350 m Tiefe"; members from the Styrian association register
  (Hitzendorf, St. Oswald bei Plankenwarth, Thal). **2 new** (Thal, St. Oswald; Hitzendorf
  is typed from the Söding-Lieboch list, which names its Ortsteile).
* [Wasserverband Feistritztal](https://www.wasserverband-feistritztal.at/verbandsanlagen.2991.html)
  — "45 Quellfassungen … 6 Tiefbrunnen (Arteser)"; its member page names six municipalities.
  **4 new** (Feistritztal, Kaindorf, Pöllau, Stubenberg; Hartl and Pischelsdorf am Kulm
  were already found).
* [Wasserverband Söding-Lieboch](https://www.wv-soeding-lieboch.at/ueber-uns/mitgliedsgemeinden)
  — "eigenen Quellen und Tiefbrunnen", 26,000 people in seven member municipalities; the
  member page gives the part of each municipality supplied. **6 new** (Söding-Sankt Johann,
  Haselsdorf-Tobelbad, Lieboch, Hitzendorf, Krottendorf-Gaisfeld, Ligist). Stallhofen (only
  "Teile von Kalchberg") stays open.
* [Wasserverband Schöckl Alpenquell](https://wv-schoeckl.at/) — "Unser Versorgungsgebiet
  umfasst die Gemeinden St. Radegund, Weinitzen, Kumberg und Eggersdorf bei Graz"; the
  history page records spring catchments only. **4 new.**

Checked and left open in this pass (details in `AT/leads.md`): **Ebreichsdorf** (the town
operates its own network but publishes only measured values; the Triestingtal list confirms
it is a "Vertragsgemeinde … nur bei Bedarf", so that association's split does not apply) and
**Velden am Wörther See** (the WVV Faaker-See supplies only the west of the municipality, the
Wasserwerk Velden-Schiefling "den Großteil", and neither publishes its origin; the protocols
name the Auenquelle and Schlossquelle without a share). Also left open: Wasserverband
Eferding (still no origin text), Wasserverband Totes Gebirge (its domain now serves an empty
WordPress blog), Wasserverband Eibiswald-Wies (members but no origin page), and the member
associations Koralm, Lannach-St. Josef, Stainztal, Greisdorf, Floing-Puch and Oberes Raabtal
(members only). The WIS Wasserbuch search forms of Steiermark and Salzburg are unchanged:
only plant extracts by id can be read.

## Eighth pass, 2026-12-10 (28 more rows)

The open cases named in the brief first, then the Styrian water associations whose origin is
stated in the Land's water-supply plan. Three of the seven "open" associations turned out to
be readable: the Eibiswald-Wies and Eferding pages the earlier passes logged as "no source
type" do carry an origin sentence, the Stainztal and Lannach associations have current
origin pages of their own, and Totes Gebirge is not a supplier at all.

**Water associations with their own origin page (15 rows, `low`).**

* [Wasserverband Eibiswald-Wies](https://wasserverband.com/wasser/wasser) — the "Wasser"
  page the sixth pass recorded as 404 exists: "Dieses Trinkwasser wird zu 100% aus
  Quellwasser gewonnen. Der Wasserverband Eibiswald-Wies ist Eigentümer von insgesamt 92
  Trinkwasserquellen"; the [Technik page](https://wasserverband.com/technik) adds "92
  Quellfassungen ... 1 Grundwasserbrunnen (nur Notversorgung)", so the one well is a standby.
  **4 rows** — Eibiswald, Wies, St. Martin im Sulmtal, Gleinstätten.
* [Wasserverband Stainztal](https://www.wv-stainztal.at/der-wasserverband/ueber-uns) — "Der
  Wasserverband Stainztal ... liefert der Marktgemeinde Groß Sankt Florian, Ortsteile der
  Marktgemeinde Stainz, sowie Ortsteile der Stadtgemeinde Deutschlandsberg ..."; operating
  data "62 Quellfassungen ... 2 Pumpwerke". **2 rows** (Groß St. Florian, Stainz);
  Deutschlandsberg was already typed from its own Wasserbuch extract.
* [Wasserverband Lannach - St. Josef](https://www.wv-lannach.at/page/2/ueber-uns) — "Der
  derzeitige Ausbaustand umfasst: 5 Brunnen mit Schutzgebieten ... Unsere Brunnenleistung
  beträgt rund 330.000 m3 jährlich" of about 400,000 m3 fed in. **2 rows** (Lannach, St.
  Josef (Weststeiermark)).
* [Wasserverband Eferding und Umgebung](https://wasserverband-eferding.at/wasserverband/) —
  "fördern das Wasser aus 21 Metern Tiefe aus den Brunnen in der Schaunburgleiten und dem
  Brunnen Deinham"; the page names the six member municipalities and Hartkirchen, which it
  also supplies. **7 rows.**
* [Wasserverband Wasserversorgung Vulkanland](https://wasserversorgung.at/anlagen/) — the same
  "16 Brunnen in 9 Wassergewinnungsgebieten" statement as the second pass, now applied to the
  three member municipalities that pass had missed: Bad Radkersburg, Mettersdorf am Saßbach
  and Fürstenfeld (Fürstenfeld typed from its own waterworks instead, see below). **2 rows.**

**Land Steiermark water-supply plan 2002 (5 rows, `low`).** The
[Kurzfassung of the Wasserversorgungsplan](https://www.wasserwirtschaft.steiermark.at/cms/dokumente/12971295_4660005/e5f28edf/Wasserversorgungsplan_2002.pdf)
has one section per association with its plant table and an "Analyse des IST-Zustandes".

| Association | What the plan says | Rows |
|---|---|---|
| Floing-Puch | "60 % des Jahresbedarfes ... werden aus den verbandseigenen Brunnen und Quellen gewonnen, der Rest wird von den Naintscher Talkumwerken bezogen" | Anger, Floing |
| Oberes Raabtal | "Im Besitz des Wasserverbandes liegen weder eigene Quellen und Brunnen ... Das gesamte Wasser wird von der Stadt Weiz (Quellen in der Weizbachklamm) bezogen" | Albersdorf-Prebuch, Mitterdorf an der Raab, Sankt Ruprecht an der Raab |

The member municipalities are the current register list, not the plan's.

**Own municipal or utility statement (7 rows).**

| Municipality | What the source says | Conf. |
|---|---|---|
| Voitsberg | Stadtwerke Voitsberg: "8 Hochbehälter, 5 Grundwasserbrunnen und 120 km Leitungen"; "5 Grundwasserbrunnen sind das Herzstück" | high |
| Sankt Andrä | "Die Wasserversorgungsanlage der Stadtgemeinde St. Andrä umfasst derzeit 74 Quellfassungen, 14 Hochbehälter ... ca. 78 % der Bevölkerung" | high |
| Frauental an der Laßnitz | Municipal newsletter: "Das Trinkwasser wird über Transportleitungen von den Quellfassungen auf der Koralm (Bärental) nach Deutschlandsberg und Frauental ... gefördert"; "im Wasserverband 'Koralm' mit knapp 26 % beteiligt" | medium |
| Fürstenfeld | "Seit 1905 gibt es in Fürstenfeld eine moderne öffentliche Wasserversorgung, von drei Brunnen damals sind noch zwei aktiv. Erweitert wurde ab 1994 in Altenmarkt und Übersbach. Die Anlage Söchau wird seit 2001 betrieben." | medium |
| Ebreichsdorf | NÖ Wasserbuch: EVN Wasser's Industrieviertel extract ("Gewässer: GR Grundwasser", well fields Petronell, Mitterndorf, Moosbrunn, Reisenberg) lists "WVA Ebreichsdorf (Triestingtaler WLV) BN-2530" among the plants it supplies | low |
| Purkersdorf | NÖN: "die Wasserversorgung in allen Gemeinden der Region vom Wiener Hochquellwasser auf die EVN umgestellt" | low |

Checked and left open in this pass (details in `AT/leads.md`):

* **Velden am Wörther See** — unchanged. The WVV Faaker-See serves only the west from
  Karstquellen; the ÖEK 2019 still says the Wasserwerk Velden-Schiefling supplies "der
  Großteil der Gemeinde", and neither the town's pages nor the 2024 council reporting name
  that plant's intake.
* **Wasserverband Totes Gebirge** — now explained rather than unresolved: the 2002 plan says
  "Dieser Verband betreibt keine Wasserversorgungsanlagen, sondern kümmert sich ... um den
  Schutz der Karstwasservorkommen". It is a protection association, so its seven member
  municipalities have no association-level origin to map, and the empty WordPress domain is
  not a loss.
* **Wasserverband Greisdorf** — St. Stefan ob Stainz names its suppliers (Wasserverband
  Greisdorf, WG Greisdorf, WG Schlieb, WG Stierhämmer, WG Gundersdorf, own plant) but no
  origin for any of them.
* **Wasserverband Eibiswald-Wies** note: its 2018 anniversary article says the water reached
  "3.562 Liegenschaften ... in den vier Mitgliedsgemeinden Eibiswald, Wies, St. Martin im
  Sulmtal und Gleinstätten", while the current page counts properties "in drei von vier
  Mitgliedsgemeinden" without naming which. All four are typed, and the caveat is in `notes`.
* Also not usable: **Altmünster**'s 2026 Trinkwasserbefund is a scan without a text layer;
  the book [Die Wasserversorgung in der Steiermark](https://www.ooewasser.at/redx/tools/mb_download.php/ct.XULKZA/sst.1/mid.ye501c25aeff83791/AK-Die_Wasserversorgung_in_der_Steiermark.pdf)
  gives statute member lists but no per-municipality origin.

## Ninth pass, 2026-12-10 (45 more rows, one `needs check`)

The two named open cases first, then two regional suppliers and two associations that
publish both their served municipalities and their intake kind, and the remaining sections
of the Land's 2002 water-supply plan.

**Leibnitzerfeld Wasserversorgung GmbH (21 rows).** The regional supplier's
["Betriebsanlagen" page](https://www.leibnitzerfeld.at/betriebsanlagen) states
"Unsere Jahrestrinkwasserförderung beträgt rund 3,7 Mio. m³, wobei 29 Gemeinden ... versorgt
werden", lists "12 Brunnenanlagen (200 l/s)" in the four well fields Leibnitz-Kaindorf,
Leitring, St. Georgen an der Stiefing and Haslach, and names every municipality it serves:
the 5 of its "Zentralraum Leibnitz, LFWV-GmbH versorgt bis zum Endverbraucher" and the 24
of its "Transportsystem, LFWV-GmbH liefert das Trinkwasser als Fernwasserversorger".
Leibnitz itself was already typed from the same company in an earlier pass; 21 of the
remaining 28 were open. The four Zentralraum municipalities (Gralla, Wagna, Tillmitsch,
Gabersdorf) get `medium` (delivery to the end consumer), the 17 bulk-supplied ones `low`
with "utility-level". Several are named only for an Ortsteil (Wagna with Hasendorf and
Leitring, Kirchbach-Zerlach, Sankt Nikolai im Sausal, Wildon with Stocking and Weitendorf,
Sankt Georgen an der Stiefing); the note says so.

**NÖ Wasserbuch — EVN Water's "An der Leitha" plant (10 rows, `low`).** The public
[water-right extract](https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=N1220465R3) of EVN
Wasser's plant states "Gewässer: GR Grundwasser" and describes the well fields Petronell,
Hof/Leithagebirge, Reisenberg and Mitterndorf. Its "liefert Wasser an" list names the
municipal supply plants it feeds; ten of those municipalities were still open (Bad
Deutsch-Altenburg, Bruck an der Leitha, Göttlesbrunn-Arbesthal, Haslau-Maria Ellend,
Höflein, Hundsheim, Petronell-Carnuntum, Prellenkirchen, Rohrau, Scharndorf). This is the
Ebreichsdorf route of the eighth pass applied to the whole list. The record shows delivery
into the municipal plant, not the share EVN covers.

**Gemeindeverband Wasserversorgung Schneebergland (5 rows, `low`).** The association's
["Versorgungsgebiet" page](https://www.wasser-gv.at/verband/versorgungsgebiet) names its
five member municipalities (Würflach, Willendorf, Hohe Wand, St. Egyden, Winzendorf) and
states "Unser Netz ... wird durch Brunnen- und Quellwasser aus der Region gespeist"; the
"Wasserqualität" page names the Badbrunnen in Würflach and the Wiesbrunnen in St. Egyden as
deep wells on the Thermenlinie. Wells and springs are both groundwater. Schrattenbach is
"mitbetreut" but not a member and stays open.

**Wasserverband Grieskirchen und Umgebung (3 rows, `low`).** The "Versorgungssystem" page
states the association's water comes "von einer Quelle, drei Eigenbrunnenanlagen und einer
Fremdbrunnenanlage" and gives the share of each plant in the total output (spring 26 %, wells
40 %, 20 % and 12 %, foreign well 1 %); "Verbandsorganisation" names the three members
(Grieskirchen, St. Georgen bei Grieskirchen, Tollet) and the connection degree of each
(96 %, 62 %, 70 %).

**Land Steiermark water-supply plan 2002, remaining association sections (6 rows, `low`).**
The same Kurzfassung used in the eighth pass also covers:

| Association | What the plan says | Rows |
|---|---|---|
| Safental | plants are "Arteser 3" and "Brunnen 2" with no spring; members from the Styrian register: Bad Waltersdorf, Hartberg | Bad Waltersdorf, Hartberg |
| Köflach - Voitsberg | "Der Wasserverband beliefert über rund 10.000 Hausanschlüsse etwa 25.000 Einwohner in den Gemeinden Köflach, Voitsberg, Maria Lankowitz und Rosental"; "Quellen 4", "Brunnen 4" | Maria Lankowitz, Rosental an der Kainach |
| Weizberg-Jaritzberg | "Der Wasserverband versorgt die Gemeinden Stiwoll und St. Bartholomä sowie einen Teil der Gemeinde St. Oswald b. Plankenwarth"; "Quellen 9", "Brunnen 1" | Stiwoll, Sankt Bartholomä |

**Sankt Stefan ob Stainz — `needs check` (the Greisdorf case).** The municipality's
[suppliers page](https://www.st-stefan-stainz.gv.at/wasserversorgung) names six suppliers
(its own plant, Wasserverband Greisdorf with Wassergenossenschaft Greisdorf Zone 1 and
Langegg, and the cooperatives Schlieb, Stierhämmer and Gundersdorf) and no origin for any of
them. The Greisdorf association publishes no intake, and the 2015 water-supply plan lists a
"TL Gem. Greisdorf - WV Söding-Lieboch" only as a planned measure. The one origin that
exists is the 2002 plan's entry for the **Wasserverband Raum Reinischkogel**: "gewinnt ...
aus den Quellen beim Aibelwirt am Westhang des Schusterkogels und verteilt das Wasser ... zu
50 % an die Gemeinde St. Stefan o. Stainz, zu 40 % an die Wassergenossenschaft Stierhämmer
und zu 10 % an die Wassergenossenschaft Gundersdorf". Springs, but only 50 % of one of six
suppliers, so the row stays `needs check` rather than being typed.

**Checked and left open.** *Velden am Wörther See* — nine Gemeinderat protocols of 2024-2026
were read as text; they name the new "Trinkbrunnen" at the ATUS cycle rest area but no intake
of the Wasserwerk Velden-Schiefling, and neither the town's "Wasser & Kanal" page, the
"Gemeindebetriebe" page nor the 2024 ÖEK name one. *Wasserverband Mittleres Burgenland*
(wvmb.at) — its "Herkunft" page names two well fields (Neckenmarkt, Lackendorf) and the
Sieggraben spring and says it supplies "66 % des Bezirks Oberpullendorf", but it publishes
no municipality list, so it types nothing new. *Wasserverband Ansfelden* — its three wells
are listed, but two are "nicht am Netz (Grenzwertüberschreitung)"; no usable statement.
*Stadtgemeinde Horn* — "Die Wasserversorgung der Stadtgemeinde Horn ist in einem
Gemeindeverband organisiert, dem auch die Gemeinden Altenburg und St. Bernhard-Frauenhofen
angehören" and its waterworks maintains "aller Brunnen und Leitungsnetz", but the published
inspection reports are scans without a text layer, so no source type could be read and Horn,
Altenburg and St. Bernhard-Frauenhofen stay open.

## Tenth pass, 2026-12-11 (77 more rows, no `needs check` left)

The five open cases of the brief first, then the largest remaining places.

**Burgenland: five association data sheets (55 rows, 54 of them in Burgenland; `low`).**
The [Plattform WASSER Burgenland](https://wasser-burgenland.at/ueber-uns.html) keeps one
data sheet per member association: served municipalities, member count, served population
and "Brunnen und Quellen (Anz.)". Read together with each association's own pages:

| Association | What it says | Rows |
|---|---|---|
| [Wasserverband Mittleres Burgenland](https://www.wvmb.at/trinkwasser/messdaten-unserer-brunnen.html) | its "Messdaten" table names the places of each water source: 18 places from the deep-groundwater well field Lackendorf, 19 from Neckenmarkt, Sieggraben from the spring; 11 wells and springs, 18 members | 17 |
| [Wasser- und Abwasserverband Lockenhaus & Umgebung](https://wasser-burgenland.at/ueber-uns/mitglieder/wav-lockenhaus-umgebung.html) | "Versorgungsgebiet Lockenhaus, Mannersdorf, Oberloisdorf, Draßmarkt, Steinberg-Dörfl, Piringsdorf, Unterrabnitz-Schwendgraben, Kaisersdorf"; "4 Quellen" | 8 |
| [Wasserverband Thermenland](https://wasser-burgenland.at/ueber-uns/mitglieder/wv-thermenland.html) | eight municipalities named ("Stegersbach ... Burgau (Stmk.)"); "Brunnen und Quellen (Anz.) 14" | 8 |
| [Wasserverband Stögersbachtal](https://wasser-burgenland.at/ueber-uns/mitglieder/wv-stoegersbachtal-1.html) | "Loipersdorf mit Kitzladen, Markt Allhau mit Buchschachen, Wolfau, Wörterberg, Stinatz Nord"; "7 Brunnen 1 Quelle" | 4 |
| [Wasserverband Unteres Lafnitztal](https://www.wasserverband-ul.at/downloads/wvul_satzungen.pdf) | § 3 of the 2025 Satzung names all 18 members; "Förderung von Grundwasser aus zahlreichen eigenen Brunnenanlagen" | 18 |

Every one of the five draws from wells and springs only, so groundwater everywhere. Stinatz
is typed from Thermenland, not from the "Stinatz Nord" entry of Stögersbachtal.

**Horn / Altenburg / St. Bernhard-Frauenhofen (3 rows).** The case that the ninth pass left
open because the town's inspection reports were scans. The October 2025 report *is* a text
PDF: "Die Wasserversorgung der Stadtgemeinde Horn erfolgt über den Gemeindeverband Horn für
Wasserversorgung. Wasserspender sind bis zu elf Bohrbrunnen, deren Wässer vor der
Aufbereitung im Wasserwerk gemischt werden." Horn gets it as `medium`; Altenburg and
St. Bernhard-Frauenhofen rest on the town's 2026 press report, which names the same eleven
deep wells for the three Verbandsgemeinden (`low`).

**Sankt Stefan ob Stainz (the Greisdorf case) — now `found`, `low`.** Two more of its six
suppliers turned out to be documented: the [Wassergenossenschaft
Gundersdorf](https://www.wasserwirtschaft.steiermark.at/cms/dokumente/12903821_173836314/908c5c9c/TW_Interview_Ausgabe18_Gundersdorf2.pdf)
has "6 Quellen" and a 10 % share in the Raum Reinischkogel association, and the
Wassergenossenschaft Stierhämmer "verfügt über drei Quellen, wobei eine Quelle etwa zur
Hälfte von der Gemeinde St. Stefan genutzt wird" (TU Graz, Diplomarbeit Tröster 2002) — i.e.
the municipal plant itself takes spring water. Four of the six suppliers are therefore
documented, all four from springs, and no well, river or lake intake is named for any
supplier anywhere. That is why the row moved from `needs check` to `found`; the two
unpublished suppliers (the Greisdorf association and the Schlieb cooperative) are named in
its `notes`.

**Velden am Wörther See — now `found`, `low`.** The 2026 report on the Pumpwerk Auen names
the intake at last: "Künftig kann Wasser aus den Penkenquellen über das Pumpwerk Auen in
weitere Teile des verbundenen Trinkwassernetzes geleitet werden." The majority supplier
(Wasserwerk Velden-Schiefling, "der Großteil der Gemeinde" per the 2019 ÖEK) therefore draws
from springs (Penkenquellen, plus the Auenquelle and Schlossquelle of the 2018 protocol), and
the western part from the Faaker-See association's Karstquellen. No well field, river or lake
intake is named for the municipality.

**Wasserverband Grenzland Süd-Ost** is today's Wasserverband Wasserversorgung Vulkanland
(renamed 2019) and was already exhausted in earlier passes: its "Wasserqualität" page gives
a supply zone for every member municipality, and every one of those municipalities that was
still open (32 rows) is already typed from it. Nothing new.

**Largest remaining places (17 rows).** One statement per town, mostly from the utility
itself: Kitzbühel ("zu 90 % aus Quellen und zu 10 % aus dem Grundwasser", `high`),
Attnang-Puchheim (OÖ Landesrechnungshof: "zu 90 bis 95 Prozent aus zwei gemeindeeigenen
Tiefbrunnen", `high`), Zirl (three named springs, `high`), St. Valentin (own well and the
Erla well field, "Gewässer: Grundwasser", `medium`), the four St. Veit district towns from
one MeinBezirk article (Althofen two thirds deep well, Friesach majority two deep wells,
Straßburg "das gesamte Trinkwasser ... ist also Quellwasser"), Sierning (four springs per the
Landesrechnungshof, wells and a spring today), Mooskirchen (all five suppliers from springs,
TU Graz thesis), Rosegg (Faaker-See association, 97 % springs), and the five municipalities
of the Wasserverband Gruppenwasserversorgung Perg und Umgebung (three well plants), plus
Thaya and Waidhofen an der Thaya-Land from the EVN district list that the fourth pass had
already used for six of their neighbours.

## Eleventh pass, 2026-12-11 (17 more rows)

The open cases the tenth pass named first, then the largest remaining towns.

**The Faaker-See case, now closed.** Finkenstein am Faaker See (9,144) and St. Jakob im
Rosental (4,280) were left open because the association serves only part of each and the
cooperatives published nothing. Two routes opened them:
* the municipality of Finkenstein's own "Wasser & Kanal" page lists **all eight** suppliers
  (seven cooperatives plus the association), and three of them publish their intakes: the
  WGAichwald-Faakersee-Süd "wird in den Karawanken am Fuße des Mittagskogels aus fünf
  Quellen gesammelt ... Es ist reines Quellwasser" (village sheet 2021-09, and its own site
  names the five springs Trpinjak, Ulbing, Ischnig, Aschem and Makusce), the
  Wassergenossenschaft Fürnitz "Mit dem Dargebot der wasserrechtlich genehmigten Quellen
  wird die Wasserversorgung des Versorgungsgebietes sichergestellt" (its one deep well is
  "Trinkwassernotversorgung"), and the association "hauptsächlich aus Karstquellen";
* St. Jakob's own cooperative publishes its **Wasserbuch extract** ("Typ: Versorgungsanlage
  - Trinkwasser", "Fassung der Quelle", "Quellfassung Rosenbachquellen") and its spring
  yields, and the municipality's 2026 water notice speaks of "einer der beiden
  Transportleitungen von der Quelle zum Hochbehälter".
Both are `low`: three of eight and two of two documented suppliers, no per-supplier share.

**Wasserverband Unteres Raabtal — closed (3 rows).** The association owns no source: ORF
Burgenland (2025-10-02) "Seit über 20 Jahren werden die Gemeinden Jennersdorf, Weichselbaum
und Mogersdorf als Wasserverband Unteres Raabtal vom Verband Unteres Lafnitztal mit
Leitungswasser versorgt", and the Lafnitztal "betreibt fast 20 Brunnenanlagen" (its own
page: "Förderung von Grundwasser aus zahlreichen eigenen Brunnenanlagen"). Jennersdorf,
Weichselbaum and Mogersdorf are typed `low` from it.

**Wasserverband Bad Tatzmannsdorf-Oberschützen-Mariasdorf — closed (3 rows).** There is
still no data sheet, but the association's one published description of its water is spring
water (MeinBezirk 2018 on the Sulzriegel reservoir: "Täglich wird zwischen 300 und 600m³
Quellwasser eingespeist"), and its 2026 information sheet is signed by the three mayors of
Bad Tatzmannsdorf, Oberschützen and Mariasdorf — exactly the three municipalities that were
open. `low`, because no share is published.

**Greisdorf and Schlieb — no new row.** St. Stefan ob Stainz, the only municipality they
serve, was already typed in the tenth pass; the association and the cooperative still
publish no intake, and nothing was added. The case stays documented in the tenth-pass text
rather than producing a second row.

**Largest remaining towns (8 rows).**
* Rum (9,311) and Aldrans (2,761): IKB's service table gives "davon indirekt ... in Rum und
  Aldrans", and IKB's water is the Mühlauer Quelle (karst spring) — `low`, utility-level.
* Deutsch-Wagram (9,018): the NÖ water-right record of the town's own plant is "Brunnenfeld
  Fabrikstraße, Brunnen I / Brunnen II", "Typ: Brunnen - Trinkwasser" — `medium`.
* Langenzersdorf (8,084): "Anspeisung durch die WVA 'Bisamberg-Langenzersdorf' (Brunnenfeld
  Bisamberg)" and "bezieht Wasser von WVA EVN Wasser GesmbH, Rußbachtal" — `medium`.
* Herzogenburg (7,823): "Gewässer: Grundwasser", "Brunnen Oberndorf Ost / West" — `medium`.
* Pottendorf (7,322): the joint plant of Ebenfurth and Pottendorf, "Gewässer: ... Grundwasser",
  wells in Landegg, Pottendorf and Siegersdorf — `medium`.
* Himberg (7,569): EVN's "Nördliches Wienerfeld" plant, "Gewässer: I. Wiener
  Hochquellenleitung ... GR Grundwasser" plus wells — `low`, utility-level.
* Vorchdorf (7,572): OÖ Landesrechnungshof, "Das Wasser wird vom Brunnen im Theuerwanger
  Forst bezogen", the rest on cooperatives and house wells — `medium`.
* Ebensee am Traunsee (7,597): OÖ Landesrechnungshof, "die aus Quellen geförderten
  Wassermengen", 99.39 % connected — `medium`.

**New enumerable route (for the next pass): the NÖ Wasserbuch extracts.** The search form on
`wis.noe.gv.at/wbo_wbext_search.aspx` has a real municipality dropdown (576 entries) but
rejects every POST with "Invalid postback or callback argument" (the same event validation
as the Styrian and Salzburg forms). The plant-by-plant extract *is* indexed by the search
engine, so "<municipality> Wasserbuch Auszug WVA" returns the public record of the
municipality's own supply plant — that is how five of this pass's rows were made. Kärnten's
WISOnline is closed to outsiders ("Fehlende Berechtigung"), and Burgenland's digital
Wasserbuch and Wasserleitungs-/Kanalkataster are GIS viewers that were not opened yet.

## Twelfth pass, 2026-12-11 (6 more rows, one `needs check`)

The largest remaining towns, worked through their own sites, their published inspection
reports and one waterworks account. The pass was planned around the NÖ Wasserbuch
extract-by-search route of the eleventh pass, but **every web search endpoint used here
stopped answering** about a third of the way in (DuckDuckGo bot challenge, Bing "no results",
Brave 429, Mojeek/Ecosia 403, SearXNG instances behind bot walls), so nothing could be found
by search after that; only pages reachable directly could be opened. The negative is recorded
in `AT/leads.md`.

| Municipality | What the source says | Conf. |
|---|---|---|
| Landeck (7,686) | Waterworks account "Die Wasserversorgung der Stadtgemeinde Landeck": "Die Stadtgemeinde Landeck bezieht ihr Trinkwasser aus 14 Hochquellen mit einer Jahresschüttmenge von ca. 500.000 m³ und dem Horizontalfilterbrunnen Perfuchsbergerau mit einer jährlichen Fördermenge von ca. 300.000 m³." The old Perjen deep wells are now utility/emergency water | high |
| Jenbach (7,175) | The municipal supply's inspection report (inaq, 2025) samples "Moosbachquelle (Großvertikalbrunnen)" and "Quellstube (Mühlbacherquelle)" — spring sources by name, no share | medium |
| Hörbranz (6,636) | "Die Prüfberichte bescheinigen dem untersuchten Quell-, Grund- und Netzwasser ein positives Ergebnis"; "mit ausreichend und sauberem Quell- bzw. Grundwasser versorgt zu sein" | medium |
| Gratkorn (8,147) | Drinking-water test report PB263477: "Monitoring Brunnen I-III vor UV", "Anlagenteil: Pumpenhaus Murlager", second sample after UV disinfection | medium |
| Mattighofen (7,098) | OÖ Prüfungsbericht (Direktion Inneres und Kommunales): "Die Wasserversorgung erfolgt aus dem Quellgebiet im Bereich des Siedlbergs über drei Brunnenanlagen", connection degree 99.75 % | medium |
| Garsten (6,603) | BH Steyr-Land Prüfungsbericht: "Die Gemeinde ist Mitglied des Wasserverbandes Region Steyr und bezieht ihr Wasser aus einem verbandseigenen Brunnen"; "Der Großteil des Wassers wird aus einem Brunnen gefördert, der sich im Gemeindegebiet von Garsten befindet" | low (utility-level) |

**St. Johann in Tirol (9,663) stays `needs check`.** The February 2026 report on the town's
water supply names one source: "die Neufassung der Quelle 5 im Reintal" with its 270 m
"Quellableitung", laid by the municipal water department. That shows a spring intake but
neither a share nor the other sources, and the town's own Trinkwasserversorgung page gives
contact data only, so the row is not typed groundwater on that basis.

**Opened and left open** (all recorded with URLs in `AT/leads.md`): Altmünster (its
"Wasser & Kanal" page is a contact box, the 2026 Trinkwasserbefund is still a scan, and the
OÖ Bezirkshauptmannschaft's audit chapter names the connection degree but not the plant's
intake), Engerwitzdorf (all four water sub-pages, and its Eurofins summary PDF is a scan whose
OCR finds sampling points only), Neulengbach (the "Wasserversorgungsanlage" page lists clerks;
the "Gaiawater GmbH" entry is a private water-treatment firm), Straßwalchen (13 water
cooperatives listed, no origin), and the municipal sites of Wattens, Absam, Reutte, Axams,
Traismauer and Pressbaum (no water page with an origin; probing their sitemaps finds none).

**A new partial lead: WIS Tirol.** Tirol has the same public single-plant extract as the other
provinces (`wis.tirol.gv.at/wisSrvPublic/wis/wbo_wb_auszug.aspx?ANL_ID=…&TYPE=S`), but its
search form needs a Bezirk postback and rejects every POST with "Invalid postback or callback
argument", so an extract can be read only once its plant id is known.

## Thirteenth pass, 2026-12-11 (14 more rows)

The towns named at the end of the twelfth pass, plus a second mining of the NÖ Wasserbuch
extracts. **Every search endpoint stayed dead for the whole session** (the "no search" entry
in `AT/leads.md` was re-tested: DuckDuckGo and its lite/html endpoints bot-challenge, Bing
answers "Es gibt keine Ergebnisse" and its RSS feed is empty, Mojeek and Ecosia 403, the
public SearXNG instances bot-wall, Google serves its consent/JS shell, Yandex 302). All rows
below were therefore read on pages reached directly from the municipality's or the utility's
own site.

| Municipality | What the source says | Conf. |
|---|---|---|
| Ebenthal in Kärnten (8,107) | "Gemeindebetriebe", "Wasserversorgung": **"Wassergewinnung: mehrere Tiefenbrunnen"**; max. 42 l/s, average demand 14 l/s; 2,350 consumers plus several water cooperatives | high |
| Ferlach (7,206) | Wasserwerk "Daten & Fakten": "2 Wasserversorgungsanlagen (Ferlach und Windisch Bleiberg) ... **16 Quellen** ... 1 Trinkwasserkraftwerk", 4 reservoirs, 7,132 inhabitants | medium |
| Zeltweg (7,039) | Published "Trinkwasseruntersuchung 2026" (AGROLAB) samples the municipal plant's two wells, **"P1 Brunnen Farrach"** and **"P2 Brunnen Pfaffendorf"**, each "Rückschluß auf Grundwasser JA" | medium |
| Pressbaum (7,762) | The town publishes EVN Wasser's report; its "Brunnenfeld" column names **"Brunnenfelder Pottenbrunn und Böheimkirchen"** and, at Rekawinkel, **"MA31 Wiener Wasser"** for the Pressbaum supply points | low (utility-level) |
| Leopoldsdorf (5,250) | NÖ Wasserbuch extract "WVA EVN Wasser GesmbH, Nördliches Wienerfeld BL-1907": "Gewässer: **I. Wiener Hochquellenleitung** ... **GR Grundwasser**"; its "liefert Wasser an" list names "WVA Leopoldsdorf (EVN Wasser GesmbH) BL-2028" | low (utility-level) |
| Ebergassing (4,006) | same extract, recipients "WVA Ebergassing ... BL-2182" and "WVA Ebergassing, Wienerherberg ... BL-1875" | low (utility-level) |
| Gramatneusiedl (3,639) | same extract, recipient "WVA Gramatneusiedl (EVN Wasser GesmbH) BL-2071" | low (utility-level) |
| Schwadorf (2,220) | same extract, recipient "WVA EVN Wasser GesmbH, Schwadorf BL-1905" | low (utility-level) |
| Maria-Lanzendorf (2,156) | same extract, recipient "WVA EVN Wasser GesmbH, Maria-Lanzendorf BL-1917" | low (utility-level) |
| Lanzendorf (1,905) | same extract, recipient "WVA EVN Wasser GesmbH, Lanzendorf BL-1981" | low (utility-level) |
| Moosbrunn (1,778) | same extract, recipient "WVA Moosbrunn (EVN Wasser GesmbH) BL-1908" | low (utility-level) |
| Zwölfaxing (1,743) | same extract, recipient "WVA Zwölfaxing (EVN Wasser GmbH) BL-1899" | low (utility-level) |
| Rauchenwarth (775) | same extract, recipient "WVA Rauchenwarth (EVN Wasser GesmbH) BL-1783" | low (utility-level) |
| Klein-Neusiedl (970) | NÖ Wasserbuch extract "WVA EVN Wasser, An der Leitha BL-837": "Gewässer: **GR Grundwasser**" (well fields Petronell, Hof/Leithagebirge, Reisenberg, Mitterndorf), recipient "WVA EVN Wasser GesmbH, Klein-Neusiedl BL-1968" | low (utility-level) |

**The NÖ Wasserbuch is enumerable after all.** The twelfth pass recorded the register as
plant-level only, because its search form rejects every POST. This pass found that each
public extract page **hyperlinks every plant it names** (`ANL_ID=` links under "bezieht
Wasser von" and "liefert Wasser an"), so the register can be walked from a known plant id.
Seven seeds (the EVN "An der Leitha", "Nördliches Wienerfeld", Korneuburg, Deutsch-Wagram,
Langenzersdorf, Herzogenburg and St. Valentin extracts) reached 120 plants before the time
box ended, with a queue of 111 more still open; that is the route for the next NÖ pass.
The 14 rows above use the first 14 of those plants.

**Opened and left open in this pass** (URLs in `AT/leads.md`): **Wattens** (municipality site
wattens.com: "Wasser & Kanal" and "Trinkwasserqualität" give chemistry only; the Vögelsberg
"Ersatzwasserversorgung" building notice names no source), **Absam**, **Kuchl** and
**Straßwalchen** (only a "Wassergenossenschaften" list, no origin), **Bad Goisern** (only the
cooperatives list), **Fohnsdorf** (KWM Versorgungsbetriebe staff page; kwm.at times out),
**Arnoldstein** (no water page), **Hainburg a.d. Donau**, **Laa an der Thaya**, **Nenzing**,
**Frastanz**, **Völs**, **Abtenau**, **Reutte** and **Neumarkt am Wallersee** (water pages are
contacts, tariffs or measured values), **Regau, Timelkam, Micheldorf, Kremsmünster and
Gunskirchen** (OÖ audit reports carry a "Wasserversorgung" chapter with the connection degree
but no intake; Timelkam's chapter names the plant but not its source), and **Traismauer**
(its WVA test reports name the plant, not the intake).

## Fourteenth pass, 2026-12-11 (111 more rows, the NÖ Wasserbuch crawled)

The twelfth pass found that the public Niederösterreich Wasserbuch extracts hyperlink every
related plant; the thirteenth pass used 14 of them. This pass **walked the whole reachable
register** instead of single plants: 762 extracts, from seven seeds, in about 28 minutes.

**Method** (scripts: `AT/noe_crawl.py`, `AT/noe_rows.py`). Start from the seven known plant
ids of the twelfth and thirteenth passes — N8911321R3 (EVN "Nördliches Wienerfeld" /
"Industrieviertel"), N1220465R3 (EVN "An der Leitha"), N232530R3 (Deutsch-Wagram
Brunnenfeld Fabrikstraße), N7545094R3 (Langenzersdorf), N236160R3 (Herzogenburg Brunnen
Oberndorf), N1438094R3 (GWVV Ebenfurth-Pottendorf) and N18995404 (St. Valentin) — fetch each
`https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=<id>`, read the `ANL_ID` links under
"bezieht Wasser von" and "liefert Wasser an", and repeat breadth-first, deduplicating ids.
Four to five requests in parallel were polite enough for the server; failed ids were retried
twice. The queue ran empty at **762 plants** (the connected component of those seeds), of
which **673 returned a record** and **89 returned the empty page template** (the id exists
but no public extract is served for it). The extracted facts (name, type, operator, the
"Lage" municipality, "Gewässer", both plant lists) are cached outside the repository in
`/tmp/opencode/noe_plants.json`; the pages themselves are not committed.

**Reading rules applied in `AT/noe_rows.py`, not by eye:**

* **Kind.** `GR`/`GW`/`Grundwasser`, `QU`/`Quelle(n)`/`Quellwasser`, `Brunnen`,
  `Brunnenfeld`, `Horizontalfilterbrunnen` are groundwater; `FL`/`SE`/`UF`,
  `Fließgewässer`, `Oberflächenwasser`, `Uferfiltrat`, `Stausee`, `Talsperre` are surface
  water. A block with both is left unresolved. A bare water-body name is never used: "WVA
  An der Leitha" is EVN's plant, not the river, and "Neufelder See" is a place name — the
  first classification run produced exactly those two false surface-water plants and was
  corrected. Austria has no surface-water row in this file, and this pass did not create one.
* **Attribution.** A plant types a municipality only when (a) the municipality's name (or its
  unambiguous short form, e.g. "WVA Stetteldorf/W." for Stetteldorf am Wagram) appears in the
  plant name **and** (b) the plant's own "Lage" (`Gde`) is that municipality — so "WVA
  Ziersdorf, Hollenstein" does not type Hollenstein an der Ybbs, and "WVA Sieghartskirchen,
  Kogl-Röhrenbach-Penzing" does not type Röhrenbach. A municipality takes the kind only when
  **every** plant matched to it resolves to the same kind; with several plants and mixed
  kinds it stays open (this pass: 2 such municipalities, both resolved once the false surface
  classification was removed).
* **Delivery rows.** Where the municipality's own plant states no kind but is named in a
  groundwater plant's "liefert Wasser an" list, the row is `low` and marked **utility-level**
  in `notes`, and the recipient plant's own extract is linked in the note as well. Two-chain
  deliveries (A → B → C, where B states no kind) were not typed: the quote would have had to
  claim a kind that the cited page does not state.

**Result.** 253 municipalities have at least one plant in the crawled part of the register;
137 rows in the file rest on it — the 26 of the earlier passes (Stockerau, Korneuburg,
Hollabrunn, Deutsch-Wagram, Langenzersdorf, Herzogenburg, Pottendorf, Himberg, Ebreichsdorf,
Klein-Neusiedl, Leopoldsdorf, Ebergassing, Gramatneusiedl, Schwadorf, Maria-Lanzendorf,
Lanzendorf, Moosbrunn, Zwölfaxing, Rauchenwarth, Götzendorf, Enzersdorf an der Fischa,
Seibersdorf, Sommerein, Trautmannsdorf, Mitterndorf, St. Valentin) were left untouched, and
**111 are new**. All are `Groundwater`: **70 `medium`** (the municipality's own supply plant,
"Typ: Versorgungsanlage - Trinkwasser", with an explicit groundwater/spring "Gewässer") and
**41 `low`** (utility-level, water delivered from another plant). The 111 new rows add
241,391 inhabitants.

| Municipality | Population | Plant quoted | Conf. |
|---|---|---|---|
| Neulengbach (31926) | 8,345 | "WVA Neulengbach-Tausendblum (zus. EVN Wasser GmbH) PL-1053" | medium |
| Gloggnitz (31810) | 5,815 | "WVA Stadtgemeinde Gloggnitz NK-1023" | medium |
| Schrems (30935) | 5,356 | "WVA EVN Wasser, Waldviertel GD-2249" | low |
| Waidhofen an der Thaya (32220) | 5,289 | "WVA Waidhofen an der Thaya (zus. evn wasser GesmbH) WT-106" | medium |
| Gmünd (30908) | 5,238 | "WVA Gmünd GD-168" | medium |
| Sollenau (32327) | 5,231 | "WVA GWV Felixdorf-Sollenau WB-3592" | low |
| Böheimkirchen (31903) | 5,121 | "WVA EVN Wasser GesmbH, Westbahn-Wienerwald PL-4091" | low |
| Eggendorf (32305) | 5,052 | "WVA Stadt Baden, städtische Wasserleitung BN-291" | low |
| Gablitz (31949) | 5,019 | "WVA EVN Wasser GesmbH, Gablitz PL-4101" | low |
| Wöllersdorf-Steinabrückl (32337) | 4,732 | "WVA Wöllersdorf-Steinabrückl WB-3301" | medium |
| Eichgraben (31905) | 4,705 | "WVA Eichgraben (EVN Wasser GesmbH) PL-2561" | medium |
| Felixdorf (32307) | 4,413 | "WVA GWV Felixdorf-Sollenau WB-3592" | low |
| Zwentendorf an der Donau (32141) | 4,133 | "WVA EVN Wasser GesmbH, Tullnerfeld West TU-1331" | low |
| Lanzenkirchen (32316) | 4,012 | "WVA MGde Lanzenkirchen WB-3664" | medium |
| Gumpoldskirchen (31709) | 3,921 | "WVA Gumpoldskirchen MD-64" | medium |
| Heidenreichstein (30916) | 3,882 | "WVA Heidenreichstein (evn wasser GesmbH) GD-572" | medium |
| Hausleiten (31208) | 3,849 | "WVA Hausleiten KO-141" | medium |
| Theresienfeld (32330) | 3,817 | "WVA Theresienfeld WB-667" | medium |
| Mauerbach (31950) | 3,574 | "WVA EVN Wasser GesmbH, Mauerbach PL-4073" | low |
| Bad Fischau-Brunn (32301) | 3,477 | "WVA MG Bad Fischau-Brunn WB-3900" | medium |
| Katzelsdorf (32313) | 3,224 | "WVA Gde Katzelsdorf WB-233" | medium |
| Ebenfurth (32304) | 3,182 | "WVA Ebenfurth, Haschendorf und Erholungszentrum WB-3493" | medium |
| Altlengbach (31901) | 3,121 | "WVA Altlengbach, Altlengbach-Hocheichberg (Stadt Wien) PL-2290" | medium |
| Markt Piesting (32319) | 3,106 | "WVA Markt Piesting (zus. EVN Wasser GmbH) WB-3474" | low |
| Münchendorf (31718) | 3,080 | "WVA Mödling MD-129" | low |

The remaining 86 new rows, all Niederösterreich and all groundwater: Tulbing,
Maria-Anzbach, Gaming, Furth bei Göttweig, Tullnerbach, Pitten, Lichtenwörth,
Hofstetten-Grünau, Weitra, Alland, Kilb, Paudorf, Wölbling, Obritzberg-Rust, Krumbach,
Ernsthofen, Asperhofen, Großdietmanns, Kirchstetten, Litschau, Karlstetten, Gedersdorf,
Rohrendorf bei Krems, Matzendorf-Hölles, Zillingdorf, Altenmarkt an der Triesting,
Payerbach, Waldegg, Göstling an der Ybbs, Hadersdorf-Kammern, Senftenberg, Staatz,
Aspangberg-St. Peter, Wolfsgraben, Straß im Straßertale, Klausen-Leopoldsdorf, Hafnerbach,
Wartmannstetten, Stronsdorf, Rastenfeld, Neustift-Innermanzing, Prinzersdorf,
Wildendürnbach, Wiesmath, Neidling, Brand-Nagelberg, Statzendorf, Lengenfeld, Rußbach,
Zöbern, Hoheneich, Kapelln, Burgschleinitz-Kühnring, Grimmenstein, Kirchberg am Walde,
Bischofstetten, Jaidhof, Großschönau, Bromberg, Waldenstein, Walpersbach, Gnadendorf, Laab
im Walde, Großharras, Kirnberg an der Mank, Amaliendorf-Aalfang, Weikersdorf am Steinfelde,
Stetteldorf am Wagram, Droß, Feistritz am Wechsel, Dietmanns, Hollenthon, Unserfrau-Altweitra,
Stratzing, Edlitz, Gaubitsch, Fallbach, Bad Schönau, Eisgarn, Hirschbach, Unterstinkenbrunn,
Ottenthal, Falkenstein, Haugschlag, St. Corona am Wechsel and Breitenstein.

**What the crawl could not type**, and why (so the next pass does not redo it):

* **The register is a graph, not a directory.** It is reachable only from plant ids that
  appear in another plant's lists. The seven seeds cover EVN Wasser's Industrieviertel,
  Weinviertel, Tullnerfeld, Waldviertel and Triestingtal networks plus the municipal plants
  those name; the queue emptied at 762 plants, so municipalities whose plant hangs on no
  other plant in that component stay unreachable without a new seed id.
* **Villages of the same name.** Many extracts are named after a cadastral village
  ("WVA Ziersdorf, Hollenstein", "WVA Atzenbrugg, Weinzierl", "WVA Sieghartskirchen,
  Kogl-Röhrenbach-Penzing"); they are not the municipalities of that name, and the "Lage"
  check rejects them. Municipalities such as Hollenstein an der Ybbs, Weinzierl am Walde and
  Röhrenbach therefore stay open.
* **Plants that only pass water on.** About 400 of the 673 records name no kind of their own
  (a network, a reservoir, a protection zone, or "bezieht Wasser von" only). Where a
  municipality's plant is one of them and its supplier's extract states groundwater, the row
  is a `low` utility-level delivery row; where the chain is two hops long it was left open.
* **Two municipalities briefly looked mixed, and were not.** Eggendorf and Zillingdorf first
  came out as groundwater *and* surface water, because the classifier had read EVN's plant
  name "An der Leitha" as the river and "Neuleder See" as a lake. Both phantom markers were
  removed; both municipalities are typed groundwater in the list above and nothing in the
  file is left ambiguous for that reason.
* **The search form is still unusable** (`wbo_wbext_search.aspx` rejects every POST), so the
  register cannot be queried by municipality; a different seed id is the only way in. The
  queue emptied, so the next NÖ pass needs **new seed ids** — the extracts of the remaining
  municipalities, once found by any other route, each open a new branch.

## Sixteenth pass, 2026-12-14 (165 more rows)

The largest remaining block was Tirol: 277 LAU units with only 14 sourced rows. This pass
found the way in, and it is the Niederösterreich route of the fourteenth pass applied to two
more provinces: **the WIS Wasserbuch extracts of Salzburg, Tirol and Steiermark are the same
public ASP.NET page** (`wbo_wb_auszug.aspx?ANL_ID=…`, Tirol with `&TYPE=S`), and each page
renders the plant's own **intake plants inline** — the springs and wells with their type.

**Tirol, 162 rows.** The missing piece was a seed id per municipality, because the register's
search form still rejects every POST. It exists: the
[data.tiris layer "Wasserinformationen"](https://services3.arcgis.com/hG7UfxX49PQ8XkXh/arcgis/rest/services/Wasserinformationen/FeatureServer/0)
(CC BY 4.0) holds one point per water-right plant with `ANL_ID`, `ANL_TYPE`/`ANL_SUBTYPE`,
`GEMNR` and the extract URL. `AT/tirol_harvest.py` took, for each of the 264 open Tyrolean
municipalities, up to four candidate plants (supply-named plants first, then reservoirs) and
fetched their extracts: **822 extracts for 257 municipalities**. A municipality's reservoir
page names the water right it belongs to and lists the intakes that feed it, e.g. Wattens'
"HB Halbeis", "Teil von: VZ Halbeis (3/3115 WVA Vögelsberg)", with "Stögerquelle" and
"Eggerquelle" ("Typ: Quelle - Quellart nicht näher bestimmt").

`AT/wis_rows.py` applies the reading rules in the script, not by eye:

* a plant counts as a public drinking-water supply only when its water right ("Teil von",
  "Urkunden" or the head of its "Baum") names a **WVA** (Wasserversorgungsanlage) — private
  works (BWVA/EWVA/NWVA/TWVA/LWVA), irrigation, fire-fighting, snowmaking, cooling and
  groundwater-return rights are dropped, and so is anything the register answers with "Die
  ausgewählte Anlage ist nicht in der Kategorie Wasserbuch";
* the kind comes from the intake plants listed inline: `Quelle`, `Brunnen` and
  `Grundwasseranlage` (Entnahme) are groundwater, a `Fließgewässeranlage - Entnahme` is
  surface water; protection zones, reservoirs, UV plants and "Wasserentnahme aus dem
  Trinkwassernetz" give no kind, and abandoned or unused intakes are ignored;
* a municipality takes a kind only when every intake found for it resolves to that kind
  (no municipality came out mixed, and no surface-water intake was found at all);
* the plant must sit in the municipality it types ("Lage: Gde: 70367 Wattens");
* `medium` when the plant's water right names the municipality (or its short form, "WVA
  Arzl i. P."), `low` with "utility-level" in `notes` otherwise.

All 162 Tirol rows are `Groundwater`: 158 `medium`, 4 `low` (Hopfgarten im Brixental,
Kramsach, Niederndorf and Assling, whose supply is a cooperative's water right). Together
with the three Salzburg rows they add 276,836 inhabitants, Tirol's
largest open towns among them — Wattens, Absam, Völs, Reutte, Telfs' neighbours, Axams,
Kirchbichl, Ebbs, Fieberbrunn, Seefeld, Neustift im Stubaital.

**Salzburg, 3 rows.** The same crawl (`AT/wis_crawl.py salzburg`) from the Wasserverband
Salzburger Becken seed `A3581875` walked the reachable component of the Salzburg register:
**70 plants, queue empty**, 20 municipalities. Salzburg names its supply plants "TWA GD …"
(Trinkwasseranlage der Gemeinde) rather than "WVA", so the public-supply test there is the
plant's own `Typ: Versorgungsanlage - Trinkwasser` plus `Sparte:
Trinkwasserversorgungsanlage einer Gemeinde / für eine Genossenschaft`. Three municipalities
were still open: **Adnet** ("TWA GD Adnet": "Brunnen Waidach" and "Kuhmannquelle"), **Krispl**
("TWA WG Krispl-Gaissau": Bonlandl-, Klausegg-, Klaus- and Mörtlbach springs) and **Sankt
Georgen bei Salzburg** ("TWA WG St. Georgen": "Brunnen Stierling 1" plus 26 springs).

**What could not be done, and why** (recorded in `AT/leads.md`): the Salzburg register has no
open index by municipality, so its other ~100 municipalities need seed ids from elsewhere —
the crawl's component is exhausted. In Steiermark the extract states the kind directly
("Gewässer: Hauptgewässer: Quellwasser") and even names the association it buys from, but it
lists no intake plants inline and there is no open index, so a seed per municipality is still
missing; Tirol's equivalent is the data.tiris layer, Steiermark has none. Kärnten's WISOnline
stays closed ("Fehlende Berechtigung"). The data.gv.at CKAN API is still 404.

**The operator check.** A "WVA" in the register can also be a farm's or a hotel's supply
("3/2919 WVA Knabl", "Versorgungsanlage - Trinkwasser für Private", Berechtigter "Stefan
Knabl"). `AT/wis_verify.py` therefore follows each candidate plant's water right to its own
page and keeps it only when the right's purpose is a public one —
"Versorgungsanlage - Trinkwasser für eine Gemeinde / für eine (Wasser)genossenschaft / für
einen Verband" — **and records the holder** ("Marktgemeinde Wattens", "Gemeinde Arzl im
Pitztal", "Wassergenossenschaft Ober- und Unterlängenfeld"). 559 water rights were checked,
245 of them public supply; a plant held by a private person, an Alpenverein, an
Agrargemeinschaft or a lift company types nothing.

Scripts: `AT/wis_crawl.py` (generic crawler for the provincial WIS extracts),
`AT/tirol_harvest.py` (per-municipality harvest from data.tiris), `AT/wis_verify.py` (the
water right's purpose and holder), `AT/wis_rows.py` (reading rules → `AT/wis_evidence.py`).
`AT/open_before_wis_pass.txt` is the frozen list of the 1,324 municipalities that were open
at the start, so the scripts can be re-run after `AT.csv` has been rebuilt. The pages are
cached outside the repository and not committed.

## Eighteenth pass, 2026-12-14 (98 more rows, one `needs check`)

The brief named Kärnten, Vorarlberg, Oberösterreich, Niederösterreich and Steiermark. The
Kärnten register turned out to be open through a side door, and it is the pass.

**Kärnten, 95 rows (one `needs check`).** The [KAGIS Wasserbuch MapServer](https://gis.ktn.gv.at/arcgis/rest/services/WebGIS/Wasserbuch/MapServer)
serves the water-right register as ArcGIS layers, and it is *not* behind the login that
closes `info.ktn.gv.at/wbonline`:

* layer 31 "Versorgungsanlage" — every supply plant with its id (`WIS_ID`), its name and its
  operator category (`SPRT_NAME`): "Trinkwasserversorgung durch eine Gemeinde / eine
  Genossenschaft / einen Verband / von Gemeinschaften (TwVo.)". Only those four are public
  drinking-water supply; "Nutzwasserversorgung", "Trinkwasserversorgung durch Einzelne und
  Gruppen", "… für Betriebe" and "… durch einen privaten Großverbraucher" are dropped, as in
  the Tirol operator check;
* layer 34 "Wasserbuch Grundstücke" — every plant with the municipality of the property it
  stands on (`GEM_NAME`), the top plant it belongs to (`ROOT_ANL_ID`) and the **public extract
  URL** (`info.ktn.gv.at/wbonline/wbo_wb_auszug.aspx?ANL_ID=…`).

The extract prints the whole plant tree with each intake and its type, so the register is
readable exactly like the Tirol one. `AT/ktn_rows.py` fetches, for every open Kärnten
municipality, the extracts of the public supply plants standing in it (303 extracts for 100
municipalities) and applies the reading rules in the script:

* springs (`Quelle`), wells (`Brunnen`) and groundwater abstractions (`Grundwasseranlage`)
  are groundwater; a `Fließgewässeranlage - Entnahme`, `Stehendes Gewässer`, `Bodensee`,
  `Staulage` or `Staubecken` is surface water; reservoirs, UV plants, protection zones, pipes
  and pump stations give no kind;
* a municipality is typed only when at least one intake is recorded for it and **no** intake
  of its public supply plants is a surface-water intake;
* plants whose tree lists no intake (a reseller taking water from another plant) are counted
  and named in `notes`; they are why most rows are `low`;
* `medium` only when the cited plant is the municipality's own ("Trinkwasserversorgung durch
  eine Gemeinde" and the plant carries the municipality's name); a cooperative's, a
  village-named cooperative's or an association's plant is `low` with "utility-level" in
  `notes`;
* a plant that merely *stands* in a municipality but is named after another one (the
  Greifenburg well field in Berg im Drautal, Gmünd's plant in Trebesing, Velden's in
  Keutschach) types nothing — the property is not evidence that the municipality draws the
  water. Those three, plus Pörtschach am Wörther See (its plants list no intake), stay open.

95 found rows, 65 `medium` and 30 `low`; the largest are Hermagor-Pressegger See, Kötschach-
Mauthen, Radenthein, Bleiburg, Arnoldstein, Bad Kleinkirchheim, Malta, Hüttenberg, Ruden,
Eisenkappel-Vellach. 19 Kärnten municipalities stay open (no public supply plant of their own
in the register, or no intake recorded). Kärnten's found count rises from 17 to 112.

**Hermagor-Pressegger See — `needs check` (the one surface-water intake found in Austria).**
The extract of "WVA Hermagor (GWVA Hermagor) 203/783" lists 58 spring and well intakes **and**
`"Entnahme Förolacher Stollen" ("Typ: Fließgewässeranlage - Entnahme")`. That is a genuine
surface-water intake of the town's public supply, but the register publishes no share for it,
so no majority kind can be derived and the row stays open for the operator's own statement.
It is the first surface-water intake found anywhere in the file (see the merge warnings).

**Three direct rows.** Melk and Ybbs an der Donau from the public NÖ Wasserbuch extract of
their own plants ("WVA StGde Melk ME-445" with the wells Kolomaniau and Spielberg,
"Gewässer: Grundwasser"; the three wells of "WVA Ybbs an der Donau ME-176" in the Göttsbach
well field), Engerwitzdorf from the mayor's statement in the regional press ("durch unsere
eigenen Tiefbrunnen die gesamte Wasserversorgung in der Gemeinde abdecken"), confirmed by the
OÖ Landesrechnungshof's 2025 report.

**What could not be done, and why** (all recorded with URLs in `AT/leads.md`):

* **Vorarlberg** (79 open): VOWIS is the same ASP.NET search as Styria, but a web application
  firewall answers every POST ("Request Rejected … support ID"), and the VOGIS GeoServer WFS
  (467 layers) holds no supply-plant layer. **Needs a working way into VOWIS or a human.**
* **Steiermark** (149 open): the search form now answers HTTP 500 to every POST, even an
  unmodified one with the page's own viewstate; the OGD dataset page is 404 and its INSPIRE
  WFS returns no features. The Styrian extract states the kind in one page, so a seed id per
  municipality would still be the cheapest route.
* **Oberösterreich** (346 open): DORIS holds the water-book plants but serves them through a
  signed webgis-cloud API, and the extract page needs a Wasserbuch-Postzahl that only the map
  yields; `ags.doris.at` has no plant layer. `ooewasser.at` has a page per water cooperative
  with its intake, but no index of them by municipality.
* **Niederösterreich** (244 open): the fourteenth pass exhausted the crawled component of the
  register, and the clean data — the whole Wasserbuch as shapefile — sits behind a
  registration at `geoshop.noel.gv.at` (login). New seed ids and that geoshop are the two
  ways on.

## Remaining municipalities

`AT/remaining_municipalities.txt` lists all 692 `no source found` rows
(`lau_id<TAB>name`). The six `needs check` rows (St. Johann in Tirol, Hermagor-Pressegger
See, Unterweißenbach, Altmünster, Ulrichsberg, Bad Leonfelden) are not in it. They are
not "no water" — they are
municipalities for which no public statement names the intake, and the tenth and twelfth
passes searched almost none of them one by one (time box): their `notes` keep the file's
standard sentence, "No
municipality-specific source found. Austria's public supply is almost entirely ground and
spring water (BMLUK); the national groundwater average applies", rather than a bare "not
searched", because earlier passes did document the negative for many of them. Austria's
national figure (groundwater, ~55 % wells and 45 % springs, plus ~7 % house wells) applies to
them through `scripts/build_national_average.py`.

What was tried and did not work, so the next pass does not repeat it:
* EVN's own "Versorgungsgebiet" page is an interactive check with a map image, no list.
  The 2025 district articles are the usable form; only four districts could be found
  through the search engine, and the rest are not indexed. EVN's nature-filter plant pages
  (fifth pass) are the better route: they name whole groups of municipalities and are
  indexed.
* `wasser.echonet.at` (a per-municipality waterworks profile with source) is offline;
  `wasserwerk.at` / `unsertrinkwasser.at` link to ~74 municipal water pages, of which
  roughly one in eight states the source.
* ZWHS (Hochschwab Süd) publishes its handover points and shareholders but not a
  municipality-by-municipality share; Wasserverband Eferding publishes its members but no
  source statement.
* The search forms of the provincial WIS registers (Steiermark, Salzburg, Tirol,
  Niederösterreich) reject every POST ("Invalid postback or callback argument", even
  unmodified), so a register cannot be queried by municipality. **But the NÖ extract pages
  link every related plant**, so the register is enumerable by following those links from a
  known ANL_ID (found in the thirteenth pass; 120 plants reached from seven seeds before the
  time box ended). A single
  extract was used where it is the supply plant of a whole municipality: Deutschlandsberg
  and Gratwein-Straßengel (sixth pass).
* The Wasserschiene Kärnten is a project (construction from 2028), not an operating
  source; it cannot type the Klagenfurt–Villach ring. St. Veit's own waterworks page, by
  contrast, names its deep wells and the existing Klagenfurt–St. Veit main, so the town is
  now found.
* The Wasserwerk Velden-Schiefling has no page of its own; its intake became readable only
  through the 2026 press report on the Pumpwerk Auen ("Wasser aus den Penkenquellen"). The
  Gemeinderat protocols, the "Wasser & Kanal" page and the Kärnten water-right notice for
  the plant name no source.
* Finkenstein am Faaker See and St. Jakob im Rosental were left open in the tenth pass
  because the Faaker-See association serves only the eastern part of Finkenstein and the
  western part of St. Jakob. The eleventh pass closed both: the municipality's own page
  lists all eight suppliers of Finkenstein and three of them name spring intakes, and
  St. Jakob's cooperative publishes its water-right extract ("Quellfassung
  Rosenbachquellen") and spring yields. Rosegg, where the association covers "den Großteil",
  was typed earlier.
* "Wasserverband Grenzland Süd-Ost" **is** the Wasserverband Wasserversorgung Vulkanland
  (renamed 2019); its supply-zone page was already read in an earlier pass, so the case
  adds nothing new. The 2002 plan's "70 members" is the association of that year.
* The Plattform WASSER Burgenland has no data sheet for the Wasserverband Unteres Raabtal
  or the Wasserverband Bad Tatzmannsdorf-Oberschützen-Mariasdorf (both links point to the
  general member page; the four slug variants tested return 404), so the tenth pass left
  them open. The eleventh pass closed them from other sources: the Raabtal municipalities
  buy from the Unteres Lafnitztal association (ORF Burgenland 2025), and the Tatzmannsdorf
  association's published water is spring water (see above).
* Kitzbühel's works also serve parts of Kirchberg in Tirol, Jochberg and Oberndorf in
  Tirol ("einzelne Gebiete"), which is not enough to type those three.

Practical routes left, in order of yield:
0. **The two enumerable registers.** (a) The NÖ Wasserbuch plant extracts are indexed by the
   search engine — searching "<municipality> Wasserbuch Auszug WVA" returns the public extract
   of that municipality's own supply plant ("Gewässer: Grundwasser", the wells). Eleven
   municipalities are typed this way (St. Valentin, Ebreichsdorf in pass 8/10, five in the
   eleventh). The register's own search form is unusable (POST rejected). **The fourteenth
   pass crawled the register through its related-plant links and exhausted that component
   (762 plants); the next step needs new seed ids**, not more crawler time. (b) The Plattform
   WASSER Burgenland data sheets: all eight sheets are read and every municipality they name
   is typed.
1. EVN Wasser's remaining page and press list — the nature-filter pages are exhausted;
   every EVN municipality they name is typed. What is left of the 219 is the district
   press series (fourth pass) and EVN's postcode water-values tool.
2. The remaining water associations — one member list plus one source sentence each. Two
   routes work: (a) the `Versorgungsgebiete` field of the Styrian association register
   (`https://www.stwv.at/verband/mitglieder`) plus the association's own site, which is how the
   seventh pass typed 16 municipalities of four associations; (b) the association's own member
   page when it lists the part of each municipality supplied; (c) the Land's
   water-supply plan 2002, which states the origin of every association, when the association
   has no site of its own (eighth pass). The eighth pass finished Eibiswald-Wies,
   Stainztal, Lannach-St. Josef, Floing-Puch and Oberes Raabtal and showed that Totes Gebirge
   is a protection association, not a supplier. Still unworked: the
   Gemeindeverband Wasserversorgung Wolkersdorf/Pillichsdorf (postcodes 2120, 2211, 2122,
   site unser-wasser.at, which did not answer from this host; the next concrete lead).
   Wasserverband Greisdorf and WG Schlieb serve only St. Stefan ob Stainz, which is already
   typed, so they cannot add a row.
3. Municipal websites one by one (works, but ~1 request per municipality and the site
   layouts are inconsistent). The AGES inspection reports that municipalities publish
   under §6 Trinkwasserverordnung are the quickest version of this: they give the number
   and type of intakes (Mistelbach's report is the example).
4. German-language Wikipedia's "Versorgungseinrichtungen" sections sometimes name the
   springs or wells of a town (Zell am See), but they are not official; only use them to
   find the official page.

## Reuse terms

`AT/reuse.csv` was started in the fourth pass. It records the terms of the sources newly
used (EVN district articles and nature-filter pages, the Salzburg and Styrian water
registers, ZWHS, the Wagram and Rheintal associations, St. Veit, Lienz, Feldbach, Weiz,
Götzis, Mistelbach, Zell am See, ORF Salzburg, Flachau, and in the sixth pass the
Fernwasserverband Mühlviertel, the Wasserverband Kurbezirk Bad Hall, Seekirchen, Lauterach,
Wolfurt and Laakirchen/AGES, in the seventh pass the eight municipal/utility sources and
the four Styrian associations, and in the eighth pass the twelve new sources). The ~60
older sources are still listed as `not checked`; the
validator now reports only `not checked` for them, no missing names.

Of the 545 `found` rows of the ninth pass, the new ones rest on: 42 district-article rows (NÖN articles are
`not allowed`; MeinBezirk articles are `not stated`), 34 EVN nature-filter rows
(`not allowed`), 11 from the Land Salzburg water register (`not stated`), 5 from ZWHS
(`not stated`), 3 from municipal pages (`not stated`/`not checked`), 2 from Rheintal
municipal pages (`not allowed`/`not checked`), 7 from the fifth-pass town sources
(Feldbach and Weiz `not stated`, Götzis and Zell am See `not allowed`, Deutschlandsberg
`not stated`, Mistelbach `not stated`), 3 from the Pongau sources (ORF Salzburg
`not stated`, Gemeinde Flachau `not stated`), and in the sixth pass 35 from the
Fernwasserverband Mühlviertel (`not allowed`) plus 10 municipal and association rows
(Seekirchen and Wolfurt `not stated`; Lauterach, Laakirchen, Bad Hall `not allowed`; the
Gratwein-Straßengel row rests on the Styrian Wasserbuch, `not stated`). The seventh pass
adds 24 rows: Bischofshofen and Kindberg `not stated`, Trofaiach and the Wasserverband
Feistritztal `not allowed`, Gerasdorf `not stated`, Köflach and Liezen `not checked`, Imst
`not checked`, Waidhofen an der Ybbs `not checked` (Interreg programme site), the
Wasserverband Steinberg `not checked`, the Wasserverband Söding-Lieboch `not stated` (only
the images are restricted) and the Wasserverband Schöckl Alpenquell `not stated`. The
eighth pass adds 28: the Wasserverband Eibiswald-Wies, Stainztal, Lannach-St. Josef and
Stadtwerke Voitsberg `not allowed`, the Wasserverband Eferding, the Land's water-supply
plan, the Frauental newsletter, the NÖ Wasserbuch and the MeinBezirk article `not stated`,
and NÖN `not allowed`. The `not
allowed` publishers are NÖN, EVN, the municipality of Mäder, the municipality of Götzis, the
municipality of Fels am Wagram (seat of the Wagram association), the Zell am See-Kaprun
tourism board, the Fernwasserverband Mühlviertel, the municipalities of Lauterach,
Laakirchen and St. Andrä, Stadtwerke Voitsberg, the Wasserverband Kurbezirk Bad Hall,
Stadtwerke Trofaiach, the Wasserverband Feistritztal and the Wasserverbände
Eibiswald-Wies, Stainztal and Lannach-St. Josef.

The ninth pass adds the 45 rows' sources: the Leibnitzerfeld Wasserversorgung GmbH
`not stated` (its imprint only asserts copyright), the Gemeindeverband Wasserversorgung
Schneebergland and the Wasserverband Grieskirchen und Umgebung `not allowed` (both forbid
reuse without written permission), the Land's 2002 water-supply plan `not stated` for the
three further association sections and for the Sankt Stefan row, and the NÖ Wasserbuch
`not stated` (same register as the eighth pass). The new `not allowed` publishers are
therefore the Gemeindeverband Wasserversorgung Schneebergland and the Wasserverband
Grieskirchen und Umgebung.

The tenth pass adds the 77 rows' sources: the Plattform WASSER Burgenland data sheets of
the Wasserverbände Thermenland, Stögersbachtal and Lockenhaus are `not allowed` (the
platform's imprint forbids every reproduction), the Wasserverband Mittleres Burgenland and
the Wasserverband Unteres Lafnitztal are `not allowed` (their own imprints), the
Wasserversorgungsverband Faaker-See-Gebiet is `not allowed`, the TU Graz thesis behind the
Mooskirchen and St. Stefan rows is `not allowed` (its imprint), and the following are
`not stated`: the Land Steiermark newsletter, the MeinBezirk articles (Horn, Villach,
St. Veit ×3), the municipal pages of Zirl and the Stadtwerke Kitzbühel, the two
Landesrechnungshof reports (OÖ), the Stadtgemeinde Horn's Eurofins report, the NÖ Wasserbuch
extract, and the Wasserverband Perg's Satzung (its imprint page returns 404). The new
`not allowed` publishers are therefore the Plattform WASSER Burgenland and its three member
associations, the Wasserverbände Mittleres Burgenland and Unteres Lafnitztal, the
Wasserversorgungsverband Faaker-See-Gebiet and TU Graz. `AT/reuse.csv` now covers every
`found` row's source name (146 rows; 329 `not checked` remain, the older sources nobody has
reviewed yet).

The eleventh pass adds the 17 rows' sources: the municipality of Finkenstein and the
Wassergenossenschaft St. Jakob im Rosental are `not allowed` (their imprints); the
Wassergenossenschaft Aichwald-Faakersee-Süd and the Wassergenossenschaft Fürnitz are
`not stated` (the first has no terms page, the second restricts only its images); the
OÖ Landesrechnungshof reports for Vorchdorf and Ebensee and the ORF Burgenland article are
`not stated`; the MeinBezirk article on the Tatzmannsdorf reservoir is `not stated`. The
Innsbrucker Kommunalbetriebe row was re-checked and is now `allowed with conditions`
(personal, non-commercial use with attribution), replacing the earlier `not checked`
entry. `AT/reuse.csv` has 154 rows and covers every `found` row's source name; the
validator's current split is 328 `not checked`, 191 `not allowed`, 117 `not stated` and
3 `allowed with conditions`. The new `not allowed` publishers are the municipality of
Finkenstein am Faaker See and the Wassergenossenschaft St. Jakob im Rosental.

The twelfth pass adds the 7 rows' sources, all `not stated`: the Stadtgemeinde Landeck's
waterworks PDF (the /Impressum path returns the site's "page removed" notice), the
Marktgemeinde Gratkorn's test report (its imprint carries contact data only), the inaq report
published by the Marktgemeinde Jenbach (/Impressum returns 404), the Marktgemeinde Hörbranz's
"Wasserversorgung" page (imprint without a rights statement) and the MeinBezirk Kitzbühel
article. `AT/reuse.csv` has 159 rows and covers every `found` and `needs check` row's source
name.

The thirteenth pass adds the 14 rows' sources: the Marktgemeinde Ebenthal in Kärnten
`not allowed` ("Eine weitere öffentliche Verwendung darf nur nach erfolgter Zustimmung
erfolgen"), the Stadtgemeinde Zeltweg / AGROLAB `not allowed` (use and reproduction only with
express consent), the Stadtgemeinde Ferlach / Wasserwerk and the Stadtgemeinde Pressbaum /
EVN Wasser `not stated` (generic clause submitting use to copyright law, no permission), and
the NÖ Wasserbuch `not stated` (already in the file). `AT/reuse.csv` has 163 rows and covers
every `found` and `needs check` row's source name; the validator's split is 328 `not checked`,
193 `not allowed`, 135 `not stated` and 3 `allowed with conditions`. The new `not allowed`
publishers are the municipality of Ebenthal in Kärnten and the Stadtgemeinde Zeltweg.


The fourteenth pass adds the 111 new rows' source, which is the same NÖ Wasserbuch
(`not stated`: the extract pages carry no licence or terms statement, like the Styrian and
Salzburg ones). `AT/reuse.csv` is unchanged and still covers every `found` and `needs check`
row's source name; the validator's split is now 328 `not checked`, 246 `not stated`,
193 `not allowed` and 3 `allowed with conditions` (the 111 new rows all point at one
already-recorded source, so the file gained no new terms to check).

The sixteenth pass adds the 165 new rows' two sources. The Tirol row
(`Amt der Tiroler Landesregierung, Wasserbuch (WIS Tirol), via data.tiris Wasserinformationen`)
is `allowed with conditions`: the data.tiris layer is **CC BY 4.0** with attribution "Land
Tirol - data.tirol.gv.at", while the WIS extract pages themselves state no terms. The
Salzburg row (`Amt der Salzburger Landesregierung, Wasserbuch (WIS Salzburg)`) is `not
stated`, like the Niederösterreich and Steiermark extracts. `AT/reuse.csv` has 168 rows and
covers every `found` and `needs check` row's source name; the validator's split is 328 `not
checked`, 249 `not stated`, 165 `allowed with conditions` and 193 `not allowed`.

## Merge warnings

* **Do not read `no source found` as "no supply".** The column means no
  municipality-specific statement was found.
* **All 1,397 found values are Groundwater.** No Austrian municipality was found whose
  public supply is majority surface water. Rivers and lakes are used for industry,
  hydropower and irrigation, not for drinking water; the Vienna and Innsbruck systems
  are karst springs, not surface water. **Six rows are `needs check`:** St. Johann in Tirol,
  where the only source found names a single spring of the municipal supply without a share,
  and Hermagor-Pressegger See, whose Kärnten water-right record lists a surface-water intake
  ("Entnahme Förolacher Stollen", "Typ: Fließgewässeranlage - Entnahme") beside 58 spring and
  well intakes and publishes no share (eighteenth pass), and Unterweißenbach, Altmünster,
  Ulrichsberg and Bad Leonfelden, whose Oberösterreich plant trees name a
  "Fließgewässeranlage - Entnahme" beside 5 to 50 springs and wells (nineteenth pass).
  Sankt Stefan ob
  Stainz is typed groundwater because four of its six suppliers publish spring
  intakes and no well, river or lake intake is documented for any of them (tenth pass).
* **The 95 Kärnten rows are plant records, not a supply census.** Each rests on the public
  WIS extract of the public supply plants standing in the municipality (their plant tree and
  the "Typ" of every intake), 65 of them on the municipality's own plant ("medium"), 30 on a
  cooperative's or an association's plant ("low", "utility-level" in `notes`). The register
  gives no share, so no row is `high`; plants without a recorded intake are named in `notes`,
  and three municipalities whose only plant is another town's plant stay open. `year` is 2026,
  the year the extract was read, not the year of the water right.
* **Seventeen rows of the eleventh pass are utility-level or plant-level, not measured
  shares:** Finkenstein (3 of 8 suppliers documented), St. Jakob im Rosental (2 of 2
  documented), Rum and Aldrans (IKB's indirect supply), Himberg (EVN plant), the three
  Raabtal and three Tatzmannsdorf municipalities (associations). The five NÖ Wasserbuch and
  two OÖ Landesrechnungshof rows are the municipality's own supply plant, so they are
  `medium`. All are marked in `notes`.
* **Three well fields sit in floodplains and could be read as bank filtration:**
  Braunau's Ranney well in the Lachforst, Schwechat's and Tulln's horizontal filter
  wells in the Donauauen, Stockerau's wells in the Stockerauer Au, and Korneuburg's
  Hofau wells. None of the pages says the river feeds the wells, and the NÖ Wasserbuch
  gives "Gewässer: Grundwasser" for Stockerau and Korneuburg, so they are typed
  groundwater. If the merge wants Ranney and horizontal filter wells counted as bank
  filtration, these are the rows to change.
* **`low` rows are utility/association-level.** If the merge wants originals only,
  filter `confidence in ('high','medium')` (387 rows). The `low` rows duplicate the
  national average's category, so dropping them loses no map colour.
* **Duplicated evidence is intentional:** the 66 Burgenland rows share one quote and
  one URL, the 41 older EVN rows share one, the 29 Triestingtal rows another, the 19
  "Wasserverband Südliches Burgenland" rows one, the 32 Vulkanland rows one, the 21
  LINZ AG rows one, the 5 Stockerau-area rows one, the 3 Ternitz-area rows one, the 2
  Hard/Fußach rows one. The 42 fourth-pass EVN rows share four district articles
  (Hollabrunn 22, Horn 9, Zwettl 5, Mödling 5) and the 11 Salzburg rows share one
  water-register extract. The 34 fifth-pass EVN rows share four plant pages (Bisamberg 16,
  Reisenberg 7, Drösing 7, Obersiebenbrunn 4). The 35 sixth-pass Mühlviertel rows share one
  member page and one origin page, and the 5 Bad Hall rows share one association page. They
  are not independent observations. The eighth pass adds four groups of that kind: the 4
  Eibiswald-Wies rows share one origin page, the 7 Eferding rows one, the 5 water-supply-plan
  rows one PDF, and the 2 Floing-Puch rows one quotation. The ninth pass adds five: the 21
  Leibnitzerfeld rows share one page, the 10 NÖ Wasserbuch rows share one water-right
  extract, the 5 Schneebergland rows share one association page, the 3 Grieskirchen rows
  one, and the 6 water-supply-plan rows (Safental 2, Köflach-Voitsberg 2, Weizberg-Jaritzberg
  2) two further sections of the same 2002 PDF. The tenth pass adds six: the 17 Mittleres
  Burgenland rows share one well-field table, the 18 Unteres Lafnitztal rows one Satzung,
  the 8 Lockenhaus, 8 Thermenland and 4 Stögersbachtal rows one data sheet each, and the 5
  Perg rows one Satzung.
* **The 21 Leibnitzerfeld rows and the 10 NÖ Wasserbuch rows are delivery lists, not
  shares.** The supplier and the water-right record name the municipalities (or their
  supply plants) that receive the water; neither says how much of a municipality's supply
  it is, and a local well or cooperative may add a share. Both sources' own water is
  groundwater (12 wells; "GR Grundwasser"). The four Zentralraum rows (Gralla, Wagna,
  Tillmitsch, Gabersdorf) are `medium` because the company supplies them to the end
  consumer; the rest are `low`.
* **The 3 Grieskirchen rows rest on a connection degree, not a full share.** The
  association supplies 96 % of Grieskirchen, 62 % of St. Georgen bei Grieskirchen and 70 %
  of Tollet from one spring and four wells; the rest of each municipality is on local
  cooperatives whose origin is not published.
* **The LINZ AG rows** rest on a waterworks-to-municipality assignment table, not on a
  share. "St. Florian" is listed only with the parts "Wambacher Berg" and
  "Betriebsgebiet Taunleiten"; the list's "Weißkirchen" is read as Weißkirchen an der
  Traun (Wels-Land).
* **The 35 Mühlviertel rows are a member list, not a share.** The association delivers to
  the municipal reservoir and the municipality distributes from there, so a local well may
  add a share. "Altenberg", "Haibach" and "Hagenberg" on its list are read as Altenberg bei
  Linz, Haibach im Mühlkreis and Hagenberg im Mühlkreis (the only LAU units with those
  names in the Mühlviertel). The 8 Teilmitglieder are not supplied and stay open.
* **`year` on EVN rows is the year of the district list or plant page** (2025 for Tulln,
  Waidhofen, Hollabrunn, Horn, Zwettl, Mödling and Obersiebenbrunn; 2026 for Drösing and
  Reisenberg; 2023 for Bisamberg; 2020 for Gänserndorf), not of EVN's source statement.
* **The Bisamberg row of the fifth pass cites an archived page.** EVN's live page
  `/home/wasser/aktuelles/nfa-bisamberg` returned 404 on 2026-12-10; the Internet Archive
  copy of 2026-02-13 is the `source_url`. If the merge prefers live URLs, those 16 rows
  should be dropped or re-sourced.
* **`low` EVN rows include partly supplied municipalities.** The district lists and the
  Obersiebenbrunn plant page mark municipalities as direct, indirect or partial; all three
  were typed, "on demand" ones were not. A municipality may also run its own wells, but
  both kinds are groundwater.
* **IDs** are GISCO LAU 2021 `LAU_ID` (5-digit Gemeindekennzahl, first digit =
  province). Names follow the shapefile, including "Weissenbach an der Triesting",
  "Sooß", "Sankt Andrä-Wördern", "Grafenbach-St. Valentin" and
  "Wimpassing im Schwarzatale".
* **Population** is `POP_2021` from GISCO, not a 2024/2025 figure.
* `current_category` and `current_value_type` are blank: no AT value existed in the
  pipeline before this file.
* **`water_body`, `water_body_lat`, `water_body_lon` are empty** — every value is
  groundwater.
* **One earlier quote was refreshed.** Klosterneuburg's page was re-worded since the first
  pass: it now reads "Mit 8 Brunnen, 15 Hochbehältern ... Selbst lange Trockenperioden
  halten die Brunnen, allesamt in den Augebieten gelegen, durch" instead of "Aus sieben
  Brunnen ... 99 %". Status, category and confidence are unchanged; only the quote and note
  follow the live page.
* **`AT/reuse.csv` is partial.** It records the sources newly used in the fourth and fifth
  passes; the sources behind the earlier `found` rows still need rows, and the validator
  prints warnings for them.
* **Five eighth-pass rows rest on the Land's water-supply plan of 2002** (Anger, Floing,
  Albersdorf-Prebuch, Mitterdorf an der Raab, Sankt Ruprecht an der Raab). The plan describes
  the associations' plants; springs and wells do not change, but the statement is old, so
  these rows are `low` and say so. Re-check them against a current association page if one
  appears. The ninth pass adds six rows of the same kind (Bad Waltersdorf, Hartberg,
  Maria Lankowitz, Rosental an der Kainach, Stiwoll, Sankt Bartholomä) and one `needs check`
  (Sankt Stefan ob Stainz). For Hartberg the plan's figures are those of the town's own
  Stadtwerke (18 springs, 6 artesian and 4 pumped wells), not of the Safental association,
  of which the town is also a member.
* **Two eighth-pass rows are regional rather than municipal statements:**
  Ebreichsdorf (the NÖ Wasserbuch shows EVN groundwater delivered into the town's plant) and
  Purkersdorf (a press sentence about "all municipalities of the region"). Both are `low`,
  both say "utility-level", and neither should be read as a measured share.
* **The Vulkanland count stays 32 rows** after the eighth pass (30 + Bad Radkersburg and
  Mettersdorf am Saßbach); Fürstenfeld is also a member but is typed from its own waterworks,
  not from the association, so it is not part of that duplicated group.
* **The twelfth pass's four rows are the municipality's own plant**, not a supplier list:
  Landeck from the waterworks' account of its 14 springs and one horizontal filter well,
  Jenbach and Gratkorn from their published drinking-water inspection reports (spring
  sources by name and wells I-III), Hörbranz from its own "Wasserversorgung" page. None of
  them gives a percentage; Landeck's figures are annual volumes (about 62 % springs).
* **The fourteenth pass's 111 rows are plant records, not a supply census.** 70 of them rest
  on the municipality's own supply plant ("Typ: Versorgungsanlage - Trinkwasser") with an
  explicit "Gewässer: Grundwasser"/"Quellen", 41 on water delivered from another plant named
  in a groundwater plant's "liefert Wasser an" list (all 41 say "utility-level"). The register
  is a water-right record: it shows the permitted intakes of a plant, not how much of a
  municipality's tap water comes from each, so no row carries a share and none is `high`.
* **Krumbach exists twice in the LAU list** (Niederösterreich 32315 and Vorarlberg 80221).
  `scripts/build_at.py` now resolves an evidence entry by `lau_id` when its name is not unique: the NÖ
  Krumbach is typed from its plant ("WVA MGde Krumbach WB-3397", "Gewässer: Grundwasser, /
  Quellen"), the Vorarlberg one stays `no source found`. Any future row for a duplicated name
  must pass its `lau_id` the same way.
* **This pass is small because web search failed, not because the towns have no source.**
  From about the middle of the session every search endpoint used here answered with a bot
  challenge or an error, so the NÖ Wasserbuch extract-by-search route and the routine
  "<municipality> Wasserwerk" search could not be run. The page-by-page negatives for
  Altmünster, Engerwitzdorf, Neulengbach, Straßwalchen, Wattens, Absam, Reutte, Axams,
  Traismauer and Pressbaum are in `AT/leads.md`; a later pass with a working search engine
  should re-try them, and should try the NÖ extracts and `wis.tirol.gv.at` again.
* **The sixteenth pass's 165 rows are plant records, not a supply census.** Each rests on the
  water right of the municipality's own supply plant (the reservoir, "HB Halbeis, Teil von:
  VZ Halbeis (3/3115 WVA Vögelsberg)") and the intake plants listed on that page, not on a
  measured share. 161 are `medium` — the water right is held by the municipality itself
  ("Versorgungsanlage - Trinkwasser für eine Gemeinde", Berechtigter "Marktgemeinde
  Wattens") — and 4 are `low` (utility-level: the Greek-style cooperatives' rights,
  "Wassergenossenschaft …"). A cooperative or a second plant may add water, and the register
  gives no percentage, so no row is `high`.
* **Tirol's 162 rows type the plant, not the municipality's whole supply.** A municipality
  with several networks was typed only because **every** intake found resolved to groundwater.
  Farm, estate, alpine-club and ski-lift water rights ("Versorgungsanlage - Trinkwasser für
  Private", Berechtigter a person, an Alpenverein or a lift company) were excluded: a
  municipality whose only reachable right is of that kind stays open (Axams and Kematen in
  Tirol are examples), and it is why 102 of Tirol's 279 municipalities are still
  `no source found` after the pass. No surface-water intake was found anywhere in
  the two registers, which is consistent with the file's picture: Austria has no surface-water
  row.
* **The Salzburg component is exhausted at 70 plants.** The register has no index by
  municipality, so the other Salzburg municipalities still need a seed id; the three typed
  ones came from the Wasserverband Salzburger Becken branch.
* **`year` on the new rows is 2026** (the register's extract as read on 2026-12-14), not the
  year of the water right, which is often much older (Wattens' right is from 1989).
* **The Tirol evidence comes through a CC BY 4.0 open-data layer.** The data.tiris layer was
  used only to find the plant ids; the category rests on the WIS extract quoted in each
  `source_url`.

## Seventeenth pass, 2026-12-14 (146 more rows)

This pass took the sixteenth pass's two routes further and added a third.

**Tirol, 64 rows.** The first harvest had only looked at the layer's reservoirs and at
springs/wells whose *name* contains "WVA", and its operator check accepted only water rights
"für eine Gemeinde", so it stopped at 162 rows. Two gaps were closed:

* `AT/wis_verify.py` now also accepts "Versorgungsanlage - Trinkwasser **für eine
  Wassergenossenschaft**". A cooperative is a public drinking-water supply (the register's
  own category, `Sparte` "Trinkwasserversorgungsanlage"), unlike "für Private", "für
  Einzelne" and "für einen Betrieb", which stay excluded. 70 of the 1,056 water rights read
  are cooperatives.
* `AT/tirol_harvest2.py` reads every plant of the open municipality that can carry a supply
  right — `Grundwasserentnahme` wells, springs, reservoirs — and takes the well or spring
  itself as the intake when its extract names the water right it belongs to ("Teil von: VZ
  Dorf (3/469 WVA Kolsass)") and that right names the municipality. 2,157 extracts for 261
  municipalities.

All 64 new rows are groundwater, 44 `medium` (municipal water right) and 20 `low`
(cooperative, utility-level). They close most of the remaining Tyrolean small towns, e.g.
Jerzens, Längenfeld, Axams, Navis, Fieberbrunn, Mayrhofen, Tux and Zell am Ziller.

**Salzburg, 82 rows.** The register has no index by municipality, but the Land Salzburg
publishes its supply areas as open data:
[Wasserversorgungsgebiete Land Salzburg](https://service.salzburg.gv.at/ogd/client/showDetail/6a7b2b6a-48ab-4256-a3eb-accb331e0af1)
(CC BY 4.0, OGD portal of the Land). Every polygon is one supply plant, with its WIS
`ANL_ID` and its annual output to the network (`VRS_AGV_J`, m³/a). `AT/sb_rows.py` assigns
each polygon to the municipality it lies in (geopandas join with the GISCO LAU 2021 layer),
reads the public WIS extract of the plant and weights it by its share of the municipality's
published volume; a municipality takes a kind only when resolved plants of that kind carry
more than 50 % of the volume. 84 rows (82 new), 62 `medium` and 22 `low`, all groundwater;
the largest are Bad Gastein, Bad Hofgastein, Abtenau, Straßwalchen, Oberndorf, Radstadt and
Saalfelden's neighbours. 14 municipalities stay open: their supply plants list no intake
inline (`TWA GD Ebenau`, `TWA GD Plainfeld`) or the volumes of the plants with a kind stay
below half (`Tamsweg`, `Bruck an der Großglocknerstraße`, `Krimml` — private hut and alpine
works dominate the volume).

**Reuse.** The Salzburg OGD layer is CC BY 4.0; the WIS extract pages carry no licence
statement, as for the other provinces (see `AT/reuse.csv`).

## Eighteenth pass: reuse

Two rows were added to `AT/reuse.csv`. The Kärnten source
(`Amt der Kärntner Landesregierung, Wasserbuch (WIS Kärnten), via KAGIS Wasserbuch
MapServer`) is `not stated`: the ArcGIS layer metadata names neither a licence nor terms
(`copyrightText` empty) and the public WIS extract pages carry no licence or terms statement,
so the 95 Kärnten rows are treated like the Niederösterreich, Salzburg and Steiermark extract
rows. The Engerwitzdorf source (`Gemeinde Engerwitzdorf / MeinBezirk Urfahr-Umgebung`) is
`not stated` (the MeinBezirk imprint grants no reuse permission). The Melk and Ybbs rows rest
on the already-recorded NÖ Wasserbuch row (`not stated`). The validator's split after this
pass: 328 `not checked`, 311 `allowed with conditions`, 252 `not stated`, 193 `not allowed`;
no `found` row's source name is missing from `AT/reuse.csv`.

## Nineteenth pass, 2026-12-14 (217 more rows, four `needs check`)

The brief named Oberösterreich (346 open), Niederösterreich (244), Steiermark (149) and
Vorarlberg (79). The pass found a new door into two of those registers and one into the
Oberösterreich cooperatives; Niederösterreich and Vorarlberg stayed closed.

**The way in: the provincial map portals' own APIs.** Burgenland's "Geodaten Burgenland" and
Oberösterreich's DORIS are both webgis-cloud viewers. Their map pages hand the signing key
(HMAC) to every browser, so the layer queries the browser makes can be made from a script:
each returns the register's plants as points with their id and their public extract link. The
public extracts are the same ASP.NET page as the Niederösterreich, Salzburg, Tirol and
Kärnten ones, and they print the holder, the "Lage: Gde" (the 5-digit Gemeindekennzahl) and
the plant tree with the type of every intake. This is the Kärnten route of the eighteenth
pass, applied twice more.

**Oberösterreich, 166 rows (`AT/ooe_rows.py`).** DORIS serves the water book as
"Anlage\Anlagen Wasserbuch" (every plant) and "Anlage\Trinkwasseranlagen (Wasserbuch)" (the
drinking-water plants). One query answers at most 20 000 sub-plants, so the two layers gave
two slices of the register; from them the plants whose name carries an open municipality's
name were read (532 extracts for 312 municipalities).
`https://e-gov.ooe.gv.at/wiswb2/wbo_wb_auszug.aspx?ANL_ID=…` answers without the
"Wasserbuch-Postzahl" that the eighteenth pass recorded as a gate. Reading rules: the plant
must be a "Versorgungsanlage - Trinkwasser", stand in the municipality (`Lage: Gde` = LAU id)
and be held by a public supply (Gemeinde, Stadtgemeinde, Marktgemeinde, Wassergenossenschaft,
Wasserverband, Stadtwerke); springs (`Quelle`, `Quellschacht`, `Quellsammelschacht`) and wells
(`Bohrbrunnen`, `Schachtbrunnen`, `Schlagbrunnen`) are groundwater. 126 rows are `medium`
(the municipality's own plant), 36 `low` (a cooperative's or association's plant, utility-level)
and 4 `needs check`. **A subtype matters: "Fließgewässeranlage - Einleitung" is a discharge
into the river, not an abstraction** — reading every "Fließgewässeranlage" as surface water
first produced six false `needs check` rows, which the corrected classifier removed.

**Oberösterreich, 73 rows from the water cooperatives (`AT/ooe_wg_rows.py`).** The eighteenth
pass recorded that `ooewasser.at` publishes no index of its cooperative pages; its SEO sitemap
does (`/api/seositemap/sitemap.xml?sitelang=de`, 307 pages). Each page gives the cooperative's
`Gemeinde` and an "Anlagenbeschreibung" that many fill with their intake ("4 Quellen in 2
Quellgruppen", "Bohrbrunnen 70 m"). 73 rows, all `low` and utility-level: a cooperative is one
supplier among the municipality's suppliers and the portal publishes no share. A page whose
slug the sitemap no longer lists is dropped rather than cited (one page had been renamed).

**Burgenland, 25 rows (`AT/bgld_rows.py`).** The map's `wis@geodaten:versorgungsanlagen`
query returns 781 plants (521 "Trinkwasser", 754 in operation). The extract's operator
category is worded "Trinkwasserversorgung **einer** Gemeinde / für eine Genossenschaft / für
einen Verband", so the public-supply test is a category that starts with
"Trinkwasserversorgung" and names a Gemeinde, Genossenschaft, Verband or Gemeinschaften
(the operational, single-user, fire-fighting and irrigation categories are dropped). 25 rows,
13 `medium` (the municipality's own plant) and 12 `low`; 11 of them were already typed from
another source, so Burgenland gains 14. The pass read the plants whose name carries the open
municipality, not the whole register.

**What still did not open** (recorded with URLs in `AT/leads.md`):

* **Niederösterreich (244 open):** unchanged. The fourteenth pass exhausted the reachable
  component of the plant graph and the clean data sits behind a registration at
  `geoshop.noel.gv.at`. New seed ids are still the way on.
* **Steiermark (149 open):** the ArcGIS service tree of the province
  (`gis.stmk.gv.at/arcgis/rest/services`, folders `OGD`, `wsa`, `Services`, `INSPIRE`,
  `Utilities`) holds terrain, climate, geology, broadband, orthophoto and traffic services —
  no water-supply plant layer with a plant id — so a seed `ANL_ID` per municipality is still
  missing.
* **Vorarlberg (79 open):** the VOGIS WFS (467 feature types) was re-read: the water layers
  are groundwater bodies, protection zones and `hs_versorgungsgebiet`, which is the
  **electricity** supply area. VOWIS stays behind its web application firewall.
* **Oberösterreich, 139 municipalities stay open.** DORIS serves at most 20 000 sub-plants per
  query and the register is larger, so some municipalities' plants are in the slices that
  were not read; others (e.g. Stadl-Paura, Sattledt, Pichl bei Wels) have no public plant
  carrying their name in the slice, and a few have plants whose tree lists no intake.

**Merge warnings for this pass.** The 166 OÖ and 25 Burgenland rows are plant records, not a
supply census: the register shows the permitted intakes and gives no share, so none is
`high`. The 73 cooperative rows rest on the cooperative's own account of its plant and on the
`Gemeinde` field of its portal page — a cooperative can serve a village of a neighbouring
municipality, so those rows are the weakest in the file and are marked utility-level. The
four new `needs check` rows (Unterweißenbach, Altmünster, Ulrichsberg, Bad Leonfelden) each
have a genuine surface-water abstraction beside their springs and wells. The DORIS map
declares CC BY 4.0 with the attribution "Datenquelle: Land Oberösterreich - DORIS"; the
Burgenland Wasserportal and `ooewasser.at` forbid reuse without written permission
(`AT/reuse.csv`).

## Nineteenth pass: reuse

Three sources were added to `AT/reuse.csv` (it now covers every `found` row's source name):

* **Oberösterreich Wasserbuch (DORIS)** — `allowed with conditions`, CC BY 4.0: the DORIS map
  page states "Nutzung mit Namensangabe (CC BY 4.0): Zitat: „Datenquelle: Land Oberösterreich
  - DORIS“" and asks for DORIS as a clickable link. The single WIS extract pages carry no
  licence of their own, so the map's CC BY 4.0 is what is recorded; attribute
  "Land Oberösterreich - DORIS" when published. 166 rows.
* **Burgenland Wasserbuch (Geodaten Burgenland)** — `not allowed`: the Wasserportal's imprint
  says "Jede Nutzung bzw. Weiterverwendung von Inhalten … außerhalb der Internetseiten des
  Landes Burgenland … bedarf ausnahmslos der schriftlichen Genehmigung des Medieninhabers."
  25 rows.
* **OÖ Wasser, Wassergenossenschaften online (ooewasser.at)** — `not allowed`: the OÖ WASSER
  imprint forbids every reuse outside its pages without written permission. 73 rows.

The validator's split after this pass: 473 `allowed with conditions`, 348 `not stated`,
328 `not checked`, 248 `not allowed`; no `found` row's source name is missing from the file.
