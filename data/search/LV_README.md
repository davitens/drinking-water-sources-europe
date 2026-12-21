# Latvia (`LV`) — Drinking-water source search

## Summary

- **Total municipalities (`data/search/LV/municipalities.csv`, GISCO LAU 2021):** 119 (`POP_2021` = 1,892,623)
- **Covered:** 119 (0 missing, 0 extra)
- **Sourced population (`status=found`):** 1,740,231 / 1,892,623 (**91.9%**, target ≥80%)

### Counts by status

| Status | Municipalities | Share |
|---|---:|---:|
| `found` | 103 | 86.6% |
| `needs check` | 16 | 13.4% |
| `no source found` | 0 | 0.0% |

### Counts by category (`found` rows)

| Category | Municipalities |
|---|---:|
| `Groundwater` | 102 |
| `Surface water` | 1 |

### Counts by confidence (`found` rows)

| Confidence | Municipalities |
|---|---:|
| `high` | 38 |
| `medium` | 58 |
| `low` | 7 |

## Main datasets & utility overrides

1. **Direct utility verification (`high` confidence, 5 largest cities = 851,917 pop / 45.0% of LV):**
   - **Rīga (`0010000`, 614,618)** — `Surface water`: SIA "Rīgas ūdens" 2024 Sustainability and Annual Report (`https://www.rigasudens.lv/app/uploads/2026/07/Rigas-udens_Ilgtspejas-un-gada-parskats-2024_0.pdf`, also `https://www.rigasudens.lv/par-mums/udens-ieguve/`). Direct abstraction from **Daugava River (Riga HPP reservoir)** was **19,537.7 tūkst. m³ (52.3%)** of **37,346.3 tūkst. m³** total in 2024. The Baltezers / Baltezers I–II wellfields (10,098.8 tūkst. m³, 27.0%) are artificially recharged with **4,573.8 tūkst. m³** of surface water from **Lake Mazais Baltezers**, bringing the surface/artificially-recharged share to **64.6%** (79.4% if counting the entire Baltezers wellfield). `water_body`: `Daugava (Riga HPP reservoir); Mazais Baltezers (artificial recharge, Baltezers)`.
   - **Daugavpils (`0050000`, 80,627)** — `Groundwater`: SIA "Daugavpils ūdens" (`https://daugavpils.udens.lv/udens-piegades-sistema/`) — 3 artesian wellfields: Ziemeļi (12 wells), Vingri (18 wells), Kalkūni (3 wells). Switched from Daugava River in 2001.
   - **Liepāja (`0170000`, 67,964)** — `Groundwater`: SIA "Liepājas ūdens" (`https://www.liepajas-udens.lv/par-mums/udensapgade/`) — 24 deep groundwater wells (Otaņķi: 15, Aistere: 9). Overrides city-total `DRU010` which includes non-drinking-water surface abstraction.
   - **Jūrmala (`0130000`, 55,336)** — `Groundwater`: SIA "Jūrmalas ūdens" (`https://jurmalasudens.lv/udenspiegade/`) — 20 artesian wells across Dzintari, Jaundubulti, Kauguri, and Ķemeri (2.7 million m³/year).
   - **Ventspils (`0270000`, 33,372)** — `Groundwater`: PSIA "Ūdeka" (`https://www.udeka.lv/lv/udens-apgade`) — 11 high-capacity artesian wells at Ogsils (Tārgales pagasts).

2. **VVD water resource use permits (`aqu.csv`, CC0-1.0, `https://registri.vvd.gov.lv/opendata/permits/aqu.csv`):**
   - Used for 12 municipalities where `DRU010` total abstraction across all sectors is `<50%` groundwater due to aquaculture/energy/industry, but the municipal utility's active VVD permit explicitly states groundwater abstraction (`Pazemes ūdens ieguve`): **Cēsu novads** (7 former units, SIA "VINDA" & Cēsu novada pašvaldība), **Salaspils novads** (`0801200`, PSIA "Valgums-S"), **Ikšķiles novads** (`0740600`, SIA "Ikšķiles māja"), **Rēzeknes novads** (`0780200`, `0781800`, SIA "Rēzeknes novada komunālserviss"), and **Aizkraukles novads** (`0320200`, Aizkraukles novada pašvaldība).

