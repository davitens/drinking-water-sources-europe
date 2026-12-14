# Kanton Basel-Landschaft (CH-BL): drinking-water source search

Basel-Landschaft has **no lake and no river intake**: the cantonal water strategy puts the public supply at
"24 Mio. Kubikmeter (86 %) … aus rund 100 Grundwasserpumpwerken" and "4 Mio. Kubikmeter (14 %)" from "die rund 200
genutzten Quellen" — wells and springs, i.e. groundwater in the project's sense. The only surface-water element is
Rhine water that is **infiltrated into the aquifer** (artificial recharge) in the Hardwald near Muttenz (Hardwasser AG)
and in the Langen Erlen (IWB); those two central works deliver to Allschwil, Binningen and, through the Wasserwerk
Reinach und Umgebung, to most of the Leimental.

`data/search/CH_BL.csv` has one row per Basel-Landschaft Einwohnergemeinde: **86 rows** (GISCO LAU 2021, built by a
spatial join with the swisstopo cantonal boundary, see `CH_BL/municipalities.csv`; the cut is not sensitive, the
nearest excluded unit Bättwil lies only 5 % inside the canton).

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 86 | 289,468 (100 % of 289,468) |
| `needs check` | 0 | — |
| `no source found` | 0 | — |
| **total** | **86** | **289,468** |

| Category (`found` rows) | Rows |
|---|---|
| Groundwater | 84 |
| Surface water | 0 |
| Mixed | 2 (Allschwil, Binningen) |

| Confidence (`found` rows) | Rows |
|---|---|
| high | 21 |
| medium | 37 |
| low | 28 |

Population is `POP_2021` from the GISCO LAU 2021 list, as `data/search/lau_2021_list.csv` gives it.

