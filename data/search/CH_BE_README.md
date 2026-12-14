# Kanton Bern / Canton de Berne (CH-BE) — main drinking-water source per municipality

Output: `data/search/CH_BE.csv` — **340 rows**, one per Bern municipality (Politische Gemeinde / commune
politique). The canton has 335 municipalities after the mergers of 2022–2023; the extra 5 are LAU 2021 units that
were merged afterwards and are still in the GISCO layer (see "Merge warnings").

Build: `python3 data/search/CH_BE/make_csv.py`, from the files in `data/search/CH_BE/` (below).

## Counts

| Status | Rows | Population (POP_2021) |
|---|---|---|
| found | 182 | 862,497 |
| needs check | 0 | — |
| no source found | 158 | 169,544 |
| **total** | **340** | **1,032,041** |

**Sourced population: 84%** of the canton's population (target about 80%). The first pass (2026-12-13) reached
100 rows; the second pass (2026-12-14) added 82, 156,793 people, without changing a single row of the first pass.

| found_category | Rows |
|---|---|
| Groundwater | 178 |
| Surface water | 2 (Biel/Bienne, Nidau — lake water) |
| Mixed | 2 (Twann-Tüscherz, and one 2021 row) |
| blank (no source found) | 158 |

| Confidence | Rows |
|---|---|
| high | 99 |
| medium | 12 |
| low | 71 (41 trinkwasser.ch group-area readings + 24 earlier utility-level + the 6 trinkwasser.ch reservoir areas of the WVRB) |
| blank | 158 |

Where the 182 `found` rows come from:

| Evidence | Rows | What it is |
|---|---|---|
| already in `data/places_ch_communes.csv` (trinkwasser.ch) | 55 | the maintainer's existing originals, **carried over unchanged, not re-researched**; `current_category`/`current_value_type` are filled from that file. The dead URL was replaced by the supply area's current page, which shows the same shares. |
| trinkwasser.ch supply-area pages read for this file | 10 | Bern supply areas that `scripts/build_ch.py` did not use (areas whose point falls in a different municipality — six of them are WVRB reservoirs, marked utility-level and `low` — plus areas published after that extraction) |
| utility and municipality statements opened by hand (first pass) | 35 | `findings.csv` (`findings.py`), 24 of them utility-level |
| **second pass: trinkwasser.ch areas attributed through their catchment area** | 41 | `findings2.csv` (`build_findings2.py`), all utility-level and `low` |
| **second pass: per-municipality statements opened by hand** | 41 | `findings2.csv`: 17 WGB member sheets (`read_wgb.py`) + 24 commune/utility pages |


## Main datasets

| Dataset | URL | Unit | What it gives |
|---|---|---|---|
| trinkwasser.ch (SVGW) map + one page per supply area | https://trinkwasser.ch/de/karte | supply area | **Supply**: the supplier's own shares of Quellwasser / Grundwasser / Seewasser / zugekauftes Wasser under "Herkunft und Aufbereitung des Wassers", plus the field **"Einzugsgebiet"** (the municipalities the area supplies) and the PLZ served. Only 113 area points fall in Kanton Bern, but the catchment area field extends each of them to its whole group network — see the second pass row below. |
| Kanton Bern AWA — "Öffentliche Wasserversorgungen im Kanton Bern" (19.12.2019) | https://www.bvd.be.ch/content/dam/bvd/dokumente/de/awa/wasser/wasserversorgung/chlorothalonil/liste-der-wasserversorgungen-des-kantons-bern.pdf | supply | **Index only** (no source type): 349 supplies with name, address, PLZ, place and the utility's own website, used to find the right page per municipality (`awa_supplies_ch_be.csv`). |
| Kanton Bern AWA — Grundwasserschutz | https://www.bvd.be.ch/de/start/themen/wasser/gewaesserschutz/grundwasserschutz.html | canton | Cantonal context, **not used in a row**: "Im Kanton Bern werden 96% des Trinkwassers aus dem Grundwasser (inkl. Quellen) gewonnen" [96% of Bern's drinking water comes from groundwater, springs included]. |
| Kanton Bern — Gewässerschutzkarte | https://opendata.swiss/de/dataset/gewasserschutzkarte2 | polygon / point | Water-protection zones and the locations of the public groundwater and spring intakes. Not used: it says where water is abstracted, not which municipality is supplied (that would be a buffer). |
| Energie Wasser Bern (ewb) | https://www.ewb.ch/angebot/aues-fuer-baern/wasserversorgung/wasserqualitaet.php | city of Bern | "Aus Quellen 0% / Aus Grundwasser 100%" — the city of Bern row. |
| Wasserverbund Region Bern AG (WVRB) — Versorgungsgebiet | https://www.wvrb.ch/ueber-uns/versorgungsgebiet | 20 municipalities + ewb | Names the municipalities it supplies; its water is groundwater from five/six well fields in the Aare and Emmental valleys (`wvrb.ch/unser-wasser/dargebot-und-nachfrage`). Applied utility-level to 13 municipalities. |
| Wasserverbund Kiesental (WAKI) | https://www.waki.ch/ | Konolfingen + Kiesental | "2 Grundwasserfassungen, 4 Quellgebiete" — no surface water. Member municipalities on `waki.ch/geschichte/`. 9 rows, utility-level. |
| Energie Thun AG / WARET | https://energiethun.ch/privatkunden/wasser | Thun | "25 Prozent aus Quellen und 75 Prozent aus Grundwasser". |
| Industrielle Betriebe Interlaken (IBI) | https://www.ibi.ch/angebote-produkte/wasser/trinkwasserqualitaet | Interlaken, Matten, Unterseen | "98 % aus Quellen im Saxettal, die restlichen Mengen ... im Grundwasserpumpwerk Matten". |
| NetZulg (Steffisburg) | https://www.netzulg.ch/wasser | Steffisburg | "Steffisburger Trinkwasser stammt aus den Grundwasserpumpwerken Burgergut und Amerikaegge". |

