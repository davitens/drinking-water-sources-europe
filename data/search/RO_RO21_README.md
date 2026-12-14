# Romania — Nord-Est (NUTS 2): drinking-water source search

Search file: `data/search/RO_RO21.csv` — one row per GISCO LAU 2021 unit of the six counties
Bacău, Botoșani, Iași, Neamț, Suceava and Vaslui.

## Code warning for the merge (read first)

**The region in this file is Nord-Est, which GISCO NUTS 2021 codes as `RO21`. `RO11` is Nord-Vest**
(Bihor, Bistrița-Năsăud, Cluj, Maramureș, Satu Mare, Sălaj). The task named "RO11" together with the six
Nord-Est counties; the county list was followed and the file is named `RO_RO21.csv` as instructed, but the
NUTS code in the file name does not match the NUTS layer. Rename to `RO_RO21.*` (and to `data/search/RO_RO21/`)
if the region code matters for the build.

## Municipality list

Built with `data/search/RO_RO21/build_municipalities.py`:

- LAU 2021 polygons (`LAU_RG_01M_2021_4326.shp`, GISCO) filtered to `CNTR_CODE = RO`;
- representative point of each LAU joined to the NUTS 2021 level-2 polygon (`NUTS_ID = RO21`);
- the county of each unit comes from the same method with NUTS level 3.

Result: **552 LAU units**, population 3,987,727 (GISCO `POP_2021`; the national statistics give about
3.0–3.2 million for the region, so the LAU population field is on the high side — it is the GISCO value,
unchanged). By county: Suceava 114, Iași 98, Bacău 93, Vaslui 86, Neamț 83, Botoșani 78.
Romanian LAU_ID values are SIRUTA-based; their leading digits do not encode the county, hence the spatial join.

## Counts

