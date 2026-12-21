# United Kingdom, Scotland (GB-SCT): drinking-water source search

One row per **council area** (32), the stable Scottish unit: Scotland has a single public supplier, Scottish Water, and
no open zone-by-source register, so the council area is the level at which the sources can be evidenced.

- **32 rows**, 32 `found` (100%), 0 `needs check`, 0 `no source found`.
- **Category:** `Surface water` 32.
- **Confidence:** high 5, medium 17, low 10.
- **Water body named:** 31 of 32 rows (the blank is West Dunbartonshire: no page opened names the raw water of
  Blairlinnans WTW). No coordinates: no source or official register gave an intake point in this pass.
- **Population:** ONS mid-2025 estimates per council area (Nomis dataset NM_31_1, all ages), in
  `GB_SCT/municipalities.csv` and copied by `make_csv.py`; the validator's "sourced population" is 100%.
- **Map:** drawn from ONS council-area boundaries (`GB/ons_lad_dec2025_buc_sct_ni.geojson`, Local Authority Districts
  December 2025, ultra generalised, Scotland and Northern Ireland only; Open Government Licence v3, contains OS data
  © Crown copyright and database right 2025), through the `GB` entry of `BOUNDS` in `scripts/build_search.py`.

## What was searched

| File | Contents |
|---|---|
| `data/search/GB_SCT.csv` | the 32 council-area rows |
| `data/search/GB_SCT/municipalities.csv` | the search list: 32 ONS council codes and names |
| `data/search/GB_SCT/make_csv.py` | writes the CSV from the row list (so a correction means one edit + rerun) |
| `data/search/GB_SCT/check_sources.py` | re-opens every `source_url` and checks the quoted words are on the page |
| `data/search/GB_SCT/fetch_text.py` | helper: prints a page's or PDF's text (browser-like headers; `pdftotext` for PDFs) |
| `data/search/GB/leads.md` | 12 checked leads (the country file, shared with the rest of GB) |
| `data/search/GB/reuse.csv` | reuse terms of every source used |

`python data/search/GB_SCT/check_sources.py` prints `ALL SOURCES OK` for all 25 sources; `python
data/search/validate_countries.py --require-leads GB_SCT` prints `ALL OK`.

## Method and datasets

Leads first (see `GB/leads.md`). The result: **there is no Scottish equivalent of SINAC/VEETI** — no public register of
supply zones with their sources. The evidence is per-area statements that pair (a) a water treatment works, (b) the
reservoir, loch or river it abstracts, and (c) the towns or council areas it serves. These pages carry all three:

| Dataset | URL | What it gave |
|---|---|---|
| Scottish Water, reservoir / investment / news pages | https://www.scottishwater.co.uk/in-your-area/investments-in-your-area/gladhouse-reservoir (and the pages in the CSV) | the per-area statements behind 25 rows, e.g. "Gladhouse Reservoir is a drinking water source to 150,000 customers in Midlothian", "Black Esk Reservoir supplies over 40,000 homes and businesses" |
| Scottish Water, "Where water comes from" | https://www.scottishwater.co.uk/your-home/your-water/water-quality | "Surface water supplies most of our customers" — the national qualitative majority, used only where no area statement exists |
| Scottish Government, Hydro Nation annual report 2021 | https://www.gov.scot/publications/hydro-nation-annual-report-2021/pages/3 | the Katrine aqueduct and the towns served by Milngavie and Balmore WTWs (Glasgow, East Dunbartonshire, North Lanarkshire, Falkirk, West Lothian) |
| DWQR, annual reports 2021-2025 | https://dwqr.scot/information/annual-report | per-works service areas and raw waters in incident write-ups (Glendevon WTW "serving Fife, Clackmannanshire and Kinross-shire"; "Daer WTW (South Lanarkshire)") |
| River South Esk Catchment Partnership | https://theriversouthesk.org/issues/water-as-a-resource/drinking-water-supplies | "The main source ... for residents in ... Angus, is Loch Lee ... and Loch of Lintrathen and Backwater Reservoir" |
| Council documents (Moray Evidence Report) | https://www.moray.gov.uk/media/4pxndqxe/file155614.pdf | each Moray works and the settlements it serves |

