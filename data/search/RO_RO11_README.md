# Romania — Nord-Vest (NUTS 2 RO11): drinking-water source search

Search file: `data/search/RO_RO11.csv` — one row per GISCO LAU 2021 unit of the six counties
Bihor, Bistrița-Năsăud, Cluj, Maramureș, Satu Mare and Sălaj.

## Municipality list

Built with `data/search/RO_RO11/build_municipalities.py`. Romanian `LAU_ID` values are SIRUTA-based
and their leading digits do **not** encode the county, so the region was cut spatially:

- GISCO LAU 2021 polygons (`LAU_RG_01M_2021_4326.shp`, read from the main checkout's `data/raw/`);
- representative point of each LAU joined to the NUTS 2021 level-2 polygon `NUTS_ID = RO11`;
- the county of each unit from the same method with NUTS level 3 (`counties.csv`, helper only).

Result: **446 LAU units**, population **2,823,706** (GISCO `POP_2021`). A mission estimate said
"about 450 communes"; the actual count of LAU units (communes + towns + municipalities) is 446.
By county: Bihor 101, Cluj 81, Maramureș 76, Satu Mare 65, Bistrița-Năsăud 62, Sălaj 61.
The population is the GISCO figure, which is above the 2021 census for the region.

## Counts

| Status | Rows |
|---|---|
| found | 147 |
| needs check | 2 (Bratca, Șomcuța Mare) |
| no source found | 297 (295 `not searched (time box)`, 2 documented negatives) |

Sourced population: **69%** of the file's population (1,959,930 of 2,823,706). All 20 most populous
units are `found`.

| Category | Rows |
|---|---|
| Surface water | 78 |
| Groundwater | 69 |
| Mixed | 0 |

| Confidence | Rows |
|---|---|
| high | 20 |
| medium | 107 |
| low | 20 |

| County | found | needs check | not searched | population | found share |
|---|---|---|---|---|---|
| Bihor | 39 | 1 | 61 | 614,001 | 68.6% |
| Cluj | 19 | 0 | 62 | 739,293 | 78.8% |
| Maramureș | 34 | 1 | 41 | 517,608 | 74.8% |
| Satu Mare | 31 | 0 | 34 | 384,119 | 73.9% |
| Sălaj | 17 | 0 | 44 | 242,105 | 59.9% |
| Bistrița-Năsăud | 7 | 0 | 55 | 326,580 | 42.8% |

## Datasets and documents used

No national per-commune register exists. The evidence comes from two basin-authority tables (surface
intakes by commune), the regional operators' own statements and the county public-health reports.

| Document | Unit | What it gives | URL |
|---|---|---|---|
| ABA Someș-Tisa, *Sinteza calității apelor 2023*, Table 20 | potabilisation intake | 41 drinking-water intakes of the Someș-Tisa basin: intake name, river/lake, mean daily abstraction, population served. Covers Cluj, Sălaj, Maramureș, Bistrița-Năsăud, Satu Mare; surface water only | https://somes-tisa.rowater.ro/wp-content/uploads/2024/07/Sinteza-calitatii-CA-ABAST_2023.pdf |
| ABA Crișuri, *Sinteza apelor de suprafață 2021*, Table 11 | potabilisation intake | 22 intakes in the Crișuri basin (Bihor, plus Nușfalău/Ip/Boghiș in Sălaj) with source river and population served | https://crisuri.rowater.ro/wp-content/uploads/2024/04/SINTEZA-APE-DE-SUPRAFATA_2021.pdf |
| Compania de Apă Someș (Cluj, Sălaj), public information 2026 | zonal system | Sources of each system: Tarnița/Gilău/Someșul Cald (surface) for Cluj-Napoca, Dej, Gherla and the Gilău–Dej rural corridor; Florești groundwater; Huedin/Bologa; Vârșolț lake for Zalău and Șimleu Silvaniei; Jibou and Cehu Silvaniei from local wells | https://casomes.ro/wp-content/uploads/2026/08/Informatii-de-interes-public-07_2026-1.pdf |
| Compania de Apă Someș, sustainability report 2025 | local source | Groundwater sources in Sălaj by place (Sărmășag, Ileanda, Lozna, Letca, Gâlgău-Poiana Blenchi) and the surface sources Fântânele-Rus and Nușfalău | https://casomes.ro/wp-content/uploads/2026/05/Raport-Durabilitate-CASSA-2025.pdf |
| Compania de Apă Oradea, water plants page + environmental permit 95/2011 (rev. 2026) | town / commune | Oradea: drains in the Criș floodplain enriched by 23 infiltration basins fed from the river; the 11 rural communes supplied from the Oradea plants | https://www.apaoradea.ro/pages/statiipompare.html · https://djmbh.anmap.gov.ro/wp-content/uploads/sites/15/2026/07/AM-95-din-03.05.2011-rev.-06.02.2026-COMPANIA-DE-APA-ORADEA.pdf |
| DSP Bihor, county drinking-water reports 2022, 2024, 2025 + ZAP sheets | supply zone (ZAP) | "Sursa de apă: adâncime/suprafață" per non-compliant zone, with consumers affected; Beiuș zone explicitly "izvor captat"; Marghita and Salonta zone sheets with source and population | https://dspbihor.gov.ro/2025/03/Monitorizare%20apa/Raport_apa_potabila_Bihor_2024.pdf · https://dspbihor.gov.ro/2026/02/Monitorizare%20apa/Raport_apa_potabila_Bihor_2025.pdf · https://dspbihor.gov.ro/2024/02/Monitorizare%20apa/Marghita_ZAP.pdf |
| Compania de Apă Arieș, system description (ADI Arieș 2023) | zonal system | Turda system: 76 shallow wells in the Arieș floodplain (groundwater), serving Turda, Mihai Viteazu, Săndulești etc. Câmpia Turzii system: Hășdate surface intake (300 l/s) plus two drains | https://adiava.ro/wp-content/uploads/2024/08/Anexa-CS-Descriere-apa-canal-CAA-2023.pdf |
| World Bank, Cluj-Napoca Urban Development Program assessment (2021) | metropolitan commune | "water supply for Cluj-Napoca City and for most of the communes that are part of the CMA is achieved mainly from the basic surface source of Tarnița Lake"; Aiton, Ciurila, Petreștii de Jos and Tureni from local springs/drains | https://documents1.worldbank.org/curated/en/099845410282227674/pdf/P17238409778dd0b408fc405989b85ba237.pdf |
| Apaserv Satu Mare, Memoriu de prezentare 2018 | zonal system | Satu Mare system: Mărtinești–Micula (60 boreholes) + Botiz well field, with the full list of localities; Carei system from the Doba capture front; Tășnad from underground fronts; Negrești-Oaș from three surface intakes | https://www.apaservsm.ro/media/images/Memoriu%20de%20prezentare.pdf |
| APM Satu Mare permits (Căpleni, Doba) | commune | Căpleni connected to the Carei network; Doba from a 120 m borehole and the Carei adduction | https://anmap.gov.ro/documents/26567/34406884/proiect%20aut%20Apaserv%20Capleni.pdf · https://anmap.gov.ro/documents/26567/3625186/proiect%20aut%20Apaserv%20Doba.pdf |
| Vital S.A. Baia Mare, system pages + environmental impact study 2022 | town / commune | Baia Mare plant from the Strâmtori–Firiza reservoir, with the communes it supplies; one paragraph per system (25 SAA) for Sighet, Vișeu de Sus, Târgu Lăpuș, Baia Sprie, Cavnic, Ulmeni, Seini, Ardusat, Sarasău, Vadu Izei etc. | https://www.vitalmm.ro/ro/servicii/apa/sistemul-de-alimentare-cu-apa-al-municipiului-baia-mare · https://anmap.gov.ro/documents/23445/76754038/MMDPA_2022.06.14_DezbaterePublicaAcord%20VITAL%20SA%20-%20StudiuIMPACT.pdf |
| DSP Maramureș, *Raportul pentru sănătate și mediu 2022*, Table 2 | supply zone | "Tipul sursei de aprovizionare" (Suprafață/Profunzime) for the 10 large zones, including the two rural Baia Mare zones with their communes | http://dspmm.ro/RaportSanatateSiMediu2022.pdf |
| DJM Cluj, state of the environment report 2024 | zonal system | Gilău plant from Tarnița (main), Gilău and Someșul Cald; Florești groundwater; distribution to Cluj-Napoca, Dej, Gherla; Huedin from the Bologa groundwater source | https://djmcj.anmap.gov.ro/wp-content/uploads/sites/26/2025/08/RAPORT-ANUAL-PRIVIND-STAREA-MEDIULUI-IN-JUDETUL-CLUJ-PENTRU-ANUL-2024.pdf |
| Aquabis Bistrița-Năsăud, "Apa, izvor de sănătate" | county | County-level: sources are the Bistrița Ardeleană, Anieș, Rebra, Someșul Mare and the Colibița reservoir; six zonal systems named on the operator's site | https://www.aquabis.ro/apa-izvor-de-sanatate/ |

## How the rows were read

- **Surface intakes (basin tables).** A commune whose own name is the name of a potabilisation intake
  takes `Surface water` with `confidence=medium`; the population served in the table may cover several
  villages. Rows where the intake serves a whole town are used for the town (e.g. Bistrița 110,632;
  Vârșolț lake 96,665).
- **Utility statements.** Where an operator names the towns/communes of a zonal system, those rows are
  `confidence=low` or `medium` and the notes say "utility-level". Utility statements were **not** spread
  to communes the operator does not name.
- **Oradea** is recorded as `Surface water`: the plants draw from the phreatic layer, but that layer is
  artificially recharged from the Crișul Repede through 23 infiltration basins, and the direct river
  intake (plant 5) is the reserve. This follows the brief's rule that artificial recharge counts as
  surface water; the operator itself calls the resource groundwater, which the notes say.
- **Borșa** is `Groundwater`: the DSP Maramureș zone table gives "Profunzime", while the basin table
  lists a surface intake serving only 2,100 of the town's 29,500 people. The DSP figure wins because it
  describes the zone's supply, not one intake.
- **Sighetu Marmației** is `Groundwater`: ~50 boreholes and 6 drains at Crăciunești on the Tisa. This is
  a riverbank well field, but neither source calls it bank filtration, so the operator's own word
  ("profunzime", boreholes) was followed.
- **No `Mixed` rows** were written: no source gave a split with neither kind above 50% for a commune.
- **`needs check`** (Bratca, Șomcuța Mare): the source names one village (Pădurea Neagră, surface) or
  uses "front de captare" without saying whether it is a surface intake or drains.

## What was not searched

297 units are `no source found`: 295 `not searched (time box)` plus two documented negatives
(Șișești and Câmpulung la Tisa, where the operator states there is no centralised supply). The rest
are mostly rural communes:

- **Bistrița-Năsăud (55)**: the weakest county. Aquabis serves 44 of the 62 UATs from the Colibița
  reservoir and the Someșul Mare, but its list of the 44 localities is not published on its site (the
  master plan is only offered as a `.rar` archive, not opened in the time box). Only the towns with a
  named system and the communes with a basin intake are typed.
- **Cluj (62)**: rural communes outside the Tarnița corridor and the Arieș area. The county health
  report is a scanned 20-page PDF with no text layer (OCR not available for Romanian).
- **Bihor (61)**: rural communes whose ZAP was not among the non-compliances listed in the health
  reports. Săcueni (12,538) and Valea lui Mihai (10,693) are the largest gaps.
- **Sălaj (44)**: the DSP Sălaj site is "under construction" and its ZAP tables were not accessible.
- **Maramureș (41)** and **Satu Mare (34)**: communes outside the documented systems (e.g. Moisei 9,362,
  Bixad 7,539, Livada 7,211).

## Merge warnings

- `population` is the GISCO `POP_2021` value, higher than the 2021 census for the region.
- Municipality names carry the GISCO prefix (`Municipiul …`, `Oraş …`), as in `lau_2021_list.csv`.
- Place-name collisions across counties were resolved by the NUTS-3 spatial join in
  `counties.csv`; the build script matches on name **plus** county and reports unmatched facts.
- `needs check` rows have an empty `found_category` (the merge ignores them).
- Utility-level rows (low confidence) are: the 11 rural communes of the Oradea permit, the Satu Mare
  zonal-system communes, the Sălaj local-source communes, the three Aquabis towns, and the four rural
  Baia Mare zones. Each says "utility-level" in `notes`.
- Bihor's permit OCR spells one commune "Lezereni"; it was not matched (probably Lăzăreni) and stays
  untyped.
- `Compania de Apă Arieș` pages block direct fetch with a CAPTCHA; the operator's content quoted here
  was read through the search integration, and the same facts are corroborated by the ADI Arieș PDF and
  the World Bank report.

## Five `found` rows rechecked (URL, quote, category)

1. **Câmpani** (Bihor, Groundwater): DSP Bihor 2025 report, line "Zap afectat: Câmpani - Fânaţe /
   Sursa de apă: adâncime" — confirmed in the PDF.
2. **Odoreu** (Satu Mare, Groundwater): Apaserv memorandum — confirmed; the text even says
   "Localitatea Odoreu ... este alimentata in prezent din sistemul Satu Mare".
3. **Romuli** (Bistrița-Năsăud, Surface water): ABAST 2023 — the table row "am.loc. Romuli 113.5 mc/day,
   1,600 served" and the potabilisation-section list confirm it.
4. **Negrești-Oaș** (Satu Mare, Surface water): Apaserv memorandum — "Valea Rea - debit nominal de
   50.0 l/s", "Valea Alba - 10.0 l/s", "Tur - 15.0 l/s" confirmed.
5. **Sălacea** (Bihor, Groundwater): DSP Bihor 2024 report — "Zap afectat: Sălacea - Otomani / Sursa de
   apă: adâncime" confirmed.

## Follow-up, 2026-12-22: ANAR drinking-water protection zones

88 `not searched (time box)` rows were typed (283,850 people): **80 Groundwater**, **8 Surface water**, all
`low` confidence, notes starting `region-wide: ANAR drinking-water protection zones`. Script and rule:
`python data/search/RO/apply_anar_intakes.py RO_RO11 <LAU_RG_01M_2021_4326.shp>`, described in `RO_RO12_README.md`
(follow-up section) and `RO/leads.md`. In short: a unit is typed when every public drinking-water protection zone whose
name contains the unit's name, and which lies in it, is of one kind (EU code GW = groundwater, RW/LW = surface); private,
industrial and institutional intakes are dropped first. Agreement with the Romanian rows already typed from other sources
is 92%; the misses are mostly suburban communes that also take a city's surface water.

Largest typed: Oraş Săcueni, Oraş Valea Lui Mihai, Oraş Livada, Diosig (Groundwater); Gilău, Bixad, Ruscova, Călineşti (Surface water).
Rechecked against the freshly downloaded layer (code and name): Oraş Săcueni (ROAB08GW000051), Oraş Valea Lui Mihai (ROAB08GW002631), Gilău (ROAB09LW00016), Bixad (ROAB09RW00059), Oraş Livada (ROAB09GW0010).

After this pass: found 235 (2,243,780 people), needs check 2,
no source found 209 (567,247 people), of which 207 still `not searched (time box)`.

## Follow-up, 2026-12-22: Bistrița-Năsăud county master plan

Source: Aquabis, *Actualizare Master Plan apă și apă uzată județul Bistrița-Năsăud* (2022), chapter 2
"Analiza situației curente", inside https://www.aquabis.ro/wp-content/uploads/2023/03/master_plan.rar
(29 MB; opened with 7-Zip). Section 2.9.1 names each zonal system's raw-water source and, subsystem by
subsystem, which villages are connected to it. Script: `python data/search/RO_RO11/apply_bn_masterplan.py
[<Cap 2 Situatia existenta_rev.pdf>]`. With the PDF path given it asserts every quote first. It runs after
`build_csv.py` and `apply_anar_intakes.py`.

- **Surface water (28):**
  - Bistrița zonal system (Bistrița river, 1,300 l/s, plus the 28–30 l/s Cușma springs): Dumitra, Budacu
    de Jos, Șintereag, Șieu-Măgheruș, Galații Bistriței, Teaca, Șieu-Odorhei, Nimigea, Nușeni, Lechința,
    Matei, Cetate.
  - Bârgău system (Colibița): Livezile, Prundu Bârgăului, Josenii Bârgăului, Tiha Bârgăului.
  - Beclean (Someșul Mare): Braniștea, Uriu, Petru Rareș, Ciceu-Giurgești, Căianu Mic, Chiuza.
  - Năsăud (Rebra): Rebrișoara, Feldru, Salva.
  - Maieru-Rodna (Anieș): Maieru, Rodna.
  - Lunca Ilvei: local stream intake.
  - Budacu de Jos, Cetate and Livezile are `low`, because some of their villages are on the Cușma line.
- **Groundwater (11):**
  - Springs: Ilva Mare, Șieu, Coșbuc, Șieuț.
  - Drains: Leșu, Rebra, Măgura Ilvei.
  - Wells: Milaș, Micești de Câmpie, Sânmihaiu de Câmpie.
  - Correction: **Oraș Sângeorz-Băi**, previously Surface water at utility level, is now Groundwater. Its
    system uses 14 wells in the Someșul Mare terrace.
- **Left open:**
  - Budești and Mărișelu: listed in the zonal tables, but their connection is not described.
  - Parva: a spring plus a stream intake, with no split given.
  - Monor, Urmeniș and Silivașu: supplied by Aquaserv Mureș from the Craiești network; the source is not
    stated.
  - Spermezeu, Zagra and Chiochiș: no central system.
  - Târlișua: only one village has a system.
  - Telciu: not described.

After this pass: found 273 (2,387,485 people, +38 units / +143,705 people), no source found 171 (423,542).

Urmeniș and Silivașu de Câmpie: Surface water (low), supplied by the Târgu Mureș zonal system. See the Mureș follow-up in `RO_RO12_README.md`. After this pass: found 275 (2,390,215 people).
