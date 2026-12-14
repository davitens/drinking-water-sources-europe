# Kanton Schwyz (CH-SZ) — drinking-water source search

Canton-level file for the Swiss dataset. `data/search/CH_SZ.csv` has **34 rows**, one per GISCO LAU 2021 unit inside
the canton: **30 political municipalities + 4 lake units** (Zugersee (SZ), Zürichsee (SZ), Sihlsee,
Vierwaldstättersee (SZ), all 0 inhabitants). Swiss LAU IDs (`CH0001`…) do not encode the canton, so the list was built
by geometry, not by an ID prefix.

## What is in the file

| Status | Rows | Population |
|---|---|---|
| `found` | 14 | 62,932 (39.2 % of the file's population) |
| `needs check` | 4 | 11,868 |
| `no source found` | 16 | 85,680 |
| of which: already has a trinkwasser.ch original (not re-researched) | 10 | 69,488 |
| of which: searched, nothing usable | 1 (Einsiedeln) | 16,106 |
| of which: not searched (time box) | 1 (Riemenstalden) | 86 |
| of which: lake area, no supply of its own | 4 | 0 |

| `found_category` | Rows | Population |
|---|---|---|
| Groundwater | 13 | 46,426 |
| Surface water | 1 | 16,506 |
| Mixed | 0 | 0 |

| `confidence` | Rows |
|---|---|
| high | 8 |
| medium | 5 |
| low | 1 (utility-level) |

**Population coverage.** `status = found` alone reaches 39 % of the file, because **10 of the 30 municipalities
already carry a trinkwasser.ch original** in `data/places_ch_communes.csv` (69,488 inhabitants) and were deliberately
not re-researched. Counting those existing originals together with this file's `found` rows, **82.5 % of the canton's
population (132,420 of 160,480) has a sourced value**; what is left is 4 `needs check` municipalities (Galgenen,
Wangen, Oberiberg, Alpthal), Einsiedeln and Riemenstalden. The validator's 39 % is therefore not the canton's coverage
— see merge warning 1.

## Municipality list

`data/search/CH_SZ/municipalities.csv` (34 rows), built by `scripts/build_municipalities.py`:

1. the official canton polygon of Schwyz (FSO canton 5, 908 km²) from the swisstopo layer
   `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` through the geo.admin.ch API;
2. the 2,242 Swiss LAU 2021 polygons of `data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp` (read-only, main checkout),
   reprojected to LV95, kept when their representative point falls inside the canton polygon;
3. area overlap as a check: the lowest share inside SZ is 97.0 % (one unit) and only a handful are below 98 %, so no
   unit is ambiguous.

Schwyz has no enclave and no odd lake boundary, so no special geometry handling was needed.

## Datasets and statements used

Every row was read on the live page (or the file) named in `source_url`; the wording is quoted and translated in
`evidence`.

| Source | URL | Applies to | Kind of evidence |
|---|---|---|---|
| trinkwasser.ch (SVGW), existing originals | https://www.trinkwasser.ch/karte | 10 municipalities (Schwyz, Küssnacht, Arth, Lachen, Wollerau, Altendorf, Rothenthurm, Sattel, Innerthal, Vorderthal) | supply: shares per supply area, already in `data/places_ch_communes.csv`; recorded in `current_*` only |
| Kanton Schwyz — RWVP innerer Kantonsteil, Technischer Bericht 2017 (PDF) | https://www.sz.ch/public/upload/assets/75179/Regionale_Wasserversorgungsplanung_RWVP_fuer_die_Gemeinden_Arth_Ingenbohl_Kuessnacht_Lauerz_Rothenthurm_Sattel_Schwyz_Steinen_Steinerberg.pdf?fp=3 | Ingenbohl, Steinen, Steinerberg, Lauerz | **share table**: "Anteile ca. [%] im Normalbetrieb" spring/ground/lake per supply — Ingenbohl 80/20/0, Steinen 100/0/0, Steinerberg 100/0/0, Lauerz 100/0/0 |
| Kanton Schwyz — RWVP Muotathal, Morschach, Illgau, Technischer Bericht 2018 (PDF) | https://www.sz.ch/public/upload/assets/75181/Regionale_Wasserversorgungsplanung_RWVP_fuer_die_Gemeinden_Muotathal_Morschach_Illgau.pdf?fp=4 | Muotathal, Morschach, Illgau | "Die Trinkwassergewinnung umfasst bei allen Gemeinden ausschliesslich Quellwasserfassungen (Q)"; Tabelle 1: 100 % Quellwasser each |
| Kanton Schwyz — RWVP Bezirke March und Höfe, Technischer Bericht 2015 (PDF) | https://www.sz.ch/public/upload/assets/75180/Regionale_Wasserversorgungsplanung_Bezirke_March_und_Hoefe_Technischer_Bericht.pdf?fp=3 | Freienbach, Schübelbach, Reichenburg, Tuggen (`found`), Wangen (`needs check`) | who supplies whom, and the works by type: the lake water works Appertweidli feeding Pfäffikon, the groundwater works of Schübelbach (Breitfeld, Haslen, Niederwies), Tuggen (Gugeli), the "Quellfassungen Reichenburg"; Pfäffikon's wells Hurden/Seefeld are emergency plant. **No share table** (balances are in scanned annexes) |
| Kanton Schwyz — RWVP Einsiedeln-Ybrig-Alpthal-Biberbrugg, Technischer Bericht 2016 (PDF) | https://www.sz.ch/public/upload/assets/75178/Regionale_Wasserversorgungsplanung_Einsiedeln_Ybrig_Alpthal_Biberbrugg_Technischer_Bericht.pdf?fp=4 | Oberiberg, Alpthal (`needs check`) | names the supplies (Oberiberg: WV Buoffen and WV Moos; Alpthal: WV Alpthal and the Brunni works) but gives no source kind or share |
| trinkwasser.ch — WV Unteriberg, supply area Unteriberg | https://trinkwasser.ch/de/versorger/1379/wv-unteriberg/2044/unteriberg | Unteriberg | **shares**: "Herkunft und Aufbereitung des Wassers: Quellwasser (90%) / Grundwasser (10%)" (2024) |
| trinkwasser.ch — Korporation Wollerau (Feusisberg/Wollerau/Wilen/Bäch) | https://trinkwasser.ch/de/versorger/698/korporation-wollerau/3623/gemeinden-feusisberg-wollerau-und-die-ortsteile-wilen-sowie-bach-der-gemeinde-freienbach | Feusisberg (`found`, utility-level) | **shares 2025**: "Quellwasser (30%) / Grundwasser (70%)"; supplier text: "Die Produktion besteht aus Quell- und Grundwasser (1/3 zu 2/3) … Die Wasserversorgung Wollerau bereitet kein Seewasser auf" |
| Bezirk Gersau — Wasser/Abwasser | https://www.gersau.ch/topics/verwaltung/infrastruktur/versorgung-entsorgung/wasser-abwasser | Gersau | "Das Wasser stammt hauptsächlich aus dem Grundwasserbrunnen Matt und Quellen oberhalb des Dorfes, Rämsy, Roteggi und Tschuoplis" |
| Gemeinde Galgenen — Gemeindewerke, Wasser | https://www.galgenen.ch/wasser | Galgenen (`needs check`) | "Wassergewinnung aus natürlichen Ressourcen und allfällig naturnaher Aufbereitung" — no intake named. Read on the Wayback copy of 2026-10-17 (live host unreachable) |

Leads checked before the municipality pass are in `data/search/CH/leads.md` (13 Schwyz leads added; the file now holds
124 checked leads for Switzerland as a whole).

## Canton-level figures (README only, never in a row)

- "Im Kanton Schwyz ist der Anteil sogar noch grösser, rund 95 % des Trinkwassers werden aus dem Grundwasser (Grund-
  und Quellwasser) gefördert." — Amt für Umwelt und Energie, Grundwasserschutz,
  https://www.sz.ch/verwaltung/umweltdepartement/amt-fuer-umwelt-und-energie/grund-und-trinkwasser/grundwasserschutz.html/8756-8758-8802-9447-9453-10709-10756
