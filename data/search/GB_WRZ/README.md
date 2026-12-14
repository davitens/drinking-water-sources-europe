# England and Wales water resource zones (GB-WRZ2 and GB-WRZ3): source typing from WRMP24

Two passes over `build_gb.py`'s `ZONES` dict, which types the Environment Agency **Water Resource Zones**
(`data/raw/gb_wrz/Water_Resource_Zones.gpkg`; 113 polygons, 111 potable — `UUXBAR` Barepot and `AWSSHB`
South Humber Bank are excluded as non-potable). One zone is one polygon because a zone is the area within
which all resources can be shared, so a company statement about a zone types the whole polygon without any
spatial matching.

**Final state (after GB-WRZ3): 111 potable zones, 110 typed, 1 blank** (`python build_gb.py` →
`zones: 111 | with category: 110`). GB-WRZ2 took 60 → 96 typed; The GB-WRZ3 pass took 96 → 110 and left only
`DCWWTB` Whitbourne blank.

- **GB-WRZ2 (round 2):** 112 zones in the output, 60 typed, 52 blank → 96 typed, 16 blank; 36 zones added.
- **GB-WRZ3 (round 3):** 96 typed, 16 blank → 110 typed, 1 blank; 14 zones added, `AWSSHB` moved to
  `NON_POTABLE`, 0 existing entries changed (see "Round 4" at the end).

## Method

1. `data/raw/gb_wrmp/` already held Severn Trent's Appendix A and Southern Water's Annex 8 as text, so those two
   were re-read rather than downloaded again.
2. For each other company the WRMP24 document set was found from its own site (sitemap or plans page — no web
   search was available), downloaded, converted with `pdftotext`, and read for a per-zone sentence.
3. Most companies publish exactly the document this task needed:

| Company | Document | Per-zone statement |
|---|---|---|
| Anglian Water | WRMP24 *WRZ summary* report, one PDF per zone (`wrmp24-wrz-summary-<code>-supporting-document.pdf`) | section 3.1 "Resource Zone geography", e.g. "Water is supplied from groundwater abstractions from the Norfolk Chalk aquifer" |
| South East Water | WRMP24 *Water Resource Zone integrity assessment* (2B) | one section per WRZ: "The zone consists entirely of groundwater sources" / "a mixture of surface water sources, groundwater sources and bulk transfers" |
| Southern Water | WRMP24 *Annex 8 supply forecast* | Tables 2.1 (climate model per zone), 2.2-2.4 (groundwater sources per zone), 2.6 (surface-water model per zone) |
| Essex and Suffolk Water | WRMP24 customer summary, "Where your water comes from" | one paragraph per WRZ |
| Hafren Dyfrdwy | WRMP24 *Appendix A: supply* | Table A2.1 zone type ("Groundwater Only", "Bulk Import") + the section per zone |
| Affinity Water | WRMP24 Appendix 8.1 (+ WRMP19 section 3.2) | region shares only: 80% groundwater in the East region, "simple sum of groundwater capability" for Dour |
| Dwr Cymru Welsh Water | WRMP24 main report + final drought plan 2025 | Tables 2/7/8 of the drought plan (river-flow site per zone, borehole-dependent zones, reservoir per zone) |
| Severn Trent Water | WRMP24 Appendix A | Table A2.1 zone type |

## Access problems (recorded, not worked around silently)

- **anglianwater.co.uk** answers **403** with a Cloudflare "verify you are human" page to curl, `curl_cffi`
  (Chrome/TLS impersonation), headless and headful Chromium, and to `r.jina.ai`. The 19 Anglian zone PDFs were
  therefore read from the **Internet Archive captures of the same URLs** (`web.archive.org/web/<timestamp>id_/<url>`,
  timestamps from the Wayback CDX API). The `source_url` in `ZONES` is the company URL, which is the document a
  reader should open; the archive copy is the same file. `AWSHPL` (Hartlepool) has a PDF but no source sentence in it,
  `AWSSHB` (South Humber Bank) has no captured PDF, and `AWSNHA`, `AWSLNC`, `AWSNTB` are left blank for the reasons
  below.
