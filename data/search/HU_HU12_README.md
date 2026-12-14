# HU_HU12 — Pest county (NUTS HU12), drinking-water source search

Hungary is split by county/NUTS region because it has 3,155 LAU units. This file covers **Pest county**, the
NUTS 2021 region `HU12` (level-3 code `HU120`). Budapest (`HU110`) is a separate region and is not in this file.

## Counts

| | |
|---|---|
| Municipalities (GISCO LAU 2021) | **187** |
| Population 2021 (LAU list) | 1,309,802 |
| `found` | **161** (1,215,912 people, 92.8% of the file) |
| `needs check` | **0** |
| `no source found` | **26** (93,890 people, 7.2%; 10 of them checked with nothing usable, 16 `not searched (time box)`) |

By category (found rows): **Groundwater 91**, **Bank filtration 70**, `Surface water` 0, `Mixed` 0.

Confidence: `medium` 100, `low` 61. No `high`: the register is a base register, and the utility statements are
for a service area, not for one town's meter. Of the `low` rows, 54 are utility-level (DMRV 48, Fővárosi
Vízművek 6) and 7 rest on a base name or a missing type code (see below).

### How the region list was built

Hungarian `LAU_ID`s are 5 digits and their leading digits do **not** encode the NUTS region, so the list is a
spatial join (`data/search/HU_HU12/build_municipalities.py`):

1. GISCO **NUTS 2021 level 3** boundaries,
   <https://gisco-services.ec.europa.eu/distribution/v2/nuts/download/ref-nuts-2021-01m.shp.zip>
   (`NUTS_RG_01M_2021_4326_LEVL_3.shp`, `NUTS_ID = HU120` = Pest).
2. GISCO **LAU 2021** polygons with `CNTR_CODE = HU`
   (`data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp`).
3. A LAU unit belongs to Pest when its representative point falls inside the Pest polygon. Cross-check with an
   area overlay: no LAU unit is split between Pest and a neighbouring county (0 units in the 5–95% band), so the
   point join and the area join give the same 187 units.

## Datasets used

| Dataset | URL | What it gave |
|---|---|---|
| **VGT3 (3rd river basin management plan), Annex 2-1 "Ivóvízbázisok"**, OVF | <https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/2_1_melleklet_ivovizbazisok.xlsx> | The register of drinking-water bases: settlement, base name, status (`üzemelő`, `üzemen kívül`, `tartalék`, `távlati`), water-type code (`P` parti szűrés = bank filtration, `R` rétegvíz, `T` talajvíz, `K` karszt, `E` egyéb hasadékos), protected production. **99 rows** filled as `region-wide: VGT3 2-1/b ivóvízbázisok`, plus 7 rows that use the register's base names (below). |
| **DMRV Duna Menti Regionális Vízmű Zrt.** — Vízbázisvédelem, Pap-sziget and Leányfalu base pages | <https://www.dmrvzrt.hu/hu/vizbazis-vedelem> , <https://www.dmrvzrt.hu/hu/pap-szigeti-vizbazis> | "Víztermelésünk jelentősebb hányada a Duna jobb- és bal partján található partiszűrésű vízbázisokról … történik"; the Pap-sziget page names 16 settlements the right-bank network serves. |
| **DMRV Zrt. üzletszabályzat v23, Annex 32 "Víziközmű-fejlesztési hozzájárulás – Ivóvízellátás"** | <https://www.dmrvzrt.hu/static/internet/download/Uzletszab_v23_MEKH_jovahagyott.pdf> | The settlements of DMRV's **drinking-water service area** (64 names, 44 in Pest). Used together with DMRV's majority statement for **34 towns** that have no base of their own in the register. |
| **Fővárosi Vízművek Zrt.** — Szolgáltatási terület (+ Üzletszabályzat, Annex 18) | <https://www.vizmuvek.hu/hu/tarsasagunk/tarsasagunk/szolgaltatasaink/szolgaltatasi-teruletunk> | Service area in Pest county and "Vízátadás esetében társaságunk mindig parti szűrésű vizet ad át"; wells on the Szentendre island, Csepel island, the left bank of the Danube, Ercsi, Dunabogdány. **6 rows**. Its service table also marks Remeteszőlős as *not* supplied with drinking water by FV. |
| **ÉDV Zrt. (Északdunántúli Vízmű)** — Vízellátás | <https://edv.hu/szolgaltatasaink/vizellatas> | "Dunaharaszti: A település vízellátása a Fővárosi Vízművektől átvett partiszűrésű vízzel történik." **1 row**. |
| Érd és Térsége Víziközmű Kft. (ÉTV) — Ivóvíz-szolgáltatás | <https://www.erdivizmuvek.hu/ivoviz-szolgaltatas> | Service area only (Érd, Diósd, Herceghalom, Pusztazámor, Sóskút, Tárnok, Törökbálint); publishes wells and volumes, no kind of water → used to document the negatives for Törökbálint, Tárnok, Sóskút, Pusztazámor and Herceghalom. |

