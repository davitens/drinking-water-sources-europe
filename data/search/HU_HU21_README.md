# HU_HU21 — Central Transdanubia (NUTS HU21), drinking-water source search

Hungary is split by county/NUTS region because it has 3,155 LAU units. This file covers **Central
Transdanubia**, the NUTS 2021 level-2 region `HU21` = three counties (level-3 codes `HU211`,
`HU212`, `HU213`):

| County | NUTS 3 | LAU units | Population 2021 |
|---|---|---|---|
| Fejér | HU211 | 108 | 418,701 |
| Komárom-Esztergom | HU212 | 76 | 299,772 |
| Veszprém | HU213 | 217 | 341,113 |
| **total** | **HU21** | **401** | **1,059,586** |

## Counts

| | |
|---|---|
| Municipalities (GISCO LAU 2021) | **401** |
| Population 2021 (LAU list) | 1,059,586 |
| `found` | **314** (970,651 people, **91.6%** of the file) |
| `needs check` | **13** (24,223 people, 2.3%) |
| `no source found` | **74** (64,712 people, 6.1%; all 74 `not searched (time box)`) |

By category (found rows): **Groundwater 296**, **Bank filtration 15**, **Surface water 3**,
`Mixed` 0.

Confidence: `medium` 162, `low` 152. No `high`: the register is a base register (abstraction side),
and the utility statements are for a service area, not for one town's meter.

Of the `low` rows, **143 are utility-level** (`notes` says "utility-level"): 79 BAKONYKARSZT,
39 ÉDV found rows and 25 Fejérvíz-area rows whose category rests on the operator's statement for its
whole area; the other 9 `low` rows are VGT3 rows where the category comes from the protected
production of the bases (8) or from the two sheets read together (1).
**159 rows carry `region-wide: VGT3 … ivóvízbázisok`** in `notes` (the register read by script for
the whole region); the map hatches them.

### How the region list was built

Hungarian `LAU_ID`s are 5 digits and their leading digits do **not** encode the NUTS region, so the
list is a spatial join (`data/search/HU_HU21/build_municipalities.py`):

1. GISCO **NUTS 2021 level 2** boundaries,
   <https://gisco-services.ec.europa.eu/distribution/v2/nuts/download/ref-nuts-2021-01m.shp.zip>
   (`NUTS_RG_01M_2021_4326_LEVL_2.shp`, `NUTS_ID = 'HU21'` = Közép-Dunántúl).
2. GISCO **LAU 2021** polygons with `CNTR_CODE = HU`
   (`data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp`; only in the main checkout, not in a worktree).
3. A LAU unit belongs to HU21 when its representative point falls inside the HU21 polygon.
   Area-overlay cross-check: **no LAU unit is split** between HU21 and a neighbouring region
   (0 units in the 5–95% band), so the point join and the area join agree.

The per-county split in the table above is the same join against `HU211`, `HU212`, `HU213`.

## Datasets used