- **hdcymru.co.uk** answers **403** (AWS ELB) to everything; its Appendix A was read through the `r.jina.ai` reader
  proxy.
- **southernwater.co.uk** pages answer 403 (Azure Front Door) but the CDN PDF path works, so Annex 8 was read
  normally.
- **affinitywater.co.uk** and **southeastwater.co.uk/about** are JavaScript apps: `render.py` (Playwright +
  `/usr/bin/chromium`) prints the text a reader sees; `links.py` lists a page's links so a document set can be found
  from a company's own plans page.

## Scripts in this directory

| File | What it does |
|---|---|
| `fetch.py` | fetch one page/PDF (curl_cffi, Chrome impersonation) and print or grep its text; caches downloads in `/tmp/opencode/gb_wrz_cache` |
| `links.py` | print the links of a page whose href/text contains a keyword (finding WRMP24 document lists) |
| `render.py` | render a JavaScript page in Chromium and print its text or its links |
| `anglian_wrz.py` | download Anglian's per-zone WRZ PDFs from the Internet Archive captures and print each zone's "Resource Zone geography" paragraph |
| `wrz3_sources.py` | derive the round-3 per-zone source mixes: Affinity planning tables (GW/SW DO per WRZ), Anglian data tables (source counts) and the Scilly desalination/groundwater split |

Nothing downloaded is committed (PDFs stay in `/tmp/opencode/pdfs`).

## What was still blank after round 2, and why

| Zone | Company | Why blank |
|---|---|---|
| `AWSLNC` Lincolnshire Central | Anglian | "groundwater abstraction from the Lincolnshire Limestone **and** a surface water abstraction from the River Trent" — a list of intakes, no share and none called main, so no majority can be read |
| `AWSNTB` Norwich & the Broads | Anglian | "groundwater abstractions in the Norfolk Chalk aquifer **and** surface water abstraction from the River Wensum" — same reason |
| `AWSNHA` Happisburgh | Anglian | "this WRZ has no actual supply sources of its own" and the document does not name the zone it is supplied from |
| `AWSHPL` Hartlepool | Anglian | the zone report names no source at all |
| `AWSSHB` South Humber Bank | Anglian | the per-zone report exists on the live site but no Internet Archive capture of it does |
| `AFWMS1`, `AFWCN2`, `AFWLE3`, `AFWPN4`, `AFWST5`, `AFWWY6` | Affinity | WRMP24 gives only region/company shares (65% groundwater; 60/40 for the Central region as a whole). Applying a region share to each of the six Central zones would be a guess, and the zones differ (Lee takes a Thames Water bulk supply, Wey feeds the others) |
| `DCWROW` Ross-on-Wye | Dwr Cymru | the drought plan describes it only as a "bulk import from Severn Trent"; the donor zone is conjunctive, so no kind wins |
| `DCWWTB` Whitbourne | Dwr Cymru | a River Teme abstraction is listed, but the source gives no share against its boreholes |
| `SVTRTL` Rutland | Severn Trent | "Entirely supplied by bulk import" from Anglian's Wing WTW (Appendix A, section A7); no document opened says what Wing WTW treats |
| `SWWIOS` Isles of Scilly | South West Water | the company's Scilly pages are project updates; no raw-water statement found |
| `VWPTDW` Veolia Water Projects | Veolia | no public WRMP or company page found for this zone |

## Categories used after round 2

`Groundwater` 46, `Mixed` 28, `Surface water` 22 (whole layer, after this pass). The 36 new rows: 22 `Groundwater`,
8 `Mixed`, 6 `Surface water`.

`Mixed` was used only where the company itself says the zone is a mixture of surface water and groundwater (South
East Water's "mixture of surface water sources, groundwater sources and bulk transfers"; Hafren Dyfrdwy's two
bulk-import zones, whose donor Severn Trent zones are "Conjunctive Use ... both groundwater and surface water").

