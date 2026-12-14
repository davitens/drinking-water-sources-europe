# Kanton Luzern (CH-LU) — main drinking-water source per municipality

Output: `data/search/CH_LU.csv` — 87 rows for the 87 GISCO LAU 2021 units inside the canton: 82 political
municipalities and 5 lake units (Baldeggersee, Sempachersee, Hallwilersee (LU), Zugersee (LU),
Vierwaldstättersee (LU)). Built by `CH_LU/build_ch_lu.py`; the municipality list is
`CH_LU/municipalities.csv`, made by `CH_LU/build_municipalities.py` (spatial join, see below).

## Result in one line

36 municipalities are newly sourced in this file (135,816 people, 32.9 % of the canton); 30 already had an
original trinkwasser.ch value in `data/places_ch_communes.csv` and were deliberately not re-researched
(236,823 people); 6 are `needs check`; 10 were searched without finding a usable statement; 5 are lake units.
Together with the existing trinkwasser.ch values, **90.2 % of the canton's 413,120 people have an original
value** (372,639 / 413,120).

| status | rows | first pass (2026-12-10) |
|---|---|---|
| found | 36 | 13 |
| needs check | 6 | 5 |
| no source found | 45 | 69 |

Of the 45 `no source found`: 30 are existing trinkwasser.ch rows (not re-researched), 5 are lake LAU units, and
10 were searched in the second pass without a usable statement (see "What was not found").

| found_category | rows |
|---|---|
| Groundwater | 33 |
| Surface water | 2 |
| Mixed | 1 |

| confidence | rows |
|---|---|
| high | 23 |
| medium | 6 |
| low | 7 |

**Population:** 135,816 in this file's `found` rows (32.9 % of the file). Adding the 30 existing trinkwasser.ch
rows gives **372,639 / 413,120 = 90.2 %** of the canton with an original value. The validator prints 33 %
because it counts only this file's `found` rows, as intended; the 80 % target of `CONTRIBUTING.md` is met once
the existing trinkwasser.ch rows are counted.

## What the second pass changed (2026-12-14)

The first pass stopped with 69 rows unsourced, of which 34 had never been searched. The second pass worked
through those 34 largest-first and, more importantly, resolved the four large `needs check` cases by reading the
**buying utility's own mix**:

- **Kriens** (27,847): 40 % own springs + 60 % from ewl; ewl publishes its 2026 mix (51 % spring, 44 % lake,
  5 % groundwater) → about 74 % groundwater.
- **Adligenswil** (5,460): buys all its water (Ebikon 197,260 m³, ewl Luzern 209,962 m³, Meggen 54,622 m³ in
  2022) → 54.5 % groundwater against 45.5 % lake water by volume.
- **Udligenswil** (2,294) and **Meierskappel** (1,451) could not be resolved: both buy a large share from
  Küssnacht am Rigi, whose water is spring *and* lake water without published shares.
- **Beromünster**, **Rothenburg** and **Reiden** stay `needs check` for the reasons given in the first pass.

21 municipalities were newly typed (Schötz, Eschenbach, Grosswangen, Entlebuch, Nebikon, Rain, Zell, Wikon,
Hergiswil bei Willisau, Schwarzenberg, Gisikon, Luthern, Gettnau, Altbüron, Doppleschwand, Fischbach,
Grossdietwil, Honau, Dagmersellen, Buttisholz, Hitzkirch) and 2 were upgraded from `needs check`
(Kriens, Adligenswil).

## Municipality list

Swiss LAU IDs do not encode the canton, so the list was built by a spatial join
(`CH_LU/build_municipalities.py`): the representative point of every Swiss LAU 2021 polygon in
`data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp` (`CNTR_CODE == 'CH'`) was tested against the Luzern canton
polygon of the 26-canton GeoJSON
`https://raw.githubusercontent.com/codeforgermany/click_that_hood/main/public/data/switzerland.geojson`.
A second test (more than 50 % of the LAU area inside the canton) returns the same 87 units. The five lake
units have population 0 and no supply of their own; they are kept so the file covers the LAU list exactly.

## Datasets and leads (see also `data/search/CH/leads.md`)