Twelfth pass (2026-12-11, follow-up branch `search/ro-ro21m`): the 458 `found` rows of the eleventh pass are
unchanged and **seven rows were added** (six `no source found` and one `needs check`). The new evidence came from
three document types the earlier passes had not used: the **DSP Neamț library on its new domain `sant.ro`** (the
2022 county report names the 21 small zones with a deep source, and 18 **water-safety plans** written by APA SERV
describe each system's capture), the **communes' own water-project files** (memorii de prezentare on
`anmap.gov.ro`, town-hall decisions on `hotarari.ro`) and the **commune monographs/annual reports**. See "Twelfth
pass" below.

| Status | Rows |
|---|---|
| found | 465 |
| needs check | 28 (Iași 18, Neamț 4, Suceava 4, Bacău 1, Botoșani 1) |
| no source found | 59 (Neamț 19, Iași 15, Suceava 13, Vaslui 11, Bacău 1) |

Sourced population: **91.1%** of the file's population (3,633,417 of 3,987,727). Passes 1 → 12:
56% → 73% → 79% → 83% → 86% → 87% → 89% → 90% → 89.7% → 89.8% → 90.2% → 91.1%.

| Category | Rows |
|---|---|
| Groundwater | 365 |
| Surface water | 100 |
| Mixed | 0 |

| Confidence | Rows |
|---|---|
| high | 11 |
| medium | 305 |
| low | 149 |

Eleventh pass (2026-12-11, follow-up branch `search/ro-ro21l`): the 454 `found` rows of the tenth pass are
unchanged and **four rows were added, two moved to `needs check`**. The new evidence is a document type the
earlier passes had not read: the **delegation-area development strategy** that the regional water association
writes for its operator (`arsacis.ro/docuri/Strategie_servicii.pdf`, the APAVITAL Iași area, 2023), which has one
fișă per UAT with an „Infrastructura actuală → Sursa” line, plus the **2026 PUG environmental report** of
Frătăuții Noi and the ACET study's STAP Siret sub-system table. See "Eleventh pass" below.

| Status | Rows |
|---|---|
| found | 458 |
| needs check | 29 (Iași 18, Suceava 4, Neamț 4, Bacău 2, Botoșani 1) |
| no source found | 65 (Neamț 23, Iași 15, Suceava 14, Vaslui 12, Bacău 1) |

Sourced population: **90.2%** of the file's population (3,596,942 of 3,987,727). Passes 1 → 11:
56% → 73% → 79% → 83% → 86% → 87% → 89% → 90% → 89.7% → 89.8% → 90.2%.

Tenth pass (2026-12-11, follow-up branch `search/ro-ro21k`): the 453 `found` rows of the ninth pass are
unchanged and **one row was added**: `Prăjeni` (Botoșani) moves from `needs check` to `Surface water`.
Its `needs check` rested on a conflict between the 2016 master plan (local drains) and the county
report's surface blend (Hălceni reservoir + Prut). The 2025 report's own block for the commune's supply
system (`ZAP afectat: Sistem de alimentare cu apă Prajeni … Sursa de apă: Amestecul surselor de apa de
suprafata — sursa de suprafata Acumularea Halceni cu râul Prut`) settles the category without a share,
because **both** blended sources are surface water. The rest of the pass went to the three largest
blocked groups and produced documented negatives, not rows (see "Tenth pass" below): the 18 Iași
Timișești/Moldova blends still have no published split, and none of the 26 Neamț, 16 Suceava or 12
Vaslui communes has a document naming an intake.

| Status | Rows |
|---|---|
| found | 454 |
| needs check | 27 (Iași 18, Suceava 4, Bacău 2, Neamț 2, Botoșani 1) |
| no source found | 71 (Neamț 26, Iași 16, Suceava 16, Vaslui 12, Bacău 1) |

Sourced population: **89.8%** of the file's population (3,581,131 of 3,987,727). Passes 1 → 10:
56% → 73% → 79% → 83% → 86% → 87% → 89% → 90% → 89.7% → 89.8%.

| Category | Rows |
|---|---|
| Groundwater | 355 |
| Surface water | 99 |
| Mixed | 0 |

| Confidence | Rows |
|---|---|
| high | 9 |
| medium | 302 |
| low | 143 |

Ninth pass (2026-12-11, follow-up branch `search/ro-ro21j`): the 451 `found` rows of the eighth pass are
unchanged; **2 communes were added and 3 rows changed from `no source found` to `needs check`**. The new
evidence is not a new document type but a **document the earlier passes had not read in full**: the DSP Iași
county reports of **2021 and 2022** carry the complete table of the county's 11 large supply zones, each with
the communes and towns it covers and its source statement (the 2024 and 2025 editions read in the sixth pass
are summary-only). That table types `Grozești` (ZAP Prut, surface) and puts `Oțeleni`, `Sinești` and
`Alexandru I. Cuza` inside ZAP Timișești, the Timișești/Moldova blend whose share is still unpublished — the
fate of the 15 blends already in the file. `Ruginoasa` comes from APAVITAL's water-safety-plan (PSA) summary
of the commune's own system, which describes its two 180 m boreholes.

| Status | Rows |
|---|---|
| found | 453 |
| needs check | 28 (Iași 18, Suceava 4, Bacău 2, Botoșani 2, Neamț 2) |
| no source found | 71 (Neamț 26, Iași 16, Suceava 16, Vaslui 12, Bacău 1) |

Sourced population: **89.7%** of the file's population (3,577,812 of 3,987,727). Passes 1 → 9:
56% → 73% → 79% → 83% → 86% → 87% → 89% → 90% → 89.7%.

Eighth pass (2026-12-11, follow-up branch `search/ro-ro21i`): the 443 `found` rows of the seventh pass are
unchanged and **8 rows were added** — six communes and two `needs check` rows resolved from 2025–2026
operator permits and commune project files read in the five county environment agencies' media libraries —
see "Eighth pass" below.

Seventh pass (2026-12-10, follow-up branch `search/ro-ro21h`): the 424 `found` rows of the sixth pass were
unchanged and **19 rows were added** from the county environment agencies' document libraries (DJM, ANMAP) —
see "Seventh pass" below. That pass closed at 443 found / 27 needs check / 82 no source found, 89% of the
population.

Sixth pass (2026-12-11, follow-up branch `search/ro-ro21g`): the 416 `found` rows of the fifth pass are
unchanged. Two documents that were not reachable before gave 8 new rows:

- the **Vaslui county drinking-water report for 2025**, found on the Directorate's *new* site `dspvs.ro`
  (`dspvaslui.ro`, recorded as unreachable in earlier passes, no longer resolves): 6 communes
  (Dragomirești, Pușcași, Poienești, Boțești, Blăgești, Coroiești) whose supply zone is described as
  „profunzime (foraje X)”, and Vulturești as part of the Negrești-Vulturești zone fed from the Căzănești
  reservoir;
- the **Prut-Bârlad basin authority's 2024 water-quality synthesis** (cap. G), which lists the localities
  served by each surface potabilisation section: it settles `Hlipiceni` (Botoșani), left `needs check` in the
  fifth pass, as surface water from the Stânca-Costești reservoir.

The other 97 rows were searched again and stayed negative (see "What was not searched").

| Status | Rows |
|---|---|
| found | 424 |
| needs check | 30 |
| no source found | 98 (Suceava 25, Neamț 30, Iași 23, Vaslui 19, Bacău 1) |

Sourced population: **87%** of the file's population (3,467,050 of 3,987,727). Passes 1 → 2 → 3 → 4 → 5 → 6:
56% → 73% → 79% → 83% → 86% → 87%.

| Category | Rows |
|---|---|
| Groundwater | 330 → 354 → 355 |
| Surface water | 94 → 97 → 98 |
| Mixed | 0 |

| Confidence | Rows |
|---|---|
| high | 0 → 8 → 9 |
| medium | 291 → 300 → 301 |
| low | 133 → 143 |

| County | found (pass 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10 → 11 → 12) | needs check | no source found |
|---|---|---|---|
| Bacău | 48 → 55 → 63 → 86 → 87 → 87 → 88 → 90 → 90 → 90 → 90 → 91 | 1 | 1 |
| Botoșani | 5 → 68 → 71 → 75 → 75 → 76 → 76 → 76 → 76 → 77 → 77 → 77 | 1 | 0 |
| Iași | 39 → 58 → 60 → 60 → 60 → 60 → 60 → 62 → 64 → 64 → 65 → 65 | 18 | 15 |
| Neamț | 17 → 29 → 49 → 50 → 50 → 50 → 53 → 55 → 55 → 55 → 56 → 60 | 4 | 19 |
| Suceava | 18 → 46 → 55 → 59 → 84 → 84 → 93 → 94 → 94 → 94 → 96 → 97 | 4 | 13 |
| Vaslui | 5 → 30 → 37 → 44 → 60 → 67 → 73 → 74 → 74 → 74 → 74 → 75 | 0 | 11 |

## Datasets and documents used

No national per-commune register was found. The evidence comes from county master plans (which name the
capture front and the UAT it supplies), county public-health drinking-water reports (which name the source of
each supply zone) and the regional operators' own source lists:

| Document | Unit | What it gives | URL |
|---|---|---|---|
| Actualizare Master Plan, județul Bacău, cap. 2 | capture front → UAT | Table 2.7-8 lists every groundwater front with type (boreholes/drains), capacity and supply zone; §2.7 names the main surface sources (Poiana Uzului, Ciobănuș) | https://adibacau.ro/wp-content/uploads/bsk-pdf-manager/2022/03/Cap_2_Rev1.pdf |
| DSP Bacău, county water-supply report 2013 | town, county | Source of each town's plant; "surface water is 80%, deep groundwater 20% of the supply of the central plants of the main localities" | https://www.aspjbacau.ro/index.php?option=com_content&view=article&id=418 |
| APAVITAL S.A. (Iași) sources booklet | source → communes | Each intake (Prut Țuțora, Chirița, Hălceni, Tansa, Pârcovaci, Tungujei, Timișești drains, Zvorănești/Verșeni/Moțca/Cristești well fields) with capacity and the communes it supplies | https://www.apavital.ro/uploads/pages/438089/BROSURA%20APAVITAL.pdf |
| Master Plan județul Neamț, cap. 2 | system → commune | Main sources with capacities and supply zones (Vaduri 678 l/s, Bâtca Doamnei 185 l/s, Simionești 540 l/s, Lunca 58 l/s) and, per commune, the system that supplies it | https://www.adiaquaneamt.ro/wp-content/uploads/2014/07/REV.-Cap-2-Analiza-situatiei-existente.pdf |
| RIM — proiect regional apă, AQUAVAS Vaslui | town | Sources of Vaslui (Solești, 80% of the volume), Bârlad (Cuibul Vulturilor), Huși (Prut, Pogănești), Negrești (Cazănești); Muntenii de Jos connected to the Vaslui network | https://anmap.gov.ro/documents/29689/71289772/RIM%20AQUAVAS%20SA%20-%20modificar%20rev.%201.pdf |
| Actualizare Master Plan, județul Botoșani, cap. 2, §2.10.1 | commune, town | One sub-chapter per commune with "Sursa de apă și aducțiunea" (boreholes, drains, springs, or the Bucecea/Stânca-Costești surface supply), and the list of communes that had no centralised system in 2016 | https://www.apabotosani.ro/documente/masterplan/Cap%202%20-%20Analiza%20situatiei%20existente_febr%202016.pdf |
| Actualizare Master Plan, județul Botoșani, cap. 2 (first pass) | town | Botoșani and Dorohoi from the Bucecea reservoir; Darabani bank intake in the Prut; Săveni and Ștefănești boreholes in the Bășeu floodplain | https://www.apabotosani.ro/documente/masterplan/Cap%202%20-%20Analiza%20situatiei%20existente_febr%202016.pdf |
| DSP Suceava, county drinking-water report 2024 | supply zone (ZAP) | Source type of each zone that had a non-compliance (Solca surface; Dolhasca, Bogdănești, Forăști, Siminicea, Cacica, Verești, Salcea deep groundwater) | https://www.dspsv.ro/uploads/Rapoarte%20apa%202024/Raport%20judetean%20calitatea%20apei%20potabile%202024.pdf |
| Studiu de specialitate ACET Suceava (all 53 service-area communes and towns) | commune, town | Sources of every ACET town and, in §2.10.1, of each commune: its own boreholes, drains or springs, or the connection to the Suceava (Berchișești), Fălticeni (Baia wells), Rădăuți (Măneuți) or Câmpulung system. Also names the communes with no centralised system. Sources of every ACET town: Câmpulung Moldovenesc (Sadova/Aeroport wells), Fălticeni (Baia 1–2 wells, Baia 3 surface in conservation), Rădăuți (Măneuți wells), Vatra Dornei (Dorna river), Gura Humorului (Voroneț wells), Liteni (wells), Broșteni (drain), Siret (Austriac well), Salcea (Salcea-Prelipca wells) | https://campulungmoldovenesc.ro/files/infoHCL/anexa-3_2023-12-07-110644_mvfy.pdf |
| Strategia integrată de dezvoltare urbană, zona urbană Suceava | city | Suceava: Berchișești groundwater (75 wells) is the main source, Mihoveni (Suceava river) the second | https://www.comunamoara.ro/wp-content/uploads/2021/07/2.6.-Echiparea-Tehnico-Edilitara_SIDU-Suceava.pdf |
| Primăria Vicovu de Sus | town | "the main source of water is groundwater ... four boreholes" | https://primaria-vicovudesus.ro/comunitate/prezentare-generala/ |
| DSP Iași, county drinking-water report 2020 | supply zone (ZAP) → commune | All 24 zones of the county with their source and the component systems (communes) of each: ZAP Prut (Prut + Chirița), ZAP Vlădeni (Hălceni), ZAP Gorban (Prut), ZAP Țibănești (Tungujei), ZAP Belcești (Tansa), ZAP Andrieșeni-Bivolari (Stânca-Costești + Hălceni), ZAP Victoria (Prut), ZAP Pașcani and the small zones (Moțca-Pașcani, Cristești, Lespezi-Velnița, Deleni, Boldești) on groundwater, and the blended zones (Timișești + Moldova, the Prut/Timișești blend) | https://dspiasi.ro/wp-content/uploads/documents/raportapa//2020/Raport%20Judetean%20apa%202020.docx |
| DSP Botoșani, county drinking-water reports 2024 and 2025 (scanned, read by OCR) | supply zone → localities | Source and served localities of the two large zones (Bucecea reservoir on the Siret; Stânca-Costești reservoir on the Prut) and ~15 small zones with "Sursa de apă: adâncime / profunzime" | https://dspbotosani.ro/raport-anual-privind-calitatea-apei-potabile/ |
| **DSP Botoșani, county drinking-water report 2025, the Prajeni block** (tenth pass) | commune → its own supply system | The block that describes the commune's system names it and gives its source: „ZAP afectat: Sistem de alimentare cu apă Prajeni - SC. Apavital SA … Sursa de apă: Amestecul surselor de apa de suprafata — sursa de suprafata Acumularea Halceni cu râul Prut din com. Plugari, jud. Iași”, 555 consumers affected, and explains that the blend was introduced in April 2023 to dilute the sulphates of the Hălceni source. **Both components are surface water**, which is what settles `Prăjeni`. | https://dspbotosani.ro/wp-content/uploads/2026/02/DSP-Botosani-Raport-Judetean-al-calitatii-apei-potabile-pentru-anul-2025.pdf |
| DSP Bacău, county drinking-water report 2025 | supply zone (ZAP) | The 21 zones with a non-compliance, each with "Sursa de apă: apa de profunzime – puțuri forate / drenuri" | https://www.aspjbacau.ro/images/stories/file/2026/RAPORTUL%20JUDETEAN%20APA%20%202025_final_%2009%20Martie.pdf |
| APASERV S.A. (Neamț), "Sistemele publice de alimentare cu apă și de canalizare" | system → commune | The operator's systems one by one with their intake and the communes supplied: Bicaz and Tașca (Ticoș wells), Bodești-Dobreni and Ștefan cel Mare (deep source), Horia (5 boreholes), Ruginoasa (3), Brusturi (2), Pipirig (surface capture on the Dolia), the Roman zone (Pildești-Simionești boreholes and caissons) | https://www.apaserv.eu/sistemele-publice-de-alimentare-cu-apa-si-de-canalizare/ |
| RIM AQUAVAS, §2.2.2 "Descrierea situației actuale" (the same Vaslui document) | commune, village | One paragraph per commune with its existing supply: borehole counts for ~25 communes (Zorleni, Perieni, Fălciu, Stănilești, Miclești, Dodești, Bogdana, Laza, Tanacu, Ivăști, Pădureni, Rebricea, Băcani, Fruntișeni, Rafaila, Băcești, Vetrișoaia, Costești, Berezeni, Codăești, Iana, Dimitrie Cantemir, Alexandru Vlahuță, Bogdănești, Murgeni), all groundwater | https://anmap.gov.ro/documents/29689/71289772/RIM%20AQUAVAS%20SA%20-%20modificar%20rev.%201.pdf |
| DSP Suceava, county drinking-water report 2025 | supply zone (ZAP) | Source type of the 17 zones with a non-compliance (Vatra Dornei and Solca surface; Pătrăuți, Dorna Candrenilor, Voitinel, Șaru Dornei, Mălini, Poiana Stampei, Brodina deep groundwater) | https://www.dspsv.ro/uploads/Rapoarte%20apa%202025/Raport%20calitatea%20apei%20potabile%202025.pdf |

| ACET Suceava, „Studiu de specialitate”, update 2025 | UAT of the 53-UAT service area | One section per commune/town with „Surse de apă”, the network's capture and the projects under way; 16 communes have no network | https://campulungmoldovenesc.ro/files/infoPHCL/Anexa_2025-11-17-091156_qvts.pdf |
| DSP Iași, water-safety plan summaries (PSA) per zone | supply zone (ZAP) | The capture of each zone step by step with intake type and flow (Tătăruși: 8 boreholes 180–230 m; Ciortești: two springs; Timișești: drains + bank-infiltration wells + the Moldova intake) | https://dspiasi.ro/informatii-utile/apa-potabila/ |
| Feasibility study, Vaslui regional water project, annex 10 | supply zone (ZAA) → UAT | 16 systems / 47 UATs / 159 localities, each zone with its capture („captare subterana: n foraje”, „captare de suprafata”, „dren + 1 foraj”, „nu există”) | https://anmap.gov.ro/documents/29689/71289772/AQUAVAS%20SA%20-%20Anexa%2010_Descrierea%20detaliata%20a%20proiectului.pdf |
| AQUAVAS / ADI-APC Vaslui, fișa infrastructurii, annex to HCL 213/2023 | UAT (the 8 run by the operator) | Per-UAT „Surse de apă”: Vaslui and Bârlad with their reservoirs, river intakes and well fields | https://cjvs.eu/wp-content/downloads/Hotarari/2023/HotarareaNr213_2023.pdf |
| Actualizare Master Plan, județul Bacău, cap. 2, §2.10.1 (fourth pass) | commune | One sheet per system (55 systems) with „Captare/sursă de apă brută”, plus the plan's own list of the 21 communes without any public system („În prezent 21 comune nu deţin sisteme de alimentare cu apă potabilă, acestea fiind …”) and the 2012 list of localities connected to the CRAB Bacău network | https://adibacau.ro/wp-content/uploads/bsk-pdf-manager/2022/03/Cap_2_Rev1.pdf |
| DSP Bacău, „Raport privind aprovizionarea cu apă a locuitorilor jud. Bacău” 2011 (fourth pass) | county | The rural-supply statement used for the two-step rows: „Alimentarea cu apa potabila pentru localitatile din mediul rural … este realizata prin microinstalatii de tip central, (ce au drept sursa de apa, surse de profunzime), fantani individuale, fantani publice si izvoare captate” | https://aspjbacau.ro/images/stories/file/aprovizionarea%20cu%20apa%20in%20jud%20bacau%202011.pdf |
| Actualizare Master Plan, județul Botoșani, cap. 2, §2.10.1.7 (fourth pass) | town | Bucecea town: „Lacul Bucecea furnizeaza apa bruta statiei de tratare Bucecea”, i.e. the reservoir on the Siret | https://www.apabotosani.ro/documente/masterplan/Cap%202%20-%20Analiza%20situatiei%20existente_febr%202016.pdf |
| Studiu de fezabilitate, Vaslui regional project, annex 10, tables 1–16 (fourth pass) | supply zone (ZAA) | The same tables read zone by zone for the 25 ZAAs of the Vaslui, Huși, Bârlad and Negrești systems; 7 zones still empty in the file record „captare subterana: n foraje” or „dren si 1 foraj” | https://anmap.gov.ro/documents/29689/71289772/AQUAVAS%20SA%20-%20Anexa%2010_Descrierea%20detaliata%20a%20proiectului.pdf |
| Compania Județeană APA SERV S.A. (Neamț), „Sistemele publice de alimentare cu apă și de canalizare”, §II.1.1 (fourth pass) | system → commune | „Captarea Ruginoasa (sistem local-captare proprie) – are în componență 3 puțuri forate … de unde sunt alimentaţi consumatorii din localitățile Ruginoasa şi Bozieni” | https://www.apaserv.eu/sistemele-publice-de-alimentare-cu-apa-si-de-canalizare/ |
| Studiu de specialitate ACET Suceava, update 2025, §2.2.17–2.2.49 (fourth pass) | commune | The commune sheets the earlier passes did not read: Adâncata (not connected; future supply from Suceava), Crucea (uranium-company system, no intake named), Drăgoiești (no system), Gălănești (1987 system, non-potable; new 4-well capture), Marginea (no system; 11-borehole project), Râșca (no system; planned phreatic well field), Sucevița (system under execution, horizontal drain) | https://campulungmoldovenesc.ro/files/infoPHCL/Anexa_2025-11-17-091156_qvts.pdf |
| **Actualizare Master Plan, județul Suceava, cap. 2 „Analiza situației existente”, Vol II (635 p.)** (fifth pass) | UAT (all 114) | One sheet per UAT with the raw-water capture: Bosanci (drain + 3 boreholes in the Suceava floodplain), Dumbrăveni (7-well field), Vicovu de Jos (two drain wings + 3 springs), Zvoriștea (4 wells), Păltinoasa (6 boreholes), Stulpicani (well + new borehole), Straja (2 shallow wells), Grănicești (3 boreholes), Valea Moldovei (Belti well field), Drăgușeni (3 wells on the Moldova), Capu Câmpului (drain + collector well), Vulturești (110 m borehole), Iacobeni (3 captured springs), Coșna (4 springs), Ciocănești (Rece-Suhard stream), Bălăceana (individual wells), and the projects of Todirești, Iaslovăț, Hânțești, Dolhești, Comănești, Panaci, Pojorâta, Drăgoiești, Hartop; the towns' own sheets give Suceava (Berchișești field, 75 boreholes), Iacobeni, Ostra (Suha intake + Băișescu wells), Crucea. 24 sheets record no system at all | http://www.cjsuceava.ro/documente-nou/MP%20Jud.%20Suceava/Parte%20scrisa/Capitolul%202/Capitolul%202-Analiza%20situatiei%20existente.pdf |
| **Consiliul Județean Vaslui, Strategia de dezvoltare economico-socială a județului Vaslui 2021-2027, cap. 4.2** (fifth pass) | UAT (23 named) | INS data for 2018: "in 2018 there were 23 communes where the citizens were supplied only from their own sources (booster pumps, wells), uncontrolled for potability" — 19 communes with no network and 4 whose network supplied no drinking water. Its table also gives the urban sources (Vaslui: Solești and Pușcași reservoirs and the Bârlad river; Bârlad: Cuibul Vulturilor reservoir, the Tutova-Bădeana well front and local wells; Huși: the Prut; Negrești: Căzănești reservoir; Murgeni: underground well fronts; Muntenii de Jos: from the Vaslui network, 13.5 l/s) | https://vechi.cjvs.eu/downloads/strategie/2020/Strategia_de_dezvoltare_a_judetului_Vaslui_2021-2027_final.pdf |
| **DSP Vaslui, „Raport județean calitatea apei potabile 2025”** (sixth pass) | supply zone (ZAP) → commune | 121 zones (4 large, 117 small). The four large zones have their source (Vaslui: Solești and Pușcași reservoirs + the Bârlad; Bârlad: Cuibul Vulturilor + Tutova-Bădeana wells; Negrești-Vulturești: the Căzănești reservoir; Huși: the Prut) and 50 of the small zones have „Sursa de apă: profunzime (foraje X)”. Six communes were typed from a zone named after them. The report is on the Directorate's new domain `dspvs.ro` (the old `dspvaslui.ro` does not resolve). | https://dspvs.ro/wp-content/uploads/2026/06/Raport-privind-calitatea-apei-potabile-din-judetul-Vaslui-AN-2025.pdf |
| **ABA Prut-Bârlad, „Sinteza calității apelor în spațiul hidrografic Prut-Bârlad 2024”, cap. G** (sixth pass) | supply zone (surface section) → localities | The 16 surface potabilisation sections of the basin with intake, water body, volume, **population served and the list of localities served**. Resolves `Hlipiceni` (Stânca-Costești) and gives the water body of every surface row of the basin (Stânca-Costești/Prut, Chirița/Prut, Pârcovaci/Bahlui, Tansa/Bahlui, Hălceni/Miletin, Tungujei/Sacovăț, Căzănești/Durduc, Solești, Pușcași, Cuibul Vulturilor, Poșta Elan). It gives no share for the zones that also receive Timișești groundwater, so the 15 Iași blends stay `needs check`. | https://prut-barlad.rowater.ro/wp-content/uploads/2025/07/Sinteza-calitatii-apelor-integrala-2024.pdf |

| ABA Siret, „Sinteza calității apelor în spațiul hidrografic Siret”, ediția multianuală 2018–2020, cap. D + Tabel D.1 (checked, not used for a row) | surface section | The 16 monitored potabilisation sections with the water body and the population served (Mihoveni 18,780; Baia 4,926; Timișești 35,890; Solca 2,438; Ostra 1,460; Crucea/Bârnărel 1,410; Durău 1,280; Ciobănuș 10,274; Poiana Uzului 304,120; Slănic 2,824; Bucecea 156,810). **No list of served localities**, so it cannot type a commune; the latest edition on the site is this one. | https://siret.rowater.ro/abas/wp-content/uploads/2021/10/SINTEZA-MULTIANUALA-2018-2020.pdf |
| **Direcția Județeană de Mediu Suceava (ANMAP) — media library, commune by commune** (seventh pass) | commune → permit | One environmental permit per commune that runs its own water service (CAEN 3600), each with a „Surse apă” block naming the intake: Fântânele „11 puțuri, grupate în 5 zone de captare”; Frumosu „front de captare pe malul stâng al râului Moldovița, 3 chesoane … 8 m”; Grămești „rețeaua de alimentare cu apă a orașului Siret”; Horodnic de Sus „branșament la conducta de distribuție a apei în municipiul Rădăuți”; Stroiești „aducțiunea Berchișești-Suceava”; Satu Mare (memoriu) four 100 m wells. Most permits are scans, read by OCR. **8 Suceava rows.** | https://djmsv.anmap.gov.ro/wp-json/wp/v2/media?search=Fantanele |
| **Direcția Județeană de Mediu Vaslui (ANMAP) — media library, commune by commune** (seventh pass) | commune → permit / decision | The communes' CAEN 3600 permits and screening decisions: Vinderei „captarea apei subterane prin intermediul a două foraje”; Pogana „puț forat, cu adâncimea de 150 m”; Ibanești/Mânzați „3 foraje … F3 … 140 m”; Puiești two 120 m boreholes, „sistemul vechi de captare … din 3 izvoare … nu este utilizat”; Roșiești „acviferul de adâncime captat prin intermediul a patru foraje”; and the Tutova PUG „alimentată cu apă extrasă din puțuri forate”. **6 Vaslui rows.** | https://djmvs.anmap.gov.ro/wp-json/wp/v2/media?search=Vinderei |
| **Direcția Județeană de Mediu Neamț (ANMAP) — media library, commune by commune** (seventh pass) | commune → permit / PUG | The only per-commune source statements found for Neamț outside the master plan: the communes' CAEN 3600 permits — Grințieș „acviferul freatic, prin intermediul izvoarelor individuale și difuze de pe pantele versanților … 10 izvoare de coastă”; Ghindăoani „sursa de apă este stratul freatic … captarea s-a executat sub forma unui puț săpat” — and the Rediu PUG („preponderent din surse subterane”). **3 Neamț rows.** | https://djmnt.anmap.gov.ro/wp-json/wp/v2/media?search=Gr%C3%AEntie%C8%99 |
| **Direcția Județeană de Mediu Bacău (ANMAP) — media library** (seventh pass) | commune → project | Berzunți: the memorandum for the commune's adduction („nu dispune de alimentare cu apă provenită de la un sistem centralizat … interconectare în conducta de apă brută Poiana Uzului – Bacău DN 800”). One row. | https://djmbc.anmap.gov.ro/wp-json/wp/v2/media?search=Berzunti |
| **Direcția Județeană de Mediu Iași (ANMAP) — media library** (seventh pass; checked, no row) | commune → permit | Two APAVITAL permits (Ciurea, Țibana). The Ciurea permit names the plants and kinds („stațiile de tratare Chirița și Timișești, ce utilizează sursele de apă Prut și Timișești” plus a direct Iași-network connection) but gives no share, so the 15 blends stay `needs check`; Țibana's covers wastewater only. The 23 empty Iași communes have gas, road, forestry and building files whose water paragraphs name no intake. | https://djmis.anmap.gov.ro/wp-json/wp/v2/media?search=Ciurea |
| **APASERV Neamț environmental permits** (eighth pass) | commune → operator permit | „Autorizația de mediu” of the operator's commune systems, with a „Surse” block: Urecheni (AM 35/22.05.2026) „un puț cu adâncimea de 6,30 m … pe malul drept al Râului Topolița, prevăzut cu barbacane”, „alimentarea cu apă se realizează din frontul de captare subteran”; Bârgăuani (AM 86/04.11.2026) „sursa subterana: put forat de mare adancime … H = 150,00 m” at Breaza. Bîra (AM 7/21.02.2025) names the Timișești–Iași adduction and its Oțeleni branch. | https://djmnt.anmap.gov.ro/wp-content/uploads/sites/67/2026/05/AM-35-COMPANIA-JUDETEANA-APA-SERV-SA.pdf |
| **Moldovița water-system screening decision** (eighth pass) | commune → project | DEI 192/01.09.2023 for the commune's new water and sewerage system: „Se va capta apa din acviferul freatic din terasa de pe malul stâng al râului Moldoviţa, prin intermediul a două chesoane (C1 și C2) … H= 12,00 m”. The post-2014 system the county master plan does not record. | https://djmsv.anmap.gov.ro/wp-content/uploads/sites/59/2025/11/DEI-192-din-01.09.2023-Com.-Moldovita-apa-canalizare.pdf |
| **Solești–Șerboșteni water-system decision** (eighth pass) | commune → project | Decizia de încadrare 52/07.07.2026: „Prin proiect se propune realizarea rețelelor de alimentare cu apă în localitatea Șerboșteni … Execuția a două foraje cu adâncimea de cca. 200 m”. Read by OCR. | https://djmvs.anmap.gov.ro/wp-content/uploads/sites/63/2026/01/decizia-de-incadrare-nr.52-din-07.07.2026-COMUNA-SOLESTI-Alimentare-cu-apa-Serbotesti.pdf |
| **Vânători (Iași) water-system memorandum** (eighth pass) | commune → project | „Înființarea sistemului de alimentare cu apă” for Crivești village, 2026: „front de captare: 3 foraje de mare cu adâncimea de 200 m”. | https://djmis.anmap.gov.ro/wp-content/uploads/sites/42/2025/07/04-Memoriu-prezentare-comuna-Vanatori.pdf |
| **Drăgușeni (Iași) PUG environmental report** (eighth pass) | commune → network connection | „s-a executat un branșament la rețeaua de distribuție existentă pe raza comunei Ipatele … în dreptul rezervorului de înmagazinare existent”; the Ipatele reservoir is fed from the Tungujei reservoir (surface) per the APAVITAL booklet. | https://djmis.anmap.gov.ro/wp-content/uploads/sites/42/2025/07/20260303_RM_PUG-Draguseni-IS.pdf |
| **APAVITAL, „Istoria apei la Iași”** (eighth pass; checked, no row) | city | „sistemul … asigură în prezent cca. 60% din necesarul de apă potabilă si industrială” for the Prut system — a published majority for Iași city, but not per commune, so it does not resolve the 15 blends. | https://www.apavital.ro/istoria-apei-la-iasi |
| **DSP Iași, county drinking-water reports 2021 and 2022 (docx)** (ninth pass) | supply zone (ZAP) → communes | The complete table of the **11 large zones** with the communes and towns included in each and the zone's source: ZAP 1 Timișești („Sursa subterană Timișești în amestec cu sursa de suprafață râu Moldova”, 20 communes), ZAP 2 Prut („Sursa de suprafață râul Prut și sursa de suprafață Acumularea Chirița”), ZAP 3 the Prut/Timișești blend (Bârnova, Ciurea, Horlești, Voinești, Miroslava, Mogoșești), ZAP 4 Pașcani, 5 Belcești (Acumularea Tansa), 6 Hârlău (Pârcovaci + Deleni groundwater), 7 Gorban (Prut), 8 Vlădeni (Hălceni), 9 Țibănești (Tungujei), 10 Boldești-Hârlău (Pârcovaci + Boldești), 11 Andrieșeni-Bivolari (Stânca-Costești + Hălceni). The 2024 and 2025 editions of the same report are summary-only. **3 rows changed to `needs check`, 1 typed.** | https://dspiasi.ro/wp-content/uploads/2023/03/Raport-judetean-apa-2022.docx |
| **APAVITAL, „Rezumat plan de siguranță a apei (PSA) pentru sistemul de aprovizionare cu apă Ruginoasa”** (ninth pass) | commune → intake | The operator's own description of the system: „Sursa de apă/ captarea apei - frontul de captare Ruginoasa, alcatuit din 2 foraje”, „o captare subterana de apa ce cuprinde 2 foraje de adancime: captarea Puiești și captarea Bulhac”, both drilled to 180.00 m, network in Ruginoasa, Rediu and Dumbrăvița. One row. | https://dspiasi.ro/wp-content/uploads/2025/03/REZUMAT-PSA-RUGINOASA-12-2024.pdf |

| **ARSACIS, „Strategia de dezvoltare a serviciilor publice de alimentare cu apă și de canalizare la nivelul ariei delegării, 2023–2028”** (eleventh pass) | UAT → its own system and source | One fișă per UAT of the APAVITAL Iași delegation area (98 Iași UATs plus ten Neamț, Botoșani and Vaslui UATs). The „Infrastructura actuală → Sursa” line names the capture: Gherăești „Captare subterană prin foraje de mică adâncime”, Bozieni a spring drain, Ion Creangă a nine-well front, Doljești „Aducțiunea Timișești-Iași”, Botești „Magistrala Timișești II”, Dumbrăveni „Aducțiunea Siret–Dumbrăveni” (not in this region); and for the communes without a system it names the connection the regional project builds (Chirița, Gorban, Timișești, Brăești–Bocnița). **Types Gherăești and Cucuteni; moves Doljești and Botești to `needs check`.** | https://www.arsacis.ro/docuri/Strategie_servicii.pdf |
| **Primăria Frătăuții Noi, PUG — raport de mediu 2026** (eleventh pass) | commune → household supply | „Comuna Fratautii Noi nu dispune de sistem centralizat de alimentare cu apa. Alimentarea cu apă a populației și a unităților administrativ teritoriale este asigurată din surse proprii și anume – puțuri săpate ori forate alimentate din pânzele freatice.” The planned centralised system is a drilled-well capture too. **One row.** | https://djmsv.anmap.gov.ro/wp-content/uploads/sites/59/2026/04/Raport-de-mediu-PUG-Fratautii-Noi_Revizuit.pdf |
| **ACET Suceava, „Studiu de specialitate” update 2025, §2.2.14 — STAP Siret sub-system table** (eleventh pass) | sub-system → plant | The four sub-systems served by the Siret plant after POIM (Siret, Negostina, Grămești, Mușenița) and the plant's groundwater sources: „Puțul Austriac”, called „principala sursă de apă a Orașului Siret”, plus the Dubova and Mihăileni well fields. **Types Mușenița.** | https://campulungmoldovenesc.ro/files/infoPHCL/Anexa_2025-11-17-091156_qvts.pdf |

| **DSP Neamț, „Raport județean al calității apei potabile 2022” — the small-zone list** (twelfth pass) | supply zone → source kind | The 22 small zones of the county, 21 of them listed under „ZAP mic cu sursa de potabilitate sursa de apa de adancime” (Bodești, Ștefan cel Mare, Hlăpești-Dragomirești, Traian-Zănești, Tașca, Brusturi, Păstrăveni, Bara, Ruginoasa, Horia, Tămășeni, Cordun, Doljești, Gherăești, Săbăoani, Sagna, Timișești, Botești, Lunca Nemțișor, Urecheni, **Tibucani**) and Pipirig as the one surface zone; the six large zones carry their localities and source. The 2023 and 2025 editions list the groups by zone number without the names. **Types Tibucani.** The Directorate's domain changed: `dspneamt.ro` no longer resolves, the reports are on `sant.ro`. | https://sant.ro/sites/default/files/2026-08/raport-calitatea-apei-potabile-2022.pdf |
| **DSP Neamț, water-safety plans (PSA) of 18 systems, written by APA SERV** (twelfth pass) | system → intake | One plan per system with a „Descrierea sistemului de aprovizionare cu apă → Sursa de alimentare” section: Tibucani „un front de captare situat pe malul stâng al râului Umbrări, construit din 5 puţuri forate”; Păstrăveni „branşament racord din conducta de aducţiune PREMO Dn 1000 Timişeşti”; the others cover systems already typed. **Types Tibucani; re-documents Păstrăveni.** Scans, read by OCR. | https://sant.ro/sanatate-publica/calitatea-apei/plan-de-siguranta-a-apei |
| **Primăria Udești, „Memoriu de prezentare — Extindere rețea de alimentare cu apă și canalizare în comuna Udești”** (twelfth pass) | commune → existing system and its source | „În prezent, comuna Udesti dispune de un sistem centralizat de alimentare cu apă potabilă”; „Sursa de alimentare cu apă: Debit prelevat din 6 puţuri forate cu pompe submersibile”, the six-well front on the right bank of the Suceava, aquifer at about 110 m. The same file's SEA study (2017, `anmap.gov.ro/documents/27459/32308564/SEAUdesti_Final.pdf`) describes the capture in full. **Types Udești**, which the 2014 master plan still records as having no system. | https://anmap.gov.ro/documents/27459/66984079/Memoriu%20prezentare-Comuna%20Udesti-Extindere%20retea%20de%20alimentare%20cu%20apa%20si%20canalizare%20in%20sat%20Udesti.pdf |
| **Consiliul Local Mănăstirea Cașin, HCL 76/2026** (twelfth pass) | commune → completed investment objective | Approves the updated indicators „la finalizarea lucrărilor de execuție” for „Alimentare cu apă a localităților aparținătoare comunei Mănăstirea Cașin — Sursă de apă de suprafață, aducțiune și stație de tratare”, on the basis of the **final reception of 11.08.2025** (PV 7181). The region's operator (CRAB Bacău, `apabacau.ro`) signed the works in December 2024 („Realizare conductă de aducțiune Cașin - Mănăstirea Cașin”). **Resolves Mănăstirea Cașin.** | https://hotarari.ro/manastirea-casin/hcl-76-2026 |
| Primăria Pângărați, „Monografia comunei” (twelfth pass) | commune → source kind | „Principala sursă de alimentare cu apă este pânza freatică subterană.” The commune runs five small local systems; the same page and the 2021 press describe springs captured on ROMSILVA land. **Types Pângărați** (commune-level, low). | https://pangarati.ro/comuna-pangarati/monografia-comunei/ |
| Primăria Poiana Teiului, „Raport privind starea economico-socială și de mediu … 2012” (twelfth pass) | commune → existing systems | „Alimentarea cu apa a localitatii Poiana Teiului se realizeaza in momentul de fata prin 8 retele centralizate avind ca sursa captarea unor izvoare de suprafata”, plus a drilled well for Poiana Lărgului, a supplementary spring for Roșeni and an inverted-filter drain for Poiana Teiului/Topoliceni; the same report calls the supply sources „sursele subterane de apă”. **Types Poiana Teiului** (low). | https://poianateiului.ro/wp-content/uploads/2025/01/Raport_2012.pdf |
| Ziarul Atitudinea de Neamț (interview with the mayor, 13.07.2022) and Ziar Neamț (prefect's control, 12.06.2026) (twelfth pass) | commune → household supply | Crăcăoani: „Nu avem nicăieri [apă și canalizare]. Oamenii s-au grupat, au săpat fântâni …”; the 2026 control finds the school and town hall drawing from „un puţ forat” and the two public sources sampled in 2025 non-potable. **Types Crăcăoani** (two-step, low). | https://ziarulatitudineadeneamt.ro/2022/07/13/cracaoani-10-proiecte-demarate-si-doua-in-curs-de-deblocare-dupa-8-ani-de-abandon/ |
| BZV and Monitorul de Vaslui (May–June 2025) on the Drânceni water project; HCL 46/2026 (twelfth pass) | commune → works being commissioned | The project of the villages Ghermănești and Râșești includes „forarea a 4 puţuri de mare adâncime pentru asigurarea unei surse sigure de apă potabilă”, a capture reservoir and a treatment plant; the 2026 decision approves „lucrări de extindere în vederea punerii în funcţiune a reţelei de apă din comuna Drânceni”. **Types Drânceni** (project-level, low). | https://bzv.ro/a-inceput-proiectul-de-alimentare-cu-apa-in-satele-ghermanesti-si-rasesti-comuna-dranceni-foto-2/ |

Checked and not usable: data.gov.ro *Captări de apă destinate potabilizării* (a polygon layer of drinking-water
protection areas with no volumes and no served locality — a proxy, not supply); INS TEMPO (county volumes by
source, no commune); the national synthesis of the 2024 county reports (insp.gov.ro) gives county totals only.

## Method and caveats

- Rows sourced from a capture front that a master plan assigns to a UAT, or from a source that an operator
  lists as supplying the commune, are `confidence=medium`. Rows where a commune is fed by a system whose own
  sources are documented elsewhere in the same plan (Neamț: Piatra Neamț and Târgu Neamț systems) are
  `confidence=low` and say "utility-level" in `notes`.
- Iași city and Piatra Neamț have both surface and groundwater sources, so the kind comes from the capacities
  published in the same table (Iași: Prut 5,000 l/s + Chirița 1,150 l/s against 635–1,500 l/s from Timișești;
  Piatra Neamț: Vaduri wells 678 l/s against the Bâtca Doamnei lake 185 l/s). Both notes say so; they are not
  stated percentages.
- Suceava: the 2021 urban strategy calls the Berchișești well field the main source with Mihoveni as second;
  the 2023 study of the same system says the Mihoveni surface intake is in conservation.
- No `Mixed` rows were written: no document gave a 50/50 split.
- Counts by utility (not usable as rows, for information): Bacău county's central plants 80% surface / 20%
  groundwater; Suceava county's capture 70% groundwater / 30% surface (master plan, 2012 data).
- Second pass: the county reports are read as supply evidence only where they name the commune (a ZAP's
  "subzonele (sistemele) componente" list, a zone named after the commune, or the localities a system serves).
  Rows filled from a zone list are `confidence=medium` and say "zone-level" or "utility-level" in `notes`.
- Second pass: zones that blend two kinds with no share were **not** forced into a category. The 21
  `needs check` rows are exactly those conflicts, each with the quotes that create them: 15 Iași communes of ZAP
  Timișești (Timișești drains + Moldova river) and of the Prut/Timișești blend; 3 Neamț communes fed from the
  Apavital Iași adduction (Păstrăveni, Bira, Rediu); and 3 Botoșani communes where the county report and the
  master plan give different sources (Răchiți: Bucecea surface zone + its own Costești wells; Hlipiceni: a borehole
  in the plan, the Ștefănești surface zone in the 2024 report; Prăjeni: local drains in the plan, the Hălceni/Prut
  surface mix in the 2025 report).
- Botoșani's 2024 and 2025 reports are scans without a text layer. They were read by OCR (Tesseract); the
  quotes in `evidence` are the reports' wording with the diacritics restored, and no figure was taken from a
  doubtful OCR token.
- Botoșani: for 15 communes the master plan states only that the commune had no centralised supply in 2016 (the
  DSP 2024/2025 reports name none of them either), and one paragraph of the same chapter says "Mare parte din
  populația rurală folosesc apa din fântâni … exploatează acviferul freatic". Those 15 rows are `Groundwater`,
  `confidence=low`, with both quotes and a note saying it is a two-step reading, not a per-commune intake. They are
  the only rows in the file built this way; reverse them to `no source found` if supply evidence only is wanted.
- `water_body` was added to the file in this pass and filled for the 39 new surface-water rows; the 41 surface
  rows of the first pass are still without a water body (they are in the water-body queue).
- Third pass: the Neamț master plan has one sub-chapter per commune (2.10.1–2.10.83), and 19 of the communes
  still empty say in that sub-chapter that they have **no** centralised system („Comuna X nu detine un sistem
  de alimentare cu apa in satele …”). Those rows combine that sentence with the same chapter's county statement
  („Apele subterane reprezinta principala sursa de alimentare cu apa pentru populatia judetului; apa subterana
  este folosita … ca sursa locala – fantani, fronturi de captare – pentru zonele rurale”) into `Groundwater`,
  `confidence=low` — the same two-step reading used for the 15 Botoșani communes (and 3 more Botoșani rows in
  this pass). It is not a per-commune intake; reverse them to `no source found` if only supply evidence is
  wanted. The 2014 date matters: several of these communes may have been connected since.
- Third pass: Bacău's master plan names the localities each zonal system serves; the Dărmănești system (Lake
  Poiana Uzului) and the Comănești system (Ciobănuș stream) are surface-water systems, so Ardeoani, Măgirești,
  Buciumi, Cașin and Poduri were typed `Surface water`, `confidence=low` (system-level) and Asău `medium`.
  Ghimeș-Făget, Livezi and Măgura come from their own capture-sections (groundwater).
- Third pass: Suceava's 2025 update of the ACET study gives the capture of the UATs outside the 2023 copy's use:
  Frasin, Milișăuți, Vadu Moldovei, Pârteștii de Jos and Arbore are groundwater systems, Mănăstirea Humorului
  lives on captured springs, Volovăț and Bunești buy from Rădăuți/Fălticeni (utility-level), and Cajvana has no
  network yet but the system 90% built is groundwater.
- Third pass: the 15 Iași `needs check` rows stay unresolved. The PSA summaries now give the Timișești flows
  (old drain 300 l/s, new drain 1200 l/s, Zvoronești 250 l/s, Miroslovești 200 l/s) but not the flow of the
  Moldova river intake that is treated at the same plant, so no share can be read without comparing a treatment
  capacity with operating flows. The 2025 county report repeats the same „amestec” wording.
- Third pass: `dspneamt.ro` and `dspvaslui.ro` no longer resolve at all (directly and through r.jina.ai), so the
  two missing county reports cannot be recovered from the live web under those names.

- Seventh pass, method: the county environment agencies (DJM, ANMAP) publish, per commune, the **environmental
  permit of the commune's water service** („autorizația de mediu”, activity CAEN 3600 „captarea, tratarea și
  distribuția apei”), and the permit's „Activitatea autorizată → Dotări → Surse / Instalații de captare” block
  names the intake and its kind. The five libraries were read with
  `RO_RO21/djm_index.py` (the WordPress media endpoint, `?per_page=100&page=N`, 15,767 items in all), matched to
  the file's empty communes by name, then the documents were opened one by one. This is the only per-commune
  source statement that exists for the Suceava communes the 2014 master plan leaves empty and for the Neamț
  communes outside APASERV's area.
