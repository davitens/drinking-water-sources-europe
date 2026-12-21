# United Kingdom, Northern Ireland (GB-NI): drinking-water source search

One row per **district** (11 local government districts), the stable Northern Ireland unit: GB has no GISCO LAU units,
the public supply is one company (NI Water), and the regulator publishes its water supply zones by district.

- **11 rows**: 11 `found` (100%), 0 `needs check`, 0 `no source found`.
- **Category:** `Surface water` 11.
- **Confidence:** medium 10, low 1 (Derry City and Strabane).
- **Water body named:** 11 of 11 rows. No coordinates: no page opened gives an intake point for these works, and
  estimating one from a map is forbidden.
- **Population:** 11 of 11 rows (NISRA mid-2024 LGD estimates), 1,927,855 people in the file → the validator's
  "sourced population" is 100%.
- **Population served:** NI Water reports 1,928,880 domestic customers, "99.9% of the total population of Northern
  Ireland" (2025 report, p.13) — the same population as the 11 districts.

## What was searched

| File | Contents |
|---|---|
| `data/search/GB_NI.csv` | the 11 district rows |
| `data/search/GB_NI/municipalities.csv` | the search list: 11 ONS GSS district codes (N09000001–N09000011), names, NISRA mid-2024 population |
| `data/search/GB_NI/make_csv.py` | writes the CSV from one row list (a correction is one edit + rerun) |
| `data/search/GB_NI/check_sources.py` | re-opens every `source_url` and every page named in `notes`, and checks the quoted words are there |
| `data/search/GB_NI/fetch_text.py` | helper: prints a page's or PDF's text (browser-like headers; `pdftotext` for PDFs) |
| `data/search/GB/leads.md` | 20 checked GB leads, 8 of them Northern Ireland (the country file, shared with Scotland) |
| `data/search/GB/reuse.csv` | reuse terms of every source used, Scotland and Northern Ireland |

```bash
python data/search/GB_NI/check_sources.py                 # ALL SOURCES OK (6 URLs, 84 phrases)
python data/search/validate_countries.py --require-leads GB_NI   # ALL OK
```

**Rechecked after writing:** all 6 URLs were re-opened by `check_sources.py` and all 84 quoted phrases (every
`Water comes from` line, every `Supplies` figure, every one of the 104 zone names, the three national-share figures and
the zone populations in DWI Table 3) were found on the page. All 11 rows were then read again one by one against the
source: category (`Surface water`, from the works each row names, not from the national figure), `water_body` (the
catchment page's own wording, including its spellings) and `source_url` (the same catchment page for all 11, since that
is where the raw water is stated).

## Method and datasets

Leads first (`GB/leads.md`). The result: **there is no NI equivalent of SINAC**, but Northern Ireland is the one GB
region where both halves of the evidence are official and complete, because they come from two different publishers:

1. **NI Water publishes the source of each works.** Its catchment page has one block per works, each with a
   `Water comes from:` line, a `Supplies:` figure and the nearest town. 23 of NI Water's 24 water treatment works have
   a block (the 24th, Carran Hill, is covered by a case study instead).
2. **The regulator publishes which works serves which district.** Appendix 3 of the annual report lists, council by
   council, the "2025 water supply zones wholly or partially within the council area". NI Water's register names every
   zone after the works that supplies it (`ZN0401 Dunore Point Antrim`, `ZS0503 Castor Bay Stoneyford`), and the
   report defines a zone as an area "normally supplied from a single water supply source or combination of sources".

So the district row is: the works named in that district's zone names → the `Water comes from:` line of each of those
works. 104 zone entries across the 11 districts (a zone that crosses a boundary appears in each district's list, and
several zones are named for a service reservoir rather than a works).

