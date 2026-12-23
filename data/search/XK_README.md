# Kosovo (XK) — main drinking-water source per municipality

Output: `data/search/XK.csv` (38 rows, one per municipality), built by `data/search/XK/build_xk.py`.
Helper files: `data/search/XK/municipalities.csv`, `leads.md`, `reuse.csv`.

## Municipality list

Kosovo is **not** in the GISCO LAU 2021 file, so the list was built separately:

- **Source:** geoBoundaries `gbOpen XKX ADM2` — <https://www.geoboundaries.org/api/current/gbOpen/XKX/ADM2/>
  (boundaryID `XKX-ADM2-46174442`, build 2026-11-02, 38 units, licence CC BY-SA 2.0, boundary source
  OpenStreetMap/Wambacher).
- **`lau_id` = the geoBoundaries `shapeID`** (e.g. `46174442B58319520988808` for Prishtinë). The `shapeName` is kept
  in `municipalities.csv` and repeated in every row's `notes`, so the polygons can be joined back. There are no LAU
  codes and no GISCO population for Kosovo.
- **Names** are the Albanian official forms (Prishtinë, Pejë, Gjakovë, Mitrovicë, Mitrovica e Veriut …). The
  geoBoundaries `shapeName` is the English form ("Municipality of Peja") and is in `notes`.
- **Population:** Kosovo Agency of Statistics, census 2024 first final results, table 4.4 —
  <https://askapi.rks-gov.net/Custom/525e04d7-4fcf-406c-81b0-ae57721ab464.pdf>. The 38 values sum to **1,585,566**,
  the published census total. The four northern municipalities (Leposaviq 3,185; Zubin Potok 763; Zveçan 434;
  Mitrovica e Veriut 2,326) largely boycotted the census: ASK estimates about 9,500 / 3,400 / 2,900 and roughly
  17,000 respectively, so these four are understated here (noted in their rows).

Drawn on the map from `XK/gb_xkx_adm2_simplified.geojson` (geoBoundaries gbOpen XKX ADM2, simplified geometry,
CC BY-SA 2.0), listed in `BOUNDS` in `scripts/build_search.py` and joined on `lau_id` = `shapeID` (all 38 match).
The licence is share-alike, so the file is not kept in the repository: `scripts/build_search.py` downloads it from
geoBoundaries when missing, and the dataset has the zones without geometry (`data/places_xk_search_zones.csv`).

## Result

| Status | Rows |
|---|---|
| found | **29** |
| needs check | **5** |
| no source found | **4** |
| **total** | **38** |

Sourced population: **96%** of the file's population (`status = found`).

| Category (29 found rows) | Rows | Population |
|---|---|---|
| Groundwater | 12 | 507 k |
| Surface water | 17 | 1,018 k |
| Mixed | 0 | — |

| Confidence | Rows |
|---|---|
| high | 7 |
| medium | 12 |
| low | 10 |

Groundwater rows are springs and well fields (Pejë, Istog, Deçan, Junik, Klinë, Prizren, Suharekë, Malishevë,
Kaçanik, Kamenicë, Viti, Mamushë). Surface-water rows are the reservoirs and canal of the two northern systems
(Batllava, Badovc, Ujman/Ibër-Lepenc), the Radoniq reservoir, the Përlepnica reservoir, the Radesha river capture and
the Pleshinë plant. No `Mixed` and no `Bank filtration` row was justified: no source gave shares with neither kind
above 50%, and no source used the words "bank filtration".

## Main datasets and pages

| Source | URL | What it gives | Rows |
|---|---|---|---|
| AMMK/KEPA, *Status Report of Water in Kosovo 2020* | <http://ammk-rks.net/assets/cms/uploads/files/ANGLISHT_WEB_uji(1).pdf> | 34 declared sanitary protection areas naming source + municipality (springs, wells, river captures); reservoir table with users and a drinking-water flag | 3 |
| MMPHI, *Water management issues in Kosovo* (draft, March 2026) | <https://mmphi.rks-gov.net/MMPHIFolder/OtherDocuments/SHQIP_Raporti_SWMI_9-Mars-2026.pdf> | Declared protection zones by basin; Radoniq as the main source for Gjakova and Rahovec; Junik/Deçan spring complexes | 2 |
| KRU Hidrodrini (Peja), company history | <https://kruhidrodrini.com/historiku> | Source per operational unit: Peja, Istog, Klinë, Junik, Deçan | 3 |
| KRU Hidroregjioni Jugor (Prizren), annual report 2022 | <https://hidroregjioni-jugor.com/wp-content/uploads/2025/07/Raport-vjetor-2022.pdf> | Springs of Prizren, Radesha capture in Dragash, Novak well for Mamusha, Banja spring for Malisheva | 3 |
| KRU Gjakova, water production | <https://kru-gjakova.com/prodhimi-i-ujit/> | Radoniq reservoir as raw water | 1 |
| KRU Hidromorava, audited statements 2023 / annual report 2022 | <https://documents1.worldbank.org/curated/en/099010625064541600/pdf/P169150-8d090258-c9b2-4ba1-ae8c-4a0c7781f34e.pdf> | 60% of the service area from the Përlepnica dam; Letnica spring for Viti | 2 |
| KRU Prishtina, website | <https://kru-prishtina.com/> | The eight municipalities it serves | 2 |
| KRU Mitrovica, site + service notice (via Arbresh.info) | <https://www.kru-mitrovica.com/about/> | Service area and the Shipol/Balincë plants on Ibër-Lepenc canal water | 5 |
| KRU Bifurkacioni, business plan 2026–2028 | <https://me.rks-gov.net/njpmnp/wp-content/uploads/sites/3/2026/08/Rishikimi-i-Planit-te-Biznesit-2026-2028.pdf> | Pleshinë plant = main treatment object of the service area | 2 |
| Municipality of Kamenica, development plan 2024–2032 | <https://kamenice.rks-gov.net/wp-content/uploads/2024/11/Projekt-PLANI-ZHVILLIMOR-KOMUNAL-2024-2032.pdf> | "supplied from groundwater through wells by pumps" | 1 |
| Municipality of Kaçanik, development plan 2024–2029 | <https://kacanik.rks-gov.net/wp-content/uploads/2023/12/draft_pvm-komunakacanik.pdf> | 24 named springs used by the shared water systems | 1 |
| MDPI *Sustainability* 15(21):15554 | <https://www.mdpi.com/2071-1050/15/21/15554> | Badovc plant and lake supply Graçanica | 1 |
| Univ. of Prishtina, Faculty of Civil Engineering | <https://fin.uni-pr.edu/desk/inc/media/8CD08B63-A1BB-4D05-9F13-65381C40ECAE.pdf> · <https://fin.uni-pr.edu/desk/inc/media/DFBB38BF-24D6-4FE8-A1BA-81085CE84A27.pdf> | Prishtina supplied from Batllava/Badovc/Ujman; Istog spring supplies Istog | 2 |