`data/search/HU/leads.md` lists all 20 leads checked (including the unreachable ones: MEKH licensee list,
data.gov.hu, KSH) and `data/search/HU/reuse.csv` their terms.

## Rows that are not per-municipality measurements

* **99 `region-wide:` rows** come from the VGT3 base register. The register lists the wells of the *public
  supply base at that settlement* and their water type; it is a base register (abstraction side), not a metered
  delivery split. A settlement whose operating bases are all of one type takes that type.
* **54 utility-level rows** (`confidence=low`, "utility-level" in `notes`):
  * 6 Fővárosi Vízművek (its service area and its statement that its water is bank-filtered),
  * 48 DMRV: 10 rows from the Pap-sziget page's 16 settlements, Pilisjászfalu, the 34 towns of DMRV's
    Annex 32 service area, and the 3 karst towns below (the other 3 Pap-sziget settlements).
  Category from the operator's own statement, applied only to municipalities the operator names as served.
* **7 rows read from a base name or a missing type code** (`confidence=low`, no "utility-level"):
  * **Bag, Iklad** — the register's base at Aszód is called `Regionális vízmű (Aszód, Bag, Iklad)`; **Kerepes** —
    the base at Kistarcsa is `Kerepes-Kistarcsa Vízmű`; **Vácszentlászló** — the base at Valkó is
    `Valkó, Valkó-Vácszentlászlói vm.`. All four are type `R`, and no other base names them.
  * **Ráckeve, Szigetújfalu** — each has its own settlement waterworks (`Ráckeve Vm. települési`, type `R`;
    `Szigetújfalu Községi vm.`, type `T`) *and* a much larger `Vmt.` field on Csepel island (95,000 + 40,000 and
    85,000 m³/day, type `P`) that is a regional field and not the town's waterworks. The town's own base fits its
    demand, so its kind is taken; the operator's split is not published.
  * **Pilis** — the register row (`Pilis Gerje-Forrás Termv.,Környv. M. Kht`) has **no water-type code** (its type
    field `Q3 Iv7` is only a capacity and vulnerability code), so the kind comes from the base's own name, a
    spring (`forrás`), and springs count as groundwater.