| Dataset | URL | What it gave |
|---|---|---|
| **VGT3 (3rd river basin management plan), Annex 2-1/b "Felszín alatti ivóvízbázisok"**, OVF | <https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/2_1_melleklet_ivovizbazisok.xlsx> | The register of groundwater drinking-water bases: settlement, base name, status (`üzemelő`, `üzemen kívül`, `tartalék`, `távlati`), water-type code (`P`/`Psz` parti szűrés = bank filtration, `R` rétegvíz, `T` talajvíz, `K` karszt, `E` egyéb hasadékos), protected production. **249 rows at 186 HU21 settlements, of which 199 rows (`üzemelő`) at 158 settlements are operating.** **157 rows** are typed from it, 6 of them Bank filtration from a `Psz` river-bank well field (Dunaújváros, Ercsi, Esztergom, Komárom, Nyergesújfalu, Dömös). |
| **VGT3 2-1-a "Felszíni ivóvízbázisok"** | same workbook | Three HU21 rows, all operating bases on **Balaton**: Balatonalmádi 7,000, Balatonfüred 13,000, Balatonkenese 10,000 m3/day, treatment category A1, water body "Balaton" (AIH049). **3 Surface water rows** (Balatonfüred in `low` because the town also has a karst spring base of 4,000 m3/day registered in 2-1-b). |
| **VGT3 2-1-e "felszíni víz kapcsolat"** | same workbook | Links each base to a surface-water body ("vízfolyás víztest", "részben benne"): Ercsi and Dunaújváros → "Duna Budapest–Dunaföldvár között"; Esztergom, Komárom, Nyergesújfalu → "Duna Gönyű–Szob között"; the Balaton bases → "állóvíz víztest". Source of the `water_body` column. |
| **Fejérvíz Zrt. — "A FEJÉRVÍZ ZRt. által ellátott települések"** | <https://fejerviz.hu/wp-content/uploads/2023/02/FEJERVIZ-ellatasi-terulet-2023-2.pdf> | The operator's service list (126 entries with `v` = drinking water, `szv` = sewerage), 78 of them HU21 LAU units. |
| **Feol — "A vizünk egész Fejérben ivóvíz-minőségű" (2021-11-05)** | <https://www.feol.hu/helyi-kozelet/2021/11/a-vizunk-egesz-fejerben-ivoviz-minosegu> | Fejérvíz's own statement: "A területen üzemelő ivóvízbázisok egy része karsztvíz, egy része rétegvíz, egyetlen település esetében (Ercsi) parti szűrésű víz" → Groundwater for its area (`low`, utility-level). And the ten-town sentence: "Tíz település (Adony, Beloiannisz, Gárdony, Iváncsa, Kápolnásnyék, Kulcs, Nadap, Pusztaszabolcs, Sukoró és Velence) vízellátása az ercsi parti szűrésű kutakból történik" → **Bank filtration, settlement-level, `medium`** for the 8 of them in HU21. |
| **BAKONYKARSZT Zrt. — "Honnan származik a … ivóvíz?"** | <https://bakonykarszt.hu/ideas/ivoviz-szolgaltatas/vizminoseg-vedelem/honnan-szarmazik-a-bakonykarszt-zrt-altal-szolgaltatott-ivoviz-vannak-e-az-ivovizben-gyogyszermaradvanyok-hormonok_21> | "A BAKONYKARSZT Zrt. felszín alatti vízbázisokból termeli ki a szolgáltatott ivóvizet. … Vízbázisaink 84 %-a kiváló minőségű karsztvíz … Vízbázisaink további 16 %-a rétegvíz" — 100% groundwater. **79 rows**, `low`, utility-level. |
| **BAKONYKARSZT Zrt. — tariff settlement selector** | <https://bakonykarszt.hu/hu/water_select> | The served-settlement list (158 entries, 146 HU21 units) behind those rows; one page per town with an operated base at <https://bakonykarszt.hu/water_bases>. |
| **ÉDV Zrt. (Északdunántúli Vízmű) — "Regionális vízellátó rendszerek"** | <https://edv.hu/szolgaltatasaink/vizellatas> (live host timed out; read via <https://web.archive.org/web/20260519133603/https://edv.hu/szolgaltatasaink/vizellatas>) | "Tatabánya, Tata, Bicske, Oroszlány, valamint Kisbér térségének vízellátását biztosítja legnagyobb részt a tatabányai karsztvízzel. A vízellátás kiváló minőségű karsztvízzel biztosított." → **Groundwater, `low`, utility-level** for the settlements of the Tatabánya-Tata and Oroszlány-Kisbér üzems (52 rows). For the **Esztergom-Dorog** system the page names **both** bank-filtered Danube wells and karst boreholes with no share ("nagyrészt a tokodaltárói ereszkék, Dunára telepített Prímás-szigeti partiszűrésű kutak, valamint a dorogi és a sárisápi mélyfúrású kút karsztvízkészlete") → the 13 settlements of that üzem without a VGT3 base of their own are **`needs check`**. |
| **ÉDV Zrt. — Üzemek** | <https://edv.hu/uzemek> (Wayback, 2026-05-19) | One page per üzem with its full settlement list (Tatabánya-Tata, Duna-völgyi, Oroszlány-Kisbér, Esztergom-Dorog, Budakörnyéki, Budapesti Agglomerációs). Read to know which settlements the statements apply to. |
| **Tapolca — környezetvédelmi program 2021-2026** | <https://www.tapolca.hu/content/hivatal/tapolca_varos_kp_felulvizsgalata_2021_2026.pdf> | "A város közüzemi ivóvízellátása jelenleg a Nyirád térségi karsztvíz-bázisból történik" → Tapolca Groundwater, `medium` (the Nyírád base is VGT3 type `K`, 43,200 m3/day). |
| **Sümegi Szó (2026-08-03), quoting DRV Zrt.** | <https://sumegiszo.com/2026/08/03/tajekoztatas-sumeg-vizellatasa-es-vizkorlatozas/> | "Sümeg ivóvízellátása továbbra is biztosított a nyirádi vízbázisból" → Sümeg Groundwater, `medium`. |
| **Ács — környezetvédelmi program 2021-2026** | <https://www.acsvaros.hu/docs/acs_KVP.pdf> | "Ács város vízellátását a Komárom, Koppánymonostoron lévő parti szűrésű vízműkutak biztosítják" → Ács **Bank filtration**, `medium`, water body Duna. |