| Dataset | URL | What it gave |
|---|---|---|
| NI Water, "Where are our drinking water catchments?" | https://www.niwater.com/about-your-water/watercatchment/where-are-our-drinking-water-catchments | the raw water of 23 works: Lough Neagh (Dunore Point, Castor Bay), Silent Valley and Lough Island Reavy (Drumaroad), River Faughan (Carmoney), Altnaheglish/Banagher (Caugh Hill), Altnahinch, Ballinrees, Killylane, Dungonnell, Dorisland/Copeland/Lough Mourne/Woodburn, Lough Bradan, Lough Fea, Lough Macrory, Glenhordial, Seagahan dam, Clay Lake, Upper and Lower Lough Erne, Derg/Strule, plus the two borewells (Moneymore, Rathlin) |
| NI Water, Drinking Water Quality Annual Report 2025 | https://www.niwater.com/media/rp0n3ud5/2025-ni-water-drinking-water-quality-annual-report.pdf | the zone list per council area (Appendix 3); the national input by source (boreholes 0.1%, impounding reservoirs 43.8%, river abstractions 56.1%); "Raw water is drawn from Lough Neagh to supply our Dunore Point, Moyola, and Castor Bay water treatment works ... such as Portadown, Antrim, parts of Belfast and parts of Newry" |
| DWI (NIEA), Drinking Water Quality in Northern Ireland 2025 | https://www.daera-ni.gov.uk/sites/default/files/2026-11/Drinking%20Water%20Quality%20in%20Northern%20Ireland%2C%202025_0.PDF | the regulator's account of the same year: 24 works, 288 service reservoirs, 64 zones; no per-works source |
| DWI (NIEA), water quality tables 2024 | https://www.daera-ni.gov.uk/sites/default/files/2026-02/DWI%20-%20Annual%20Report%202024%20-%20Drinking%20Water%20Quality%20Tables.PDF | Table 1 "Ground 0.1% / Surface 99.9% / Mixed-Other 0%"; Table 2 zones per council (used to cross-check Appendix 3); Table 3 population and volume per zone (used to order the water bodies of the larger works first) |
| Causeway Coast and Glens Borough Council, Environmental Services report 2017 | https://causewaycoastandglens.gov.uk/assets/minutes/ITEM_13_-_170801_ES_Water_Quality_NI_Report_item.pdf | the only page found linking the Corrody (Derry city) zone to a works: a Corrody contravention "was caused by treatment issues at Caugh Hill WTW" |
| BRE Group, Carran Hill WTW case study | https://bregroup.com/case-studies/carran-hill-water-treatment-works | "The works treats water from nearby Lough Ross" — the one works with no NI Water catchment page |
| NISRA, 2024 mid-year population estimates | https://www.nisra.gov.uk/system/files/statistics/2025-09/MYE24-POP_TOTALS.xlsx | population of the 11 districts (sheet `Flat`, 2024, `Unrounded`) |

Read as a set the sources agree, and agree with the national figures: Northern Ireland's public supply is surface
water almost without exception. Groundwater is 0.1% of the volume and two borewells — Moneymore (Mid Ulster) and
Rathlin Island (Causeway Coast and Glens) — serve 2,313 and 144 people. That is far too small to make any district
`Mixed`, so all 11 rows are `Surface water`.

## What is not covered

- **No zone-level file.** This is a district file; the map's unit for GB is the district. A zone-level pass would be
  possible (64 zones, each with a stated works) but would need the zone polygons, which are not public.
- **Corrody (Derry city)**, the largest zone in both Derry City and Strabane (59,806 people) and Causeway Coast and
  Glens, has no NI Water catchment page. Its works is inferred from a 2017 council paper (Caugh Hill) and NI Water's
  2020 statement that Carmoney WTW is "an essential source of water for customers throughout Derry city". Either way
  the zone is surface water; the Derry City and Strabane row is `low` for this reason.
- **Service-reservoir zones** (Belfast Purdysburn, Belfast Ballyhanwood, Belfast Breda North/South, Belfast Oldpark,
  Poleglass Dunmurry, Lisburn South, Belfast Purdysburn) are named after a reservoir, not a works. Their supplying works
  is not stated in the sources opened; those rows say how many of their zones are in that position (7 of 15 in Belfast,
  4 of 12 in Lisburn and Castlereagh, 1 of 8 in Ards and North Down).
