# Romania — Centru (RO12): drinking-water source search

Counties: Alba, Brașov, Covasna, Harghita, Mureș, Sibiu. Output: `data/search/RO_RO12.csv`,
one row per GISCO LAU 2021 unit.

## Municipality list

`RO12` is NUTS 2; the Romanian `LAU_ID`s are SIRUTA codes and do **not** encode the county, so the
list was built by a spatial join (`RO_RO12/build_municipalities.py`):

- GISCO NUTS 2021 level 3 `NUTS_RG_01M_2021_4326_LEVL_3.geojson`
  (<https://gisco-services.ec.europa.eu/distribution/v2/nuts/nuts-2021-files.html>), kept the six
  counties RO121–RO126 and dissolved them;
- each GISCO LAU 2021 polygon (`data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp`) assigned to a county by
  its representative point.

**414 LAU units, 2,619,046 people** (GISCO `POP_2021`): Alba 78, Brașov 58, Covasna 45,
Harghita 67, Mureș 102, Sibiu 64.

The brief expected "about 500+ communes"; an `intersects` join instead gives 493 because 79
neighbouring LAUs only touch the region outline. 414 is the correct count: it equals the real number
of municipalities, towns and communes of the six counties (e.g. Alba 78 = 4 municipii + 7 orașe +
67 comune). There is no `data/search/units/RO.csv`, so every LAU unit was searched as its own unit.

## Counts

| Status | Rows | Population |
|---|---|---|
| found | 221 | 1,973,676 (75%) |
| needs check | 13 | 103,626 |
| no source found | 180 | 541,744 |

(After the December 2026 follow-up, below. First pass: 149 found, 252 no source found.)

Category (found rows): **Surface water 124**, **Groundwater 25**, Mixed 0.
Confidence: low 49, medium 100, high 1.

Per county (found / needs check / no source found):

| County | found | needs check | no source found |
|---|---|---|---|
| Alba | 53 | 12 | 13 |
| Brașov | 14 | 1 | 43 |
| Covasna | 4 | 0 | 41 |
| Harghita | 31 | 0 | 36 |
| Mureș | 38 | 0 | 64 |
| Sibiu | 9 | 0 | 55 |

## Datasets that worked

1. **DSP Alba, Raport județean calitatea apei potabile 2024** —
   <https://dspalba.ro/wp-content/uploads/2025/04/RAPORT-JUDETEAN-APA-2024.pdf>
   The only county health report of the six that publishes a full table: for each supply zone (ZAP)
   the communes and villages it covers and its source, e.g. `RO-AB-L-002 SĂSCIORI-SEBEȘ … Sursa de apă
   ZAP Mari: -Râul Sebeș-acumulare Obreja de Căpâlna` or `RO-AB-S-009 BLANDIANA … Sursă subterană`.
   53 Alba rows come from it. 12 more are `needs check`: for Câmpeni, Zlatna, Abrud, Baia de Arieș and
   Șugag the report names only a treatment plant (Mihoiești, Zlatna, Buninginea, Țarina, Dobra) without
   saying whether the intake is surface or ground; Aiud, Copand and Lupșa mix a surface plant with deep
   wells and no share is given; Noșlac's villages are split between a surface zone and two groundwater
   zones.

2. **Proiectul regional de dezvoltare a infrastructurii de apă și apă uzată din județul Harghita,
   Studiu de fezabilitate (2025)** — <https://hargitamegye.ro/wp-content/uploads/2025/05/Anexa-1-.pdf>
   Chapter 3.1 and 4.1 describe each supply system with its intake and the UATs it serves: the Ciuc
   system from the Frumoasa dam (surface), Zetea–Odorheiu Secuiesc from the Ivo stream and the Târnava
   Mare, Vlăhița from two surface intakes, Praid from the Târnava Mică; Sândominic from the karst spring
   "Lacul fără Fund", Sânsimion and Tușnad from boreholes on the Olt, Sânmartin from a deep borehole,
   Dealu from five hillside springs (groundwater). 31 Harghita rows.

3. **Compania Apa Brașov** — <https://www.apabrasov.ro/servicii/captarea-apei-brute/> and
   <https://www.apabrasov.ro/monitorizarea-calitatii-apei/rapoarte-de-analiza-a-apei-potabile-2/rapoarte-de-analiza-a-apei-potabile/istoric-rapoarte/>
   "Lacul Târlung, sursa cea mai importantă ce acoperă mai mult de 90% din sistemul de alimentare";
   per-town pages give "Sursa de apă: Apă de suprafață Lac de acumulare Târlung" for Brașov zone I and
   "apă subterană captări" for Codlea; Lake Dopca is named as the source of the Rupea–Racoș area.
   12 Brașov rows are the >90% statement applied to localities the operator lists as its customers
   (utility-level).

4. **DSP Sibiu, Raport județean calitatea apei potabile 2024** —
   <https://www.dspsibiu.ro/pdf/evaluare-factori/Raport-judetean-apa-Sibiu-2024.pdf>
   Gives the source of the six large zones only: Sibiu (Cibin/Gura Râului + Sadu surface; Steaza wells
   and Păltiniș springs deep), Sibiu Sud (Sadu), Mediaș (Târnava Mare), Avrig (râul Avrig), Agnita (râul
   Arpășel), Tilișca (pârâul Tilișca), plus Șeica Mare (drilled wells). No list of the 19 small zones.
   6 rows. Cisnădie, Rășinari and Sadu come from the Apă Canal Sibiu manager quoted by
   <https://www.oradesibiu.ro/2024/06/28/explicatia-directorului-apa-canal-despre-a-doua-principala-sursa-de-apa-din-judetul-sibiu-care-este-contaminata-cu-fecale/>
   ("Din râul Sadu luăm pentru comuna Sadu, pentru Cisnădie, Rășinari, Cisnădioara").

5. **Compania AQUASERV S.A. (Mureș)** — <https://aquaserv.ro/apa> and <https://aquaserv.ro/compania>
   "Pentru producerea apei potabile se utilizează apă brută – sursă naturală de suprafaţă." 38 Mureș
   rows apply this company-wide statement to UATs named in the company's own area (the UAT list of its
   regional project, APM Mureș decision 8154/07.03.2025,
   <https://anmap.gov.ro/documents/24337/149522375/Proiect%20DEI_8154din2025.03.07_COMPANIA%20AQUASERV%20SA-proiect%20regional%20infrastructura%20apa.pdf>)
   and to Sighișoara, which the company lists among its branches.

6. **ABA Olt, Planul de management al bazinului hidrografic Olt, Anexa 9.2** —
   <https://olt.rowater.ro/abaolt/wp-content/uploads/2021/10/Anexa-9.2-Masuri-de-baza-apa-potabila_ABA-Olt.pdf>
   The measures table describes the *existing* source of each agglomeration it lists: Sfântu Gheorghe
   "Reabilitare sursa existenta (10foraje)", Târgu Secuiesc "(20foraje)" (groundwater), Covasna
   "extindere captare-sursa de suprafata ptr 25l/s", Baraolt "… 50l/s" (surface). 4 Covasna rows.

Checked and not usable:
- **INSP national drinking-water report** (<https://insp.gov.ro/>, 2021–2024): gives per county the
  share of large zones by kind (Harghita 2022: "de suprafață – 97,3%"; Mureș 2021: "suprafață – 100%")
  and, for 2021–2022, lists of zone names. That is a county average, so it is **not** in the CSV; it is
  recorded here only.
- **data.gov.ro "Captari de apă destinate potabilizării"** (ANAR, CC BY 4.0, 2025,
  <https://data.gov.ro/dataset/b661ed9b-8b38-4fe4-becb-c0f7a3c351df>): a 3,577-polygon layer of
  drinking-water protection areas with only the intake's name — no ground/surface field, so it cannot
  type a municipality.
- **data.gov.ro "Calitatea Apei Potabile"** (INSP 2023,
  <https://data.gov.ro/dataset/calitate-apa-potabila>): sheet `10_ZAP` lists 776 supply zones with their
  localities and population but **no source type**; the six RO12 counties are represented by 75 zones
  only, so it is not a complete zone list either.
- **ANRSC per-operator benchmarking sheets 2025** (e.g.
  <https://www.anrsc.ro/wp-content/uploads/2026/06/COMPANIA-AQUASERV-SA-Tg.-Mures.pdf>): operator
  address, number of UATs, permits — no UAT names and no source.

## What was not searched

252 units (877,791 people) are `no source found` with `notes = not searched (time box)`. The largest
of them:

- **Brașov county** (43 units, 211k): Făgăraș, Zărnești, Râșnov, Victoria, Feldioara, Cristian and the
  rural communes. The county health report is a **scanned PDF without a text layer** (18 pages) and the
  operator's customer list is a scanned PDF scan too, so the per-zone table could not be read.
- **Covasna county** (41 units, 122k): only the four towns have a statement. The county report was not
  found on <https://www.dspcovasna.ro/ro/calitatea-apei> (page lists no downloadable file) and the
  operator HYDROKOV's own site was not reached.
- **Harghita** (36 units, 160k): Gheorgheni, Toplița, Cristuru Secuiesc, Bălan, Borsec, Remetea, Corund
  and the communes outside the Harviz/PDD area — they have separate small operators.
- **Mureș** (64 units, 188k): Sovata, Iernut, Sărmașu, Band, Gurghiu, Albești and the rest; the county
  health report publishes only the non-conformity chapter, not the zone table, and Aquaserv's UAT list
  is not published in full.
- **Sibiu** (55 units, 180k): Șelimbăr, Dumbrăveni, Tălmaciu, Săliște, Roșia and the villages — the
  report gives only the six large zones.
- **Alba** (13 units, 16k): Roșia Montană, Arieșeni, Vidra, Scărișoara, Sălciua, Vadu Moților, Almașu
  Mare, Livezile, Poiana Vadului, Râmetea, Ponor, Întregalde, Râmeț — the 2024 report lists **no supply
  zone** for them, i.e. no centralised supply is reported (marked `no source found`, not searched).

## Warnings for the merge

- **DSP Sibiu URL not reachable from this machine.** `www.dspsibiu.ro` timed out; the 2024 report text
  (including the six zone sources quoted above) was read through the search provider's fetch of that
  same PDF URL. Re-open it before merging; the six Sibiu zone rows rest on it.
- **Utility-level rows (49 `low`):** 38 Mureș (AQUASERV's company-wide "surface water" statement applied
  to UATs from its project area) and 12 Brașov (Compania Apa Brașov's ">90% Târlung" applied to
  localities it lists as customers). None of these says anything about the single municipality; they are
  the operator's majority kind. `notes` starts with "utility-level".
- **Supply-zone rows (medium):** 53 Alba rows are zone-level, not commune-level; the zone name and code
  are in `notes`. A commune whose villages sit in two zones of different kinds is `needs check`
  (Noșlac, Lupșa, Aiud, Copand, Meteș).
- **Year:** Alba and Sibiu 2024, Harghita 2025, ABA Olt 2021 (the measures table describes the existing
  source at that date), AQUASERV page undated in substance (the page cites 2015 volumes) — recorded as
  2015.
- **Population** is GISCO `POP_2021` (2.62 M for the region, against ~2.28 M in the 2021 census); the
  file's own total is what the validator reports against.
- **No `Mixed` rows.** Every source that named both kinds either gave no share (kept as `needs check`)
  or named a clear main source.
- No duplicate `lau_id`, all 414 IDs are in `data/search/lau_2021_list.csv`, all populations present.

## Rechecked rows (five random `found`)

| Municipality | Category | Source | What the page says |
|---|---|---|---|
| Sebeș (Alba) | Surface water | DSP Alba 2024 | zone `RO-AB-L-002 SĂSCIORI-SEBEȘ`, "Sursa de apă ZAP Mari: -Râul Sebeș-acumulare Obreja de Căpâlna" |
| Miercurea Ciuc (Harghita) | Surface water | PDD Harghita | "captarea apei se face din barajul Frumoasa"; UAT Miercurea Ciuc listed in the Ciucul de Mijloc zone |
| Codlea (Brașov) | Groundwater | Apa Brașov, Istoric rapoarte | "Municipiul CODLEA / Sursa de apă: apă subterană captări" |
| Mediaș (Sibiu) | Surface water | DSP Sibiu 2024 | "ZAP Mediaș: sursă de suprafață – râul Târnavа Mare" |
| Sfântul Gheorghe (Covasna) | Groundwater | ABA Olt, Anexa 9.2 | "Sf.Gheorghe … Reabilitare sursa existenta (10foraje)" |

## Files

- `data/search/RO_RO12.csv` — the table (414 rows)
- `data/search/RO_RO12/municipalities.csv` — the LAU list with county code and name
- `data/search/RO_RO12/build_municipalities.py` — NUTS 3 + LAU spatial join
- `data/search/RO_RO12/parse_alba_dsp.py` — splits the DSP Alba report into supply-zone blocks
- `data/search/RO_RO12/make_csv.py` — writes the CSV from the parsed sources and the decision tables

Downloaded PDFs are not committed (git-ignored); their URLs are above.

## Follow-up, 2026-12-22: ANAR drinking-water protection zones

72 of the 239 `not searched (time box)` rows were typed (335,047 people): **62 Groundwater, 10 Surface water**,
all `low` confidence, notes starting `region-wide: ANAR drinking-water protection zones`. Script:
`python data/search/RO/apply_anar_intakes.py RO_RO12 <LAU_RG_01M_2021_4326.shp>` (shared by all Romanian regions).

- **Source:** ANAR, "Captări de apă destinate potabilizării" (data.gov.ro, CC BY 4.0), the 3,577 sanitary
  protection zones of drinking-water intakes. The zone's EU code gives the water body kind (GW groundwater,
  RW river, LW lake); its name usually says whose supply it is, e.g. "Alimentare Cu Apa Zarnesti Izvoare
  Gura Raului" (ROAB03GW00046), "Sc Compania Aquaserv Sa Tg Mures Suc Ludus Iernut Mures" (ROAB07RW00016).
- **Rule:** a LAU is typed when every zone whose name contains the LAU's name, and which lies in that LAU, is of
  one kind. The location only separates communes with the same name; a zone is never assigned by location
  alone (CONTRIBUTING: protected areas are "wrong level" when matched by location only).
- **Dropped first:** zones named as farms, factories, bottlers, hospitals, hotels, army units, and companies
  (SC, SRL, SA) that are not water or communal-services utilities; reservoirs named "Acumulare …", which feed
  cities.
- **Accuracy:** the script compares the rule with every Romanian row already typed from other sources:
  1,040 rows, 92% agree. The misses are mostly suburban communes with their own wells that also take a city's
  surface water (Ilfov, around Brașov and Timișoara), so a typed commune near a city may be `Mixed` in reality.

Largest typed: Zărnești, Râșnov, Tălmaciu, Cristian (Groundwater); Gheorgheni, Toplița, Cristuru Secuiesc,
Sovata, Iernut (Surface water). Rechecked against the freshly downloaded layer: Zărnești (ROAB03GW00046),
Gheorgheni (ROAB07RW00001), Toplița (ROAB07RW00002_3), Iernut (ROAB07RW00016), Dumbrăveni (ROAB07GW00022).

Still `no source found`: 167 unsearched rows with no public zone named after them, or zones of both kinds,
plus the 13 Alba communes with no supply zone. Făgăraș (37,886) is among them: its only named zone is a
decommissioned factory well.

## Follow-up (2026-12-22)

8 more units, added as `ONE_OFF` rows in `make_csv.py`:

- **7 in Covasna**, from the regional operator's service specification (annex to HCL 348/2023).
  - Groundwater: Întorsura Buzăului, Sita Buzăului and Barcani (Întorsura Buzăului system); Ilieni and Chichiș
    (Sfântu Gheorghe system); Sânzieni (Târgu Secuiesc system).
  - Surface water: Brateș (Covasna system, which takes stream water).
- **Feldioara**: Groundwater, low. In the Brașov master plan (2013), its base option is the Hărman-Sânpetru wells.

The rows were patched into the committed CSV rather than regenerated, because a full rerun needs the
ANAR step (`RO/apply_anar_intakes.py`) and the GISCO LAU shapefile. A rerun of `make_csv.py` with
`apply_anar_intakes.py` reproduces them.

All 12 quoted strings were matched against the downloaded PDFs.

Not typed: Făgăraș, Victoria, Șelimbăr, Aiud, Bălan, Zlatna and Câmpeni. Their sources were not found, or the page
refused scripted fetches. See `RO/leads.md`.


## Follow-up, 2026-12-22: Mureș, ADI Aqua Invest Mureș strategy 2024-2030

Source: https://www.primariaungheni.ro/wp-content/uploads/2024/11/Strategia-servicii-apa-canal-ADI-Aquainvest-Mures-NOI.pdf.
For each Aquaserv zonal system, the strategy lists the UATs that "apa tratata se distribuie catre": operated by
Aquaserv or sold at the property limit. It names the raw water of the Reghin plant (Gurghiu river), the Luduș plant
(Mureș river) and the Sighișoara plant (Târnava Mare).

Script: `python data/search/RO_RO12/apply_mures_strategy.py [<strategy.pdf>]`. With the PDF path given it asserts
every quote first.

- **Reghin system, Surface water `medium`:** Suseni, Ideciu de Jos, Beica de Jos, Voivodeni, Băla, Batoș, Breaza.
  Lunca and Gurghiu are `low`: only one village of Lunca has a network, and Gurghiu only buys water at the boundary.
- **Luduș system, Surface water `medium`:** Sânger, Grebenișu de Câmpie, Șăulia, Mihesu de Câmpie, Bogata, Ațintiș,
  Bichiș, Chețani.
- **Sighișoara system, Surface water `medium`:** Albești, where the Târnava Mare intake and the plant are.
- **Târgu Mureș system, Surface water `low`:** Sărmașu, Band, Râciu, Sânpetru de Câmpie, Pogăceaua, Șincai,
  Crăiești, Mădăraș. Urmeniș and Silivașu de Câmpie are in Bistrița-Năsăud and so in `RO_RO11.csv`. The strategy
  does not name the Târgu Mureș plant's raw water, so the rows also cite the operator's company-wide statement
  (aquaserv.ro/apa, re-read 2026-12-22).
- **Târnăveni system, Surface water `low`:** Adămuș, Băgaciu. Same reason as Târgu Mureș.
- **Corrected to `no source found` (documented negative):** Mica, Bahnea, Coroisânmărtin. They were Surface water
  from the company-level statement, but the strategy says "Localitatile apartinatoare UAT-urilor Mica, Bahnea,
  Zagar (Seleus), Coroisanmartin, nu dispun de sisteme centralizate de alimentare cu apa". Zagăr is kept as is,
  because only its village Seleuș lacks a network.
- **Not used:** the Iernut, Deda and Valea Nirajului extensions, Gănești and Cuci. These are POIM zones under
  construction, not current supply.

After this pass, RO_RO12 has 254 found units (2,078,151 people): +28 typed, −3 corrected, +69,123 people net.


## Follow-up, 2026-12-22: Brașov, Master Plan 2013 second pass

Script: `python data/search/RO_RO12/apply_brasov_masterplan.py [<Cap 2 pdf>]`. The quotes are asserted against the PDF.

- Groundwater: Moieciu, Bunești and Budila (`medium`), and Bran (`low`: springs, but the plan also mentions unquantified surface intakes).
- Surface water (`medium`): Predeal. The Azuga stream intake gives 100 l/s and the Glăjerie springs give 20 l/s.
- Cața is now `no source found` (documented negative): "Nu exista infrastructura".

All rows describe the 2013 situation. After this pass: found 259.


## Follow-up, 2026-12-22: Covasna, ADI AQUACOV strategy 2023-2030

Script: `python data/search/RO_RO12/apply_covasna_strategy.py [<hcl-348-anexa.pdf>]`. The quotes are asserted against the PDF.

- **Groundwater:**
  - Arcuș (`high`): it is connected to the Sfântu Gheorghe wells.
  - Comandău (`high`): springs and boreholes.
  - Brăduț (`medium`): the Cormoș drains.
  - Dalnic, Ojdula and Bixad (`medium`).
  - Moacșa (`low`): only Pădureni has borehole F10.
- **Surface water:**
  - Cernat (`medium`): a bank intake on the Mărcușa.
  - Bățani (`low`): stream intakes, but only for two of its villages.
- **Left untyped:**
  - Vâlcele, Zăbala, Boroșneu Mare, Poian, Estelnic and Valea Mare: the strategy says they have no centralised system.
  - Dobârlău: "surse proprii", with no type given.

All rows describe the 2023 situation. After this pass: found 268.