Other pages used one by one: Münsingen (`inframuensingen.ch`), Urtenen-Schönbühl, Saanen (2025 quality notice),
Schwarzenburg, Sumiswald, Port (EWV, buys from the Seeland supply at Gimmiz), Ins (WAGROM volumes), Adelboden (LWA),
Konolfingen (WAKI). Every URL is in the `source_url` column of the CSV and in `findings.csv`.

### Second pass (2026-12-14) — what closed the gap from 68% to 84%

| Source | URL | Unit | What it gave |
|---|---|---|---|
| **trinkwasser.ch area page, field "Einzugsgebiet"** | e.g. https://trinkwasser.ch/de/versorger/804/seelandische-wasserversorgung-swg/3327/seeland-swg-worben | supply area → its municipalities | Each area page names the municipalities it supplies. Reading that instead of the network point turned one area into 19 communes (SWG Worben, groundwater 100 %), one into 10 (Emmental Trinkwasser, spring 95 %/ground 5 %), three WUL pressure zones into 6, Evolon's Aarberg/Lyss areas into 4, plus Laupen and WV Zulgtal. **41 rows**, all utility-level and `low`. `read_trinkwasser_einzugsgebiet.py` → `trinkwasser_einzugsgebiete.csv`. |
| **Wasserversorgung Gemeindeverband Blattenheid (WGB)** | https://www.blattenheid.ch/wasserqualitaet-gemeinden/ | one .docx per member municipality | The WGB publishes a separate "Information zum Trinkwasser" sheet per commune, i.e. the commune's own TBDV Art. 5 notice, with its own percentages ("91.0 Quellen Blattenheid, Blumenstein / 9.0 Grundwasser Amerikaegge, Uetendorf"). 18 communes (17 of them empty until now), 24,723 people, `high`. `read_wgb.py` → `wgb_trinkwasser.csv`. |
| TLN Aqua AG (Twann-Tüscherz, Ligerz, La Neuveville) | https://tln-aqua.ch/wasser/ | per village | "Twann – Ligerz: 100% … aus der Quellfassung Brunnmüli", "Tüscherz – Alfermée: 100% … aus der Wasserversorgung Energie Service Biel/Bienne" (lake water, so Twann-Tüscherz is `Mixed`), "La Neuveville: 100% … aus dem Grundwasser „Prés de La Tour“". |
| Wasserversorgung Brandis AG (Lützelflüh + Rüegsau) | https://www.wvbrandisag.ch/ | two communes | "Wir versorgen die Gemeinden Lützelflüh und Rüegsau" from the "Grundwasserpumpwerk Schlossberg"; no share, so utility-level and `medium`. |
| Commune de Tramelan — SDE | https://www.tramelan.ch/services/energies-et-r%C3%A9seaux/eau-potable-sde.html | Tramelan | "Origine de l'eau: Captages «Moulin brûlé» «Gare» «Beunez» + Appoint par le SEF"; the 2026 notice adds "25 % … par le biais de ses propres sources, le solde est fourni par le SEF", whose resource its analysis table calls "Nappe". |
| Commune and utility pages of 20 further municipalities | see `source_url` in `findings2.csv` | one municipality each | Langnau i. E. (own TBDV notice, PDF), Frutigen (WVG, three pressure zones), Saint-Imier (STSI), Madiswil, Zweisimmen, Oberburg (70/30), Wimmis, Rüeggisberg, Guggisberg, Melchnau, Trubschachen (55/45), Eriswil, Trub, Leissigen, Burgistein (80/20), Münchenwiler, Thörigen, Heimenhausen (WV Oenz). |