The 21 `high` rows are the trinkwasser.ch readings that were **already** in `data/places_ch_communes.csv`; they were
not re-researched (only the canton's volumes were added to their evidence) and the file keeps their
`current_category` / `current_value_type`.

## Datasets used

| Dataset | URL | What it gave | Rows |
|---|---|---|---|
| Kanton BL **Wasserstatistik** (Amt für Daten und Statistik BL, Amt für Umweltschutz und Energie), tables `2_3_2_1`, `2_3_2_3`, `2_3_2_4` | https://statistik.bl.ch/web_portal/2_3_2 | Per municipality and year: own production split into `Quellwasser` and `Grundwasser`, water bought from and sold to each named utility (IWB, Hardwasser AG, Wasserverbund Birstal, WWR, ZVADP, RWV Wühre, WSU, …), 2005–2024. Read with `CH_BL/fetch_wasserstatistik.py`; each row's `source_url` is that municipality's own table, e.g. https://statistik.bl.ch/web_portal/2_3_2_1?Gemeinde=47&Jahre=19&sheet=3 (Liestal). | 65 `found` (region-wide) |
| trinkwasser.ch (SVGW) supplier pages | https://trinkwasser.ch/de/karte | Spring / ground / lake / bought-in shares published by the supplier, already read into `data/places_ch_communes.csv`. 29 supply areas fall inside the 86 municipalities; 21 carry a usable split, all Groundwater. | 21 `found` |
| Wasserstrategie Basel-Landschaft (2024) | https://bl-api.webcloud7.ch/politik-und-behorden/direktionen/bau-und-umweltschutzdirektion/umweltschutz-energie/wasser/publikationen-wasser-abwasser-1/download/wasserstrategie_basel-landschaft_b1.pdf/@@download/file/Wasserstrategie_Basel-Landschaft_B1.pdf | The cantonal 86 % wells / 14 % springs split, quoted in the evidence of every region-wide row | (context) |
| Regionale Wasserversorgungsplanung Kanton BL, region reports (AUE BL) | https://bl-api.webcloud7.ch/politik-und-behorden/direktionen/bau-und-umweltschutzdirektion/umweltschutz-energie/wasser/wasserversorgung/wasserversorgungsplanung/downloads/231130-bericht-wvp-region-1-leitbild-massnahmenplanung.pdf/@@download/file/231130%20Bericht%20WVP%20Region%201%20Leitbild%20Massnahmenplanung.pdf (Region 1); Region 8: https://bl-api.webcloud7.ch/politik-und-behorden/direktionen/bau-und-umweltschutzdirektion/umweltschutz-energie/wasser/wasserversorgung/wasserversorgungsplanung/downloads/l3533_rwp_berichtleitbild_region_8.pdf/@@download/file/L3533_RWP_BerichtLeitbild_Region_8.pdf | Municipality-by-municipality description of the supply and the well/spring tables. Used for Lauwil (Bürtengraben springs) and as the cross-check for Region 1 | 1 + context |
| Gemeinde Bretzwil — Wasserversorgung | https://www.bretzwil.ch/de/entsorgung-und-umwelt/wasserversorgung/ | "Das Trinkwasser der Gemeinde Bretzwil stammt aus der Aumatt- und der Rappenlochquelle" | 1 |
| Gemeinde Burg im Leimental — Chochlöffel 4/2022 | https://kanton.baselland.ch/gemeinden/burg-il/chochloeffel-1/pdf_chochloeffel-1/4-chochloeffel-dezember-2022.pdf/@@download/file/4.%20Chochl%C3%B6ffel%20Dezember%202022.pdf | "Wasserherkunft: Quelle Falkenfels und wenn nötig Grundwasserpumpwerk «In der Klus»" | 1 |
| Hardwasser AG, Jahresbericht 2024 | https://www.hardwasser.ch/publikationen.html?file=files%2FPDFs%2FJahresbericht%2FJahresbericht%202024.pdf | Deliveries 2024 to Allschwil (1'507'365 m³), Binningen (1'137'253 m³), Birsfelden (400'059 m³), WWR&U, Münchenstein; the water is "mit vorgereinigtem Rheinwasser künstlich angereichertes Grundwasser" | (cross-check) |
| IWB — how Basel's drinking water is made | https://www.iwb.ch/klimadreh/ratgeber/sauberes-trinkwasser/wie-funktioniert-die-trinkwasserversorgung-in-basel | "Das Wasser, das IWB aus dem Rhein entnimmt, tritt in den Langen Erlen … über Sandfilter, Wässerstellen, Grundwasser" | (cross-check) |

### How a row was read

1. The municipality's own production (springs + wells) is Groundwater; springs and wells both count as groundwater.
2. Purchases are followed to the supplier. All Baselbieter suppliers except IWB and the Hardwasser AG deliver
   groundwater or spring water from the Birs, Ergolz or Lüssel aquifers.
3. Where more than half of the water comes from IWB / Hardwasser AG, the supply is Rhine water infiltrated into the
   aquifer — artificial recharge, which the project counts as surface water, while about half of the abstracted water
   is native groundwater. No kind is above 50 %, so those rows are `Mixed`, confidence `low`, "utility-level"
   (Allschwil 97.5 % IWB, Binningen 100 % IWB). This is the same reading the dataset already applies to the city of
   Basel in `data/places_cities_communes.csv` ("Groundwater enriched with Rhine water … each about half").
4. Rows are `medium` when the municipality produces more than half of its own water, `low` (utility-level) when it
   buys it.

Borderline cases, left as their source gives them:

- **Birsfelden** is 53 % own wells (`St. Jakob 1+2+3`) and 47 % IWB/Hardwasser → Groundwater, `high` (trinkwasser.ch).
- **Muttenz** produces 3.70 M m³ from its own Hardwald wells and buys 1.20 M m³ from the Hardwasser AG; the own wells
  are also Rhine-enriched, but trinkwasser.ch and the canton both call the water groundwater → Groundwater, `high`.
- **Schönenbuch** has a trinkwasser.ch value (50 % spring / 50 % ground, Groundwater); the canton's 2024 figures split
  it 49'454 m³ own well / 54'351 m³ bought from Allschwil (IWB water), i.e. about 52 % artificial recharge. The
  trinkwasser.ch value is kept and the borderline is in `notes`.
- **Aesch** reports no own production in 2024 (the Klusmatt spring was shut down in 2021) and takes its water from
  the ZVADP well field Kägen and from Duggingen/WWR → Groundwater, `low`.
- The municipalities of the **Wasserwerk Reinach und Umgebung** (Biel-Benken, Bottmingen, Ettingen, Oberwil, Reinach,
  Therwil) are Groundwater: the WWR covers about 57 % of its delivery from its own Birstal wells and 43 % from
  IWB/Hardwasser/ZVADP. Its quarterly sheet that states this could not be downloaded from this machine (connection
  reset); only the canton's volumes were used, hence `low` and no WWR URL in the rows.

## What was not searched

Nothing was left unsourced, but three limits are worth knowing:

- **No municipal or utility page was opened one by one** for the 65 region-wide rows: the canton's statistic already
  reports each municipality's own production and every purchase with its counterparty, which is the same statement a
  municipal page would give, and it is uniform for all 86. The 20 most populous were additionally checked against the
  Region 1 report (Allschwil, Binningen, Birsfelden, Muttenz, Münchenstein, Reinach, Arlesheim, Aesch, Oberwil,
  Therwil, Bottmingen, Biel-Benken, Ettingen, Pfeffingen, Duggingen, Grellingen, Schönenbuch) and against the
  Hardwasser/IWB/triwasser.ch statements; Pratteln, Liestal, Sissach, Frenkendorf and Gelterkinden rest on the
  canton's table alone.
- **wwr.ch** blocks this machine's PDF downloads (connection reset); its published 57/43 split is quoted in the notes
  from the search index only and should be reopened before being cited as a source.
- The canton's own pages (`baselland.ch`, `bl.ch`) answer a **Cloudflare challenge / 403** from this machine, so the
  "Wasserversorgung" and "Regionale Wasserversorgungsplanung" overview pages were read only through their PDFs on
  `bl-api.webcloud7.ch`.

## Merge warnings

- **No duplicate `lau_id`**, every row `found`, no `no source found` rows, so nothing changes colour to grey.
- 21 rows keep an existing `data/places_ch_communes.csv` value; `scripts/build_map.py` ranks `places_ch_communes.csv` above
  `places_search_communes.csv` for the same `GISCO_ID`, so the merged value stays the trinkwasser.ch one. No
  contradiction: those rows and the search file agree on Groundwater.
- **Allschwil and Binningen become `Mixed`** in the search file while the map shows them as Groundwater through the
  national Swiss average (they have no trinkwasser.ch value). Mixed is the deliberate reading of the Rhine
  infiltration; if the maintainer prefers to keep the Swiss average's Groundwater, drop those two rows rather than
  changing the category.
- **28 `low` rows are utility-level**: the kind comes from the supplier, not from a statement about the municipality.
  They are Bottmingen, Oberwil, Therwil, Aesch, Sissach, Ettingen, Biel-Benken, Grellingen, Augst, Thürnen, Ziefen,
  Pfeffingen, Giebenach, Seltisberg, Nenzlingen, Blauen, Zwingen, Hersberg, Lampenberg, Ramlinsburg, Rümlingen,
  Nusshof, Roggenburg, Allschwil, Binningen and the remaining small buyers.
- **The trinkwasser.ch URLs in `data/places_ch_communes.csv` now return 404.** The site added a slug to each supplier
  address (`…/de/versorger/703/birsfelden/3310` → `…/de/versorger/703/birsfelden/3310/gemeinde-birsfelden`), and
  some reading ids changed (Reinach 3911 → 2756). `CH_BL/repair_trinkwasser_urls.py` reads the current addresses from
  the live map into `CH_BL/trinkwasser_urls.csv`; the 21 BL rows use those, all checked with HTTP 200 and the shares
  printed on the page (e.g. Liestal "Quellwasser (7%) Grundwasser (92%) Zugekauft (1%)"). **490 of the 514 Swiss rows
  in `places_ch_communes.csv` could be repaired the same way, 24 could not** — worth a small separate pull request.
- `population` is GISCO `POP_2021`; the canton's 2024 figures are not used as population anywhere.
- No `water_body` values: no row is Surface water, Bank filtration or Mixed-by-intakes with a named river. Allschwil
  and Binningen's Rhine water is not taken from the river directly but infiltrated, so no water body is named.

## Reuse terms

| `reuse` | `found` rows |
|---|---|
| `allowed with conditions` | 21 (trinkwasser.ch supplier pages, attribution) |
| `not checked` | 65 (the canton's Wasserstatistik: the tables load, but no terms page could be opened — `statistik.bl.ch/impressum` is 404 and `baselland.ch` answers a Cloudflare challenge) |
| `not stated` | the Bretzwil page, the Region 8 report and the Burg im Leimental newsletter, used in three rows' notes |

No `not allowed` source is used for a row; the only `not allowed` entries for Switzerland in `CH/reuse.csv` come from
other cantons' work.

## Files

| File | Contents |
|---|---|
| `data/search/CH_BL.csv` | The search table, 86 rows |
| `data/search/CH_BL/municipalities.csv` | The 86 LAU units (`LAU_ID`, `LAU_NAME`, `POP_2021`) |
| `data/search/CH_BL/build_municipalities.py` | Spatial join of the LAU 2021 polygons with the swisstopo BL boundary |
| `data/search/CH_BL/fetch_wasserstatistik.py` | Reads the canton's water statistic for all 86 municipalities |
| `data/search/CH_BL/ch_bl_wasserstatistik.csv` | What that script read (working file) |
| `data/search/CH_BL/repair_trinkwasser_urls.py` | Maps the old trinkwasser.ch supplier URLs to their current address |
| `data/search/CH_BL/trinkwasser_urls.csv` | Old → new trinkwasser.ch URL for the 514 Swiss rows (490 repaired) |
| `data/search/CH_BL/build_csv.py` | Applies the reading rules and writes `CH_BL.csv` |

Downloaded PDFs are not committed.