3. **Region-wide pass (`region-wide: OSP/CSB DRU010 (2025)`):**
   - Official Statistics Portal of Latvia (CSB/OSP) table `DRU010` (`https://data.stat.gov.lv/pxweb/en/OSP_PUB/START__ENV__DR__DRU/DRU010`, PxWeb JSON API `https://data.stat.gov.lv/api/v1/lv/OSP_PUB/ENV/DR/DRU/DRU010`, updated 2026-10-01).
   - At national level in 2025, `E36` (water collection, treatment and supply) abstracted **76,072.374 tūkst. m³**: **50,714.767** groundwater (66.7%) and **25,357.607** surface water (33.3%). Rīga's total surface water (25,840.655 tūkst. m³) accounts for virtually all public-supply surface water in Latvia.
   - Maps Latvia's **43 post-2021 administrative units** (`valstspilsētas` and `novadi`) onto the **119 pre-2021 GISCO LAU 2021 units** in `data/search/LV/build_lv.py`. Confidence is `high` when `DRU010` shows `0.000` surface water, `medium` when `≥95%` groundwater, and `low` when `50–95%` groundwater.

## Remaining `needs check` (16 municipalities, 8.1% of population)

Municipalities in post-2021 novadi where `DRU010` 2025 all-sector total abstraction shows `<50%` groundwater (driven by aquaculture, cement/limestone, or energy) and where no explicit utility permit text stating `"Pazemes ūdens ieguve"` was found in `aqu.csv`:

- **Ogres novads** (3 remaining): Ogres (`0740202`), Lielvārdes (`0741401`), Ķeguma (`0741001`) — `DRU010` SW = 17,600.0 tūkst. m³ (aquaculture/BIOR).
- **Saldus novads** (2): Saldus (`0840200`), Brocēnu (`0840601`) — `DRU010` SW = 9,280.207 tūkst. m³ (exact match to NACE `C23` non-metallic mineral manufacturing / cement).
- **Kuldīgas novads** (3): Kuldīgas (`0620200`), Skrundas (`0621200`), Alsungas (`0624200`) — `DRU010` SW = 6,989.0 tūkst. m³ (Skrundas zivju dīķi fish ponds).
- **Limbažu novads** (3): Limbažu (`0660200`), Salacgrīvas (`0661400`), Alojas (`0661000`) — `DRU010` SW = 1,204.49 tūkst. m³.
- **Aizkraukles novads** (5 remaining): Jaunjelgavas (`0321000`), Kokneses (`0326100`), Pļaviņu (`0321400`), Skrīveru (`0328200`), Neretas (`0327100`) — `DRU010` SW = 2,843.75 tūkst. m³.

## Merge warnings

- **Pre-2021 vs post-2021 boundaries:** `lau_2021_list.csv` uses Latvia's 119 pre-2021 reform units (`LAU_ID`), whereas `DRU010` uses post-2021 units (`valstspilsētas` and `novadi`). Mapping is documented in `data/search/LV/build_lv.py`. Varakļānu novads (`0701800`) merged into Madonas novads on 2025-07-01, but `DRU010` 2025 still reports `LV0055000` separately.
- **Suburban Rīga border zones:** SIA "Rīgas ūdens" reports supplying water to *parts* of **Ķekavas, Ropažu, Ādažu, and Mārupes novadi** (noted in those rows' `notes`).
- **Utility-level & region-wide rows:** 5 cities are direct utility-level rows; 12 rows are VVD utility permits; 86 `found` rows carry the `region-wide: OSP/CSB DRU010 (2025)` prefix so the map hatches them.

## Reuse terms

Recorded in `data/search/LV/reuse.csv`:

| `reuse` | `found` rows | Sources |
|---|---:|---|
| `allowed` | 98 | `Official Statistics Portal of Latvia (CSB/OSP) DRU010` (86 rows, open data / free reuse with citation); `VVD water resource use permits (aqu.csv)` (12 rows, CC0-1.0) |
| `not stated` | 3 | `SIA Rīgas ūdens`, `SIA Liepājas ūdens`, `SIA Jūrmalas ūdens` |
| `not allowed` | 2 | `SIA Daugavpils ūdens` (`All rights reserved`), `PSIA Ūdeka (Ventspils)` (`Visas autortiesības aizsargātas`) |

No rows were dropped due to reuse terms.