- Seventh pass, OCR: most Suceava permits and some Vaslui ones are scans with no text layer. They were read with
  Tesseract's Romanian model at 300–400 dpi. The quotes are the permits' wording with the diacritics restored
  (the OCR drops „ă/â/î/ș/ț”), and no figure was taken from a doubtful token. Four Vaslui PDFs (Vinderei, Pogana,
  Ibanești, Roșiești) have a text layer with a **broken font encoding** („api”, „forajutui”, „acviferut de
  addncime”); their quotes are the same words with normal spelling, and the notes say so.
- Seventh pass, Suceava chains: four rows rest on a chain rather than a direct statement, and say so with
  `confidence=low`: **Grămești** → the Siret town network (whose own source is the Austriac well, already in the
  file); **Horodnic de Sus** → the Rădăuți network (Măneuți well field); **Horodnic de Jos** → the Horodnic de
  Sus network (three links); **Horodniceni** and **Stroiești** → the Berchișești–Suceava adduction, i.e. the
  Berchișești well field, not the Mihoveni surface intake.
- Seventh pass, `Frumosu`: the permit gives three 8 m caissons in the left bank of the Moldovița. They are shallow
  bank wells; the permit calls them „puțuri” and shows no infiltration works, so the row is `Groundwater` and
  not `Bank filtration`. Review first if the maintainer reads shallow river-bank caissons as bank filtration.