| Source | URL | What it gave |
|---|---|---|
| trinkwasser.ch (SVGW) supply-area pages | https://trinkwasser.ch/de/karte ; e.g. https://trinkwasser.ch/de/versorger/809/aquaregio-ag/3793/sursee | **The main find of the first pass.** Each supply area has an "Infos" page with the origin shares and, where a utility buys all its water, the buying utility's own note on where it comes from. Also the only source for Udligenswil (30 % own well, 70 % bought). The 30 existing values in `data/places_ch_communes.csv` come from the same platform. |
| aquaregio ag (regional supplier, Sursee-Mittelland) | https://aquaregio.ch/ ; https://aquaregio.ch/unser-wasser.html | Names its eight member municipalities (Sursee, Oberkirch, Nottwil, Sempach, Eich, Schenkon, Beromünster, Hildisrieden) and links each to its trinkwasser.ch area — the route to the per-municipality shares. |
| ewl energie wasser luzern — Wasseraufbereitung / "Wie bleibt unser Trinkwasser sauber?" | https://ewl-luzern.ch/wasser/wasseraufbereitung ; https://ewl-luzern.ch/wissen/qualitaetsproben-trinkwasser | **The key to Kriens (27,847):** the city utility publishes its own mix — "1. Quellwasser aus dem Quellgebiet Eigenthal und Entlebuch (45 %) 2. Grundwasser aus dem Tal der Kleinen Emme (1 %) 3. Seewasser aus dem Vierwaldstättersee (54 %)" and, in 2026, "51 Prozent Quellwasser, 44 Prozent Seewasser … 5 Prozent Grundwasser". Every reseller in the agglomeration (Kriens, Adligenswil, Schwarzenberg, Emmen) buys this water. |
| Wasserversorgungsgenossenschaft Zell — Jahresbericht 2025 | https://wasserversorgung-zell.ch/_files/ugd/d615c5_d461ec3275a24947bdeb6e1960986355.pdf | **Three rows from one document:** Zell's own spring share ("rund 20%"), and the statement that "Die Wasserversorgungen Fischbach, Grossdietwil und Altbüron speisen ihr Wassernetz ausschliesslich mit Quellwasser". |
| Wasserversorgung unteres Rontal (Gemeinde Root) | https://www.gemeinde-root.ch/wasserversorgung | One origin line per supply area for the joint utility of Root, Gisikon and Honau: Root 10/90, Honau 90/10, Gisikon 50/50 spring/groundwater (2026). |
| Kanton Luzern UWE — Wassernutzung und Wasserversorgung (Grundlagenbericht 2021) | https://uwe.lu.ch/-/media/UWE/Dokumente/Themen/Gewaesser/Wassernutzung_Wasserversorgung_Kanton_LU_aktueller_Stand.pdf | Cantonal/regional background only: "In den 80 Gemeinden des Kantons stellen über 240 Wasserversorgungen … die öffentliche Versorgung sicher"; 2019 abstraction split ground/spring/lake per RET region (Fig. 3). No per-municipality values. |
| Kanton Luzern — Wasserversorgungsatlas | https://www.geo.lu.ch/wasserversorgungsatlas/ | **Login** (request by e-mail to grundwasser.uwe@lu.ch); the cantonal inventory of supply facilities would cover every utility. Not accessible to an agent. |
| Kanton Luzern Geodatenshop — Quellfassungspunkte (`wasfassx_col_v1`) | https://daten.geo.lu.ch/produkt/wasfassx_col_v1 | The canton sells the spring-catchment point layer with `BFS-Gemeindenummer` and `WVNAME`. Intake-level only; recorded as a lead, not used for rows. |
| Regionale Wasserversorgungsplanung IDEE SEETAL 2021–2022 (Technischer Bericht) | https://wasser-seetal.ch/wp-content/uploads/2025/10/6280.01_TB_IDEE-SEETAL_2022_Optimized.pdf | Every public groundwater and spring intake of the Seetal with concession volume, mean yield and protection-zone status, plus per-commune balances. Names intakes, never the shares of a commune's distributed water. |
| Regionale Wasserversorgung LuzernPlus — Voranalyse (2023) | https://www.luzernplus.ch/application/files/5516/8077/1853/WV_Voranalyse_LuzernPlus_Aenderungsbericht_230217.pdf | One data sheet per utility with its named spring groups, pump works, volumes and purchases (used to confirm the Schwarzenberg springs). |
| REGION LUZERN WEST — Regionaler Teilrichtplan Wasserversorgung (März 2024) | https://www.regionwest.ch/files/pdf1/20240315_trp_wasserversorgung_richtplantext_unterzeichnetes_exemplar-v1.pdf | Which utility serves which village and pressure zone in the Hinterland (Zelle 5+ etc.), plus the planned Burgrain well field. |
| raumdatenpool Kanton Luzern — Mitglieder Wasserversorgungen (Stand 01.01.2026) | https://www.raumdatenpool.ch/Dokumente/RDP_Wasserversorgungen_Diverse.pdf | The canton's utility index: every municipality with the name of each supply operating there (Hasle: Heiligkreuz, Habschwanden-March, Hasle; Luthern: Luthern, Innermoos, Buchwald-Birchbühl; Entlebuch: Bramegg, Lustenberg, Metteli-Erlengraben…). Says who supplies, never where from. |
| Kanton Luzern DILV — Trinkwasser | https://lebensmittelkontrolle.lu.ch/trinkwasser | Quality inspection only; no origin per municipality. |
| Municipality and utility pages | see `source_url` in the CSV | Willisau (annual notice, 85 % ground / 15 % spring), Dagmersellen (Dorfbrunnengenossenschaft share table), Buttisholz, Eschenbach, Grosswangen, Wikon, Nebikon, Schötz (WVGS laboratory report), Doppleschwand, Altbüron, Gettnau, Zell, Luthern, Fischbach/Grossdietwil (via the Zell report), Hitzkirch (WV Hitzkirch AG). |
| Kriens | https://www.stadt-kriens.ch/stadtbuero/dienstleistungen/wasserinformation--trinkwasserqulitaet--wasserhaerte.page/660 | 40 % own springs + 60 % from ewl Luzern → now typed `Groundwater` with `medium` after reading ewl's mix. |
| Adligenswil | https://wv-adligenswil.ch/trinkwasser | The cooperative has no sources of its own and buys everything; its 2022 purchase volumes give the groundwater/lake split. |
| Reiden | https://www.reiden.ch/public/upload/assets/7016/Trinkwasserqualit%C3%A4t%20Langnau-Richenthal%202026.pdf | Annual quality sheet; sample points only, no kind or share → `needs check`. |
| nau.ch Lokal | e.g. https://www.nau.ch/ort/kriens/schwarzenberg-verfugt-uber-einwandfreies-trinkwasser-66200836 | Reprints communes' statutory notices verbatim where the municipal site is unreachable (Schwarzenberg, Hitzkirch). A transport copy, flagged as such in the notes. |