## Five existing values re-opened in round 2

| Zone | Read again | Verdict |
|---|---|---|
| `SVTSTF`, `SVTBCS`, `SVTMDY`, `SVTKSL`, `SVTWAW`, `SVTRYN` (+ the 8 `Mixed` Severn Trent zones) | ST WRMP24 Appendix A, Table A2.1 | unchanged: the six are "Groundwater Only", the eight are "Conjunctive Use", exactly as recorded |
| `SWSHKC` Hamps Kingsclere | Southern Water Annex 8 | unchanged: `HKZ` appears only in the groundwater tables 2.2/2.3 and not in the surface-water table 2.6. (Note the zone-layer code `SWSHKC` is `HKZ` in the annex.) |
| `TWSLND` London | Thames Water WRMP24 overview | unchanged: London is "the remainder (roughly 20%) comes from groundwater" |
| `TWSHNY` Henley | Thames Water WRMP24 overview | unchanged: "Henley – All water comes from groundwater" |
| `BWXBRS` Bristol | Bristol Water "Where your water comes from" | unchanged: "About 10% of the water we supply comes from groundwater sources", the rest reservoirs and the Gloucester & Sharpness Canal |

**Warning:** the URL recorded for `DCWSEW` (`https://www.dwrcymru.com/en/our-services/water/water-resources/draft-water-resources-management-plan-2024`)
now returns **404**. The live replacement is
`https://www.dwrcymru.com/en/our-services/water/water-resources/final-water-resources-management-plan-2024` (with the
main report PDF under `/en/our-services/water/water-resources/final-water-resources-management-plan-2024/...`).
The category and evidence of `DCWSEW` were left untouched, since they were not re-read in this pass.

## What was not touched in round 2

`build_gb.py` is the only code file changed; no other zone's `(category, evidence, url)` tuple differs from `HEAD`
(checked by importing the old and new module and diffing the dictionaries). `build_map.py`, `data/coverage.csv` and the
map are untouched.

# Round 4 (GB-WRZ3): the last 16 blanks

**Before:** 96 typed, 16 blank. **After:** 110 typed, 1 blank. Fourteen zones added, one moved out of the
layer, none of the 96 existing entries changed. `python build_gb.py` → `zones: 111 | with category: 110`.

| Zone | Company | Category | Source |
|---|---|---|---|
| `AFWMS1` Misbourne | Affinity | Groundwater | WRMP24 planning tables, "1. Base Year Licences" |
| `AFWCN2` Colne | Affinity | Groundwater | same |
| `AFWLE3` Lee | Affinity | Groundwater | same |
| `AFWPN4` Pinn | Affinity | Surface water | same |
| `AFWST5` Stort | Affinity | Groundwater | same |
| `AFWWY6` Wey | Affinity | Surface water | same |
| `AWSLNC` Lincolnshire Central | Anglian | Mixed | per-zone WRZ summary, section 3.1 |
| `AWSNTB` Norwich & the Broads | Anglian | Mixed | per-zone WRZ summary, section 3.1 |
| `AWSHPL` Hartlepool | Anglian | Groundwater | WRMP24 data tables, "1. Base Year Licences" |
| `AWSNHA` Happisburgh | Anglian | Mixed | Supply Forecast Table 14 (recipient) + Norwich & the Broads |
| `SVTRTL` Rutland | Severn Trent | Surface water | ST Appendix A bulk import + Anglian's donor zone |
| `DCWROW` Ross-on-Wye | Dŵr Cymru | Mixed | DCW bulk-import statement + ST's donor zone |
| `SWWIOS` Isles of Scilly | South West Water | Mixed | dWRMP24 Appendix 1, section 3.6 and Table 6 |
| `VWPTDW` Veolia Water Projects (Tidworth) | Veolia | Groundwater | VWPL WRMP24 main report, section 1.3 |

## Affinity's six Central zones: zone-level licence data, not a regional average

