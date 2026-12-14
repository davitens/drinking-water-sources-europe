# HU_HU33 — Dél-Alföld (NUTS HU33), drinking-water source search

Hungary is split by NUTS region because it has 3,155 LAU units. This file covers **Dél-Alföld**,
the NUTS 2021 level-2 region `HU33` = three counties (level-3 codes `HU331`, `HU332`, `HU333`):

| County | NUTS 3 | LAU units | Population 2021 | `found` |
|---|---|---|---|---|
| Bács-Kiskun | HU331 | 119 | 500,026 | 110 (97.4% of the county's people) |
| Békés | HU332 | 75 | 326,530 | 75 (100%) |
| Csongrád-Csanád | HU333 | 60 | 395,617 | 60 (100%) |
| **total** | **HU33** | **254** | **1,222,173** | **245 (98.9%)** |

The 254 units are the whole of the three counties: Bács-Kiskun has 119 settlements, Békés 75 and
Csongrád-Csanád 60 (the "roughly 300" in the assignment is the NUTS-2 size, not the LAU count —
GISCO LAU 2021 is the authority here, as in `HU_HU32`).

## Counts

| | |
|---|---|
| Municipalities (GISCO LAU 2021) | **254** |
| Population 2021 (LAU list) | 1,222,173 |
| `found` | **245** (1,209,318 people, **98.9%** of the file) |
| `needs check` | **9** (12,855 people, 1.1%) |
| `no source found` | **0** |

By category (found rows): **Groundwater 218**, **Bank filtration 27**, `Surface water` 0,
`Mixed` 0. Confidence: `high` 1 (Szeged), `medium` 156, `low` 88.

**Row count per source** (found rows): VGT3 2-1/b register **136**, ALFÖLDVÍZ **68**,
BÁCSVÍZ **20**, Kiskunvíz **19**, Szegedi Vízmű **2**.

### How the region list was built

Hungarian `LAU_ID`s are 5 digits and their leading digits do **not** encode the NUTS region, so the
list is a spatial join (`data/search/HU_HU33/build_municipalities.py`):

1. GISCO **NUTS 2021 level 3** boundaries,
   <https://gisco-services.ec.europa.eu/distribution/v2/nuts/download/ref-nuts-2021-01m.shp.zip>
   (`NUTS_RG_01M_2021_4326_LEVL_3.shp`, `NUTS_ID` in `HU331`, `HU332`, `HU333`).
2. GISCO **LAU 2021** polygons with `CNTR_CODE = HU`
   (`data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp`).
3. A LAU unit belongs to the region when its representative point falls inside one of the three
   county polygons. Cross-check by area overlay: **no** unit is split 5–95% between counties on
   the 1:1M boundaries, so the assignment is unambiguous.

## Datasets used

| Dataset | URL | What it gave |
|---|---|---|
| **VGT3 (3rd river basin management plan), Annex 2-1/b "Felszín alatti ivóvízbázisok"**, OVF | <https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/2_1_melleklet_ivovizbazisok.xlsx> | The register of groundwater drinking-water bases: settlement, base name, status (`üzemelő`, `üzemen kívül`, `tartalék`, `távlati`), water-type code (`P`/`Psz` parti szűrés, `R` rétegvíz, `T` talajvíz, `K` karszt, `E` egyéb hasadékos), protected production. **136 rows** filled from it (`region-wide: VGT3 2-1/b ivóvízbázisok`). |
| **VGT3 Annex 2-1/a "Felszíni ivóvízbázisok"** (same workbook) | as above | **Nothing**: the sheet has **no HU33 row**. Dél-Alföld has no registered surface-water drinking-water base. |
| **VGT3 Annex 2-1/e "felszíni víz kapcsolat"** (same workbook) | as above | Links the three `Psz` bases to Danube water bodies: Baja → "Duna Sió torkolat–országhatár között"; Foktő-Baráka → "Duna Dunaföldvár–Sió torkolat között"; Tass Gudmon-fok → "Ráckevei-Soroksári-Dunaág" / "Duna Budapest–Dunaföldvár között". |
| **BÁCSVÍZ Zrt.** — Ivóvíz szolgáltatás + the four üzemmérnökség pages | <https://www.bacsviz.hu/cegunkrol/tevekenysegek-szolgaltatasok/ivoviz-szolgaltatas/> (+ `ivoviz-kecskemet`, `ivoviz-kiskunfelegyhaza`, `ivoviz-tiszakecske`, `ivoviz-kunszentmiklos`) | The company statement of the kind ("– az Alföldre jellemzően – védett geológiai környezetben lévő rétegvizekből", one exception: Tass, Gudmon-fok "parti szűrésű kutak") and one section per settlement naming its wells and depth range, or the network it takes water from. **20 rows**: the nine Dunai-regionális settlements + 11 settlements with no operating base of their own. |
| **Kiskunsági Víziközmű-Szolgáltató Kft. (Kiskunvíz)** — Ivóvízellátás | <https://kiskunviz.hu/ivovizellatas> | District statements ("a Kiskőrösi és a Kiskunhalasi Üzemmérnökség ellátási területén **kizárólag** mélységi rétegvizek"; "a Kalocsai Üzemmérnökség ellátási területén **nagyrészt** parti szűrésű kutakból"), one section per settlement (deep boreholes) and the **Kalocsa Kistérségi Rendszer** (6 bank-filtered wells at Barákai + 4 deep boreholes at Kalocsa-Negyvenszállás, with its 18 settlements). **19 rows**. |
| **ALFÖLDVÍZ Zrt.** — Ivóvízellátás + Ellátási terület | <https://www.alfoldviz.hu/szolgaltatasaink/alaptevekenysegeink/ivovizellatas> , <https://www.alfoldviz.hu/cegunkrol/ellatasi-terulet> | "A lakosság vízellátását **kizárólag felszín alatti vízbázisokból** … biztosítjuk" and "jó minőségű, felszín alatti (rétegvíz) vízbázisokból származó ivóvizet", plus the served-settlement table. It runs all 75 Békés systems, 57 of the 60 Csongrád-Csanád ones and 4 in Bács-Kiskun. **60 rows** (utility-level). |
| **Szegedi Vízmű Zrt.** — A szegedi vízellátás története | <https://www.szegedivizmu.hu/ceginformacio/a-szegedi-vizellatas-tortenete> | "Szegeden az ivóvíz szolgáltatás 180-560 m mélyen lévő, védett vízadó rétegre telepített mélyfúrású kutakból történik" and "77 mélyfúrású kút, 5 vízmű telep". **2 rows** (Szeged `high`, Algyő `low`). |
| Bajavíz Kft. — Ellátási terület | <https://www.bajaviz.hu/cegunkrol/ellatasi-terulet> | Only the served-settlement list (26 entries) — no source kind anywhere on the site. Used for the 9 `needs check` rows. |
| Bács-Kiskun Megyei Kormányhivatal Népegészségügyi Főosztály — ivóvízellátó rendszerek listája | <https://kormanyhivatalok.hu/system/files/dokumentum/bacs-kiskun/2026-10/vbt-megye-osszes.pdf> | Operator register per system and settlement (used for orientation only; the "típusa" column is the system type, not the water kind). |

`data/search/HU/leads.md` now lists **35** checked leads for Hungary (8 of them added here) and
`data/search/HU/reuse.csv` their terms.

## Rows that are not per-municipality measurements

* **136 `region-wide:` rows** come from the VGT3 base register. The register lists the wells of the
  *drinking-water base at that settlement* and their water type; it is a base register (abstraction
  side), not a metered delivery split. No settlement in HU33 has operating bases of two different
  water types, so the category is unambiguous; 18 settlements have several bases, all of one type.
* **Public taps and factory wells are not the town's supply.** Some Békés towns have their
  `települési vízmű` registered as `üzemen kívül` and are still counted in the register through
  public taps ("közkút"), barracks, MÁV, hospital or factory wells. `scripts/build_csv.py` ignores those
  bases (`is_settlement_works`), so **Békéscsaba, Gyula, Békés, Csabacsűd, Dévaványa, Gerendás,
  Kétegyháza, Köröstarcsa** are typed from ALFÖLDVÍZ's statement instead of from a public tap. The
  same happens where no base is registered at all: Orosháza, Szarvas, Szeghalom, Sarkad, Vésztő,
  Mezőberény, Tótkomlós, Battonya.
* **27 `Bank filtration` rows** — the only surface-linked water in the region, all on the Danube:
  * 8 settlements of the **Dunai Regionális Vízellátó Rendszer** (Tass, Kunszentmiklós, Apostag,
    Dunavecse, Szalkszentmárton, Szabadszállás, Kunadacs, Kunpeszér): BÁCSVÍZ states per settlement
    that it takes water from "a Tass, Gudmon-foki vízbázis", and calls those wells "sekély
    mélységű parti szűrésű kutak" on the Danube gravel terrace. `medium`.
  * 18 settlements of the **Kalocsa Kistérségi Rendszer** (Bátya, Drágszél, Dunapataj,
    Dunaszentbenedek, Dunatetétlen, Dusnok, Fajsz, Foktő, Géderlak, Harta, Homokmégy, Kalocsa,
    Miske, Ordas, Öregcsertő, Szakmár, Újtelek, Uszód): Kiskunvíz says the Kalocsa district draws
    its water "nagyrészt parti szűrésű kutakból" and that the system has 6 bank-filtered wells at
    Barákai and 4 deep boreholes at Kalocsa-Negyvenszállás. `low`, utility-level: **no share of the
    delivered volume is published**, so this is the "mainly" rule applied to a mixed system.
  * **Baja**: the register's only operating base there is "Baja Psz Vízmű" (20,000 m³/day). `low` —
    see the merge warnings.
* **68 utility-level rows** (`confidence=low`, "utility-level" in `notes`): ALFÖLDVÍZ settlements
  with no operating works of their own in the register. They include **Békéscsaba (58,002)**,
  **Gyula (28,602)**, **Orosháza (26,528)**, **Békés (17,998)**, **Szarvas**, **Szeghalom**,
  **Sarkad**, **Dévaványa (7,137)**, **Mezőberény**, **Vésztő**, **Tótkomlós** — the category rests
  on the operator's company-wide "kizárólag felszín alatti vízbázisokból" statement.

## What was not searched, and what is left

Nothing was left unsearched: every one of the 254 units was reached, and 245 have a category.
The **9 `needs check` rows (12,855 people, 1.1%)** are all in the south of Bács-Kiskun and all
served by **Bajavíz Kft.**, whose site names the settlements it supplies but never says where the
water comes from; the VGT3 register lists no operating base there either:

| Settlement | LAU_ID | Population | What is known |
|---|---|---|---|
| Vaskút | 28343 | 3,307 | Bajavíz served list; no kind |
| Nagybaracska | 25955 | 2,218 | Bajavíz served list; no kind |
| Katymár | 11280 | 1,559 | register row exists but not operating; no kind |
| Bátmonostor | 03656 | 1,433 | no register row; no kind |
| Csátalja | 26471 | 1,354 | no register row; no kind |
| Szeremle | 28820 | 1,338 | no register row; no kind |
| Bácsborsód | 27234 | 1,017 | no register row; no kind |
| Mátételke | 27809 | 492 | register row exists but not operating; no kind |
| Bácsszentgyörgy | 08697 | 137 | no register row; no kind |

A Baja-area follow-up would be needed: the "Baja Környéki Kistérségi víziközmű" (Dávod, Vaskút,
Nagybaracska, Szeremle, Bátmonostor, Csátalja) is registered as a system of its own, but no page
states its source.

## Merge warnings

* **No surface water, no coordinates.** The region has **no `Surface water` row**: VGT3 2-1/a has no
  HU33 base and no settlement is registered with a river or canal intake. All 27 `Bank filtration`
  rows name `Duna` in `water_body`; `water_body_lat/lon` are empty everywhere — the OVF permission
  reported by mennyivizvan.hu excludes coordinates (see the first `reuse.csv` row) and the HU12/HU32
  precedent publishes none.
* **Baja is the one inferred category.** The register's code sheet lists `P` = parti szűrés but not
  `Psz`; nationally `Psz` is applied only to river-bank well fields (Ercsi "partiszűrésű vízbázisok",
  Esztergom Prímás-sziget, Győr-Révfalu, Komárom-Koppánymonostor, Mohács, Tass, Foktő-Baráka). Baja's
  own operator (Bajavíz) publishes nothing about the origin. The row is `Bank filtration`,
  `confidence=low`, with the reasoning in `notes`; if the maintainer prefers, it can be turned into
  `needs check` without touching anything else.
* **Kalocsa** (14,847) is `Bank filtration` on the district's "nagyrészt parti szűrésű" statement,
  although the register also lists a small operating confined-groundwater works of its own
  ("Kalocsa Negyvenszállás Vízmű", R, 329 m³/day) next to the 6 bank-filtered + 4 deep wells of the
  system. `low`, utility-level.
* **Hatching.** 136 rows carry `region-wide: VGT3 2-1/b ivóvízbázisok` in `notes`, so the map will
  hatch them. The 20 BÁCSVÍZ, 19 Kiskunvíz, 68 ALFÖLDVÍZ and 2 Szegedi Vízmű rows are not hatched.
* **IDs and population.** 254 unique 5-digit GISCO `LAU_ID`s (leading zeros kept, e.g. `03522`,
  `04442`), none missing, none extra; population is `POP_2021` from the same LAU list as the other
  country files.
* **Follow-up for HU32 (not in this file).** BÁCSVÍZ's Kunszentmárton üzemmérnökség page describes
  the **Tiszazugi Regionális Vízellátó Rendszer** settlement by settlement and names the
  bank/groundwater facts for Cserkeszőlő, Tiszakürt, Tiszaug, Tiszasas, Csépa, Szelevény, Öcsöd,
  Cibakháza, Nagyrév, Tiszainoka, Martfű — all Jász-Nagykun-Szolnok (HU32) units, several of which
  are `not searched (time box)` in `HU_HU32.csv` (Cserkeszőlő, Kunszentmárton among them). The
  page is a ready source for the HU32 follow-up: <https://www.bacsviz.hu/cegunkrol/tevekenysegek-szolgaltatasok/ivoviz-szolgaltatas/ivoviz-kunszentmarton/>.
* **Tiszaug** (972) is a Bács-Kiskun unit that BÁCSVÍZ lists under its **Kunszentmárton**
  üzemmérnökség: "a Tiszasas – Tiszaug között kiépült 300 mm átmérőjű vezetéken keresztül a csépai
  vízbázis biztosítja" → supplied from the Csépa base (deep boreholes, 181.6–519.0 m). `medium`.

## Reuse terms

`data/search/HU/reuse.csv` (shared with the other HU regions).

| `reuse` | `found` rows |
|---|---|
| `not allowed` | 177 |
| `not stated` | 68 |

Precisely: **VGT3 136**, **BÁCSVÍZ 20**, **Kiskunvíz 19** and **Szegedi Vízmű 2** are `not allowed`
("Minden jog fenntartva" / "Copyright ©"); **ALFÖLDVÍZ 68** is `not stated` (its Impresszum carries
no copyright, licence or terms page). The 9 `needs check` rows rest on **Bajavíz Kft.**, recorded as
`allowed with conditions` (attribution). No row was dropped because of its terms.

## Files

| File | Contents |
|---|---|
| `data/search/HU_HU33.csv` | 254 rows, header as in `BRIEF.md` |
| `data/search/HU_HU33/municipalities.csv` | the 254 LAU 2021 units (spatial-join output, with `NUTS_ID`) |
| `data/search/HU_HU33/build_municipalities.py` | the spatial join (NUTS 2021 level 3 + LAU 2021) |
| `data/search/HU_HU33/build_csv.py` | reads the VGT3 annex and writes the CSV; the per-source rules (register, Dunai regionális group, Kalocsa system, Bácsvíz/Kiskunvíz per-settlement quotes, ALFÖLDVÍZ list, Bajavíz needs-check list) are in the script |

Re-run: download the VGT3 annex, write `data/search/HU_HU33/municipalities.csv` with
`python data/search/HU_HU33/build_municipalities.py <nuts3.shp> <lau.shp>`, then
`python data/search/HU_HU33/build_csv.py <2_1_melleklet_ivovizbazisok.xlsx>`.

## Recheck of five random `found` rows (2026-12-10)

| Row | Category | What was re-opened |
|---|---|---|
| Szeged (`33367`) | Groundwater, high | szegedivizmu.hu/ceginformacio/a-szegedi-vizellatas-tortenete: "Szegeden az ivóvíz szolgáltatás 180-560 m mélyen lévő, védett vízadó rétegre telepített mélyfúrású kutakból történik" — verbatim, and "77 mélyfúrású kút, 5 vízmű telep". |
| Kecskemét (`26684`) | Groundwater, medium | VGT3 2-1-b: "Kecskemét Kistérségi Vízellátó Rendszer vízbázisa", `üzemelő`, `R`, 22,466 m³/day — matches the row. |
| Kunszentmiklós (`28130`) | Bank filtration, medium | bacsviz.hu/.../ivoviz-kunszentmiklos/: "…a Tass- Kunszentmiklós közötti 250, 300 és 400 mm átmérőjű vezetéken keresztül a Tass, Gudmon-foki vízbázisról történik." and the base's kind ("parti szűrésű kutak", now quoted verbatim with "kavicsteraszára") — matches. |
| Harta (`18458`) | Bank filtration, low | kiskunviz.hu/ivovizellatas: Harta is in the 18-settlement list of the Kalocsa Kistérségi Rendszer and both Kalocsa quotes are verbatim — matches; the `low` flag is right because the 6+4 wells have no published shares. |
| Hódmezővásárhely (`08314`) | Groundwater, medium | VGT3 2-1-b: five `üzemelő` bases, all `R` (Hódmezővásárhely Vízmű vízbázis 8,219; Erzsébet 30; Kútvölgy 30; Szikáncs 142; Batida 30 m³/day) — matches. |
| Vaskút (`28343`, `needs check`) | — | bajaviz.hu/cegunkrol/ellatasi-terulet lists Vaskút in its 26 settlements, and no page of the site states the origin — the row says exactly that. |

All quotes in `scripts/build_csv.py` were additionally checked verbatim against the downloaded pages by
script.