## Method and rules applied

- **Leads first:** seven Luzern leads were written to `CH/leads.md` before the first municipality (UWE
  supervision page, UWE Grundlagenbericht, Wasserversorgungsatlas, DILV, opendata.swiss, trinkwasser.ch
  coverage, ewl); the second pass added eight more (canton geodata shop, IDEE Seetal, LuzernPlus, Region
  Luzern West, raumdatenpool, ewl, UWE groundwater data sheets, nau.ch).
- **No cantonal register:** UWE, DILV and opendata.swiss publish no per-municipality origin; the
  Wasserversorgungsatlas is behind a login. The search therefore went utility by utility, largest first.
- **trinkwasser.ch as a region-wide pass:** the map page embeds every supply area with its link; all 60 areas
  whose point falls in the canton were read with `CH_LU/read_trinkwasser.py`. Areas that report "bought in
  100 %" were kept only where the buying utility states where the water comes from.
- **Read the buyer, not only the seller:** where a utility buys its water (Kriens, Adligenswil, Udligenswil,
  Nottwil, Oberkirch), the row rests on the buying utility's own note plus the seller's published mix; the
  arithmetic is written into `notes` so it can be checked.
- **Majority reading:** spring water counts as groundwater; 85/15, 95/5, 76+7+17, 70/30, 75/25 and 52/48 are
  groundwater (52/48 with `medium`); 100 % lake water is `Surface water`; Rain, which takes spring, groundwater
  and treated lake water without shares, is `Mixed`.