`data/search/HU/leads.md` lists every lead checked for Hungary (including the 16 added here on
2026-12-14) and `data/search/HU/reuse.csv` their terms.

## Rows that are not per-municipality measurements

* **159 `region-wide:` rows** come from the VGT3 base register. A settlement whose *operating*
  bases are all of one water type takes that type. A settlement whose operating bases are of two
  types takes the type holding more than 50% of its **protected production**, `confidence=low`, and
  the row says so: Dunaújváros (Psz 11,800 vs R 30), Ercsi (Psz 16,100 vs R 233), Pápa (K 38,000 vs
  R 480), Esztergom (Psz 12,000 vs K 200), Szentgál (K 240 vs T 20), Ajka (R 3,000 vs K 700),
  Kőszárhegy (R 3,800 vs K 1,000). **Capacity is not delivered volume** — that is why those rows
  are `low`.
* **143 utility-level rows** (`low`, "utility-level" in `notes`): 79 BAKONYKARSZT, 52 ÉDV, and the
  Fejérvíz-area rows. They rest on the operator's statement for its whole service area, applied only
  to settlements the operator names as served (its own service list or üzem page). No
  settlement-level share is published by any of these three.
* **13 `needs check` rows**: the Esztergom-Dorog üzem settlements that have no VGT3 base of their
  own (Annavölgy, Csolnok, Dág, Epöl, Kesztölc, Leányvár, Mogyorósbánya, Máriahalom, Nagysáp,
  Piliscsév, Tokodaltáró, Tát, Úny). ÉDV's own page gives two kinds for that regional system and no
  share.
* **3 Surface water rows** rest on the 2-1-a base register (Balaton), not on a metered split;
  Balatonfüred is `low` because it also has an operating karst spring base.

## What was not searched, and what is left

**74 municipalities (64,712 people, 6.1%)**, all `not searched (time box)`; 54 of them have fewer
than 1,000 inhabitants. The largest are **Lábatlan (4,858)**, **Rácalmás (4,802)**, **Lepsény
(2,997)**, **Csabrendek (2,969)**, **Iszkaszentgyörgy (2,168)**, **Almásfüzitő (2,155)**,
**Pilismarót (2,132)**, **Fehérvárcsurgó (2,029)**, **Süttő (2,007)**, **Bajót (1,733)**,
**Magyaralmás (1,613)**, **Sárkeresztes (1,484)**, **Balatonfőkajár (1,365)**,
**Daruszentmiklós (1,341)**, **Mezőszentgyörgy (1,279)**.

What is known about them, so the next pass does not start from zero:

1. **DRV's own settlement list would close most of them.** "A Dunántúli Regionális Vízmű Zrt. által
   ellátott települések listája (2025)" is an xlsx linked from
   <https://www.drv.hu/tevekenysegre-mukodesre-vonatkozo-adatok>; the live host answers **HTTP 403**
   to automated requests and the Wayback Machine has no copy of the file. A human with a browser can
   download it in one click. It gives who is served, not the kind — DRV's own company split
   (20-30% surface, 30-40% bank-filtered/confined, 40-45% karst) is **not** a majority statement, so
   it would have to be combined with per-üzem or per-settlement statements
   (<https://drv.hu/uzemvezetosegeink> names Sümeg, Tapolca, Nemesgulács, Kesztely, Tab and Velence
   water works).
