# Croatia (HR) — main drinking-water source per municipality

Output: `data/search/HR.csv` (556 rows, one per GISCO LAU 2021 unit).
Municipality list: `data/search/HR/municipalities.csv`.
Assignments (one JSON per county): `data/search/HR/assign/*.json`.
Builder: `data/search/HR/build_hr.py` (re-runnable, reads the list and the assignment files).

## Municipality list

GISCO LAU 2021 (`LAU_RG_01M_2021_4326.shp`, `CNTR_CODE == 'HR'`) gives **556** units, which is the full
set of Croatian cities and municipalities (20 counties + the City of Zagreb). `lau_id` is the GISCO
`LAU_ID` (5 digits, e.g. `00850`). `population` is GISCO `POP_2021`; the 556 values sum to **4,284,889**,
which matches the population figure HZJZ uses for the country (4,284,889 in the 2016 report) rather than the
2021 census count (3,871,833), so it is the Eurostat/GISCO estimate, not the census. No municipality is
missing a population.

County (županija) is not a field in GISCO LAU, so `data/search/HR/municipalities.csv` adds it from a
point-in-polygon join of each LAU's representative point to geoBoundaries `HRV ADM1`
(<https://www.geoboundaries.org/api/current/gbOpen/HRV/ADM1/>), 21 units, all 556 points matched.

## What was done — dataset-first pass, then utility/county pass

### 1. No per-municipality national dataset exists (checked)

* **HZJZ, `Izvještaj o zdravstvenoj ispravnosti vode za ljudsku potrošnju` 2016–2025**
  (<https://www.hzjz.hr/sluzba-zdravstvena-ekologija/izvjestaj-o-zdravstvenoj-ispravnosti-vode-za-ljudsku-potrosnju-u-republici-hrvatskoj-za-2025-godinu/>,
  PDF <https://zzjzlsz.hr/wp-content/uploads/2026/08/IZVJESTAJ_Voda-za-ljudsku-potrosnju_2025-web-2.pdf>).
  The report gives the types of water in the **zones of supply only nationally** — „U zonama opskrbe u javnoj
  vodoopskrbi dominantno se za potrebe vodoopskrbe koristi podzemna voda i to u njih 82%; površinska voda se
  koristi u 13% ZO-a; miješanje površinske i podzemne vode prisutno je u 3% ZO-a; boćata voda koristi se u 2%
  ZO-a“. Its per-county tables (Tablica 2, Tablica 8, Tablica 11) count zones, samples and non-compliance, **not**
  the source type, so nothing per municipality can be taken from it. (This is the figure the pipeline already
  uses as Croatia's national average.)
* **DZS (Croatian Bureau of Statistics), `Skupljanje, pročišćavanje i distribucija vode` 2025**
  (<https://podaci.dzs.hr/2026/hr/121567>) and its PxWeb table **SV11 „Opskrba vodom u javnoj vodoopskrbi prema
  vrsti izvora“** (<https://web.dzs.hr/PxWeb/pxweb/hr/Okolis/>): the split by kind of source (ground, spring,
  watercourse, reservoir, lake) exists **only for the country as a whole** — SV11 has no county dimension, and
  SV12 (abstraction) is by river basin, not by municipality.
* **Hrvatske vode geoportal** (<https://preglednik.voda.hr>, WMS `.../gis-web/rest/services/oss/wms`): layers are
  cadastre and protected areas only; there is no public water-supply source layer.
* **Ministry of Health water pages** (<https://zdravlje.gov.hr/o-ministarstvo/djelokrug-1297/javnozdravstvena-zastita/voda-za-ljudsku-potrosnju/3017>):
  the published tables are the monitoring plan and the **register of sampling locations** (`Tablica 4 – Lokacije RH`,
  <https://zdravlje.gov.hr/UserDocsImages/2025_Objave/Tablica%204.%20-%20Lokacije%20RH.pdf>), which give
  county → zone of supply (ZO) → JIVU → grad/općina → naselje. That file was used as the JIVU↔municipality
  cross-check, but it carries no source type.
* **EEA WISE / WISE_DWD** (supply zones) was returning HTTP 503 during this pass; `DWD_WSZ` has no source-type
  field in any case (see `docs/potential_sources.md`).
* `data.gov.hr` is not a CKAN instance (its API returns an HTML app shell); a search of the portal found the
  protected-areas register but no supply-source table.

### 2. What did work: the Hrvatske vode county water-supply plans („vodoopskrbni planovi županija“)

Hrvatske vode publishes **one water-supply plan per county**, commissioned 2000–2016, in its document register
(<https://www.voda.hr/hr/registar-dokumentacije>, section „Vodoopskrbni planovi“ and „Novelacije vodoopskrbnih
planova“). Each plan has a chapter describing every public supply system in the county and the intakes it uses
(„crpilište“ = well field, „izvor/vrelo“ = spring, „akumulacija“ = reservoir, „vodozahvat na rijeci“ = river intake).

* Plans with a **text layer** (read in full): Zagreb County, Varaždin, Osijek-Baranja, Šibenik-Knin, Istria
  (`PUVP2 – OUE – 00009`, the 2016 novelty), Koprivnica-Križevci (OCR of the text), Lika-Senj, Međimurje.
* The other county plans (Bjelovar-Bilogora, Brod-Posavina, Dubrovnik-Neretva, Karlovac, Krapina-Zagorje, Požega-Slavonia,
  Sisak-Moslavina, Split-Dalmatia, Virovitica-Podravina, Vukovar-Syrmia, Zadar) are **image-only scans**; OCR of the
  full documents was not completed in this session, so those counties stay `no source found` except where a utility
  page covers them.

### 3. Utility pages used for the municipalities the plans do not name individually

| Utility | Page | Municipalities typed |
|---|---|---|
| Vodovod i kanalizacija Split | <https://www.vik-split.hr/o-nama/djelatnost/vodoopskrba> | 14 (Split, Solin, Kaštela, Trogir, Podstrana, Klis, Seget, Okrug, Marina, Šolta, Dugopolje, Muć, Lećevica, Prgomet) |
| KD Vodovod i kanalizacija Rijeka | <https://www.kdvik-rijeka.hr/home/voda/vodoopskrba/izvorista> | 13 |
| Vodovod Zadar | <https://www.vodovod-zadar.hr/voda/kvaliteta-vode/vodoopskrbni-sustav-zadarskog-vodovoda> | 2 |
| Vodovod i kanalizacija Karlovac | <https://www.vik-ka.hr/vodoopskrba/o-vodoopskrbi.html> | 22 (whole county) |
| Vinkovački vodovod i kanalizacija | <https://vvk.hr/usluge/vodoopskrba/> | 22 |
| Vodovod grada Vukovara | <https://vgv.hr/vodoopskrba/> | 6 |
| Zagorski vodovod | <https://www.zagorski-vodovod.hr/stranica/vodoopskrba> | 32 (whole county) |

## Counts

| Status | Rows |
|---|---|
| found | **338** |
| needs check | 0 |
| no source found | **218** |

| found_category | Rows |
|---|---|
| Groundwater | 320 |
| Surface water | 16 |
| Mixed | 2 |

| Confidence | Rows |
|---|---|
| high | 73 |
| medium | 87 |
| low | 178 |

Coverage by population (GISCO `POP_2021`): **74.7%** of the country's population is in a municipality with a
found value; 60.8% of municipalities.

Counties fully typed: Istria (41), Karlovac (22), Koprivnica-Križevci (25), Krapina-Zagorje (32), Lika-Senj (12),
Međimurje (25), Osijek-Baranja (42), Varaždin (28), Zagreb County (34) and the City of Zagreb. Partly:
Šibenik-Knin 18/20, Primorje-Gorski 13/36, Split-Dalmatia 14/55, Zadar 2/34, Vukovar-Syrmia 29/31.
Nothing: Bjelovar-Bilogora, Brod-Posavina, Dubrovnik-Neretva, Požega-Slavonia, Sisak-Moslavina, Virovitica-Podravina.

## Interpretation rules used

* Springs (`izvor`, `vrelo`, `kaptaža`) → **Groundwater**; well fields (`crpilište`, `zdenac`, `bunar`) → **Groundwater**.
* River and reservoir intakes (`vodozahvat na rijeci`, `akumulacija`, `jezero`) → **Surface water**.
* A municipality that takes both, with no share above 50% → **Mixed** (Valpovo: 15 l/s from wells against 14 l/s
  from the Drava intake of Belišće).
* Several rows are **utility-level** or **county-level** attributions, not a statement about the municipality
  itself; those are `confidence = low` and say so in `notes` (178 rows). The RJ „Rijeka“ group, the Zagorski
  vodovod group and the VVK group are utility-level (`medium`).

## Merge warnings

1. **Join on `lau_id`, never on the name.** Three names occur twice in Croatia: `Sveta Nedelja` (Istria `04324`,
   Zagreb County `04367`), `Otok` (Split-Dalmatia `03140`, Vukovar-Syrmia `05355`) and `Privlaka` (Zadar `05746`,
   Vukovar-Syrmia `05835`). A name join merges them silently.
2. GISCO `lau_id` has **leading zeros** (`00850`); read as text or the join breaks.
3. The 178 low-confidence rows are utility- or county-level. If `scripts/build_map.py` gives supply statements precedence
   over abstraction statistics, these still rank as supply, but they are not measurements for the municipality.
4. 63 municipalities have **no public water supply at all** or only local waterworks (islands, depopulated karst
   areas); for those `no source found` is the truthful answer, not a missing lookup.
5. Eleven Istrian rows and the whole Krapina-Zagorje county rest on capacity shares of one utility, not on delivered
   volumes; Istria is typed Groundwater because licensed spring capacity (Gradole 1,100 + Sv. Ivan 300 + Bulaž 150 l/s)
   exceeds the Butoniga reservoir (1,000 l/s), about 61/39. If a delivered-volume split is preferred, Istria could
   flip to Mixed.
6. `current_category` / `current_value_type` are blank everywhere: this file is a search log, not a pipeline output.

## Remaining work (218 municipalities)

Bjelovar-Bilogora 23, Brod-Posavina 28, Dubrovnik-Neretva 22, Požega-Slavonia 10, Sisak-Moslavina 19,
Virovitica-Podravina 16, Split-Dalmatia 41, Zadar 32, Primorje-Gorski Kotar 23, Vukovar-Syrmia 2.

The fastest route for these is OCR (Croatian-trained tesseract) of the scanned Hrvatske vode county plans already
listed above, or the county institutes of public health annual reports, which list each supply system with its
intakes. The Osijek-Baranja, Šibenik-Knin and Koprivnica-Križevci results show what those documents yield.

## Follow-up: Panonska Hrvatska (HR02), 2026-12-22

21 municipalities typed from utility and project documents (`HR/assign/{bjelovarsko-bilogorska,sisacko-moslavacka,pozesko-slavonska,brodsko-posavska}.json`):

- **Bjelovar, Kapela:** Delovi well field (three deep wells). Source: OPUO elaborat 2022.
- **Grubišno Polje:** drilled wells. Source: elaborat 2025.
- **Sisak, Martinska Ves:** Kupa river intake, so **Surface water**. Source: elaborat for the Petrinja-Sisak main, 2023.
- **Petrinja:** its own Pecki source (`low`).
- **Glina:** Prezdan wells.
- **Požega system** (Požega, Pleternica, Kutjevo, Brestovac, Čaglin, Jakšić, Kaptol, Velika): Orljava alluvium and Papuk springs. Source: Radovi Zavoda … u Požegi, 2012. Utility-level.
- **Slavonski Brod, Bebrina, Brodski Stupnik, Bukovlje, Oriovac, Sibinj:** the Jelas well field, named in 2018 news on its contamination. Utility-level, `low`.

**Recheck (2026-12-22):** the quotes were matched against the freshly downloaded elaborati and the Požega paper, and the Dnevnik.hr page was refetched.

**Still open in HR02:** Kutina, Novska, Popovača, Daruvar, Garešnica, Čazma, Nova Gradiška, Virovitica, Slatina and most of Virovitica-Podravina. More OPUO elaborati probably exist for these.

## Follow-up: HR02 remainder and HR03, 2026-12-22

22 more municipalities, all Groundwater:

- **Virovitica-Podravina:** all 16 municipalities. The 2013 State Audit Office report says "Vodoopskrba Županije temelji se na korištenju podzemnih voda" and names the municipalities each of the four suppliers serves. Seats are `medium`; the other municipalities are `low` and utility-level.
- **Kutina, Popovača, Velika Ludina:** Ravnik well field (elaborat 2017).
- **Dubrovnik, Župa dubrovačka, Konavle:** the karst springs Ombla and Ljuta/Duboka Ljuta. Karst springs count as Groundwater, as for Rijeka and Split in the first pass.

**Not used:** the Cetina system (Sinj, Trilj, Otok). Its Ruda intake sits in a hydropower access tunnel, so the kind of water is unclear.

**Recheck (2026-12-22):** every quote was matched by script against the freshly downloaded PDFs.

## Follow-up: remaining towns, 2026-12-22

27 more municipalities, sourced from Ministry environmental-screening reports (elaborati zaštite okoliša) and one State Audit Office report. Every quote was checked against the downloaded PDF text before it was written to the assign files.

| System | Municipalities | Kind | Conf. |
|---|---|---|---|
| Cetinska krajina (Ruda, Kosinac, Šilovka springs) | Sinj, Trilj, Otok (Split-Dalmatia), Dicmo, Hrvace | Groundwater | medium |
| Imotski (Opačac spring) | Imotski (medium); Proložac, Podbablje, Zmijavci, Runovići (low) | Groundwater | |
| Regionalni vodovod Makarskog primorja (Cetina at HE Kraljevac) | Makarska | Surface water | medium |
| Daruvar (Pakra river intake) | Daruvar (medium), Sirač (low) | Surface water | |
| Pakrac-Lipik (Šumetlica stream intake) | Pakrac, Lipik | Surface water | medium |
| Garešnica well field | Garešnica | Groundwater | medium |
| Vodovod Zapadne Slavonije (Bačica reservoir, Šumetlica, Davor wells) | Nova Gradiška and 10 municipalities | Mixed | low |

Still open: Metković, Omiš, Novska, Crikvenica, Benkovac, Ploče and the islands (see `HR/leads.md`).

## Follow-up, 2026-12-22: Brač and Omiš

The 2024 OPUO elaborat on Brač water supply describes the island as part of the Omiš-Brač-Hvar-Šolta-Vis regional system, whose intake is in the HE Zakučac gate chamber on the Cetina river.

- The 8 Brač municipalities are typed Surface water (`medium`).
- Omiš is typed Surface water (`low`) because it is served by branches of the same system.
- Hvar, Vis and the Zadar area were left open; see leads.

## Follow-up, 2026-12-22: Cres-Lošinj, Vinodol and Rab

- Cres and Mali Lošinj: Surface water (Lake Vrana is the only intake).
- Crikvenica, Novi Vinodolski and Vinodolska: Groundwater (Žrnovnica karst spring).
- Rab and Lopar: Surface water (Lika/Gacka water from the HE Senj tunnel; island wells are used at peak season only).
- All rows are medium. Krk and Gorski kotar remain open (see leads).

## Follow-up, 2026-12-22: Gorski kotar and Krk

- Groundwater (springs or wells) for all of these municipalities.
- Medium: Delnice, Mrkopalj, Fužine, Čabar, Vrbovsko, Ravna Gora and Baška, from the named springs or wells in the NZZJZ PGŽ 2005 report.
- Low: Lokve, Brod Moravice and Skrad (unnamed local springs).
- Low: Krk, Punat, Vrbnik, Dobrinj, Malinska-Dubašnica and Omišalj. The main intake is Vela Fontana groundwater, recharged from the Ponikve reservoir, and mainland spring water is added.

## Follow-up, 2026-12-22: Neretva, Pelješac and Korčula

- Groundwater for all of these municipalities.
- High: Blato, Vela Luka and Smokvica (Blatsko polje wells, plus NPKLM in summer).
- Medium: Korčula and Lumbarda (NPKLM from the Prud spring), Janjina, Orebić, Kula Norinska, and Metković (Doljani spring, BiH).
- Low: Slivno (only some settlements are named).
- Ploče remains open.

## Follow-up, 2026-12-22: Zadar regional system

Vodovod Zadar's 2014 annual report lists the municipalities it supplies. Its regional system takes water from wells and springs, and uses the Zrmanja river intake only in summer.

- Groundwater, medium: 16 municipalities.
- Groundwater, low: Obrovac and Sali.
- The southern municipalities are served by other utilities and remain open.

## Follow-up, 2026-12-22: Makarska riviera and Ploče

- **Surface water**, from the Makarska regional system, which takes the Cetina at HE Kraljevac (treated at Zadvarje):
  - Tučepi (medium).
  - Podgora, Baška Voda and Brela (low): they appear only as member municipalities of Vodovod d.o.o. Makarska.
- **Groundwater:**
  - Ploče (medium): Klokun spring, plus Modro oko for Desne.
  - Gradac (low): Gradac, Brist and Podaca are on the Ploče system, while Drvenik and Zaostrog are on the Cetina system.

## Follow-up, 2026-12-22: Biograd area (Komunalac Biograd)

The 2019 EIA study lists the sources: the springs of the Vrana polje (Kakma, Turanjsko jezero, Biba and Begovača).

- Groundwater, medium: Biograd na Moru, Sveti Filip i Jakov and Pakoštane.
- Groundwater, low: Pašman and Tkon. They are also linked to the Zadar and Šibenik systems.
- Benkovac remains open, because only part of the Kakma water goes there.
