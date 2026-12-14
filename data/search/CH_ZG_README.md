# Kanton Zug (CH-ZG) — drinking-water source search

Canton-level file for the Swiss dataset. `data/search/CH_ZG.csv` has **13 rows**, one per GISCO LAU 2021 unit inside
the canton: **11 political municipalities + 2 lake units** (`Zugersee (ZG)`, `Aegerisee`, no inhabitants). Swiss LAU
IDs (`CH0001`…) do not encode the canton, so the list was built by geometry, not by an ID prefix.

## What is in the file

| Status | Rows | Population |
|---|---|---|
| `found` | 6 | 100,770 (78.9 % of the file's population) |
| `no source found` | 7 | 26,872 |
| of which: already has a trinkwasser.ch original (not re-researched) | 5 | 26,872 |
| of which: lake area, no supply of its own | 2 | 0 |

| `found_category` | Rows |
|---|---|
| Groundwater | 6 |
| Surface water | 0 |
| Mixed | 0 |

| `confidence` | Rows |
|---|---|
| high | 3 (Zug, Risch, Unterägeri) |
| medium | 1 (Baar) |
| low | 2 (Cham, Hünenberg — both utility-level) |

**Population coverage.** Nine of the eleven municipalities already carried a **trinkwasser.ch original** in
`data/places_ch_communes.csv` (107,868 people, 84.5 % of the canton). Those originals were recorded in
`current_category`/`current_value_type` and not re-searched; Risch and Hünenberg, the two that were missing, were the
gap pass and are now `found`. Counting the existing originals together with this file's `found` rows, **all 11
municipalities and 100 % of the canton's population have a sourced value**. The validator's 79 % is only this file's
own `found` rows — see merge warning 1.

## Municipality list

`data/search/CH_ZG/municipalities.csv` (13 rows), built by `scripts/build_municipalities.py`:

1. the official canton polygon is fetched from the swisstopo/geo.admin.ch layer
   `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` (feature id 9, 239 km²);
2. every Swiss LAU 2021 polygon of `data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp` (`CNTR_CODE = CH`) is reprojected to
   LV95 and kept when its representative point falls inside the Zug polygon;
3. the lowest area share inside the canton is 0.969, so no unit is ambiguous.

`scripts/build_csv.py` writes `data/search/CH_ZG.csv` from that list plus the existing `data/places_ch_communes.csv` values.

## What the canton looks like

Zug is a **groundwater canton today**: every one of its public supplies takes spring water, groundwater or both — the
Lorzentobel and Zugerberg springs, the well fields in the Lorze and Reuss plains (Drälikon, Oberwil, Sternen, Sennweid,
Berchtwil, Reussschachen), and the mountain springs of Unterägeri, Menzingen and Walchwil. There is **no lake water
works**: the canton's "Planung Trink- und Brauchwasser Kanton Zug (PTB ZG)" only *recommends* building one at Oberwil
by 2040 and one for Walchwil, because the PTB balances show shortages from 2050 in dry peak operation (Umwelt Zug 2024,
p. 3–5). The only surface water in the file is the 2 % that Unterägeri buys from the Ägerital lake water works (owned
two thirds by Oberägeri, one third by the Unterägeri corporation) — far below a majority, so those municipalities stay
`Groundwater`.

## Main sources (all opened and quoted in the CSV)

| Source | URL | Used for |
|---|---|---|
| Stadt Zug — Trinkwasser | https://stadtzug.ch/de/natur/trinkwasser | Zug: half springs (Lorzentobel, Zugerberg), half groundwater (Oberwil, Lorzenebene) |
| Korporation Baar-Dorf — Wasserversorgung | https://www.korporationbaar.ch/taetigkeiten/wasserversorgung/ | Baar: "zum grossen Teil" springs, plus groundwater |
| WWZ AG — Trinkwasser (Herkunft) | https://www.wwz.ch/de/unternehmen/wasser | Cham (utility-level): half spring, half groundwater; names Zug, Cham, Hagendorn, Hünenberg, Walterswil as served |
| trinkwasser.ch (SVGW) — WWZ AG, area "Cham Hagendorn und Hünenberg" | https://trinkwasser.ch/de/versorger/635/wwz-ag/3230/cham-hagendorn-und-hunenberg | Hünenberg (utility-level): 2025 reading spring 61 %, ground 39 % |
| Wassergenossenschaft Rotkreuz und Umgebung (WGR) — Qualitätswerte 2025 | https://www.wgr-rotkreuz.ch/qualitatswerte | Risch: 82 % Berchtwil well, 9 % Reussschachen well, 9 % springs |
| Korporation Unterägeri — Herkunft | https://www.korporation-unteraegeri.ch/wasserversorgung-unter%C3%A4geri/herkunft/ | Unterägeri: 93 % spring, 5 % groundwater, 2 % lake water |
| trinkwasser.ch (SVGW) — supply areas of the canton | https://trinkwasser.ch/de/karte | the nine originals already in `data/places_ch_communes.csv` |

Canton-level pages checked for a register (none exists publicly): Amt für Umwelt "Wasserversorgung"
(https://www.zg.ch/de/natur-umwelt-tiere/wasser-und-gewaesser/wasserversorgung), Amt für Verbraucherschutz "Wasser"
(https://zg.ch/de/gesundheit/verbraucherschutz/wasser), *Umwelt Zug 2024* PTB summary
(https://publiclogin1.zg.ch/dam/jcr:fbe24175-bc48-4a65-bf2d-9fcc19618533/Umwelt%20Zug%202024_compressed.pdf), and
opendata.swiss (0 Zug datasets for "trinkwasser").

## What was not searched, and why

* **Oberägeri, Menzingen, Walchwil, Neuheim, Steinhausen** keep their trinkwasser.ch original (all `Groundwater`,
  2025–2026) and were **not** re-researched, per the canton instruction. Their rows are `no source found` with the
  original recorded in `current_category`/`current_value_type`, exactly as `CH_TG.csv` handles the same case. Two of
  them are documented in the cantonal PTB summary as municipalities with **their own municipal works** (Oberägeri,
  Neuheim).
* **Steinhausen**: the utility's own site `west-steinhausen.ch` did not answer this machine (connection timeout, tried
  twice), so the WES AG statement ("Trinkwasser aus vier Grundwasserfassungen im Gemeindegebiet sowie zusätzlich aus
  Uerzlikon (ZH)", seen only through a search index) was **not** added. Its original (groundwater 84 %, bought in
  16 %) stands.
* **Menzingen**: the original comes from two village supplies in the municipality — Wassergenossenschaft Finstersee
  (100 % spring, 2025) and Dorfgenossenschaft Menzingen (97 % spring, 2026) — both groundwater.
* No row is marked `not searched (time box)`: with only two gaps there was nothing left unsearched.

## Merge warnings

1. **The validator's 79 % is not the canton's coverage.** The 9 municipalities with a trinkwasser.ch original are
   `no source found` in this file by design; together with the 6 `found` rows every municipality of the canton has a
   value. If the merge prefers country files over `places_ch_communes.csv`, no population is lost, but 4 of the 6
   `found` rows duplicate an existing original with the **same** category (Zug, Baar, Cham, Unterägeri) — they add a
   second, independent source, never a different value.
2. **Hünenberg is utility-level (`low`).** Its value rests on WWZ AG's supply area "Cham Hagendorn und Hünenberg"
   (PLZ 6330–6333), which covers both municipalities; the reading is not Hünenberg's own mix. `scripts/build_ch.py` placed
   that area in Cham (the municipality containing its point), which is why Hünenberg had no original. Cham's own
   `found` row is utility-level for the same reason.
3. **Cham** could not be given a municipal statement: the town buys its water from WWZ and publishes no own origin
   figure; the row cites WWZ's own page, `low`.
4. **Two lake LAU units** (`Zugersee (ZG)` CH9178, `Aegerisee` CH9270) carry population 0 and
   `notes = "lake area, no supply of its own"`, as in the other Swiss cantons.
5. **No surface-water text or coordinates** are used in this file, so the three water-body columns are empty
   everywhere and no water-body claim is implied.
6. No population was invented: all figures are `POP_2021` from the LAU 2021 list.

## Reuse terms

`data/search/CH/reuse.csv` now carries the terms of the 6 sources behind this file's `found` rows:

| `reuse` | `found` rows | Sources |
|---|---|---|
| `not stated` | 3 | Stadt Zug, Korporation Baar-Dorf, Korporation Unterägeri (Impressum with no licence or reuse terms) |
| `not allowed` | 2 | **WWZ AG** (all rights reserved, reproduction prohibited without written consent) and **WGR** (written consent required for any use) |
| `allowed with conditions` | 1 | trinkwasser.ch (SVGW) — attribution required, all other rights reserved |

The two `not allowed` sources are the only origin statements for Cham and Risch; the maintainer decides whether the
facts (a category and a share) may be published with a bare citation instead of the wording.