2. **The Balaton-west group** (Csabrendek, Lesencetomaj, Lesenceistvánd, Balatonederics,
   Nemesgulács, Badacsonytördemic, Szigliget, Gyulakeszi) is DRV's Sümeg/Tapolca/Nemesgulács area.
   Tapolca and Sümeg are typed from their own documents ("nyirádi vízbázis"); the rest would need
   the same kind of town document or the DRV list.
3. **The Duna-völgyi ÉDV group** (Lábatlan, Almásfüzitő, Süttő, Bajót, Dunaalmás, Neszmély, Csém)
   is in ÉDV's Duna-völgyi üzem, but ÉDV's page states the kind of water only for the
   Tatabánya-Oroszlány-Bicske and Esztergom-Dorog systems. Komárom and Nyergesújfalu are typed from
   VGT3 `Psz` bases, Ács from its own programme.
4. **The Fejér villages around Székesfehérvár and Mór** (Iszkaszentgyörgy, Fehérvárcsurgó,
   Magyaralmás, Sárkeresztes, Isztimér, Csót, Külsővat, Mezőszentgyörgy, Daruszentmiklós, Nyárád)
   are **not** in Fejérvíz's 2023 service list and have no operating VGT3 base; their operator (and
   whether it is Fejérvíz after the 2026 reorganisation) has to be found first.
5. **Rácalmás** is supplied through the **Kulcs–Dunaújváros DN600 main** (racalmas.hu, 2023-06-07
   notice, signed Mezőföldvíz Kft.), i.e. water from the Ercsi/Dunaújváros bank-filtered well
   fields — but neither page says so, so the row stays empty rather than guessed.
6. **Pilismarót** has only a future base in VGT3 (`Esztergom-K-Pilismarót`, `távlati`, type `P`);
   no operator of today's supply was found.

Not usable for this task, recorded so nobody repeats it: **NNGYK**'s annual report and quality map
give quality classes, not origin; **OVF data.vizugy.hu** and **VIZIR** are hydrological series and a
non-public utility register; the **MEKH** licensee list is script-rendered; **KSH** publishes volumes;
**mennyivizvan.hu** publishes national shares only; the **KEOP 2011 vulnerable-base list** duplicates
VGT3 2-1/b. No search engine was needed this time (the search tool worked on 2026-12-14, unlike the
HU12/HU32 sessions), but **edv.hu timed out and drv.hu answered 403**, so both were read through the
Wayback Machine.

## Merge warnings