- "Die Trinkwassergewinnung umfasst bei allen Gemeinden Quellwasserfassungen (Q). Zusätzlich kommen in Arth, Ingenbohl,
  Rothenthurm und Schwyz Grundwasserfassungen (GWF) hinzu. Die Wasserversorgung Küssnacht verfügt als einzige Gemeinde
  über ein Seewasserwerk (SWW)." — RWVP innerer Kantonsteil 2017, § 6.
- "In den Urkantonen gibt es rund 570 Wasserversorgungen." — Laboratorium der Urkantone,
  https://laburk.ch/kantonschemiker/trink-dusch-badewasser/
- The March/Höfe report classes only four works as "Not-Anlage" (Lachen Auhof, Lachen Kölli, Pfäffikon Hurden) and
  records that the wells Seefeld (Pfäffikon) and Seestatt (Altendorf) lose their concession (2030 / 2027).
- The canton's "Wasserversorgungsatlas" sheets the reports cite (1:25,000, state Dec. 1999) are **not** published
  online; the canton mentions an "Aktualisierung Wasserversorgungsatlas" in an AfU newsletter archive only.

These are cantonal or regional figures and were **not** applied to any municipality.

## What was not searched, and what could not be reached

- **Einsiedeln (16,106)** — no source found. `einsiedeln.ch` answers **503 "Website momentan ausgelastet"** from this
  machine on 2026-12-10 (https and http, three user agents); no water page is archived (Wayback CDX for
  `www.einsiedeln.ch` from 2024 has no `wasser` URL); there is no trinkwasser.ch supply area for Einsiedeln, Euthal,
  Bennau, Gross or Willerzell and the cantonal reports give no share. This is the largest gap of the canton.