- **Confidence rule used in the second pass:** `high` = the statement covers the whole municipality or the
  utility that serves it entirely; `medium` = it covers the dominant utility while a named smaller part is
  served elsewhere, or the majority is narrow; `low` = it covers one of several comparable utilities, and the
  row says "utility-level" in `notes`.
- **Utility-level rows** (`low`) carry "utility-level" in `notes`: Dierikon (Ebikon's area), Inwil (Inwil-Dorf
  cooperative only), Flühli (Flühli-Dorf only), Entlebuch (Dorf cooperative only), Grosswangen (WVAG's own
  2,560 inhabitants), Dagmersellen (DBG's two Ortsteile), Hitzkirch (WV Hitzkirch AG's Ortsteil), Hergiswil bei
  Willisau (municipal supply only).
- **Existing values:** the 30 municipalities already in `data/places_ch_communes.csv` keep their value in
  `current_category`/`current_value_type` (`original`) and are not repeated as `found` rows.
- **Reading through a proxy:** the i-web.ch host (195.65.10.x) and ewl-luzern.ch time out from the research
  machine; those pages were opened through the r.jina.ai text proxy. Every quoted page was read there and
  re-opened when the direct route worked.

## What was not found

10 municipalities were opened in the second pass and publish no origin (notes start with
`searched 2026-12-14:`): Aesch (LU) (1,259), Altishofen (1,959), Hasle (LU) (1,736), Greppen (1,165), Schongau
(1,030), Ermensee (989), Ufhusen (888), Roggliswil (698), Romoos (659), Alberswil (659) — 11,042 people. Their
sites carry tariffs, regulations and hardness values, not the source. For Greppen the LuzernPlus supply plan
adds that the utility submitted no data at all.

`needs check` rows (29,439 people):

- **Rothenburg (7,678)** — the residential/industrial zone is 100 % Reuss groundwater; the agricultural zone
  is 25/25/25 spring/ground/lake plus 50 % bought-in water, and the population split between the two zones is
  not published (trinkwasser.ch and the Korporation's own quality sheet).
- **Reiden (7,186)** — quality sheet without a kind; the third Ortsteil (Reiden) is not covered by it.
- **Beromünster (6,624)** — four Ortsteil zones on trinkwasser.ch (town 77 % groundwater, Gunzwil 100 % lake
  water, Neudorf 100 % groundwater, Schwarzenbach from Mosen) without weights.
- **Schüpfheim (4,206)** — the utility's own history names nine springs and two groundwater pump works (Gärbi,
  Sagewäldli) but no share; two hamlet cooperatives add their own supplies.
- **Udligenswil (2,294)** — 30 % own well, 70 % bought from Küssnacht (spring *and* lake water) and
  Adligenswil.
- **Meierskappel (1,451)** — about half from own springs, the rest from own groundwater and, in dry spells,
  from Küssnacht; no shares.

Sites that could not be read even through the proxy: `hitzkirch.ch` (the utility's own `wv-hitzkirch.ch`
worked), `schoetz.ch`, `grosswangen.ch`, `beromuenster.ch`, `buttisholz.ch` (worked at `www.`), and
`ewl-luzern.ch` only through the proxy.

## Reuse terms