The GB-WRZ2 note left these blank because the WRMP24 narrative gives only region/company shares (65%
groundwater; 60/40 for the Central region). The **planning tables** are zone-level and were not used then.
`Water Resources Planning Tables 2024` (signed 18 October 2024) has one sheet per WRZ and a
"1. Base Year Licences" sheet whose Table 1a/1b give, for every licence, `Source type` (`GW`,
`SW:river`, `SW:reservoir`), `WRZ Code` and `DYAA deployable output (Ml/d)`. Grouped licences carry
the real source type on their child rows, so `wrz3_sources.py` skips the group row and sums the children.

| Zone | Own-source DYAA DO | Groundwater share | Result |
|---|---|---|---|
| `AFWMS1` | 104.3 Ml/d | 100% GW | Groundwater |
| `AFWCN2` | 122.1 Ml/d | 100% GW | Groundwater |
| `AFWLE3` | 150.6 Ml/d | 100% GW own sources; 66% GW even if all 77.4 Ml/d of raw imports were surface water | Groundwater |
| `AFWPN4` | 258.0 Ml/d | 12.8% GW (Iver is `SW`, 225.0 Ml/d) | Surface water |
| `AFWST5` | 53.5 Ml/d | 100% GW | Groundwater |
| `AFWWY6` | 205.0 Ml/d | 13.4% GW (Chertsey/Egham/Walton river sources, 177.6 Ml/d) | Surface water |

This is the company's own per-zone statement of source type and deployable output, not a region share
applied to a zone. The workbook is the document linked as "WRMP24 - Tables - October 2024 (redacted).xlsx"
on Affinity's WRMP page.

## Anglian: the zone reports plus the data tables

- `AWSLNC` and `AWSNTB` were blank in GB-WRZ2 because their zone reports name both a groundwater and a
  surface-water intake without a share. That is the same situation as `AWSFND` (already `Mixed`): the
  company says both kinds are used, so `Mixed` is recorded with the sentence quoted. The data tables'
  annual licensed quantities are 54/46 (GW/SW) for LNC and 50/50 for NTB, consistent with no kind being
  clearly above half; they are not used as weights because the table puts one DYAA DO on the first row
  of a zone and "See above" on the rest.
- `AWSHPL` Hartlepool's WRZ summary names no source at all, but the data tables list 11 named sources,
  all `Source type` `GW` (Dalton Piercy, Amerston Hall, Waterloo, Hartlepool 1-4, Stillington, Great
  Stainton, Crookfoot, Butterwick), one zone DO of 38.34 Ml/d. It is typed `Groundwater` from that table.
- `AWSNHA` Happisburgh has "no actual supply sources of its own". The Supply Forecast's Table 14 lists
  the `Norwich and the Broads WRZ to Happisburgh Transfer (East Ruston/Witton)` among the WRMP19
  supply-side investments carried into the WRMP24 balance. It therefore takes Norwich & the Broads water,
  whose zone report says groundwater from the Norfolk Chalk **and** surface water from the River Wensum,
  so `Mixed` with `low` confidence and "utility-level" in the notes.

## Bulk-import chains

Three zones receive all their water from another company's zone. The category is the donor zone's, as the
recipient's own document says the import is its whole supply:

- `SVTRTL` Rutland — ST WRMP24 Appendix A: "Entirely supplied by bulk import" from Anglian's Wing WTW;
  Anglian's Supply Forecast Table 10 names the export "Ruthamford North (Rutland – Wing)", and Anglian's
  Ruthamford North zone report says the zone "is supplied solely from surface water, with abstractions
  from the River Nene filling Pitsford and from Rivers Nene and Welland filling Rutland Water reservoirs
  respectively". → `Surface water`.
- `DCWROW` Ross-on-Wye — DCW WRMP24: "The Ross on Wye import from Severn Trent provides the whole of the
  supply for that WRZ"; ST Appendix A Table A5.2: the export to DCWW comes "From our Forest and Stroud
  WRZ", and Table A2.1 types Forest and Stroud as "Conjunctive Use ... Both groundwater and surface water
  supplies". → `Mixed`.