## Helper files and scripts (`data/search/CH_BE/`)

| File | What it does |
|---|---|
| `scripts/build_municipalities.py` → `municipalities.csv` | spatial join: GISCO LAU 2021 units (`CNTR_CODE = CH`) against the swisstopo cantonal boundary of Bern (api3.geo.admin.ch, layer `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill`, feature 2). A unit belongs to Bern when its representative point is inside the canton polygon or more than half of its area is. 344 units → 340 after dropping the 4 lake units (Brienzersee, Thunersee, Bielersee (BE), Lac de Neuchâtel (BE)) which have no population and no commune. |
| `parse_awa_list.py` → `awa_supplies_ch_be.csv` | the canton's supply list (PDF, `pdftotext -layout`) as a table: supply, PLZ, place, website. |
| `read_trinkwasser.py` → `trinkwasser_areas_be.csv` | reads the map JSON of trinkwasser.ch and the "Herkunft" block of every supply-area page inside the canton (113 pages). |
| `read_trinkwasser_einzugsgebiet.py` → `trinkwasser_einzugsgebiete.csv` | **second pass**: the same pages, but parsing the "Einzugsgebiet" and "PLZ-Gebiet" fields and the year of the reading, so an area can be attributed to every municipality it serves (`--all` reads the whole map, 1,154 areas). |
| `read_wgb.py` → `wgb_trinkwasser.csv` | **second pass**: unzips the WGB per-municipality .docx sheets and reads their "Anteil in % | Herkunft" table. |
| `build_findings2.py` → `findings2.csv` | **second pass**: the curated commune→area attribution table (with the cross-canton name collisions removed) plus the 24 hand-read statements, in the `findings.csv` columns. |
| `append_reuse.py` | appends the reuse rows of the second pass to `data/search/CH/reuse.csv` (one per `source_name`). |
| `verify_carried_bern.py` → `carried_bern.csv` | re-checks the 57 Bern rows of `data/places_ch_communes.csv`: their trinkwasser.ch URLs were written in an older URL scheme and now return 404, so the current page of the same supply area is looked up and its shares compared with the evidence. 55 of 57 matched and give the same category (a few shares moved by a percentage point where the supplier updated
its figures, e.g. Wiedlisbach spring 100%→99%/ground 1%); the categories are unchanged in all 55. |
| `findings.py` → `findings.csv` | the statements opened by hand, with the quote and the URL. |
| `make_csv.py` → `../CH_BE.csv` | assembles the file. `findings2.csv` is consulted last, and only for municipalities that are still empty, so every row of the first pass is byte-identical. |
| `dig_page.py`, `dig_links.py`, `scan_municipal.py`, `scan_sitemap.py`, `check_terms.py`, `crawl_utilities.py`, `fetch_municipal_sites.py` | discovery helpers (fetch a page and keep the sentences about the origin; list a site's water links; follow a site's `sitemap.xml` when the navigation is JavaScript-only; read an Impressum). They write only to `/tmp/opencode/`; no page is committed. |

Downloaded pages, the AWA PDF and the trinkwasser.ch map HTML are **not** committed.

## What was not searched

158 municipalities (169,544 people, 16% of the canton) are `no source found` with `notes = "not searched (time box)"`.
They are the smaller places; the largest of them are Huttwil (5,004), Pieterlen (4,651), Moosseedorf (4,130),
Valbirse (4,012), Tavannes (3,570), Hasle bei Burgdorf (3,326), Grossaffoltern (3,031), Mühleberg (3,013),
Wilderswil (2,669), Lauperswil (2,664), Signau (2,624), Ringgenberg (2,574), Rapperswil (BE) (2,560), Meikirch and
Eggiwil (2,473 each), Krauchthal (2,401), Rüderswil (2,392), Reconvilier (2,344), Lenk (2,324), Wangen an der Aare (2,321).