36 `found` rows: **8** rest on `allowed with conditions` (trinkwasser.ch, where citing is allowed with a
correct source citation: the seven aquaregio areas and Ebikon's area), **17** on `not stated` (municipal and
cooperative sites with only an Impressum or a bare copyright line), **11** on `not allowed`: Kriens,
Adligenswil, Hitzkirch, Eschenbach, Buttisholz, Grosswangen, Wikon, Gisikon and Honau (their Impressums
require written consent), Schwarzenberg (the notice is reproduced by a news portal that reserves the rights) and
Ettiswil from the first pass ("Die Urheber- und alle anderen Rechte … verbleiben ausschliesslich bei der
Gemeinde"). Details in `data/search/CH/reuse.csv`.

## Merge warnings

1. **30 duplicate LAU IDs** with `data/places_ch_communes.csv`: intentional, status `no source found`, so
   `scripts/build_search.py` drops them. Do not read them as new gaps.
2. **5 lake LAU units** (`CH9157`, `CH9163`, `CH9173`, `CH9176`, `CH9180`): population 0, not municipalities;
   kept for LAU completeness.
3. **Utility-level rows:** 8 (`Dierikon`, `Inwil`, `Flühli`, `Entlebuch`, `Grosswangen`, `Dagmersellen`,
   `Hitzkirch`, `Hergiswil bei Willisau`) rest on one utility's statement for part of the municipality.
4. **Named lake missing:** Sempach and Eich are typed `Surface water` from "100 % aufbereitetes Seewasser", but
   the page does not name the lake, so `water_body` is left blank (not guessed). Rain names "Sempach" and is the
   only row with a `water_body`.
5. **Same-platform values:** the new rows and the 30 existing rows both come from trinkwasser.ch supply-area
   readings for that part, i.e. from the utilities themselves.
6. **Two rows rest on a neighbouring utility's report** (Fischbach, Grossdietwil: the Zell annual report) and
   one on a newspaper reproduction of a municipal notice (Schwarzenberg via nau.ch). Flagged in `notes`.
7. Municipality names follow LAU 2021 (`Eschenbach (LU)`, `Zell (LU)`, `Hasle (LU)`, `Aesch (LU)`); the
   sources use the short names. Gettnau is an Ortsteil of Willisau with its own cooperative.

## Five rechecked `found` rows (2026-12-14)

| lau_id | municipality | category | URL checked | Quote checked |
|---|---|---|---|---|
| CH1103 | Sursee | Groundwater | https://trinkwasser.ch/de/versorger/809/aquaregio-ag/3793/sursee | "Im Jahr 2026 hat die Wasserversorgung Sursee Ihr Wasser zu 95 % aus den Grundwasserpumpwerken Zellguet, Zellfeld und Hofstetterfeld bezogen. Rund 5 % stammten aus Quellen im Tannberg." |
| CH1102 | Sempach | Surface water | https://trinkwasser.ch/de/versorger/809/aquaregio-ag/3822/sempach | "…bezieht die Wasserversorgung Sempach das Trink- und Brauchwasser vollumfänglich von diesem Verbund und bestehet aus 100 % aufbereitetem Seewasser." |
| CH1094 | Nottwil | Groundwater | https://trinkwasser.ch/de/versorger/809/aquaregio-ag/3796/nottwil-hochzone | "…für die Hochzone zu 33% von der Wasserversorgung Emmen (Grundwasser) und 67% von Grundwasserpumpwerken aus Nottwil bezogen." |
| CH1052 | Buchrain | Groundwater | https://www.wasser-buchrain.ch/unser-wasser | "Wir beziehen das Trinkwasser über 5 Messschächte von der Wasserversorgung Ebikon. Diese gewinnt es aus dem Grundwasser im Schiltwald auf dem Gemeindegebiet Buchrain." |
| CH1151 | Willisau | Groundwater | https://willisau.ch/files/Files/Bilder/Inhalt/Leben_Wohnen/Wasserversorgung/Information_zum_Trinkwasser_in_Willisau_Homepageversion_2026.pdf | "Wasserverhältnis: Quellenwasser ca. 15 %, Grundwasser ca. 85 %" |

Two second-pass rows were re-opened the same day: Kriens (own page, direct) and Nebikon (PDF, direct), both
matching the quotes in the CSV.

## Files

| File | Contents |
|---|---|
| `data/search/CH_LU.csv` | the search table (87 rows) |
| `data/search/CH_LU/municipalities.csv` | LAU list from the spatial join |
| `data/search/CH_LU/build_municipalities.py` | builds the list |
| `data/search/CH_LU/build_ch_lu.py` | curated findings + CSV builder |
| `data/search/CH_LU/read_trinkwasser.py` | reads the 60 trinkwasser.ch supply areas whose point falls in LU |
| `data/search/CH_LU/sweep.py`, `sitemaps.py`, `probe_paths.py`, `crawl.py` | discovery helpers (page fetch, sitemaps, path probe); results cached in `/tmp`, not committed |
| `data/search/CH/leads.md` | fifteen Luzern leads (seven from the first pass, eight from the second) |
| `data/search/CH/reuse.csv` | 41 rows for the sources used here (18 first pass, 23 second pass) |