* **The six former `needs check` rows are now `found`**, all with `confidence=low` and the caveat in `notes`:
  * **Budakalász, Pilisborosjenő, Pilisvörösvár**: each has its own **karst** base in the VGT3 register (605, 900
    and 1,152 m³/day) *and* is named by DMRV as served by the **bank-filtered** right-bank network. Both are
    DMRV installations (the Budakalász page: "A Jobbparti Regionális Vízellátó Rendszerhez tartozó
    Poljána-karsztkút"; the Pilisszántó–Pilisvörösvár page: the karst wells were built "a pilisi települések
    ivóvízellátása biztonságának javítására"), so the town is on the regional network and DMRV's own majority
    statement (the larger part of its production is bank-filtered) is applied. No per-settlement share exists.
  * **Ráckeve, Szigetújfalu, Pilis**: see the previous bullet.

## What was not searched, and what is left

**26 municipalities (93,890 people, 7.2%)**. The largest are **Törökbálint (14,264)**, **Tárnok (10,267)**,
**Nagykovácsi (8,536)**, **Páty (8,076)**, **Kartal (5,823)**, **Zsámbék (5,675)**, **Monorierdő (4,578)**,
**Telki (4,479)**, **Ecser (4,098)**, **Sóskút (3,540)**, **Hévízgyörk (3,239)**, **Herceghalom (2,850)**,
**Galgahévíz (2,534)**, **Domony (2,217)**, **Budajenő (2,136)**, **Galgamácsa (1,837)**.

Three groups, and what is known about each:

1. **The ÉTV group (Érd és Térsége Víziközmű): Törökbálint, Tárnok, Sóskút, Pusztazámor, Herceghalom.** ÉTV
   publishes wells and volumes but not the kind of water, and its own mix is genuinely mixed: VGT3 registers the
   Érd bases as `rétegvíz`, while FV's "Vízátvétel" table shows ÉTV handing over **parti szűrésű** water at Diósd,
   Érd–Biatorbágy and Tópark. No share is published, so these stay `no source found`.
2. **The Buda-hills / Zsámbék-basin group: Nagykovácsi, Páty, Telki, Budajenő, Zsámbék, Remeteszőlős
   (+ Monorierdő, Ecser).** None of them has a base in the VGT3 register and none is in DMRV's service area;
   their commune websites (~40 pages each, crawled 2026-12-10) name no source. Nagykovácsi tenders out the
   operation of its complete water system, which suggests a local system whose operator's documents are not
   published. Remeteszőlős: FV's service table marks drinking water as "nem" and ÉTV only *operates* the
   village's system.
3. **The Galga valley group: Kartal, Hévízgyörk, Galgahévíz, Galgamácsa, Vácegres, Verseg, Bénye, Váckisújfalu,
   Domony, Bernecebaráti, Apaj, Tök, Lórév.** The VGT3 base at Tura is called `Galgamenti reg. vmt.` and the one
   at Aszód `Regionális vízmű (Aszód, Bag, Iklad)`, so a Galga-area regional system exists; but no page found so
   far says which operator runs it or which settlements it feeds beyond the three in the Aszód base name.

Not usable for this task, recorded so nobody repeats it: the **NNGYK** annual report and its per-settlement
quality map (<https://nngyk.gov.hu/ivovizminosege>) give quality classes, not origin; **OVF data.vizugy.hu** and
**VIZIR** are hydrological series and a non-public utility register; the **MEKH** licensee list is
script-rendered and could not be read; **data.gov.hu** and **KSH** were unreachable (timeout / WAF) on
2026-12-10. The **VGT3 2-1/a** sheet has no Pest surface-water base and **2-1/d** no drinking-water base for the
26 remaining settlements. There was no web search engine available in this session (the search tool returned no
results and DuckDuckGo served a bot challenge), so the 26 were only reached through their own websites.

## Merge warnings

* **Water bodies are empty everywhere.** **70 rows are `Bank filtration`** and none names a river. The register
  gives only the base name and a water-body code, the OVF publishes no base coordinates, and the settlement rows
  used here do not name the water body. These rows will appear in `data/water_body_gaps.csv`; the Danube is the
  obvious candidate for most, but it must come from a source that says so — the DMRV Dunakeszi page does
  ("Duna bal part … partiszűrésű"), the settlement rows used here do not.
* **Hatching.** 99 rows carry `region-wide: VGT3 2-1/b ivóvízbázisok` in `notes`, so the map will hatch them.
* **Utility-level.** 54 rows are `confidence=low` and say "utility-level"; they include the largest towns of the
  file (Fót, Veresegyház, Csömör, Mogyoród, Szada, Erdőkertes, Őrbottyán, Budakalász, Pilisvörösvár, Érd-side
  FV towns…), so a large share of the file's population rests on an operator's area statement, not on a municipal
  measurement.
* **Where the DMRV statement is weakest.** DMRV's majority statement is company-wide. For the **Gödöllő group**
  (Fót, Veresegyház, Csömör, Mogyoród, Szada, Erdőkertes, Őrbottyán, Csomád) the register's own operating bases
  are `rétegvíz`, and for the **Ipoly/Galga villages** (Acsa, Püspökhatvan, Galgagyörk, Csővár, Kemence,
  Márianosztra, Kóspallag, Szokolya…) the nearest DMRV bases are `rétegvíz`/`talajvíz`. Those 34 rows therefore
  take `Bank filtration` from the operator's statement while the local bases in the register are groundwater;
  the maintainer may prefer to turn that group into `needs check` or `Groundwater` if a settlement-level source
  appears. They are flagged with `utility-level` and can be selected by that string.
* **Population** is `POP_2021` from the GISCO LAU list, the same source as the other country files.
* **IDs** are the 5-digit GISCO `LAU_ID` (leading zeros kept, e.g. `01508`, `06372`); 187 unique, none missing,
  none extra.
* The register (2022) calls the Visegrádi Vízbázis `üzemen kívül` while DMRV's own page describes three
  production wells there (15,000 m³/day); either way the kind is bank filtration (type code `P`). Diósd's row is
  `Groundwater` from the register's `R` code, but FV's transfer table shows bank-filtered water handed over at
  Diósd — worth a second look if a water-body pass covers Csepel island.
* **Recheck of the FV rows (2026-12-10).** The sentence "Vízátadás esetében társaságunk mindig parti szűrésű
  vizet ad át" and the service table ("Közműves ivóvízellátás a településen: igen" for Biatorbágy, Budakeszi,
  Budaörs, Halásztelek, Kisoroszi, Pócsmegyer, Szigetmonostor, Százhalombatta, Szigetszentmiklós, Tököl,
  Dunabogdány) are on the cited URL. The second quotation in those six rows — "756 víztermelő kút:
  Szentendrei-sziget, Csepel-sziget, a Duna bal partja, Ercsi, Dunabogdány" — is **not** on that page (it was not
  found on 2026-12-10); it presumably comes from another FV page or from Annex 18 of its üzletszabályzat. The
  rows were left exactly as merged; a follow-up should either find the page that carries that sentence or drop
  the quotation from `evidence`.