- Seventh pass, `Crucea`: the new water-system memorandum (2026) names „captarea de suprafață existentă,
  amplasată pe cursul de apă Bârnărel”, which is why the row moved from `needs check` to `Surface water`; the
  same document also calls the captured water „surse subterane de mică adâncime”, and the note keeps both
  sentences. The coordinates in the document are Stereo 70, so no `water_body_lat/lon` were written.
- Seventh pass, project-level rows: `Satu Mare` (four 100 m wells), `Roșiești` (a new system whose designed source
  is four boreholes) and `Berzunți` (a planned interconnection to the Poiana Uzului raw-water main; the commune
  still has no centralised system) describe the source of a system at project stage. They are typed, with the
  note saying so; reverse them to `needs check` if only operating intakes are wanted.
- Seventh pass, **conflict to review**: `Rediu` (Neamț) was `needs check` because APASERV's page puts it on the
  APAVITAL Iași adduction (Timișești + Prut). Its own 2026 PUG says drinking water there is „preponderent din
  surse subterane”, with incomplete coverage and small local underground captures. The row is now `Groundwater`,
  `confidence=medium`, following the commune-level statement; a reviewer may prefer the operator's version.
- Seventh pass, checked and not usable: the DJM libraries' PUG dossiers of the remaining Suceava communes (their
  „Alimentarea cu apă” chapters describe the network and the protection zones, never the intake), the APAVITAL
  permit for Țibana (wastewater only) and the Arsura borehole file (it feeds a kindergarten, not the commune).