* **Water bodies:** the 15 Bank filtration rows name **Duna** and the 3 Surface water rows name
  **Balaton**; **no coordinates** are given. The workbook's 2-1-b sheet has no coordinates at all;
  the 2-1-a sheet carries EOVX/EOVY (Hungarian EOV grid) which were **not** converted or used,
  because OVF's own conditions (reported by mennyivizvan.hu) grant use of the annex *without
  coordinates*. The exact reaches named by annex 2-1-e are in the evidence ("Duna Budapest–
  Dunaföldvár között", "Duna Gönyű–Szob között").
* **Hatching:** 159 rows carry `region-wide: VGT3 2-1/b ivóvízbázisok`.
* **Utility-level:** 143 rows are `confidence=low` and say "utility-level"; they include the region's
  second and third cities (Veszprém's neighbours, Tatabánya's villages, Oroszlány, Kisbér, Mór,
  Pápa's surroundings, the whole BAKONYKARSZT area) — select them by that string.
* **Where the BAKONYKARSZT statement is weakest:** the 84%/16% split is company-wide, and the
  register's own bases at some of those settlements are `R` rather than `K` (e.g. Devecser). Both
  are groundwater, so the category holds; only the reasoning is aggregate.
* **Operator lists are in flux.** On 2026-01-01 the service areas of BAKONYKARSZT, DRV and Fejérvíz
  were partly redrawn (45 settlements; PELSO Program). The lists used here are today's BAKONYKARSZT
  selector, Fejérvíz's 2023 PDF and ÉDV's 2023 üzem pages; a settlement that changed hands in 2026
  may be typed through its previous operator's statement. Hírbalaton reports that the Sümeg,
  Tapolca and Ajka districts' operation moved **from BAKONYKARSZT to DRV** and Csór's from
  **Fejérvíz**; none of those settlements' categories depends on the operator name, only on the
  base.
* **Csór** is the only settlement in two operators' lists (BAKONYKARSZT's tariff selector and
  Fejérvíz's service list); Fejérvíz was preferred.
* **Population** is `POP_2021` from the GISCO LAU list, the same source as the other country files.
* **IDs** are the 5-digit GISCO `LAU_ID` (leading zeros kept, e.g. `03115`, `05087`); 401 unique,
  none missing, none extra, and **no `lau_id` is shared with `HU_HU11`, `HU_HU12`, `HU_HU32` or
  `HU_HU33`**.
* Dömös, Pilismarót and Esztergom are in **HU21** (Komárom-Esztergom county), not in the Pest file;
  the Pest file's DMRV rows mention Dömös but it has no Pest LAU unit.

## Reuse terms

`data/search/HU/reuse.csv` (shared with the other HU regions).

| `reuse` | `found` rows |
|---|---|
| `not allowed` | 160 (VGT3 2-1/a, 2-1/b and the combined row — OVF reserves the rights of use) |
| `not stated` | 153 (BAKONYKARSZT 79, Fejérvíz/Feol 33, ÉDV 39, Tapolca 1, Ács 1) |
| `allowed with conditions` | 1 (Sümegi Szó: non-commercial, attribution, unmodified) |

Sources marked `not allowed`: **VGT3, Annexes 2-1/a, 2-1/b and 2-1-e** (Országos Vízügyi
Főigazgatóság: "A honlapon megjelenő tartalommal és információval kapcsolatos felhasználási,
megjelenítési jogokat az Országos Vízügyi Főigazgatóság fenntartja."). They are recorded, not
dropped. The DRV pages read here were used as a lead only (its own split has no majority), so no row
rests on an `not allowed` DRV source.

## Files

| File | Contents |
|---|---|
| `data/search/HU_HU21.csv` | 401 rows, header as in `BRIEF.md` |
| `data/search/HU_HU21/municipalities.csv` | the 401 LAU 2021 units (spatial join output) |
| `data/search/HU_HU21/build_municipalities.py` | the spatial join (NUTS 2021 level 2 + LAU 2021) |
| `data/search/HU_HU21/build_csv.py` | reads the VGT3 annex and writes the CSV; the operator lists (Fejérvíz, BAKONYKARSZT, ÉDV üzems), the Ercsi group, Tapolca, Sümeg and Ács are in the script |

Re-run: download the VGT3 annex, then
`python data/search/HU_HU21/build_municipalities.py <nuts2.shp> <lau.shp>` and
`python data/search/HU_HU21/build_csv.py <2_1_melleklet_ivovizbazisok.xlsx>`.

## Recheck of five found rows (2026-12-14)

| Municipality | Category | What was re-opened and found again |
|---|---|---|
| Székesfehérvár | Groundwater (`medium`, `region-wide`) | VGT3 2-1/b: six operating bases, all type `R` (Aszalvölgyi vm. 3,680; Sóstói vm. 4,200; Csitári-kút 15; Alba Regia laktanya 117; Nagy Sándor laktanya 252; Szent György Kórház 118 m3/day). No base of another type. |
| Tatabánya | Groundwater (`medium`, `region-wide`) | VGT3 2-1/b: XV/C vízakna (`K Q7 Fv4 Vsz5`, 30,000) and XIV/A vízakna (`K Q6`, 57,600). Corroborated by the town's own environmental programme ("karsztvíz-bázis … a XIV/A és XV/C jelű vízaknákból"). |
| Esztergom | Bank filtration (`low`) | VGT3 2-1/b: Prímás-sziget `Psz Q5 Fm2`, 12,000 m3/day (operating) against Pilisszentléleki vm. `K`, 200 → 98% of protected production; 2-1-e links the base to "Duna Gönyű–Szob között". |
| Gárdony | Bank filtration (`medium`) | The Feol article's ten-town sentence names Gárdony among the settlements supplied from the Ercsi bank-filtered wells; VGT3 lists only a `tartalék` base at the town (`Gárdony / Bikavölgy`, `R`), so no operating register base competes. |
| Ács | Bank filtration (`medium`) | acsvaros.hu environmental programme, § 2.3.1: "Ács város vízellátását a Komárom, Koppánymonostoron lévő parti szűrésű vízműkutak biztosítják"; VGT3 has the Koppánymonostor `Psz` base operating (5,000 m3/day) and only `távlati` bases at Ács. |