What the second pass showed about the remainder:

- **Huttwil, Pieterlen, Moosseedorf, Valbirse, Tavannes, Hasle, Mühleberg** — a home-page crawl finds no water link
  (JavaScript navigation), their `sitemap.xml` lists no water page, and the commune pages that do exist give quality
  and hardness but no origin. Huttwil is the clearest case: the local radio reports that the town "wird nur von einer
  Trinkwasserfassung gespeist … Pumpwerk im Huttwilwald", but neither huttwil.ch nor the cantonal index states the kind,
  so no row was written.
- **Moosseedorf** is fed partly by Urtenen-Schönbühl ("Dorf Urtenen-Schönbühl und Teile von Moosseedorf im Gebiet
  Sand"), but that area publishes no shares, so it stays empty.
- **Tavannes and the Vallée de Tavannes** — the canton's 1974–76 hydrogeological report names the springs, but it is an
  abstraction study, not a supply statement; not used.
- Three pages that loaded on 2026-12-13 (Urtenen-Schönbühl, Saanen, Sumiswald) returned connection resets on re-check;
  their `notes` say so and the quotes come from the loaded copy. **trinkwasser.ch itself stopped answering this machine
  at about 12:00 on 2026-12-14** (after ~370 area pages had been read); the second-pass quotes come from the pages
  loaded that morning, and the rows say so.

What would close the rest: the per-municipality "Information über die Qualität des Trinkwassers" notices (TBDV Art. 5)
of the remaining 158 communes — the WGB sheets show that a joint board often publishes one per member commune — and the
utility pages of the smaller supplies listed in `awa_supplies_ch_be.csv`.

## Merge warnings

- **71 rows are `low`, 41 of them new.** The 41 new ones are trinkwasser.ch **group-supply readings** attributed
  through the area's catchment area (SWG Worben 19, Emmental Trinkwasser 10, WUL 6, Evolon 4, Laupen 1, WV Zulgtal 1):
  the supplier's own reading for the whole network, which the page says supplies those municipalities. The water of
  the municipality does come from that network, but no reading is published for it alone — a commune that buys from a
  neighbour inside an otherwise groundwater network can be wrong. The 30 earlier `low` rows are unchanged: the
  Wasserverbund Region Bern (13), the Wasserverbund Kiesental (9), WAGROM for Ins, Konolfingen, and the six
  trinkwasser.ch reservoir areas of the WVRB (Köniz, Ittigen, Ostermundigen, Muri, Worb, Wohlen) placed in the
  municipality that contains the reservoir.
- **Six more rows are `medium`** (Lützelflüh, Rüegsau, Heimenhausen, Twann-Tüscherz, Guggisberg, Tramelan): the name
  of the intake is published but no share, or the share moves with the weather.
- **The commune→area attribution is curated, not automatic.** Municipality names collide across cantons: Arni (BE)
  matched the Zürich "Bezirk Affoltern" area, Scheuren (BE) the Maur ZH area, Graben (BE) the Grimmialp area, Seehof
  the Emmen LU one, Walterswil (BE) the Sihlbrugg one. Those five were dropped by hand; anyone extending the table
  must keep checking.
- **The rows from `data/places_ch_communes.csv` duplicate the map's existing value.** 55 Bern municipalities already
  have a trinkwasser.ch original; they are repeated here with the same category and the same evidence, marked as
  carried over, so that the file covers every municipality. The maintainer may drop them from the merge.
- **The trinkwasser.ch URLs in `data/places_ch_communes.csv` are dead** (the site moved to
  `.../versorger/<supplier>/<slug>/<reading>/<area-slug>`). 55 of the 57 Bern rows now carry a working URL with the
  same shares; `CH0573` Brienz ("Wasserversorgung Brienz, obere Druckzone") has no current page with that name and
  keeps the old URL. This affects the whole 514-row national file, not only Bern.
- **5 of the 340 rows are former municipalities.** The GISCO LAU 2021 layer still has units that Bern merged into a
  neighbour after 2021 (the canton has 335 municipalities today), e.g. Mötschwil, Deisswil bei Münchenbuchsee,
  Romont (BE), Zwieselberg and Willadingen — each is tiny and all five are `no source found`. They keep their LAU row
  because the schema asks for one row per LAU unit; the maintainer may want to drop or merge them.
- **The 4 LAU lake units are left out** on purpose (Brienzersee, Thunersee, Bielersee (BE), Lac de Neuchâtel (BE)):
  they are water surfaces with no population, not municipalities, so the file has 340 rows for 344 cantonal LAU units.
- `population` is POP_2021 from the GISCO LAU 2021 list, not the municipality's current figure.
- **Springs are counted as Groundwater** throughout (Münsingen, Urtenen-Schönbühl, Saanen, IBI/Interlaken, LWA
  Adelboden, the trinkwasser.ch shares where spring + ground are summed, and the whole WGB network, whose communes
  drink 85.6–91 % spring water and 9–14.4 % groundwater). This is why almost every Bern row is Groundwater: springs
  and wells are the only kinds the canton uses, and the one lake-water network is Biel's (which supplies Nidau and
  half of Twann-Tüscherz).
