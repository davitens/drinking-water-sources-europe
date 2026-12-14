# Kanton Basel-Stadt (CH-BS) — drinking-water source search

Canton-level file for the Swiss dataset. `data/search/CH_BS.csv` has **3 rows**, one per GISCO LAU 2021 unit inside
the canton: **Basel (CH2701), Riehen (CH2703), Bettingen (CH2702)** — the whole canton, 195,844 inhabitants (LAU 2021).
Swiss LAU IDs (`CH0001`…) do not encode the canton, so the list was built by geometry, not by an ID prefix. There is
no lake LAU unit here (unlike Zug or Geneva): the Rhine is not a LAU unit.

## What is in the file

| Status | Rows | Population |
|---|---|---|
| `found` | 3 | 195,844 (100 % of the file's population) |
| `needs check` | 0 | 0 |
| `no source found` | 0 | 0 |

| `found_category` | Rows |
|---|---|
| Surface water | 3 |
| Groundwater | 0 |
| Mixed | 0 |

| `confidence` | Rows |
|---|---|
| high | 0 |
| medium | 1 (Basel) |
| low | 2 (Riehen, Bettingen — utility-level) |

**No municipality was left unsearched**, so no row carries `not searched (time box)`.

## Municipality list

`data/search/CH_BS/municipalities.csv` (3 rows), built by `scripts/build_municipalities.py`:

1. the official canton polygon is fetched from the swisstopo/geo.admin.ch layer
   `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` (feature id 12, 37 km²);
2. every Swiss LAU 2021 polygon of `data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp` (`CNTR_CODE = CH`, 2,242 units) is
   reprojected to LV95 and kept when its representative point falls inside the Basel-Stadt polygon — 3 units;
3. the lowest area share inside the canton is 0.916, so no unit is ambiguous (the rest is Basel-Stadt's share of the
   Rhine and the exclaves' borders).

`scripts/build_csv.py` writes `data/search/CH_BS.csv`.

## What the canton looks like

Basel-Stadt is the only Swiss canton whose household drinking water is **entirely artificial recharge of river water**.
Two plants produce it, each about half:

* **Lange Erlen** (Basel, IWB): Rhine water is taken near the Birsfelden power plant, screened, filtered over quartz
  sand in 20 basins and infiltrated through eleven "Wässerstellen" in the wooded area, then pumped from wells 8–15 m
  deep and treated with activated carbon;
* **Hardwald** (Muttenz, Basel-Landschaft, Hardwasser AG — IWB holds 40 %): the same system, Rhine water infiltrated
  through ditches and ponds.

The cantonal government puts it in one sentence: *"Das Trinkwasser für Basel-Stadt wird in den Langen Erlen durch die
IWB und im Hardwald durch die Hardwasser AG gewonnen. An beiden Standorten wird Grundwasser in den umliegenden
Waldgebieten mit vorgereinigtem Rheinwasser angereichert. Im Unterschied zu Wasserversorgungen, die ausschliesslich
natürlich gebildetes Grundwasser nutzen, kann in Basel der Grundwasserstand durch diese künstliche Anreicherung gezielt
reguliert werden."* Under the project rules river water infiltrated into an aquifer (artificial recharge) counts as
**Surface water** — so all three municipalities are `Surface water`, with the Rhine as the water body.

There is **no groundwater supply left**: IWB gave its spring supply up in 2003 (*"Die Quellwasserversorgung hat IWB im
Jahr 2003 aus Qualitäts- und Quantitätsgründen aufgegeben"*, IWB Trinkwasser brochure 2025). Riehen still has two
communal springs (Au- and Moostäli) feeding **most of its fountains** and a separate network that serves as
**emergency supply**; the canton calls the Riehen-Bettingen protection zones *"nur für die Notwasserversorgung
gedacht"*. Standby sources do not count, so they are not part of the category. Bettingen has no source of its own.

## Main sources (all opened and quoted in the CSV)

| Source | URL | Used for |
|---|---|---|
| IWB — IWB Wasser, Wassergewinnung | https://www.iwb.ch/angebote/produkte/wasser | **Basel**: "Die Basis der Wasserversorgung durch IWB ist die regionale Grundwasseranreicherung", 50 % Lange Erlen / 50 % Hardwald, enriched with Rhine water |
| IWB — Die Kraftwerke in Basel (Trinkwasserproduktionsanlagen) | https://www.iwb.ch/ueber-uns/anlagen-und-netze/kraftwerke/basel | second wording of the 50/50 split and the 40 % IWB stake in Hardwasser AG |
| Kanton Basel-Stadt — Regierungsrat, Schriftliche Anfrage 26.5298.02 (23.09.2026) | https://grosserrat.bs.ch/dokumente/100413/000000413321.pdf | **Riehen and Bettingen** (and the canton-wide wording): the water for Basel, Riehen and Bettingen comes from the two Rhine-recharge plants |
| Gemeinde Bettingen — Trinkwasserversorgung und Brunnenanlagen | https://www.bs.ch/bettingen/umwelt/wasser/trinkwasserversorgung-und-brunnenanlagen | Bettingen's households are on the cantonal IWB network; no own source |
| Gemeinde Riehen — Wasser / Trinkwasser, Brunnen und Quellen | https://www.riehen.ch/das-gruene-riehen/wasser/ | Riehen's households are on the cantonal IWB network; own springs = fountains + emergency only |
| Kantonales Laboratorium BS — Trinkwasser 2025 | https://media.bs.ch/original_file/0f3d8c8a3676007d48b2d10dc195b5945300c040/2025-trinkwasser-mik-chem.pdf | who supplies whom (IWB cantonal network in all three; two Riehen communal springs for the Riehen fountain network) |
| Kanton BS AUE — Grundwasserschutzzonen | https://www.bs.ch/wsu/aue/abteilung-gewaesser-und-boden/grundwasserschutzzonen | Riehen-Bettingen protection zones are emergency supply only |
| Umweltbericht beider Basel — Fokusthema Wasser 2024 | https://www.bs.ch/schwerpunkte/umweltbericht-beider-basel/wasser/fokusthema-wasser | canton-level wording and consumption figures |
| Hardwasser AG — Jahresbericht 2024 | https://www.hardwasser.ch/publikationen.html?file=files%2FPDFs%2FJahresbericht%2FJahresbericht%202024.pdf | cross-check: 8'997'360 m³ delivered to Basel-Stadt in 2024 (68.33 % of its deliveries) |

Leads checked for the canton, with verdicts: `data/search/CH/leads.md` (IWB ×2, Regierungsrat, Kantonales
Laboratorium, Bettingen, Riehen, AUE, Umweltbericht, data.bs.ch, trinkwasser.ch, Hardwasser AG).

### Why the canton had no value until now

`data/places_ch_communes.csv` carries 514 trinkwasser.ch municipalities and **not one of them is in Basel-Stadt**. The
map page of trinkwasser.ch embeds 1,152 supply areas; none lies in the canton (the four areas inside the Basel bounding
box are Birsfelden, Münchenstein, WV Muttenz and Frenkendorf, all Basel-Landschaft) and none is named Basel, Riehen,
Bettingen or IWB. Neither IWB nor the two municipalities publish a reading there, so the canton was showing the
national BAFU average. **No existing original was overwritten** — there was none.

## Canton-level figures (README only, not in the rows)

* Drinking-water consumption in Basel-Stadt: 142 litres per person per day; 11.3 Mio m³ consumed in 2022 (Umweltbericht
  beider Basel, Fokusthema Wasser 2024).
* IWB supplies about 210,000 people in the region, ~26 Mio m³ a year, of which 3.0 Mio m³ goes to other works
  (IWB Wasser page, figures 2024).
* Hardwasser AG delivered 8'997'360 m³ to Basel-Stadt in 2024, 1'507'365 m³ to Allschwil and 1'137'253 m³ to
  Binningen through the IWB network (Jahresbericht 2024).
* Every first number is a canton or utility figure; none of them is used to type a municipality.

## Merge warnings

1. **Basel already had a value, and it is `Mixed`, not `Surface water`.** `data/places_cities_communes.csv` lists
   `CH,CH2701,Basel,…,Mixed,"Groundwater enriched with Rhine water (Lange Erlen and Hard), each about half"`. This file
   records it as `current_category = Mixed` / `current_value_type = original` and sets `Surface water` for two reasons:
   the project counts artificial recharge as surface water, and IWB calls recharge *"die Basis der Wasserversorgung"*,
   i.e. the main source. **If the merge prefers the city value, Basel stays `Mixed`** — the two rows do not contradict
   each other on the facts, only on how the mixture is labelled.
2. **The same water is `Mixed` in `CH_BL.csv`.** Binningen and Allschwil (the two Basel-Landschaft municipalities that
   buy IWB water) were typed `Mixed` there, with the note "about half of the abstracted water is native groundwater; no
   kind is above 50 %". The maintainer may prefer one reading for all IWB/Hardwasser customers, including Basel. The
   difference is documented here rather than hidden: IWB gives no split between infiltrated Rhine water and native
   groundwater, so either label rests on an interpretation of the same sentence.
3. **Riehen and Bettingen are utility-level (`low`).** Their category is the one of the central IWB/Hardwasser plants
   that feed the cantonal network, not a statement about a municipal works; their own pages only say *who* supplies
   them. Both notes say "utility-level".
4. **The water body is named from the source, but no coordinates are given** (`water_body_lat`/`lon` empty). Neither
   IWB nor the canton publishes an intake point for the Rhine abstraction near Birsfelden; estimating it from the map
   is not allowed.
5. **Riehen's own springs are deliberately excluded** (fountains and emergency supply only, per the cantonal
   protection-zone page and the cantonal laboratory report). If the maintainer wants them counted, Riehen would need a
   share that no source gives.
6. **No population was invented**: all three figures are `POP_2021` from the LAU 2021 list.
7. The file has no `needs check` and no `not searched` rows — with three municipalities the gap pass was the whole
   canton.

## Reuse terms

`data/search/CH/reuse.csv` carries the terms of the five sources cited in this file:

| `reuse` | `found` rows | Sources |
|---|---|---|
| `not stated` | 3 | **IWB** (Impressum: address and UID only), **Kanton Basel-Stadt / Regierungsrat** and the **Kantonales Laboratorium** report (bs.ch Impressum: credits and "© 2026 Basel-Stadt", no licence; `/rechtliches`, `/nutzungsbedingungen`, `/datenschutz` all 404) |
| `not allowed` | 0 (cited in notes only) | **Gemeinde Riehen** — "Alle Rechte vorbehalten" on its Impressum; the Riehen page is quoted in the notes of the Riehen row, the row itself rests on the cantonal answer |

No source used for a `found` row forbids reuse outright; the two `not stated` institutions would have to be asked
before their wording (not their facts) is republished.

## Scripts

| File | What it does |
|---|---|
| `data/search/CH_BS/build_municipalities.py` | fetches the swisstopo canton polygon, joins the Swiss LAU 2021 units, writes `municipalities.csv` |
| `data/search/CH_BS/build_csv.py` | writes `data/search/CH_BS.csv` from the quoted sources |

Nothing is downloaded into the repository (the canton GeoJSON is parsed in memory).