- Eighth pass, method: the remaining 109 rows were looked up again in the five agencies' media libraries, this
  time with the **operators' own environmental permits** as the target: APA SERV Neamț AM 35/2026 (Urecheni and
  Ingărești), AM 86/2026 (Bârgăuani), APAVITAL AM 7/2025 (Bîra), AM 12/2026 (Ciurea) and AM 44/2026 (Țibana),
  AQUAVAS AM 72/2020 rev. 2024 (Negrești branch) and AM 136/2022 rev. 2025 (Lipovăț branch). Each carries a
  „Surse” block naming the intake and its kind, which is exactly what the empty Neamț communes outside the
  master plan lacked. The rest of the pass went to the communes' post-2014 water projects (the
  „Înființare/extindere sistem de alimentare cu apă” screening decisions and memoranda): Moldovița, Solești,
  Vânători, Adâncata, Slatina, Dorna-Arini, Udești, Drăgușeni, Ruginoasa, Popricani, Valea Seacă, Drânceni.
- Eighth pass, Bacău: `Mărgineni` and `Tamași` were resolved from the county master plan itself, which had been
  read but not cross-referenced: §2.10.1.1 names Mărgineni as a microsystem of the Bacău system and the pumping
  station that „transportă apa captată de la fronturile Margineni I, Hemeiuş I şi Hemeiuş II” (all three are
  borehole fronts), and the capture-front table 2.7-8 types the three Gioseni captures that serve Tamași as
  „Foraje”, with the same 1.3 l/s total the Gioseni paragraph gives. Both stay `medium` and say "system-level".
- Eighth pass, Urecheni and Bârgăuani are the first Neamț rows with a `high` confidence outside the master plan:
  each rests on the operator's own permit for that commune's system.
- Eighth pass, `Moldovița` is the only one of the 17 Suceava master-plan negatives that has a later source: the
  2023 „înființare sistem centralizat” decision names the two 12 m caissons in the Moldovița's terrace. The other
  16 were looked up again and still have no document naming an intake.
- Eighth pass, project-level rows: `Vânători` (three 200 m boreholes for Crivești), `Solești` (two 200 m boreholes
  for Șerboșteni) and `Moldovița` (two 12 m caissons) describe a system at project or construction stage; their
  `notes` say so and their confidence is `low`. Reverse them to `needs check` if only operating intakes are wanted.
- Eighth pass, `Drăgușeni`: the commune is connected to the Ipatele network, and Ipatele's own row is surface
  (Tungujei reservoir). It is typed `Surface water`, `low`, "utility-level, two-step", with the operator's
  booklet as the second link — the same chain reading used for Grămești/Horodnic de Sus in Suceava.
- Eighth pass, `Bîra` (Neamț) stays `needs check` but its evidence changed: the 2025 permit shows the commune is
  fed from the **Timișești** adduction (branch on the DN 800 main at Oțeleni), not from the Prut zone as the
  earlier note assumed. The Timișești capture itself blends the drains/well fields with the Moldova river intake
  and no flow share is published (the 2026 rehabilitation file DEI 5396 lists both components), so no category
  was written. If the maintainer accepts APAVITAL's own division of its sources (the booklet gives the Moldova
  intake as serving „municipiul Iași” and the aquifer source as serving the communes along the adduction), Bîra,
  Păstrăveni and the Iași blends fed only by Timișești can be typed groundwater.
- Eighth pass, checked and not usable: the Prut-Bârlad synthesis locality lists (they name surface sections only,
  and the Iași communes they list are the blends), the AQUAVAS branch permits (operator towns only), the Suceava
  and Iași PUG environmental reports of Brăești, Voinesti, Drăgușeni, Ciurea and Horlești (they describe the
  network, not the intake; Ciurea's own PUG repeats the APAVITAL blend), the Adâncata decision (branch on the
  Burdujeni II adduction, whose source is the Suceava system with two kinds), and the Arsura „put forat” file,
  which is again the kindergarten's well.

- Ninth pass, method: the pass went back to the **county public-health reports as zone registers**, not as
  non-compliance lists. Every Romanian DSP fills the national INSP workbook (the „machete”) with one block per
  supply zone that lists the zone's localities and its source; the reports print those blocks. The Iași 2021
  and 2022 editions print all 11 large zones, while the 2024 and 2025 editions read earlier print a summary
  only — which is why 2021/2022 were looked at last. The same reading was tried on the other four counties:
  - **Suceava**: the „Macheta ZAP mari” workbooks of 2018–2024 (published with the reports) give the ZAP →
    localities table and the county split (2018: 86.03% groundwater / 13.97% surface; 2022: 93.66% / 6.34%) but
    **no source kind per zone**, so nothing could be typed from them.
  - **Vaslui**: only the 2025 report exists on `dspvs.ro` (the media index hosts no older water report); it
    describes the 50 small zones with a non-compliance, and none of the 12 open communes appears among them.
    Its ZAP „Ghermănești” („Sursa de apă: profunzime (foraje Ghermănești)”) could not be attributed to a
    commune — two Vaslui communes have a village of that name (Drânceni and Banca) and the report names none.
  - **Neamț**: the operator's 2025 director-evaluation report (APA SERV, 115 pages, scanned, read by OCR) lists
    the systems and the communes each serves (it confirms an APASERV local system in Tibucani) and repeats the
    county statement that „Apele subterane reprezintă principala sursa de alimentare cu apă pentru populaţia
    judeţului”, but gives no per-commune intake.
  - **Bacău**: the county reports 2014–2024 and the „Lista planurilor de siguranță a apei” cover the
    CRAB/RAJA/Apa Serv Trotuș zones only; Brusturoasa appears in the master plan's household-consumption table
    but in none of the 55 system sheets, and it is not among the 21 communes the plan lists without a public
    system.
- Ninth pass, `Grozești`: typed from the DSP Iași ZAP Prut list. Both intakes of that zone are surface, so the
  row does not depend on a share; it is `medium` and says "zone-level".
- Ninth pass, `Ruginoasa`: the first Iași row outside the master plan and the booklet that rests on the
  operator's own description of a single commune system; `high`, like the permits of the seventh pass.
- Ninth pass, **what the three `needs check` rows now rest on**: the DSP Iași 2022 zone table names
  `Oțeleni`, `Sinești` (both also in the 2021 table) and `Alexandru I. Cuza` (2022 table only) among the
  localities of ZAP 1 Timișești. That is a better documented negative than the earlier "no source found": a
  source is named, only the share is missing. The three rows quote the blend and carry no category.
- Ninth pass, checked and not usable: the Suceava 2026 water-extension decisions of Adâncata („punctul de
  branșament se va realiza la conducta de aducțiune apă de la rezervorul …”) and Ilișești („Sursa de apă pentru
  sistemul proiectat sunt rezervoarele de înmagazinare din comuna Ciprian Porumbescu” — storage, and Ciprian
  Porumbescu's own source is itself `needs check`), the Dorna-Arini and Slatina extension decisions (no intake
  named), the Drânceni 2026 decision (a transport pipe from the commune's existing main, no intake named), the
  Păstrăveni PUG report („prin captarea de la Timişeşti”, i.e. the same unresolved blend) and the Botești PUG
  environmental report (network only).
- Ninth pass, unreachable: `dspneamt.ro` still does not resolve (direct request; no Wayback snapshot exists),
  `cjneamt.ro` is offline (no PATJ or county strategy in the archive), and `dspvs.ro`'s older editions are not
  in its media index. The DSP Bacău PSA list and the Neamț operator page were read but name no intake per
  commune.

## What was not searched

Twelfth pass (2026-12-11): 59 municipalities are still `no source found` — Neamț 19, Iași 15, Suceava 13, Vaslui
11, Bacău 1 — and 28 rows are `needs check` (Iași 18, Neamț 4, Suceava 4, Bacău 1, Botoșani 1). The pass went to
the institutions that had not been reachable or not been read: the **new DSP Neamț domain** (which produced the
2022 small-zone register and the 18 PSAs), the **communes' own water-project files and HCLs**, and the commune
monographs. What is left, by county:

- **Neamț (19 + 4):** the DSP Neamț 2022 report names only the 21 small zones, so the communes outside them stay
  negative: Borca, Valea Ursului, Români, Cândești, Hangu, Mărgineni, Costișa, Tarcău, Farcașa, Tazlău, Dulcești,
  Ceahlău, Războieni, Tupilați, Stănița, Moldoveni, Negrești, Drăgănești, Văleni. The PSA library covers 18 systems,
  none of them these. `Doljești`, `Botești`, `Bîra` and `Păstrăveni` stay `needs check` on the Timișești blend.
- **Iași (15 + 18):** unchanged. The Păstrăveni PSA now shows that the branch on the Timișești DN1000 main is the
  commune's only source, but no document publishes the share between the Timișești aquifer and the Moldova river
  intake, so the 18 blends stay untyped. Scânteia, Țibana, Grajduri, Popești, Costuleni, Valea Seacă, Sirețel,
  Schitu Duca, Șcheia, Cozmești, Dolhești, Heleșteni, Dobrovăț, Mădârjac and Roșcani remain negative: their files
  are network, gas or PUG projects and name no intake.
- **Suceava (13 + 4):** the master-plan negatives (Dărmănești, Slatina, Vatra Moldoviței, Serbăuți, Bălcăuți,
  Zamostea, Dorna-Arini, Ulma, Poieni-Solca, Izvoarele Sucevei, Moldova-Sulița, Cârlibaba, Breaza) still have no
  document naming an intake; the 2026 memorii of Adâncata and Slatina were read and name none. The 4 `needs check`
  (Adâncata, Ostra, Ilișești, Ciprian Porumbescu) are unchanged.
- **Vaslui (11):** Grivița, Todirești, Gârceni, Șuletea, Deleni, Dănești, Găgești, Pochidia, Viișoara, Pogonești and
  Arsura. The 2026 Arsura “put forat” file is the kindergarten's supply, not the commune's. `Drânceni` was typed
  from its own project.
- **Bacău (1 + 1):** Brusturoasa still has no source document; `Urechești` stays `needs check` (its master-plan
  sheet has no capture section).

Earlier text (eleventh pass): 65 municipalities with `no source found`: Neamț 23, Iași 15, Suceava 14, Vaslui 12,
Bacău 1, and 29 `needs check` rows (Iași 18, Suceava 4, Neamț 4, Bacău 2, Botoșani 1) described above. All 16 of
the Suceava ones
are documented negatives from the county master plan (its sheet for the commune names no system and no intake);
15 of them also have files in the agency library, which name no intake either, and `Poieni-Solca` has none.
The Iași blends are now the largest unresolved population (about 143,000 people, the 15 earlier blends plus the
three rows added in the ninth pass).

Tenth pass (2026-12-11): the pass targeted the three largest blocked groups and the `needs check` rows rather
than the small communes. Results per county:

- **Iași (16 + 18):** the 18 blends are the ZAP 1 Timișești and ZAP 3 (Timișești + Prut) communes. This pass read
  the operator's own filings for the Timișești plant and capture, which the earlier passes had not opened:
  APAVITAL's **memoriu de prezentare** for the plant's modernisation (DJM Neamț, 2025) and **DEI 5396/2026** for
  the new drain. They settle the *mechanism* — the surface plant's treated water (600 l/s, 51,840 m³/day, on a
  Moldova bank intake) is injected into the Timișești drain, which is why the zone is a blend — and they list the
  15 communes the **aquifer** capture supplies, but they give no flow for the Moldova intake and no annual
  volumes, so **no published share exists** and the 18 rows stay `needs check`.
  The 16 communes outside every zone are unchanged.
- **Neamț (26 + 2):** the DJM Neamț library was swept again for the 2025–2026 files of all 26: they are gas
  networks, street works, afforestation (Doljești), a medical centre (Mărgineni), a creșă (Borca), lighting
  (Crăcăoani), a forest amenajament (Negrești), a bridge (Borca), a wastewater permit (Tazlău, AM 31/2025) and
  the PUG environmental reports of Botești and Petricani. The APA SERV **POIM project DEI rev. 3** maps the 15
  systems to their UATs and adds Români, Tarcău, Războieni, Tupilați, Costișa, Pângărați and Tibucani to the
  operator page's list, but it names **no source per UAT**, and the 2014 master plan records no system at all in
  Români, Războieni and Tupilați, so the connections are the project's own — they were **not** typed as current
  sources. Botești's 2026 PUG gives its supply as a branch on the Iași Dn 1000 main („PREMO”) without naming the
  main's source. The 26 stay negative and Păstrăveni/Bîra stay `needs check`.
- **Suceava (16 + 4):** the report index on `dspsv.ro` still ends at the 2025 edition (no 2026 report, no wells
  report after 2023); the DJM Suceava 2025–2026 files of Udești, Frătăuții Noi, Dărmănești, Slatina and Vatra
  Moldoviței are a PUZ, a ballast quarry, a road modernisation, a river-bank defence and a bridge. The 16 stay
  master-plan negatives and the 4 `needs check` (Adâncata, Ostra, Ilișești, Ciprian Porumbescu) are unchanged.
- **Vaslui (12):** the DJM Vaslui 2026 files are a network-extension decision (Drânceni 43/2026), a borehole for
  a kindergarten (Arsura), a borehole for the DGASPC residential centre at Râșești, gas (Pochidia), PV, wind and
  farms. None states the commune's source.