Read as a set, the sources agree: Scotland's public supply is overwhelmingly surface water (reservoirs and lochs),
with groundwater (boreholes, springs) confined to small works — the national picture in the Scottish Water adaptation
plan ("over 420 water sources with a mix of reservoirs, lochs, rivers, boreholes and springs ... Relatively few people
get their water from boreholes").

## What is not covered

- **Clackmannanshire**: the regulator names one of Glendevon WTW's sources, "one of the Glendevon sources (Castlehill
  reservoir)" (DWQR incident assessment, October 2024); the other sources are not named. Still `low`.
- **West Dunbartonshire**: no page opened names the raw water of Blairlinnans WTW (DWQR's 2017 audit and 2024 incident
  assessment do not). `found`/`low` on Scottish Water's national statement, blank `water_body`. A human with the DWQR
  data return (which lists every raw water source per works) could fill it in minutes.
- **Partial rows** (works statement covers part of the council area, rest not evidenced): Moray (only Glenlatterach's
  source is documented), Na h-Eileanan Siar (North Uist only), Scottish Borders (Peebles area only), Shetland (Lerwick
  and the Mainland only), Inverclyde and Renfrewshire (works service areas, intake named in a second page), East
  Renfrewshire (Daer via the 2025 switch), Highland (Inverness/Nairn works only).
- **Ayrshire** rows rest on "much of Ayrshire", which is a utility-level statement about three councils, not one.
- **No coordinates** anywhere: the sources name reservoirs but give no intake points; estimating them from a map is
  forbidden.

## Notes for the merge

1. **`lau_id` is not a GISCO LAU_ID.** GB has no LAU units in `lau_2021_list.csv`, so `lau_id` holds the **ONS GSS
   council-area code** (`LAD25CD`, e.g. `S12000049` Glasgow City). The map joins it to the ONS boundary file named
   above (`BOUNDS["GB"]` in `scripts/build_search.py`, added 2026-12-21; it also draws `GB_NI`).
2. **Population** was added on 2026-12-21 (ONS mid-2025, see above).
3. **Every row is `Surface water`.** That is what the sources say, but it also means the file adds water bodies and
   confidence, not a contrast between categories. A merge that shows Scotland as a single colour is correct.
4. **Conflict with `README.md`.** The repository's gap table says "Scottish Water says groundwater supplies most
   customers (qualitative, no share), not used". The page read today says the opposite: "Surface water supplies most of
   our customers. A few receive their tap water from groundwater sources." The README line should be corrected when
   this file is merged.
5. **Utility-level rows:** Clackmannanshire, West Dunbartonshire (national statement), East Ayrshire, North Ayrshire,
   South Ayrshire, Moray, Inverclyde, Renfrewshire, Na h-Eileanan Siar, Shetland (works or "much of Ayrshire" coverage).
   Each says so in `notes`; nine of these are `low`.
6. **Water bodies are named as the source names them**, including the works that stores or transfers the water
   (e.g. "Glencorse Reservoir" for Edinburgh, which the Glencorse article says "will also be utilised").

## Reuse terms

Recorded in `data/search/GB/reuse.csv` (25 sources). Of the 32 `found` rows:

| `reuse` | rows | sources |
|---|---|---|
| `not allowed` | 17 | Scottish Water (11 source names: all rights reserved), BBC, EPS Water, Envirotec, The Orcadian |
| `allowed with conditions` | 8 | Scottish Government and DWQR (Open Government Licence, attribution), NatureScot (personal/internal, non-commercial use only) |
| `not stated` | 7 | Water Projects Online (5 articles), Renfrewshire24, River South Esk Catchment Partnership |

The **`not allowed`** sources are the ones a public release would have to replace or re-word: Scottish Water's own
pages (which carry most of the evidence), BBC, EPS Water, Envirotec and The Orcadian. The facts themselves (a works
serves a town, a reservoir supplies a works) are not copyrightable, but the wording quoted here is.
