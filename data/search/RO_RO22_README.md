# Romania — Sud-Est (NUTS 2 RO22): drinking-water source search

Search file: `data/search/RO_RO22.csv` — one row per GISCO LAU 2021 unit of the six counties
Brăila, Buzău, Constanța, Galați, Tulcea and Vrancea.

**325 of 390 units are typed, 92.3% of the file's population** (after the third pass, which
closed Brăila, the Galați tail, most of Buzău and seven Vrancea communes). The first pass had
53 found rows and 22% of the population, the second pass 216; every row those passes wrote is
unchanged.

## Municipality list

Built with `data/search/RO_RO22/build_municipalities.py`:

- LAU 2021 polygons (`LAU_RG_01M_2021_4326.shp`, GISCO) filtered to `CNTR_CODE = RO`;
- representative point of each LAU joined to the NUTS 2021 level-2 polygon (`NUTS_ID = RO22`);
- the county of each unit comes from the same method with NUTS level 3.

Result: **390 LAU units**, population **2,790,544** (GISCO `POP_2021`; the 2021 census gives
about 2.4 million for the region, so the LAU population field is on the high side — it is the
GISCO value, unchanged). By county: Constanța 70, Buzău 87, Galați 65, Vrancea 73, Tulcea 51,
Brăila 44. The mission expected "about 500 communes"; the GISCO LAU 2021 layer has 390 LAU
units for these six counties, which is the number used.

Romanian `LAU_ID` values are bare SIRUTA numbers (not county-prefixed), and the same number
also exists for other countries in `lau_2021_list.csv`, so the build script joins on
`LAU_ID` **within `CNTR_CODE = RO` only**.

## Counts

| Status | Rows |
|---|---|
| found | 325 |
| needs check | 3 |
| no source found | 62 |

Sourced population: **92.3%** of the file's population (2,576,290 of 2,790,544).

| Category | Rows |
|---|---|
| Groundwater | 275 |
| Surface water | 41 |
| Mixed | 9 |

| Confidence | Rows |
|---|---|
| medium | 241 |
| low | 84 |

| County | units | found | needs check | no source found | share of county |
|---|---|---|---|---|---|
| Constanța | 70 | 65 | 2 | 3 | 96% |
| Galați | 65 | 62 | 0 | 3 | 98% |
| Brăila | 44 | 41 | 1 | 2 | 97% |
| Tulcea | 51 | 39 | 0 | 12 | 86% |
| Buzău | 87 | 65 | 0 | 22 | 86% |
| Vrancea | 73 | 53 | 0 | 20 | 82% |

## Main datasets and documents