- **Riemenstalden (86)** — `riemenstalden.ch` does not answer (connection timeout) and no archived water page exists.
  `not searched (time box)`.
- **A whole hosting provider blocks this machine.** `freienbach.ch`, `schuebelbach.ch`, `galgenen.ch` (and
  `wangen-sz.ch`, `steinen.ch`, `ingenbohl.ch`) resolve to **195.65.10.x** and do not answer (TCP connect timeout over
  https; the text reader `r.jina.ai` times out as well), so they appear to serve Swiss addresses only. `galgenen.ch`
  could be read on its 2026-10-17 Wayback copy; for the others no archived water page exists. This is why Freienbach,
  Schübelbach, Galgenen and Wangen rest on the cantonal reports alone or stay `needs check`.
- **The cantonal groundwater/protection layers are the wrong level.** `data.sz.ch` (370 datasets, Opendatasoft) holds
  Grundwasserkarte, Grundwasserschutzzonen/-areale, Grundwassermessstellen, gespanntes Grundwasservorkommen and
  Fliessrichtung — intake and protection locations, not who is supplied. Matching them to a commune would be a buffer.
- **The drinking-water inspectorate has no origin data.** Laboratorium der Urkantone (UR/SZ/OW/NW) inspects plants and
  samples but publishes no source kind.
- **The March/Höfe water balances are scanned images.** Beilagen 8 of the 2015 report (volumes by source per supply)
  are picture pages; their numbers could not be extracted. Asking the AfU for the Excel behind them would type the
  remaining March/Höfe communes — a candidate for the "Needs a human" list.
- **Not re-searched on purpose:** the 10 municipalities whose trinkwasser.ch original is already in
  `data/places_ch_communes.csv` (Schwyz, Küssnacht, Arth, Lachen, Wollerau, Altendorf, Rothenthurm, Sattel, Innerthal,
  Vorderthal).

## Warnings for the merge

1. **Ten municipalities carry a trinkwasser.ch original and are marked `no source found`** with
   `current_category`/`current_value_type` and a note. They were not re-researched, as instructed; the merge must keep
   the existing original, otherwise 43 % of the canton's population loses its value. This is why the validator's
   "sourced population: 39 %" looks low (82.5 % with the originals).
2. **Eleven `found` rows rest on cantonal planning reports, not on utility readings** (4 from RWVP 2017, 3 from RWVP
   2018, 4 from RWVP 2015). They are official documents of the Amt für Umweltschutz, but the shares are "ca. [%] im
   Normalbetrieb" for 2016/2017 — treat them as a historical planning basis, not as a 2026 reading. Rows with a share
   table: Ingenbohl 80/20, Steinen, Steinerberg, Lauerz, Muotathal, Morschach, Illgau (100 % spring), high confidence.
3. **Four `found` rows have no share** and are set from the named intakes alone (`medium`):
   **Schübelbach** (three named groundwater well fields, no spring/lake intake), **Reichenburg** (only "Quellfassungen
   Reichenburg" named), **Tuggen** (well Gugeli plus bought groundwater from Schübelbach), **Freienbach** (lake water
   works Appertweidli; its own wells are emergency plant). If the merge prefers strict shares only, these four can be
   downgraded to `needs check` without touching anything else.
4. **Freienbach is the weakest Surface-water row.** It rests on the single 2015 cantonal report (the commune's site is
   unreachable), which never names the lake; `water_body` is therefore blank and the row belongs in the water-body
   queue. It is 10 % of the canton, so it is worth a human check.
5. **Feusisberg is `confidence=low` and utility-level**: the Korporation Wollerau's 70 % groundwater / 30 % spring
   applies to a network that serves Feusisberg, Wollerau and parts of Freienbach; Wollerau has its own trinkwasser.ch
   original (Groundwater, 2025) and agrees.