- **No coordinates** anywhere: the catchment page names reservoirs and rivers but gives no intake points.
- **No district-level source share**, so nothing here says how much of a district comes from which works; the water
  bodies are listed main-first, ordered by the population of that water body's largest zone inside the district
  (DWI 2024 Table 3, e.g. Castor Bay Tandragee 54,407 before Fofanny Dromore 34,530 in Armagh City, Banbridge and
  Craigavon). That is an ordering, not a share.

## Notes for the merge

1. **`lau_id` is not a GISCO LAU_ID.** GB has no LAU units in `lau_2021_list.csv`, so `lau_id` holds the **ONS GSS
   district code** (`N09000001`–`N09000011`), as used by ONS and NISRA. Codes and names come from the ONS Open Geography
   layer `LAD_APR_2025_UK_NC_v2` (queried for `CTRY = 'N'`) and match NISRA's LGD codes exactly, so a boundary file keyed
   on the GSS code joins without a lookup. The map joins it to `GB/ons_lad_dec2025_buc_sct_ni.geojson` (ONS Local
   Authority Districts December 2025, ultra generalised) through `BOUNDS["GB"]` in `scripts/build_search.py` (2026-12-21).
2. **Population is filled**, from NISRA's MYE 2024 `Flat` sheet, `type = Unrounded`. It sums to
   1,927,855, against NI Water's 1,928,880 domestic customers for 2025 — a 0.05% difference, from different years.
3. **Every row is `Surface water`.** As in Scotland, that is what the sources say. The value of this file is the water
   bodies (Lough Neagh, Silent Valley, Lough Erne, the Faughan, the Banagher/Glenedra system) and the fact that the
   whole country now has an original value instead of the national average.
4. **Conflict with `README.md`.** The gap table says "NI Water's split is 99.4% surface water (government strategy), not
   yet placed: its polygons are not in the GISCO layer". Two corrections: the current figure is **99.9% surface / 0.1%
   ground** (DWI 2024 Table 1; NI Water 2025 gives 43.8% impounding reservoirs + 56.1% river/lough abstractions + 0.1%
   boreholes), and the file is now district-level, so the map can show it as a zone layer once the boundary is added.
5. **One `low` row:** Derry City and Strabane (Corrody unresolved). The other ten are `medium`: each rests on two
   official statements (works → source, and zone → district), not on the national figure alone. No row rests on a
   national statement; the national figures are only in `notes`.
6. **Zone codes changed between years** (2024: `ZN0102/ZN0103 Ballinrees`, `ZS0503 Forked Bridge Stoneyford`; 2025:
   `ZN0104/ZN0105 Ballinrees`, `ZS0503 Castor Bay Stoneyford`). The rows use the 2025 codes and names.
7. **A future pass** could use the "Postcode v Zone Lookup by Year" on OpenDataNI to weight a district's population by
   zone, which would turn "largest works first" into a real share and could split a district between works.

## Reuse terms

Recorded in `data/search/GB/reuse.csv` (now 34 rows: 26 Scotland, 8 Northern Ireland). Of the 11 `found` rows:

| `reuse` | rows | sources |
|---|---|---|
| `not allowed` | 11 | NI Water (catchment pages, the 2025 annual report, the 2020 North West news release). Every row's `source_name` and `source_url` is an NI Water page or PDF, and NI Water's legal notice allows only "your own personal and domestic, non-commercial use" |

Nothing else carries a value in this file, so the table is short — but that is worth flagging for the maintainer:

- **All 11 rows rest on NI Water content, which is `not allowed`.** The facts (a works serving a town, a reservoir
  supplying a works) are not copyrightable, but the quoted wording is, and the evidence text here is mostly quotation.
- **The same annual report and the same zone registers are republished on OpenDataNI under the UK Open Government
  Licence v3** (`data/search/GB/reuse.csv`, row "OpenDataNI, Northern Ireland Water Drinking Water Quality Public
  Registers…"). Swapping `source_url` to that copy would still leave the catchment page unsourced under OGL, so the
  maintainer may prefer to paraphrase rather than quote NI Water, or to hold GB-NI out of the public release.
- The supporting pages are cleaner: the DWI tables and NISRA population are **Open Government Licence v3**
  (`allowed with conditions`, attribution), the council zone report is `not stated`, and the BRE case study is
  `not allowed`.