The regional method that made the difference is the **county utilities strategy**
("Strategia județeană privind accelerarea dezvoltării serviciilor comunitare de utilități
publice"), read for two counties, plus the **county water master plan** and the **county
public-health drinking-water report**. All three list systems, not commune pages, and name the
communes each system supplies.

### Third pass (2026-12-10)

| Document | Unit | What it gives | URL |
|---|---|---|---|
| CJ Brăila, Strategia județeană a serviciilor de utilități publice 2020-2026 | supply system | Ch. 2.1.1.2: "In judetul Braila principala sursa de alimentare cu apa este fluviul Dunarea". The Brăila zonal system ("are ca sursa de apa fluviul Dunarea", bank intake at Chiscani) serves Brăila, Lacu Sărat and "un numar de 5 comune (11 de sate)": Cazasu, Chiscani, Siliștea, Tudor Vladimirescu and the villages Băldovinești and Pietroiu of Vădeni. The Gropeni regional system (bank intake on the Calia arm of the Danube) serves Ianca and 17 communes: Gropeni, Tichești, Tufești, Unirea, Viziru, Movila Miresii, Racovița, Gemenele, Traian, Râmnicelu, Bordei Verde, Mircea Vodă, Surdila-Găiseanca, Surdila-Greci, Grădiștea, Șuțești. A third chapter covers "localitati care dispun de sisteme proprii de alimentare cu apa – sursa subterana … captari subterane prin puturi forate", one paragraph per commune, and names the communes with no centralised system at all (household wells). 38 of the 44 Brăila units typed from it (three more come from the county health report). | https://www.cjbraila.ro/dm/portal.nsf/ABBCF4822E7DAE79C22589FE00417F81/$FILE/Strategie%20Braila%20SCUP%202020-2026.pdf |
| CJ Galați, Master Planul apă-canal, "Anexa capitolului 2" (fișele ZAA), from https://cjgalati.ro/master-plan-apa-canal/ | supply zone (ZAA) | One ruled sheet per commune: "Comuna … Cod ZAA … Sate: …", population, connection rate, and a "Sursa / Tip" line — "Subterana" with the number and depth of the boreholes ("Subterana 10 foraje 125÷150 m" for Tulucești), or "Suprafata" with drains ("Suprafata 2 drenuri 6 l/s" for Poiana). Data year 2012. Typed the 20 communes the operator page does not name and resolved Smârdan's `needs check`. | https://cjgalati.ro/images/stories/formulare/anexe-capitol-2.pdf |
| CJ Buzău, utilities strategy, 2026 edition — Anexa 1 (1.1) "Situația existentă privind alimentarea cu apă la data de 31.12.2025" | UAT | Replaces the 2025 edition used in the second pass; the annex is a ruled table, one row per UAT, with a "Sursa" column: `foraj`, `foraje`, `put forat`, `f.adâncime`, `izvor`, `Panza freatica`, `subteran`, or the codes `SB`/`SP`, with the borehole count and the operator. `SP` marks the surface systems the text describes (Nehoiu and Siriu, fed from the Siriu reservoir); `SB` the borehole systems (Buzău city, Râmnicu Sărat, Pogoanele). The same chapter names the UATs with no water system at all (Buda, Mărgăritești, Mihăilești, Odăile, Pardoși, Pănătău, Racovițeni, Rușețu, Scorțoasa, Scutelnici) and the seven that sent no data (Brădeanu, Brăești, Cochirleanca, Colți, Lopătari, Țintești, Ziduri). 43 Buzău units typed from it. | https://cjbuzau.ro/wp-content/uploads/2026/11/Strategie-forma-actulizata.pdf |
| CJ Vrancea, "Serviciul public de exploatare a sistemelor rurale de alimentare cu apă Vrancea" | county rural service | "şaptesprezece sisteme de alimentare cu apă: Boloteşti, Năneşti (Călieni), Cândeşti, Cârligele, Ciorăşti, Câmpuri, Dumbrăveni, Goleşti, Gura Caliţei, Jariştea, Măicăneşti, Gugeşti (Oreavu), Rugineşti, Străoane, Suraia, Tătăranu, Vulturu" and "Sistemele de alimentare cu apă cuprind: foraje – 39", 35 localities, 58,440 inhabitants. Utility-level groundwater for the seven of those communes that were still empty. | https://cjvrancea.ro/serviciul-public-exploatare-sistemelor-rurale-de-alimentare-cu-apa-vrancea/ |

### Earlier passes

| Document | Unit | What it gives | URL |
|---|---|---|---|
| DSP Constanța, Raport județean calitatea apei potabile 2025 (40 pp.) | supply zone (ZAP) | §4 table of the 24 large zones: name, coordinates, "Localități și comune din cadrul ZAP", population, volume and "Sursa". Then 75 small zones with "Sursa de apă: adâncime …". Annex: 24 large + 144 small zones with COMUNA, SAT and distributor | https://dspct.ro/storage/uploads/articles/69faffed6e4ed.pdf |
| DSP Constanța, county report 2020 | locality | (A) one surface locality (Cernavodă), (B) eight mixed supply zones, (C) "celelalte localități urbane … precum și marea majoritate a localităților rurale" on deep boreholes | https://vechi.dspct.ro/wp-content/uploads/2021/08/RAPORT-JUDETEAN-APA-POTABILA-2020.pdf |
| RAJA S.A. Constanța, "Activități" | operator | "93% din apa furnizată beneficiarilor este extrasă din subteran"; 129 deep sources, 501 wells, four surface sources in the whole company | https://rajac.ro/activitati/ |
| DJM Constanța, starea mediului 2024, cap. II.1–II.2 | operator | "365 foraje și 2 surse de apă de suprafaţă, respectiv sursa Galeşu … şi Dealul Vifor" | https://djmct.anmap.gov.ro/wp-content/uploads/sites/27/2025/08/2024-Capitolul-II.1-si-II.2-Apa.pdf |
| DSP Tulcea, Raport județean 2025 and 2024 | supply zone | Large zones ("2 ZAP MARI – apă de profunzime, 1 ZAP MARE – apă de suprafață"; 2024 names them: "TULCEA-apa de suprafata (fluviul Dunarea); MĂCIN- apa de profunzime; BABADAG-apa de profunzime") and ~65 small zones with "Sursa de apă: profunzime – foraje captate" or "suprafață – uzină de apă – Dunăre" | https://dspjtulcea.ro/wp-content/uploads/2026/02/RAPORT-JUDETEAN-APA-POTABILA-2025_compressed.pdf |
| DSP Galați, Raport județean 2025 | supply zone | "Sursa de apă ZAP Mari: Amestec (apă de suprafață- Dunăre + apă de profunzime- Vadu Roșca-Salcia)" and the five zones with a non-compliance | https://dsp-galati.ro/wp-content/uploads/2026/01/Raport-judetean-calitate-apa-potabila-Galati-2025-1.pdf |
| APA CANAL S.A. Galați, "Rețeaua de apă" | UAT | "În restul judeţului … alimentarea cu apă este furnizată exclusiv din surse de adâncime (foraje și drenuri)" plus the list of the 40 towns and communes concerned | https://www.apa-canal.ro/uat-galati/reteaua-de-apa |
| Primăria Galați, PUG, memoriu general rev. 05 (2025) | city | "Principala sursă de apa pentru municipiul Galaţi este fluviul Dunărea, furnizând aproximativ 73% din necesarul de apă" | https://djmgl.anmap.gov.ro/wp-content/uploads/sites/35/2026/01/251207_Memoriu-PUG-Galati_AN-_REV05-semnat.pdf |
| DSP Vrancea, rapoarte județene (2025) | supply zone | "Sursa de apă ZAP Mari: apă de adâncime (foraje) 100%" and the source of each zone with a non-compliance (46 Vrancea units in the first pass) | https://www.dspvn.ro/index.php/informatii-utile/calitatea-apei-in-vrancea/ |
| DSP Brăila, Calitatea apei potabile 2024 | supply zone | 3 large zones: "ZAP Braila - Apa de suprafata din fluviul Dunarea", "ZAP Gropeni – Apa de suprafata din fluviul Dunarea", "ZAP Insuratei – Apa de profunzime (puturi forate)"; 241,971 of 247,448 consumers in the three | https://dspbr.ro/wp-content/uploads/2020/07/Raport-al-calitatii-apei-potabile-2024.pdf |
| DSP Tulcea, water-safety plan Măcin | system | "apa de suprafata: Fl. Dunarea, brat Macin … priza … aflata in conservare" + "apa subterana: 7 foraje functionale" | https://dspjtulcea.ro/wp-content/uploads/2024/11/PLAN-DE-SIGURANTA-A-APEI-PENTRU-SISTEMUL-DE-APROVIZIONARE-CU-APA-MACIN.pdf |

### Rows filled from a whole-county register

Rows whose `notes` start with `region-wide:` (262 of the 325) come from a register or county
document read at county level, not from a single municipality page:

- `region-wide: DSP Constanța ZAP register 2025` — 65 rows;
- `region-wide: DSP Tulcea ZAP register 2025/2024` — 39 rows;
- `region-wide: CJ Buzău utilities strategy` — 61 rows (18 from the 2025 edition, 43 from the
  2026 edition's annex);
- `region-wide: CJ Brăila utilities strategy 2020-2026` — 38 rows;
- `region-wide: Galați water master plan, ZAA sheets` — 21 rows;
- `region-wide: DSP Vrancea/Brăila …` — the first pass's 49 rows.

### Utility-level rows

98 rows carry `utility-level` in `notes` (47 of them `confidence=low`):

- **Brăila, 38 rows**: the county strategy names the commune as served by a zonal or regional
  system; there is no commune-level statement.
- **Galați, 41 rows**: the operator's single sentence covers the whole area outside Galați city
  and names the unit (the 38 of the second pass plus three more).
- **Vrancea, 7 rows**: the county rural water service names the system.
- **Constanța, 9 rows and Lumina**: RAJA's inventory plus the county report's list of the
  surface/mixed zones.
- **Buzău, Pătârlagele, Ceatalchioi, Cernătești, Chiojdu** (second pass).

### Communes with a share above half

Only two rows use a majority share:

- **Galați city** — "aproximativ 73% din necesarul de apă" from the Danube → `Surface water`;
- **Constanța city** — five zones, two mixed (Galeșu + Cișmea I) and three borehole-only; no
  kind reaches half → `Mixed`.

## Method and caveats

- **Brăila.** The 2020 strategy is the source of the *situation it describes*: the communes it
  places on the Brăila or Gropeni systems (Danube) are `Surface water`, the communes it lists
  under "sisteme proprii … sursa subterana" are `Groundwater`, and the two it says have no
  centralised system (Ciocile, Dudești) are `Groundwater` from household wells. The same
  strategy *plans* to connect the west, south-east and south-west systems to the Gropeni
  regional system; if that work has since been done those communes now drink Danube water.
  `notes` say so. Bordei Verde is listed both as served by Gropeni and as a system to be
  connected — the served list was used. Vădeni has its own borehole system for the commune
  seat (about 87% of the inhabitants) while two of its villages are on the Brăila system.
- **Buzău.** The 2026 annex gives a source for nearly every UAT. Where the cell is a word
  (`foraj`, `put forat`, `f.adâncime`, `izvor`, `Panza freatica`, `subteran`) the row is
  `medium`; where it is only the code `SB`/`SP` the row is `low` and `notes` explain how the
  code was read (the text describes the `SP` systems Nehoiu and Siriu as fed from the Siriu
  reservoir, and the `SB` systems Buzău and Râmnicu Sărat as borehole fronts). UATs the same
  strategy lists as having no water system stay `no source found`.
- **Galați.** The master-plan sheets are from 2012, older than the operator page; where they
  overlap they agree (all "Subterana"). Smârdan's `needs check` was resolved by its sheet
  ("Subterana 4 foraje 150 m"), which agrees with the operator's deep-water list; the 2025 PUG
  statement that it is fed from the city network is the conflicting document.
- **Vrancea.** The seven rows from the county rural service are `low` / `utility-level`: the
  page lists the systems and counts 39 boreholes for all of them, but names no commune.
- **Tulcea / Constanța.** As in the second pass: large zones take the source the report's own
  table gives; small zones take the "Sursa de apă: adâncime …" line of the non-compliance entry.
- **Ovidiu and Eforie** remain `needs check`: two zones of different kinds and no volume split.
- **Făurei** is a new `needs check`: the strategy says the town has had "un sistem centralizat
  de alimentare cu apa potabila, datand din anul 1940" but does not say where its water comes
  from, while the same document shows a treated-water main Ianca–Făurei from the Danube-fed
  Gropeni system and plans to supply the town from it.
- No `Mixed` value was written from a mere "we use both kinds"; the nine `Mixed` rows either
  have a zone explicitly called "amestec" by the report (Constanța city, Cumpăna, Agigea,
  Năvodari, Lumina, Techirghiol, Corbu, Pătârlagele) or, for Constanța city, a volume split
  with no kind above half.

## What was not searched

62 units are `no source found`:

| County | units | why |
|---|---|---|
| Buzău | 22 | the 2026 annex gives no source for them: 10 UATs have no water system at all (Buda, Mărgăritești, Mihăilești, Odăile, Pardoși, Pănătău, Racovițeni, Scorțoasa, Scutelnici, and Cătina whose network is out of use — Cătina is typed from its village rows), 7 sent no data (Brădeanu, Brăești, Cochirleanca, Colți, Lopătari, Țintești, Ziduri), and the rest only say "Serv apa" without a kind (Berca, Pârscov, Glodeanu-Siliștea, Gura Teghii, Bisoca, Boldu, Bozioru, Cilibia) |
| Vrancea | 20 | the DSP report names no zone of these communes, the county master-plan page is empty and its file 404s, and no PSA summary exists for them |
| Tulcea | 12 | Danube-delta communes and Isaccea/Niculițel/Luncavița/Carcaliu, whose zones are not described (Isaccea, Niculițel, Luncavița, Sulina, Carcaliu, Mahmudia, Ceamurlia de Jos, Chilia Veche, Grindu, Crișan, Maliuc, C.A. Rosetti) |
| Constanța | 3 | Bărăganu, Saraiu and Vulturu run their own water service and publish no source |
| Galați | 3 | Drăgușeni (master plan: works stopped at 85%), Costache Negri and Suhurlui (no ZAA sheet in the master plan; the Suhurlui village named in Rediu's sheet is not shown to be this commune) |
| Brăila | 2 | Bărăganul (not mentioned in any of the strategy's lists) and Mărașu (only a *proposed* Danube system is described, not a working one) |

Searched and rejected across the passes: `raja.ro`, `raja-canal.ro`, `apagalati.ro`,
`apaconstanta.ro`, `apatumcea.ro`, `dspgalati.ro`, `dsp-tulcea.ro`, `dsptulcea.ro`,
`apavrancea.ro`/`cavrancea.ro` (no DNS), `cjvrancea.ro` master-plan file (HTML 404),
`dspneamt.ro`, the INSP site (JS challenge), `web.archive.org` (services offline during the
second pass), and the ADI Brăila 2021-2025 strategy (scanned, no text layer).

## Reuse terms

`data/search/RO/reuse.csv` records 49 sources (the whole country, shared with the other
Romanian regions). Of the 325 found rows:

| Reuse | found rows |
|---|---|
| `not stated` | 271 |
| `not allowed` | 54 |

`not allowed` sources: **RAJA S.A. Constanța** ("Copyright © 2026, Raja Constanta. All Rights
Reserved"), **APA CANAL S.A. Galați**, **Primăria Galați PUG** (published on the ANPM county
site, "Toate drepturile rezervate") and **Compania de Apă S.A. Buzău** ("© 2026 Toate
drepturile rezervate"). The new county-council documents are `not stated`: their footers carry
a copyright line only and none grants or forbids reuse. Every row stays in the file; the
maintainer decides what goes into the public release.

## Rows from earlier passes (unchanged)

The 216 rows the second pass wrote and the 53 of the first pass were not touched. The four
first-pass surface-water rows whose report entry names the stream (Dumitrești "pârâul Motnău",
Chiojdeni "pârâul Tulburea", Negrilești "pârâul Roșchila", Nistorești) are in the water-body
queue and can be picked up there rather than in this file.

## Found rows re-checked after writing

Each URL was opened again and the quote compared with the page/PDF text — four new rows and one
from an earlier pass:

1. **Oraş Ianca (43331)** — CJ Brăila strategy, ch. 2.1.1.2: "prin Sistemul Regional Gropeni se
   preleveaza apa tratata … pentru orasul Ianca cu si un numar de 17 comune", and "sursa de apa:
   priza de mal … pe bratul Calia, fluviul Dunarea, in zona localitatii Gropeni" → Surface
   water ✔
2. **Verneşti (50102)** — CJ Buzău 2026 annex, row "VERNEȘTI | SB | C.A.Buzău" → Groundwater
   (code `SB`, the underground systems) ✔
3. **Matca (76692)** — Galați master plan, sheet "Comuna Matca, Cod ZAA 002 / Sate: Matca",
   source line "Sursa: … Tip … Subterana" → Groundwater ✔
4. **Vulturu (178821)** — CJ Vrancea rural-water page: "şaptesprezece sisteme de alimentare cu
   apă: … Vulturu" and "Sistemele de alimentare cu apă cuprind: foraje – 39" → Groundwater ✔
5. **Municipiul Constanţa (60419, second pass)** — DSP Constanța 2025, §4: "ZAA NR.1 - ZONA 1
   CONSTANŢA … Sursa Galeșu - apă suprafață + Sursa Cișmea I - apă subteran" → Mixed ✔

## Merge warnings

- `population` is the GISCO `POP_2021` value, higher than the 2021 census for the region.
- Municipality names carry the GISCO prefix (`Municipiul …`, `Oraş …`), as in
  `lau_2021_list.csv`.
- 262 rows start with `region-wide:`, so the map will hatch them.
- 38 Brăila rows, 21 Galați rows and 7 Vrancea rows are utility-level statements about a
  system, not about the commune; `notes` say which.
- The Brăila rows rest on a 2020 document that also plans the connection of the drilled-well
  systems to the Danube-fed regional system, and the Galați master-plan sheets are from 2012 —
  both are the newest per-commune statements found.
- The Buzău rows that rest only on the annex's `SB` code are `confidence=low`; the code's
  meaning is explained in `notes`.
- Place-name collisions inside the region (`Mihail Kogălniceanu` in Constanța and in Tulcea,
  `Băneasa` in Constanța and in Galați, `Independența` in both, `Cuza Vodă` in both,
  `Râmnicelu` twice in Brăila/Buzău, `Siliștea` in Constanța and Brăila, `Vulturu` in Constanța
  and Vrancea, `Frecăței` in Brăila and Tulcea, `C.A. Rosetti` in Tulcea and Buzău) were
  resolved on `lau_id`, never on the name.
- The file adds nothing outside `data/search/`.

## Follow-up, 2026-12-22: ANAR drinking-water protection zones

14 `not searched (time box)` rows were typed (41,497 people): **13 Groundwater**, **1 Surface water**, all
`low` confidence, notes starting `region-wide: ANAR drinking-water protection zones`. Script and rule:
`python data/search/RO/apply_anar_intakes.py RO_RO22 <LAU_RG_01M_2021_4326.shp>`, described in `RO_RO12_README.md`
(follow-up section) and `RO/leads.md`. In short: a unit is typed when every public drinking-water protection zone whose
name contains the unit's name, and which lies in it, is of one kind (EU code GW = groundwater, RW/LW = surface); private,
industrial and institutional intakes are dropped first. Agreement with the Romanian rows already typed from other sources
is 92%; the misses are mostly suburban communes that also take a city's surface water.

Largest typed: Berca, Câmpineanca, Milcovul, Glodeanu-Siliştea (Groundwater); Soveja (Surface water).
Rechecked against the freshly downloaded layer (code and name): Berca (ROAB05GW00234), Câmpineanca (ROAB10GW00109), Milcovul (ROAB10GW00113), Glodeanu-Siliştea (ROAB05GW00252), Gologanu (ROAB10GW00119).

After this pass: found 339 (2,617,787 people), needs check 3,
no source found 48 (141,985 people), of which 33 still `not searched (time box)`.