6. **No row conflicts with trinkwasser.ch.** Unteriberg (spring 90 / ground 10) and Sattel (spring 100) agree with the
   existing originals; Unteriberg's supply area was simply missing from `data/places_ch_communes.csv` (it was not in the
   cached map page `scripts/build_ch.py` reads), so its row is new.
7. **Populations** are GISCO POP_2021 throughout; the utilities' own "versorgte Einwohner" figures (Korporation Wollerau
   15,000; DGS Schwyz 16,800; WV Unteriberg 2,050; Gersau ~130,000 m³/yr) are not used, to keep one population source.
8. The four lake units (`Zugersee (SZ)`, `Zürichsee (SZ)`, `Sihlsee`, `Vierwaldstättersee (SZ)`) have 0 inhabitants and
   no supply of their own.

## Reuse terms

Recorded in `data/search/CH/reuse.csv` (8 rows added for this canton); nothing was dropped because of its terms.

| `reuse` | `found` rows resting on it | `needs check` rows |
|---|---|---|
| `not allowed` | 11 (the 4 RWVP 2017 rows, the 4 RWVP 2015 rows, the 3 RWVP 2018 rows) | 3 (Wangen, Oberiberg, Alpthal) |
| `allowed with conditions` | 2 (Unteriberg, Feusisberg — trinkwasser.ch, attribution required) | 0 |
| `not stated` | 1 (Gersau) | 0 |
| `not checked` | 0 | 1 (Galgenen — its legal pages could not be opened) |

`not allowed` source: **Kanton Schwyz** (all four planning reports) — "Jede vom Urheberrechtsgesetz nicht zugelassene
Verwendung bedarf vorheriger schriftlicher Zustimmung des Kantons Schwyz. Ausdrucke und Downloads von Web-Seiten
dürfen nur für den persönlichen, privaten und nicht kommerziellen Gebrauch hergestellt werden." The facts they state
(which kind of water a commune drinks) are quoted with attribution; their text and images may not be redistributed.

## Checked by hand after the build

Five `found` rows were re-opened and re-read (URL, quote, category) on 2026-12-10:

| Municipality | URL | Quote re-read | Category |
|---|---|---|---|
| Ingenbohl | sz.ch …/75179/…RWVP…Arth_Ingenbohl…pdf, Tabelle 1 | "Inge nbohl (QWV Brunnen) 1'840 80% 20%" (spring 80 %, groundwater 20 %) | Groundwater ✔ |
| Muotathal | sz.ch …/75181/…Muotathal_Morschach_Illgau.pdf | "Die Trinkwassergewinnung umfasst bei allen Gemeinden ausschliesslich Quellwasserfassungen (Q)" + Tabelle 1 100 % | Groundwater ✔ |
| Gersau | gersau.ch/topics/…/wasser-abwasser | "Das Wasser stammt hauptsächlich aus dem Grundwasserbrunnen Matt und Quellen oberhalb des Dorfes, Rämsy, Roteggi und Tschuoplis." | Groundwater ✔ |
| Unteriberg | trinkwasser.ch/de/versorger/1379/…/2044/unteriberg | "Quellwasser (90%) / Grundwasser (10%)" (Messwerte 2024) | Groundwater ✔ |
| Freienbach | sz.ch …/75180/…March_und_Hoefe…pdf | "…neben dem Bezug ab dem SWW Appertweidli ein alternativer Wasserbezugsort erschlossen werden"; "GWPW Hurden (WV Pfäffikon)" listed as "Not-Anlage" | Surface water ✔ (single report, see warning 4) |

Validation: `python data/search/validate_countries.py --require-leads CH_SZ` → ALL OK.

## Helper scripts (not committed data)

| File | Purpose |
|---|---|
| `CH_SZ/build_municipalities.py` | canton polygon from geo.admin.ch + LAU 2021 spatial join → `municipalities.csv` |
| `CH_SZ/build_csv.py` | assembles `data/search/CH_SZ.csv` from the researched rows (source strings, quotes, notes) |
| `CH_SZ/getpage.py` | fetch a page to `/tmp/opencode/pages/`, falling back to DNS-over-HTTPS when the stub resolver fails |
| `CH_SZ/txt.py` | strip a saved HTML/PDF page to text and print the lines around given keywords |

Downloaded PDFs (the four RWVP reports, the trinkwasser.ch pages) are not committed; their URLs are in the table above.