- **Bacău (1 + 2):** the DSP Bacău 2025 report was re-read (21 described zones): neither Mănăstirea Cașin, nor
  Urechești, nor Brusturoasa appears; the DJM Bacău library holds no water file for Urechești or Mănăstirea Cașin.
- **Botoșani (1):** `Prăjeni` was resolved (surface blend of two surface sources); `Răchiți` stays `needs check`
  because the 2025 report names only the Bucecea zone side of it, not the Costești system's consumer count.


Ninth pass (2026-12-11): the 101 rows the eighth pass left open were re-read against the *zone tables* of the
county public-health reports (the register part of the national INSP workbook), which the earlier passes had
used only as non-compliance lists. That gave 2 `found` rows and moved 3 rows to `needs check`; the other 96
stayed negative:

- **Iași (16 + 18):** the 2021/2022 zone tables type Grozești (ZAP Prut) and place Oțeleni, Sinești and
  Alexandru I. Cuza in ZAP Timișești; the remaining 16 communes are outside all 11 large zones and outside the
  18 small zones (Scânteia, Țibana, Grajduri, Popești, Costuleni, Valea Seacă, Sirețel, Schitu Duca, Șcheia,
  Cozmești, Dolhești, Heleșteni, Dobrovăț, Mădârjac, Roșcani, Cucuteni). Note that Țibana is **not** the
  Țibănești commune of ZAP 9 (Tungujei); the two are different UATs and the zone table names Țibănești only.
- **Neamț (26 + 2):** the operator's 2025 report adds only system names and volumes. The 26 stay negatives.
- **Suceava (16 + 4):** the ZAP workbooks give localities but no source kind; the DSP wells-and-springs report
  of 2023 samples public wells in only three of the 16 (Dărmănești, Serbăuți, Bălcăuți), too thin to type the
  group, so none was typed on that basis.
- **Vaslui (12):** the 2025 report's 50 described zones do not include any of the 12.
- **Bacău (1 + 2):** Brusturoasa is still the single negative; the county PSA list covers only the nine large
  zones of CRAB/RAJA/Apa Serv Trotuș.

Eighth pass (2026-12-11): every one of the 109 rows still open was looked up again in its county agency's media
library, and the operators' permits were read one by one. The pass produced 8 rows and left 101 documented
negatives:

- **Neamț (26 + 2):** the operator's permits are the key the master plan was missing. Urecheni and Bârgăuani
  are new `high` rows; Bîra's permit was read and settles the source network (Timișești) without a share. The
  other 24 still have only gas, road, forestry or playground files (Doljești, Negrești, Pângărați, Farcașa,
  Tazlău, Tupilați, Români, Ceahlău, Borca, Dulcești, Războieni, Stănița, Gherăești, Mărgineni, Crăcăoani,
  Tibucani, Hangu, Cândești, Costișa, Tarcău, Poiana Teiului, Valea Ursului, Moldoveni, Văleni, Drăgănești).
- **Iași (21 + 15):** Vânători and Drăgușeni are new. The other 21 have no water permit in the library, and the
  Ciurea permit and the 2026 Ciurea PUG repeat the Prut/Timișești blend without a share; the Timișești/Moldova
  share is still unpublished, so the 15 blends stand.
- **Suceava (16 + 4):** Moldovița is new (2023 system decision). The other 16 remain master-plan negatives with
  only road, forestry, lighting or PUG files.
- **Vaslui (12):** Solești is new (2026 Șerboșteni boreholes); the AQUAVAS branch permits cover the operator's
  towns only and the remaining communes have gas, road, solar or farm files.
- **Bacău (1 + 2):** the single empty commune is still Brusturoasa; its 2026 file is a forestry management plan.
  The two `needs check` rows (Mănăstirea Cașin, Urechești) have no newer source — Mănăstirea Cașin's Cașin/Ghioina
  capture is still described as a system under construction.
- **Botoșani (2):** Răchiți and Prăjeni are unchanged; the Prut-Bârlad synthesis does not list either.

Seventh pass (2026-12-10): every commune still empty in the five counties was looked up by name in its county
environment agency's media library (DJM Suceava 5,799 files, Vaslui 2,579, Neamț 2,892, Iași 2,203, Bacău 2,294)
and every document that names it was opened — the communes' environmental permits (CAEN 3600), the memorii of
their water, gas, road and forestry projects, the PUG files. The result was 19 rows and 82 documented negatives:
every row still empty now records that check in `notes` instead of "not searched (time box)".

- **Suceava (17):** all 17 are master-plan negatives; their DJM files (project memoranda for network
  extensions, PUG dossiers) name no intake, and `Poieni-Solca` has no file at all. The commune sites were
  checked in the sixth pass.
- **Neamț (28):** only 18 of the 30 had any file in the library, and only three of those documents state a
  source (Grințieș and Ghindăoani permits, the Rediu PUG). The rest are gas, road or forestry projects; the
  commune water systems are run by the communes themselves and `dspneamt.ro` still does not resolve.
- **Iași (23 + 15):** the library holds no water-supply permit for these communes, only the two APAVITAL permits
  recorded above. The Timișești/Moldova/Prut share is still unpublished, so the 15 blends stand.
- **Vaslui (13):** Puiești, Pogana, Vinderei, Ibanești, Roșiești and Tutova came from the permits; the other 13
  have files (roads, gas, a kindergarten borehole at Arsura, a residential-centre borehole at Drânceni,
  photovoltaic and wind projects) but none describes the commune's supply. Note that the Arsura borehole in the
  DJM files serves a kindergarten, not the commune — it was not used.
- **Bacău (1):** Brusturoasa stays empty; the 2026 PUG file is an urbanism dossier with no water chapter.

Fifth pass (2026-12-10): the Suceava county master plan was unblocked and read for the whole county. Bacău,
Botoșani and Vaslui were not touched in this pass; Neamț's master plan was re-read and its per-commune
`Surse de apa` sub-sections checked commune by commune (they name no intake for the 30 communes still empty).

Sixth pass (2026-12-11): seven rows were found where an *unreachable* document turned out to be alive —
the Vaslui county report on the Directorate's new domain `dspvs.ro`, and the Prut-Bârlad basin synthesis. The
rest of the pass was spent on the leads below and produced negatives, not rows:

- **Neamț (30) and Suceava (25):** the commune websites of the two counties were opened one by one (25 and 17
  sites). They publish delegated-operator contracts, tariffs, PNRR projects and the network to be built
  („Înființare rețea de apă în comuna X”), never the intake or the source kind. The Neamț master plan itself is
  password-protected on `adiaquaneamt.ro`; `dspneamt.ro` still does not resolve; DJM Neamț publishes no
  state-of-the-environment report with a per-commune water table.
- **Vaslui (19):** the new county report describes 50 of the 121 zones; the other 19 communes have a zone that
  was compliant in 2025, so nothing is said about its source (the remaining pages of the report are quality
  parameters only). `dspvs.ro`'s document gallery is behind the CatFolders plugin and answers 401 to a
  non-logged client, so older editions cannot be listed.
- **Iași (23 + 15):** the 2025 county report was read in full. It now counts 28 zones (11 large, 17 small) and
  still describes the Timișești source only as „amestec … râul Moldova și sursa subterană Timișești”, with no
  share; the PSA summary of the plant lists the drains (300 l/s old, 450–1,500 l/s new, Zvoronești 250 l/s,
  Miroslovești 200 l/s) but no flow for the Moldova intake. The 15 `needs check` rows therefore stand. The 23
  empty communes are outside every zone; APAVITAL's 2023 news place Oțeleni and Brăești in the works of
  IS-CL-13 „Oțeleni – Conducta Timișești” (a new network fed by a 31 km adduction), so they are joining a zonal
  system whose own source is the unresolved blend rather than getting a documented source of their own.
- **Bacău (1 + 5):** the master plan's sheets were re-read for Mărgineni, Mănăstirea Cașin, Berzunți, Tamași and
  Brusturoasa. Mărgineni is listed among the localities connected to the Bacău network in 2012 and hosts the
  Mărgineni well field, but no source says which of the two supplies the commune; the Gioseni system's three
  captures (Tamași) are still untyped; Berzunți's drain was still „lucrări în derulare”; Mănăstirea Cașin's
  Cașin river system was still under construction.

Where the next pass should look:

- **Suceava (25):** the 2014 master plan records no system in these communes, so only a later document can type
  them: the PNDL/Anghel Saligny project files (the 2016–2024 wave connected many of them) and the
  Rădăuți/Fălticeni/Suceava network extensions. The communes' own sites were checked in this pass and do not
  name an intake. The Suceava chapter can be downloaded with the `res=` cookie recipe in `RO/leads.md`.
- **Vaslui (19):** Puiești, Drânceni, Tutova, Vinderei, Solești, Grivița, Todirești, Pogana, Roșiești,
  Gârceni, Șuletea, Deleni, Dănești, Găgești, Pochidia, Viișoara, Pogonești, Ibanești, Arsura. All have a
  network; none has a described zone. Their PUGs, or the next edition of the county report (more zones get a
  non-compliance every year), are the next place to look.
- **Neamț (30):** the master plan's commune sheets name no intake; `dspneamt.ro` still does not resolve. Only the
  PUGs (several are on `anmap.gov.ro`), the 2021–2027 regional project's feasibility study or a person asking
  ADI „AQUA NEAMT” for the master plan password can type them.
- **Iași (23 + 15):** unchanged: the share between the Timișești drains, the Moldova river and the Prut for the
  15 blends, and any document for the 23 communes outside every zone.

## Twelfth pass (2026-12-11)

The pass changed the *institution* rather than repeating the libraries. Two keys opened the remaining rows:

- **DSP Neamț moved.** `dspneamt.ro` was recorded as unreachable in the sixth and ninth passes; the Directorate
  now publishes on **`sant.ro`**, where the county drinking-water reports 2008–2025 and the **water-safety plans
  (PSA)** of 18 systems are online. The **2022 county report** is the register earlier passes never saw: it lists
  the county's 22 small supply zones by name and states that 21 of them have a **deep source** — including
  `Tibucani`. The PSA library gave the operator's own description of the Tibucani system („5 puţuri forate” on the
  Umbrări) and, for `Păstrăveni`, the confirmation that the commune is fed from the **Timișești–Iași DN1000 main**
  (the unpublished blend), so Păstrăveni keeps `needs check` but with better evidence.
- **The communes' own files.** Where the 2014 master plan says „no system”, the works of 2015–2024 are documented
  by the commune, not the county: the memorii de prezentare of the water-network projects hosted on `anmap.gov.ro`
  describe the *existing* system before the extension (Udești: „Debit prelevat din 6 puţuri forate”), and the
  town-hall decisions indexed on `hotarari.ro` name the source kind in the investment objective itself
  (Mănăstirea Cașin: „Sursă de apă de suprafață”). The communes' monographs and annual reports type Pângărați and
  Poiana Teiului, and the local press quoting the mayor types Crăcăoani (no network; household wells) and Drânceni
  (four deep wells, network being commissioned).

Rows added (7): `Udești` (Suceava, groundwater, high), `Mănăstirea Cașin` (Bacău, surface, medium, resolves a
`needs check`), `Tibucani` (Neamț, groundwater, high), `Pângărați` (Neamț, groundwater, low), `Poiana Teiului`
(Neamț, groundwater, low), `Drânceni` (Vaslui, groundwater, low, project-level) and `Crăcăoani` (Neamț,
groundwater, low, two-step household supply).

The three blocked groups were re-checked and stayed negative, as recorded in "What was not searched": the **18 Iași
blends** still have no published Timișești/Moldova share (the DSP Neamț PSA of Păstrăveni shows only that the branch
takes water from that main, not in what proportion), the **Suceava** master-plan negatives have no water file, and
the **Vaslui** communes outside every zone have none either. Bacău's `Urechești` and Botoșani's `Răchiți` are
unchanged.

Also checked and not usable this pass: the 2026 memorii of Adâncata (branch on the Burdujeni II–Salcea adduction,
still a Suceava-system source of two kinds) and Slatina („Majoritatea gospodăriilor folosesc fântânile”, no intake
for the centralised system), the Udești and Dorna-Arini screening decisions (network works, no source), the Arsura
„put forat” file of December 2026 (again the **kindergarten's** well: „Realizare sursa de alimentare cu apa
aferenta investiriei reabilitare si consolidare gradinita … sat Fundatura”), the Ceahlău PUG environmental report
(network only), the Borca PUG (network from SAPARD reservoirs, intake unnamed) and the refresh of the five DJM
media libraries (15,775 items; the 2025–2026 files of the open communes are gas, road, forestry, lighting and PUG
dossiers).

## Eleventh pass (2026-12-11)

The pass changed documents rather than repeating the five DJM libraries: it looked for the **delegation-area
development strategies** that each regional water association writes for its operator under the service
contract. For the APAVITAL Iași area that is ARSACIS's „Strategia de dezvoltare a serviciilor publice de
alimentare cu apă și de canalizare 2023–2028”, which has one fișă per UAT and, in it, an „Infrastructura
actuală → Sursa” line. Read against the open rows of the two counties it covers (Neamț 26 + 2, Iași 16 + 18):