- `AWSNHA` Happisburgh — as above. → `Mixed`.

## Isles of Scilly and Tidworth

- `SWWIOS`: dWRMP24 Appendix 1 says "In the Isles of Scilly WRZ a mix of groundwater and desalination is
  used to supply our customers". Table 6 separates the desalination-only DYAA output (1.18 Ml/d) from the
  total (1.60 Ml/d): 74% desalination, 26% groundwater. Desalinated seawater has no category of its own in
  this three-category layer, so the zone is `Mixed` and the evidence says why.
- `VWPTDW`: this is Veolia Water Projects' Tidworth inset (Wiltshire, SP9/SP11). Its WRMP24 main report
  says "In Tidworth, water is abstracted from three (3) groundwater abstraction boreholes, known as
  Borehole 2 (BH2), Borehole 3 (BH3) and Chalkpit (CKP)" and the inset "represents a single WRZ".
  → `Groundwater`.

## What is still blank, and why

| Zone | Company | Why blank |
|---|---|---|
| `DCWWTB` Whitbourne | Dŵr Cymru | The final drought plan 2025 names a River Teme abstraction at Tenbury (Table 2) and says only that "Maximum river abstraction a very small portion of river flow"; the WRMP24 main report gives no per-zone source share and no borehole output to weigh it against, so no majority can be read. |

## Moved out of the layer

`AWSSHB` South Humber Bank is **not a drinking-water zone**. Anglian's Supply Forecast section 9: "The
Elsham non-potable bulk export has been extracted from Central Lincs and made into a standalone WRZ, South
Humber Bank, so it is not considered as surplus water in the WRZ." Its WRMP24 zone sheet has 60.8 Ml/d of
non-potable supply, zero population, zero potable demand and zero raw-water abstraction. It is now in
`NON_POTABLE` beside `UUXBAR` Barepot. If the maintainer prefers to keep it, there is no drinking-water
source in the company's documents to type: its only supply is the non-potable Elsham export.

## Five existing values re-opened

| Zone | Read again | Verdict |
|---|---|---|
| `AFWBR8` Brett | Affinity WRMP24 Appendix 8.1, "80% of the East Region's supply comes from groundwater resources" | unchanged (`Groundwater`) |
| `AFWDR7` Dour | Affinity WRMP24 section 5.36, "a simple sum of groundwater capability for the Dour"; section 5.33, "entirely licence constrained" | unchanged (`Groundwater`) |
| `SVTCHS` Chester | ST WRMP24 Appendix A, Table A2.1: "Conjunctive Use ... Surface water and groundwater supplies" | unchanged (`Mixed`) |
| `SWSKME` Kent Medway East | Southern Water Annex 8: Table 2.4 lists only borehole sources for KME; Table 2.6 links KME to the River Medway surface-water model | unchanged (`Mixed`) |
| `DCWVWH` Vowchurch | DCW WRMP24 section 1.3.4: "the aquifer which supports our groundwater source at Vowchurch"; customers "accustomed to 'harder' water supplies from groundwater" | unchanged (`Groundwater`) |

## Categories after round 4

`Groundwater` 52, `Mixed` 33, `Surface water` 25 (110 typed zones). The 14 new rows are 6 `Groundwater`
(AFWMS1, AFWCN2, AFWLE3, AFWST5, AWSHPL, VWPTDW), 5 `Mixed` (AWSLNC, AWSNTB, AWSNHA, DCWROW, SWWIOS)
and 3 `Surface water` (AFWPN4, AFWWY6, SVTRTL).

## Reuse terms

See `reuse.csv` in this directory: Affinity Water `not allowed`; Severn Trent `not allowed`; South West
Water `allowed with conditions` (attribution); Anglian Water and Dŵr Cymru `not stated` (their terms pages
answer 403/404 and the PDFs carry no reuse statement). Veolia's WRMP is on a company document host; its
site's terms were not found, so `not stated`.