No per-municipality register exists: the ARRU/WSRA regulator publishes the seven RWC licences as **scanned
image-only PDFs** (no text layer) and the sector database SISHU is behind a login. The route taken was therefore
utility-first: the RWCs name the municipalities they serve, and each RWC names its sources. Details and verdicts in
`XK/leads.md`.

## What is not covered

| Municipality | Status | Why |
|---|---|---|
| Shtime | needs check | KRU Prishtina names it as served, but nothing found says from which source. |
| Novobërdë, Ranillug, Partesh | needs check | KRU Hidromorava's Gjilan unit serves them (Kamenica environmental plan), no source statement. |
| Hani i Elezit | needs check | KRU Bifurkacioni serves it; the Pleshinë plant's raw water is not named anywhere found. |
| Shtërpcë, Kllokot, Leposaviq, Zubin Potok | no source found | Not searched (time box). The last two are the northern municipalities outside the RWC service areas. |

Also worth a later pass: the eight OCR-able ARRU licence PDFs (they fix each service area officially) and KRU
Hidroregjioni Jugor's image-only water-safety plan, whose table lists every supply system with its source and the
villages it serves.

## Merge warnings

- **`lau_id` are geoBoundaries `shapeID`s, not LAU codes.** Kosovo has no GISCO LAU units; join through
  `XK/municipalities.csv` (`lau_id` ↔ `shapeID`) once `BOUNDS` in `scripts/build_search.py` has an XK entry.
- **Utility-level rows.** All 29 `found` rows rest on an operator or register statement, and 19 of them use the
  operator's statement applied to the municipalities it names as served. The weakest are the **10 `low`-confidence
  rows**: Mitrovicë, Vushtrri, Skenderaj, Zveçan, Mitrovica e Veriut (KRU Mitrovica / Ibër-Lepenc canal), Fushë Kosovë,
  Drenas, Obiliq, Lipjan (KRU Prishtina / Shkabaj canal) and Ferizaj (Pleshinë plant). The share of canal/lake water per
  municipality is not published; `Mixed` would be wrong without a share, but treat them as weaker than the rest.
- **Zveçan and Mitrovica e Veriut are supplied "in bulk"** by KRU Mitrovica; their own distribution is not documented.
- **No `water_body` for Ferizaj and Lipjan** — neither source names the water body the plant draws from. Do not fill
  them from proximity (Badovc lake lies in Lipjan municipality, but no source says Lipjan town drinks from it).
- **No coordinates** in `water_body_lat/lon`: no source or official register gave an intake point that could be
  quoted. The Kaçanik plan does give Gauss-Krüger coordinates for its springs, which would need reprojection to WGS84
  and was left out rather than converted by hand.
- **Kamenicë** is typed `Groundwater` on the municipality's own wording ("groundwater sources exploited through wells"),
  although the plan adds that the largest volume comes from a drainage system under the Kriva Reka riverbed. If the
  maintainer prefers a stricter reading, it would be `Bank filtration`; the row says so in `notes`.
- **Klinë** is typed `Groundwater` from the source the operator calls the supplier of the town (Jarina spring), but the
  same plant also takes river water from the Drini i Bardhë; no shares are published.
- **Population of the four northern municipalities** is the boycotted census count (see above), not the ASK estimate.

## Reuse terms

`XK/reuse.csv` covers all 15 source names used by `found` and `needs check` rows. Of the 29 `found` rows:

| `reuse` | Found rows | Sources |
|---|---|---|
| `not stated` | 23 | KRU Hidrodrini, KRU Hidroregjioni Jugor, KRU Prishtina, KRU Mitrovica site, KRU Bifurkacioni, KRU Hidromorava (both), AMMK, MMPHI, Ekonomia Online, both University of Prishtina papers, Kaçanik plan |
| `not allowed` | 5 | Arbresh.info (KRU Mitrovica notice: "Të gjitha të drejtat janë të rezervuara"), Komuna e Kamenicës (development plan and FLOWS plan: "Të gjitha të drejtat e rezervuara"), KRU Gjakova ("© … Të gjitha të drejtat e rezervuara") |
| `allowed` | 1 | MDPI *Sustainability* (CC BY 4.0) |

Nothing was dropped because of its terms; the `not allowed` sources are named here for the maintainer's decision.