- **Neamț.** `Gherăești` is new: „Captare subterană prin foraje de mică adâncime” (groundwater, medium).
  `Doljești` („Aducțiunea Timișești-Iași”) and `Botești` („Magistrala Timișești II”) are **moved to
  `needs check`**: a source is now named, but it is the Timișești blend whose share is still unpublished, so
  they join the Iași group. `Boghicea` and `Sagna` are already `found` on the 2014 master plan's "no
  centralised system" sentence; the 2023 strategy shows both now connected (Boghicea to the Timișești I main,
  Sagna to the Buruienești reservoir). The rows were left untouched as instructed; a reviewer should decide
  whether to replace them (merge warning below).
- **Iași.** Five communes without a system get their **planned** source recorded in `notes` but not typed:
  Scânteia, Costuleni, Dobrovăț and Dolhești from STAP Chirița (Prut + Chirița reservoir, both surface),
  Cozmești from STAP Gorban (the Prut). Heleșteni and Valea Seacă are fed from the **Timișești** adduction and
  Popești/Mădârjac from the Brăești–Bocnița adduction; Țibana, Grajduri and Roșcani have systems under
  execution with no intake named; Șcheia's system is built but not commissioned (its 2026 PUG report), and
  Sirețel's own drilled wells deliver **industrial** water, not drinking water. None of the 18 blends moved:
  the PSA summary of the Timișești system gives the drains' flows (300, 450–1,500, 250 and 200 l/s) and the
  Moldova bank intake with **no flow**, and states that the treated Moldova water is injected into the new
  drain, so no published share exists.
- **Suceava.** `Frătăuții Noi` is new from its **2026 PUG environmental report** (own dug/drilled phreatic
  wells; the planned system is also drilled wells). `Mușenița` is new from the ACET study's STAP Siret
  sub-system table (Siret's groundwater: Puțul Austriac + Dubova/Mihăileni well fields). Udești and
  Dărmănești are listed by ACET only as **projects in progress** (Suceava–Bosanci–Udești and
  Suceava–Rădăuți adductions), and Slatina has a system with no intake named, so they stay negative.
- **Vaslui and Bacău** were not re-searched beyond the leads below; their rows are unchanged.

Also checked and not usable this pass: the DSP Iași 2023 PDF (a compliance table, unlike the 2021/2022 docx),
the DSP Bacău 2020 supply report (8 large zones + rural non-compliances, none of our three communes), the
Poiana Teiului 2022 flood-defence plan (its supply inventory records no centralised operator, no intake), the
Borca 2018 PUG (two thirds on the network, intake unnamed) and the Udești/Dorna-Arini/Bălcăuți project
memoranda (roads and networks only). `mfe.gov.ro` refused the request (HTTP 403), so its project page was not
read. The Frătăuții Noi PUG was found by re-listing the DJM Suceava media library with `PUG` as the search term
— the earlier sweep kept only the eight newest files per commune and had cut it off.

## Reuse terms

`data/search/RO/reuse.csv` records 121 source names (for all Romanian regions). Of the 465 `found` rows of this
file (twelfth pass included):

| Reuse | Rows |
|---|---|
| not stated | 327 |
| not allowed | 138 |

`not allowed` sources: the AQUAVAS regional-project report and the annex-10 study hosted on `anmap.gov.ro` (the
site footer says "Toate drepturile rezervate") — 36 Vaslui/Botoșani rows — the APAVITAL booklet (site terms:
materials "protected by copyright law", rights belonging to APAVITAL S.A.) — 39 Iași rows, the operator's
infrastructure sheet on `cjvs.eu` („© 2025 Consiliul Județean Vaslui. Toate drepturile rezervate.”) — 1 Vaslui
row, and the Suceava county master plan (site footer „Copyright © Consiliul Județean Suceava - Toate drepturile
rezervate”) — 25 Suceava rows. The Vaslui development strategy on `vechi.cjvs.eu` carries only a copyright meta
tag and is recorded as `not stated` — 16 Vaslui rows. Nothing was dropped for its terms; the county
public-health reports (the bulk of the new rows) state no terms at all, only the site footer carries a copyright
line. The sixth pass adds two `not stated` sources: the DSP Vaslui 2025 report (7 rows, footer „Copyright ©2026
Directia de Sanatate Publica Vaslui”) and the Prut-Bârlad synthesis (1 row, footer „© 2024 Administrația
Națională Apele Române”).

The seventh pass adds 19 `not allowed` rows, from six new source names: the four county environment agencies
whose sites host the documents (DJM Suceava 9 rows, Vaslui 5, Neamț 2 — every footer reads „©2025 - Agenția
Națională pentru Mediu și Arii Protejate. Toate drepturile rezervate.”) and three commune documents served from
those sites (the Tutova PUG report, the Rediu PUG memorandum and the Berzunți adduction memorandum, one row
each). The permits state no terms of their own; the reservation is the host agency's footer. Nothing was dropped
for its terms.

The eighth pass adds 8 rows: 2 `not stated` (Mărgineni and Tamași, from the Bacău master plan, already recorded)
and 6 `not allowed` from three new source names and two existing ones — the DJM Iași library (Vânători, footer
„©2025 - Agenția Națională pentru Mediu și Arii Protejate. Toate drepturile rezervate.”), the Drăgușeni PUG
environmental report served from the same site, the APA SERV Neamț operator permits published by DJM Neamț
(Urecheni, Bârgăuani — same footer), and the DJM Suceava and DJM Vaslui libraries already recorded (Moldovița,
Solești). Nothing was dropped for its terms.

The ninth pass adds 2 rows, both `not stated` and both from source names already in the file: the DSP Iași county
report (Grozești — the site carries no licence or terms page) and the DSP Iași PSA summaries (Ruginoasa — same
site). Four further rows were appended to `RO/reuse.csv` for documents opened in this pass and **not** used for
a row, so the next agent does not have to look for their terms again: the DSP Suceava ZAP workbooks
(„Copyright 2012 - 2020 | DSPSV”), the DSP Bacău PSA list („Copyright ©2010 Directia de Sanatate Publica
Bacau”), the APA SERV Neamț 2025 director-evaluation report (no copyright line found on `adiaquaneamt.ro`) and
the DSP Vaslui 2025 community-health report („Copyright ©2026 …”) — all `not stated`.

The tenth pass adds 1 row, `not stated`, from a source name already in the file: the DSP Botoșani county report
(`Prăjeni`). Three further rows were appended for documents opened in this pass and **not** used for a row: the
APAVITAL memoriu de prezentare of the Timișești plant and the APA SERV Neamț POIM project file (both published by
DJM Neamț, whose footer reads „©2025 - Agenția Națională pentru Mediu și Arii Protejate. Toate drepturile
rezervate.”, so `not allowed`) and the ABA Siret multiannual synthesis (no licence or copyright line on
`siret.rowater.ro`, `not stated`). Nothing was dropped for its terms.

The eleventh pass adds 4 rows: 3 `not stated` (Gherăești and Cucuteni from the ARSACIS strategy — the association
site carries no licence, terms page or copyright notice — and Mușenița from the ACET study, already recorded as
`not stated`) and 1 `not allowed` (Frătăuții Noi, from a PUG environmental report published on the DJM Suceava
site, whose footer reads „©2025 - Agenția Națională pentru Mediu și Arii Protejate. Toate drepturile rezervate.”).
Two further rows were appended for documents opened in this pass and not used for a row: the DSP Bacău 2020
supply report (`not stated`, same site notice as the 2013 edition) and the ARSACIS strategy itself. Nothing was
dropped for its terms.

The twelfth pass adds 8 rows for 8 new source names: `not stated` for the two APA SERV water-safety plans published
on `sant.ro` (the Neamț Directorate's new domain; footer „© 2026 … Toate drepturile rezervate”, the plans state no
terms of their own) and for the Pângărați monograph (no licence or copyright line on the page) and the
Mănăstirea Cașin HCL as republished on `hotarari.ro` („© 2026 hotarari.ro”); `not allowed` for the Udești memoriu
(the ANMAP repository footer, „©2025 … Toate drepturile rezervate”, as for the other ANMAP documents in this file),
the Poiana Teiului annual report (commune footer „Toate drepturile rezervate”), the two local-press pages behind
Crăcăoani („© 2026 - Ziar Neamț. All Rights Reserved.”) and the BZV page behind Drânceni („© 2023 - BZV.ro - Toate
drepturile rezervate”). A ninth row records the DSP Neamț county reports on `sant.ro` (`not stated`), which were
opened for the 2022 small-zone list and the 2025 report. Nothing was dropped for its terms.

## Merge warnings

- `population` is the GISCO `POP_2021` value, which is higher than the recent census figures for the region.
- Municipality names carry the GISCO prefix (`Municipiul …`, `Oraş …`), as in `lau_2021_list.csv`.
- Place-name collisions across counties (Deleni, Vlădeni, Dumești, Cristești, Dărmănești, Comănești,
  Pâncești, Ștefan cel Mare, Valea Seacă, Negrești, Bogdănești) were resolved by county from the NUTS-3 join;
  the build script matches on name plus county and refuses ambiguous matches.
- Every URL in the file was opened; `apabotosani.ro` answers 404 to HEAD but serves the PDF on GET.
- `data/search/RO_RO21.csv` gained the three `water_body` columns in this pass (empty for rows that name no water
  body, as for all groundwater rows and for the 41 surface rows of the first pass).
- Botoșani's 2024 report is served as a PDF at a page URL
  (`…/dsp-bt-raportul-judetean-al-calitatii-apei-potabile-pentru-anul-2024-dsp-botosani/`); that URL is the
  citation in those rows.
- Quotes from the Botoșani master plan have the diacritics restored: the PDF mixes ASCII and Romanian
  characters (`Comuna Suharau nu dispune în prezent, de sistem centralizat…`), and the `evidence` column gives
  the same words with normal spelling. Rechecked in this pass; the wording, not the spelling, is the quote.
- The Botoșani 2025 report URL answers 200 but the PDF has no text layer (scan), as the 2024 one; its quotes
  were read by OCR in the second pass and could not be re-verified by text extraction.
- The 27 `needs check` rows carry no category and no confidence, so they stay grey on the map until someone
  resolves the blend (the 16 new ones: Ostra, Ilișești and Ciprian Porumbescu in Suceava, Tamași in Bacău).
- 80 rows are marked `Groundwater` on a two-step reading of a county document rather than on a per-commune
  intake (19 Neamț communes with no centralised system, 18 Botoșani ones, 21 Bacău, 4 Suceava and 3 Botoșani
  from the third and fourth passes, and 16 Vaslui communes added in this pass from the county strategy's 2018
  list); their `notes` say so and their confidence is `low`. They are the rows to review first if
  the maintainer wants supply-only evidence. The 21 Bacău ones rest on the master plan's own list of the 21
  communes without a public system plus the 2011 county statement that rural supply is from deep wells and
  individual wells/springs.
- 23 further rows are utility-level or system-level (a commune named as served by a system whose own source is
  documented elsewhere in the same document): 6 Bacău, 2 Suceava, 4 Neamț, 11 Vaslui. Their `notes` start with
  "utility-level" or "system-level".
- Fourth pass: the 7 Vaslui rows added from annex 10 describe the source as it stood in the feasibility study
  (data year 2014) and the same tables plan to abandon those small well fields in favour of the zonal Vaslui
  system; their `notes` say so. If the connections have been built, the category becomes surface water.
- Fourth pass: quotes from the Vaslui annex-10 tables are reassembled from a PDF whose columns split the
  sentence („- captare subterana: dren si 1” / „foraj, debitul total disponibil este de Q=1,8 l/s”); the
  `evidence` gives the cell's words in reading order, and no figure was taken from a doubtful token.
- Fourth pass: `Oraș Bucecea` is typed `Surface water` on the Botoșani master plan's sentence that the Bucecea
  reservoir feeds the Bucecea treatment plant; the `water_body` is that reservoir.
- Fourth pass: the seven Suceava rows come from the 2025 ACET study's commune sheets; three of them (Marginea,
  Râșca, Sucevița) describe a system that is not operating yet, so their `notes` say "not a per-commune
  operating intake". Adâncata stays `needs check`: its future supply is the Suceava system, whose main source is
  the Berchișești wells but which also has the Mihoveni surface intake.
- The three new Vaslui/Botoșani source names and the Suceava 2025 study are `not allowed` or `not stated` in
  `RO/reuse.csv`; nothing was dropped for its terms.

- Fifth pass, Suceava: the county master plan is served only through a JavaScript WAF challenge (HTTP 503 to
  every plain request, and r.jina.ai receives the challenge page for the PDFs). The chapter was fetched by
  solving the challenge cookie (`res=` + the seed in the page + the counter whose SHA-1 bytes 2–3 are 0xB0 0x0B)
  and re-requesting the PDF. Anyone reproducing a Suceava URL must do the same; the URL itself is stable.
- Fifth pass, Suceava: three rows (`Coșna`, `Iacobeni`, `Stulpicani`) rest on captures the plan files as
  "izvoare de coastă" (hillside springs) or drains. `Iacobeni`'s plan even heads them "sursa de suprafață"; the
  rows are `Groundwater` because the project's category rule counts captured springs as groundwater, and their
  `notes` say so. Review these three first if the maintainer prefers the plan's own label.
- Fifth pass, Suceava: the plan's sheet for `Horodnic de Jos` (2.10.1.63) repeats the `Horodnic de Sus` text
  ("Comuna Horodnic de Sus … nu este conectata"), so Horodnic de Jos was left `no source found` rather than
  typed from a document error.