- No share, year or population was invented. Where a source gives only a list of intakes (WAKI, WVRB, the smaller
  commune pages) the evidence says so and the confidence is lowered. Two rows (`CH0573` and the areas with
  "bought in" ≥ 50%) are flagged in the notes rather than re-typed.

## Five rechecked `found` rows (2026-12-14)

| lau_id | municipality | category | URL re-opened | Quote re-read |
|---|---|---|---|---|
| CH0351 | Bern | Groundwater | https://www.ewb.ch/angebot/aues-fuer-baern/wasserversorgung/wasserqualitaet.php | "Herkunft des Wassers Aus Quellen 0% Aus Grundwasser 100%" and "Die Wasserversorgung Bern verteilt verschiedene Wasserzusammensetzungen aus den drei Fassungsgebieten Emmental, Kiesen und Belpau (Aaretal)." — still on the page |
| CH0942 | Thun | Groundwater | https://energiethun.ch/privatkunden/wasser | "Das Thuner Trinkwasser stammt zu rund 25 Prozent aus Quellen und zu 75 Prozent aus Grundwasser." — still on the page |
| CH0939 | Steffisburg | Groundwater | https://www.netzulg.ch/wasser | "Steffisburger Trinkwasser stammt aus den Grundwasserpumpwerken Burgergut und Amerikaegge." — still on the page |
| CH0944 | Uetendorf | Groundwater | https://www.blattenheid.ch/library/Uetendorf.docx | "Anteil in % / Herkunft: 91.0 Quellen Blattenheid, Blumenstein / 9.0 Grundwasser Amerikaegge, Uetendorf (WARET AG)" — sheet still served, date 19.8.2024 |
| CH0371 | Biel/Bienne | Surface water | https://trinkwasser.ch/de/versorger/735/energie-service-biel-esb/3240/biel | Quote re-read on the copy loaded earlier the same day: "Grundwasser 0%, Seewasser 100%". **The live page could not be re-opened**: trinkwasser.ch stopped answering this machine at about 12:00 on 2026-12-14 (also for the CH_ZH URLs), so the row is unchanged and this is the one recheck that rests on the same-day copy. |

## Reuse terms

`data/search/CH/reuse.csv`; the second pass appended 47 rows (one per `source_name`, `append_reuse.py`). Of the 182
`found` rows:

| reuse | rows | sources |
|---|---|---|
| not checked | 121 | the 55 carried trinkwasser.ch originals and the first-pass utility rows (their terms were never reviewed), plus the 17 WGB sheets (`blattenheid.ch` has no Impressum at the usual paths and no footer link to one) and four second-pass pages whose site has none |
| allowed with conditions | 41 | the 41 trinkwasser.ch group-area rows: the site's Impressum allows citing with a correct source reference and reserves all other rights |
| not stated | 13 | the 24 commune/utility pages whose Impressum opened but carries only an address and a liability disclaimer (or, for Tramelan and TLN, only an agency credit / a © line) |
| not allowed | 7 | Langnau i. E., Wimmis, Madiswil, Melchnau, Trubschachen, Leissigen, WV Oenz — each Impressum requires written consent for any reproduction; only the percentages and a short quote are stored |

The WGB `.docx` sheets are the one gap: no terms page was found for them, so their 17 rows are `not checked` and the
README of the third pass should revisit `blattenheid.ch` (the sheets are the communes' own legal TBDV notices, so the
obligation to inform the consumer argues for reuse, but that is an argument, not a licence).