## Reuse terms

`data/search/HU/reuse.csv` (shared with the other HU regions).

| `reuse` | `found` rows |
|---|---|
| `not allowed` | 154 (VGT3 register, DMRV pages and its üzletszabályzat: "Minden jog fenntartva", OVF reserves the rights of use) |
| `not stated` | 7 (Fővárosi Vízművek, ÉDV) |

Sources marked `not allowed`: **VGT3, Annex 2-1** (Országos Vízügyi Főigazgatóság: "A honlapon megjelenő
tartalommal és információval kapcsolatos felhasználási, megjelenítési jogokat az Országos Vízügyi Főigazgatóság
fenntartja."), **DMRV Zrt.** ("© Minden jog fenntartva!") and the **DMRV üzletszabályzat v23** (no statement
inside the PDF; the site footer carries the same all-rights-reserved notice). For the VGT3 annex the data
owner's conditions are reported by mennyivizvan.hu (use granted under OVF 32881-0291/2026: no coordinates,
unmodified, source cited); the maintainer decides. No row was dropped because of its terms.

## Files

| File | Contents |
|---|---|
| `data/search/HU_HU12.csv` | 187 rows, header as in `BRIEF.md` |
| `data/search/HU_HU12/municipalities.csv` | the 187 LAU 2021 units (spatial join output) |
| `data/search/HU_HU12/build_municipalities.py` | the spatial join (NUTS 2021 + LAU 2021) |
| `data/search/HU_HU12/build_csv.py` | reads the VGT3 annex and writes the CSV; the per-source rules (DMRV service area, base-name links, the karst towns, the checked-nothing list) are in the script |

Re-run: download the VGT3 annex, then `python data/search/HU_HU12/build_municipalities.py <nuts3.shp> <lau.shp>`
and `python data/search/HU_HU12/build_csv.py <2_1_melleklet_ivovizbazisok.xlsx>`.