- Fifth pass, Vaslui: the 16 rows from the county strategy rest on one sentence about the 23 communes where
  people drank only from their own wells in 2018; the strategy's own chapter says that a further 44 UATs were to
  join the operator's area and that 78 new boreholes were planned. The rows say they are a two-step reading and
  that a network may have been commissioned since. `Cozmești` was `needs check` (annex 10 records no source for
  the zone) and is now `Groundwater`; the annex-10 finding is repeated in the note.
- Fifth pass, Bacău: `Gura Văii` is typed `Surface water` as a customer of the Dărmănești system (Lake Poiana
  Uzului), `confidence=low`, utility-level; `Tamași` is `needs check` because the Gioseni system's three intakes
  are not typed in the plan.
- Sixth pass, Vaslui: the six new `Groundwater` rows rest on a zone named after the commune in the 2025 county
  report („Sursa de apă: profunzime (foraje X)”), `confidence=medium`. The report gives the zone's consumer
  count, which is smaller than the commune's population (e.g. Pușcași 2,160 consumers for 3,665 residents), so
  the zone confirms the source kind of the commune's own system, not a share of the whole commune.
- Sixth pass, Vaslui: `Vulturești` is the only new zone-level row (`Surface water`, `confidence=low`): the 2025
  report names the large zone „ZAP Negrești-Vulturești din Lacul de acumulare Căzănești”. The commune is named
  in the zone, but the report does not say how much of it is served, and the rural part may still use wells.
- Sixth pass, **conflict to review**: the Prut-Bârlad 2024 synthesis lists `Voinești` (Vaslui) among the
  localities served from the Căzănești reservoir (surface), while `Voinești` is `found` as `Groundwater` on the
  county strategy's 2018 two-step reading. The `found` row was left untouched; the surface statement is
  utility/zone-level and may refer to a village of that name in the Negrești area, so a reviewer should decide.
- Sixth pass, Botoșani: `Hlipiceni` (was `needs check`) is now `Surface water`, `confidence=medium`, from the
  Prut-Bârlad list of localities served by the Stânca-Costești intake, which agrees with the DSP 2024 report and
  overrides the 2016 master plan's borehole. Water body: the Stânca-Costești reservoir on the Prut.
- Seventh pass, merge notes: the 19 new rows cite documents in the five county environment agencies' media
  libraries (`djm<county>.anmap.gov.ro/wp-content/uploads/sites/<n>/...`). Those URLs are stable but the host is
  an ANMAP WordPress instance: a reorganisation of the agency sites would break them. `sites/59` is Suceava,
  `63` Vaslui, `67` Neamț, `14` Bacău and `42` Iași — the number is not a county code, it is the WordPress
  site id.
- Seventh pass, merge notes: the new `high` confidence rows (Fântânele, Vinderei, Pogana, Puiești, Grințieș,
  Ghindăoani) are the first six `high` rows of this file — each rests on the commune's own environmental permit
  for its water service, which is the strongest evidence type available for a commune with no operator register.
- Seventh pass, merge notes: `water_body` is filled for the two new surface-water rows (`Crucea`: the Bârnărel;
  `Berzunți`: the Poiana Uzului raw-water main), with no coordinates from the sources. The file still has 48 of
  96 surface-water rows with a named water body.

- Eighth pass, merge notes: six of the eight new rows rest on documents in the county agencies' media
  libraries, with the same URL-stability caveat as the seventh pass. The three new source names (DJM Iași
  library, Drăgușeni PUG report, APA SERV Neamț operator permits) are in `RO/reuse.csv` as `not allowed`, the
  Bacău two as `not stated`.
- Eighth pass, merge notes: `Urecheni` is typed `Groundwater` on a 6.30 m dug well in the Topolița's bank that the
  permit itself calls „front de captare subteran” and fits with barbacanes; if the maintainer reads shallow
  river-bank wells as bank filtration, this is the row to review first (as with Frumosu).
- Eighth pass, merge notes: `Moldovița`, `Vânători` and `Solești` describe systems at project or construction
  stage (2023 and 2026 decisions), and `Drăgușeni` rests on a two-step chain through the Ipatele network. All
  four are `low`.
- Eighth pass, merge notes: `Bacău` reaches 90 of 93; the largest unresolved populations are the 15 Iași blends (Miroslava 23,470; Ciurea 17,583; Voinești 8,517;
  Popricani 8,468; Bârnova 7,453) and the 21 Iași communes outside every zone (Scânteia 11,005; Țibana 8,232).
- Eighth pass, merge notes: `water_body` is named for `Drăgușeni` (the Tungujei reservoir, from the booklet the
  Ipatele row already cites) and for none of the seven groundwater rows.

- Ninth pass, merge notes: the two new `found` rows are `Grozești` (`Surface water`, `medium`, zone-level — the
  DSP Iași ZAP Prut list; water body `Prut; Acumularea Chirița`) and `Ruginoasa` (`Groundwater`, `high`, the
  operator's PSA summary for the commune's own two 180 m boreholes). The 3 rows moved to `needs check` are
  `Oțeleni`, `Sinești` and `Alexandru I. Cuza`.
- Ninth pass, merge notes: the file now has **28** `needs check` rows in one group of 18 Iași communes fed by the
  Timișești/Moldova blend — the 15 of the second pass plus the 3 added here. They all quote the same sentence
  („Sursa subterană Timișești în amestec cu sursa de suprafață râu Moldova”); whoever finds the published share
  can type the whole group at once.
- Ninth pass, merge note (name collision): `Țibana` (LAU 99673, `no source found`) is **not** the Țibănești
  commune of ZAP 9 Tungujei (LAU 99673's neighbour, already `found`). The DSP zone table names „Țibănești” only;
  do not type Țibana from it. The same care applies to `Deleni` (Vaslui, open) against Deleni (Iași, in ZAP 6
  Hârlău) and Deleni village in Hoceni commune (ZAP in the Vaslui report).
- Ninth pass, merge note: `Grozești`'s `water_body` has no coordinates — the DSP report names the intakes but
  gives none.
- Tenth pass, merge note: `Prăjeni` is `Surface water`, `medium`, zone-level — the 2025 DSP Botoșani block names
  the commune's own system (operated by APAVITAL) and both of its blended sources are surface (Hălceni reservoir
  + the Prut). `water_body` = `Acumularea Hălceni; râul Prut`, no coordinates (the report gives none). This
  supersedes the 2016 master plan's local drains for that commune; the reviewer should treat the newer document
  as the operating situation (the blend started in April 2023).
- Tenth pass, merge note: 50 of the 99 `Surface water` rows now name a water body (the tenth pass added one).
- Tenth pass, merge note for the reviewer: the **18 Iași blends** (Miroslava, Ciurea, Voinești, Popricani, Rediu,
  Bârnova, Lungani, Ion Neculce, Balș, Brăești, Movileni, Horlești, Costești, Românești, Mogoșești, Sinești,
  Oțeleni, Alexandru I. Cuza) are **not** typeable from any document found: the Timișești surface plant
  (600 l/s, 600 → 1,200 l/s after extension) injects its treated Moldova water into the Timișești drain, so the
  blend is physical and no flow, volume or percentage for the injected share is published. APAVITAL's booklet
  assigns the Moldova intake to Iași city and the aquifer source to the communes along the adduction, which
  *suggests* groundwater for them, but it is a reading, not a published share — if the maintainer accepts it,
  the whole group can be typed `Groundwater` in one edit.
- Tenth pass, merge note: the APA SERV POIM file maps seven still-open Neamț communes to named systems (Români,
  Tarcău, Războieni, Tupilați, Costișa, Pângărați, Tibucani). They were **not** typed: the 2014 master plan
  records no centralised system in Români, Războieni and Tupilați, the POIM project itself is the connection,
  and for Costișa (only the village Frunzeni), Pângărați (Pângărăcior, Stejaru) and Tibucani no document names
  an intake at all.
- Tenth pass, **quote to fix in a later edit** (the row was left untouched, as this pass was told to preserve
  `found` rows exactly): `Oraş Roznov`'s `evidence` quotes the Neamț master plan as „Sistemul de alimentare cu apa
  al oraşului Piatra Neamţ alimenteaza şi **comuna** Roznov”, while the plan's sheet 2.10.8 reads „… alimenteaza şi
  **orasul** Roznov ( si satele Chintinici si Slobozia)”. One word; the category and the utility-level note are
  unaffected.

- Eleventh pass, merge notes: the four new `found` rows are `Gherăești` (`Groundwater`, `medium`, the ARSACIS
  annex's own „Captare subterană prin foraje de mică adâncime”), `Frătăuții Noi` (`Groundwater`, `medium`, its
  2026 PUG report's own dug/drilled phreatic wells), `Cucuteni` (`Groundwater`, `low`, utility-level two-step via
  the Boldești/Hărmănești network) and `Mușenița` (`Groundwater`, `low`, utility-level via the Siret plant).
  `Doljești` and `Botești` are the two new `needs check` rows: their source is now named (the Timișești–Iași
  adduction / the Timișești II main) but it is the same blend without a published share.
- Eleventh pass, **conflict to review** (found rows left untouched): `Boghicea` and `Sagna` are `Groundwater`,
  `low`, on the 2014 master plan's sentence that the commune had no centralised system. The 2023 ARSACIS
  strategy shows both connected — Boghicea by „un branșament la Magistrala Timișești I”, Sagna through a stub in
  the wall of the „rezervor Buruienești” (the reservoir of Doljești's system, which the same strategy feeds from
  the Timișești adduction). If the reviewer accepts the newer document, both rows become `needs check` (the
  Timișești blend) rather than `Groundwater`.
- Eleventh pass, notes only: 20 `no source found` rows gained the 2023/2026 evidence in `notes` (the planned
  Chirița/Gorban/Timișești/Brăești connections for Iași; systems under execution; Șcheia's built-but-idle
  system; Sirețel's industrial water; Poiana Teiului's empty supply inventory; Borca's network; Udești,
  Dărmănești and Slatina). Their status and category are unchanged.
- Eleventh pass: 50 of the 99 `Surface water` rows name a water body (no change; the four new rows are
  groundwater).
- Eleventh pass, merge note: the ARSACIS strategy is one document for several counties — its ten non-Iași
  annexes (Boghicea, Botești, Bozieni, Doljești, Gherăești, Ion Creangă, Sagna in Neamț; Prăjeni in Botoșani;
  Bunești-Averești in Vaslui) are also useful to the agents working those regions.
- Eleventh pass, recheck of five `found` rows (Gherăești, Mușenița, Oraș Siret, Pușcași, Berzunți): URL, quote and
  category were re-opened and confirmed, with one wording detail for a later edit (the `found` row was left
  untouched): `Pușcași`'s `evidence` quotes „Sursa de apă: profunzime (nume): profunzime (foraje Pușcași)”, while
  the 2025 Vaslui report reads „Sursa de apă: profunzime/suprafață (nume): profunzime (foraje Pușcași)”. The
  category (deep groundwater, local well field) is unaffected.

- Twelfth pass, merge notes: the seven new `found` rows are `Udești` (`Groundwater`, `high`), `Tibucani`
  (`Groundwater`, `high`), `Mănăstirea Cașin` (`Surface water`, `medium`), `Pângărați` (`Groundwater`, `low`),
  `Poiana Teiului` (`Groundwater`, `low`), `Crăcăoani` (`Groundwater`, `low`) and `Drânceni` (`Groundwater`, `low`).
  `Mănăstirea Cașin` resolves a `needs check`: its 2026 decision approves the cost „la finalizarea lucrărilor de
  execuție”, after the final reception of 11.08.2025.
- Twelfth pass, merge note (evidence type to review): three rows rest on a **commune-level statement** rather than
  an operator's: `Pângărați` (monograph: „Principala sursă de alimentare cu apă este pânza freatică subterană”),
  `Poiana Teiului` (2012 annual report: 8 networks fed from captured springs; the report's own next paragraph calls
  them underground sources) and `Crăcăoani` (mayor: „Nu avem nicăieri … au săpat fântâni”, plus the 2026 prefect
  control). All three are `low`; reverse them to `needs check` if only operator/registry evidence is wanted.
- Twelfth pass, merge note (project-level rows): `Drânceni` describes the four deep wells of the network being put
  into service in 2025–2026, not an operating network's intake; its `notes` say so.
- Twelfth pass, merge note: `Poiana Teiului` is typed from a **2012** document because it is the commune's own
  inventory of its eight networks; the 2022 flood-defence plan read in the eleventh pass records no intake. If the
  maintainer prefers a recent document, the row is the first to review.
- Twelfth pass, merge note: `Tibucani` and `Păstrăveni` rest on scanned PSAs read with **Tesseract** (the Romanian
  model was not installed in this session, so the English model was used): the quotes carry the reports' wording
  with the diacritics restored, and no figure was taken from a doubtful token.
- Twelfth pass, merge note: `water_body` is named for `Mănăstirea Cașin` (`râul Cașin; pârâul Ghioina`, from the 2012
  master plan's description of the same system; the 2026 documents give the kind only). The other six new rows are
  groundwater.
- Twelfth pass, merge note for the next agent: **DSP Neamț is on `sant.ro`**, not `dspneamt.ro` (which no longer
  resolves); the 2022 county report is the only edition that names the small zones. The communes' water projects
  are the place to look for the Suceava and Neamț communes the 2014 master plans leave empty.
