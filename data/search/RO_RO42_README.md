# Romania — Vest (RO42): drinking-water source search

Counties: Arad, Caraș-Severin, Hunedoara, Timiș. Output: `data/search/RO_RO42.csv`,
one row per GISCO LAU 2021 unit (323 rows).

## Municipality list

NUTS 2 `RO42` is NUTS codes RO421–RO424. The Romanian `LAU_ID`s are SIRUTA codes and do
**not** encode the county, so the list was built by a spatial join
(`RO_RO42/build_municipalities.py`):

- GISCO NUTS 2021 level 3 GeoJSON (RO421 Arad, RO422 Caraș-Severin, RO423 Hunedoara,
  RO424 Timiș) — <https://gisco-services.ec.europa.eu/distribution/v2/nuts/nuts-2021-files.html>;
- each GISCO LAU 2021 polygon (`data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp`) assigned to a
  county by its representative point.

**323 LAU units, 1,987,056 people** (GISCO `POP_2021`): Arad 78, Caraș-Severin 77,
Hunedoara 69, Timiș 99. These are the real numbers of municipii + orașe + comune in the four
counties, so the brief's "about 400 communes" is too high. There is no
`data/search/units/RO.csv`, so every LAU unit was searched as its own unit.

## Counts

| Status | Rows | Population |
|---|---|---|
| found | 172 | 1,602,544 (80.6%) |
| needs check | 1 | 3,450 |
| no source found | 150 | 381,062 |

Category (found rows): **Groundwater 113**, **Surface water 58**, **Mixed 1**.
Confidence: medium 115, low 57.

Per county (found / needs check / no source found):

| County | found | needs check | no source found | sourced population |
|---|---|---|---|---|
| Arad | 78 | 0 | 0 | 467,718 (100%) |
| Timiș | 41 | 0 | 58 | 591,971 (78%) |
| Hunedoara | 29 | 1 | 39 | 367,521 (82%) |
| Caraș-Severin | 24 | 0 | 53 | 175,334 (56%) |

## Datasets and documents used

1. **Master Plan județul Arad, revised 2023 (ADIAC Arad)** —
   <https://adiac-arad.com/wp-content/uploads/2023/05/MP-2023.pdf>
   Chapter 2.1.8 states the county's supply is mostly groundwater ("Alimentarea cu apă a
   populației județului Arad este asigurată în majoritate din subteran") and that the county has
   only four surface intakes for public supply (Sebiș/Dezna, Hălmăgel/Valea Sărbilor, Căsoaia).
   Chapter 2.9.1 lists all 31 microsystems with the localities they serve, and 2.9.1.1–2.9.1.13
   describe the intake of each: the Arad zonal system (105 boreholes, 80–125 m), Chișineu-Criș
   (9 boreholes), Pecica (5 wells), Lipova (10 boreholes), Nădlac (10 wells), Vinga (2),
   Secusigiu (6), Șagu (2), Mănăștur (2), Moneasa (498 m borehole + Grota spring), Sebiș
   (Valea Deznei river intake). **All 78 Arad rows come from this document**: 32 with their own
   microsystem description (medium) and 46 with the county statement only (low).

2. **DSP Timiș, county drinking-water report 2024** —
   <https://dsptimis.ro/public/data_files/media/raport-sanatate-populatie/2025/202502271106-Raport%20apa%20potabila%20jud%20Timis%202024-27-02-2025.docx>
   210 supply zones (16 large, 194 small), each non-conformity block giving "ZAP afectat: ZAP_X …
   sursa de apa: profunzime" (deep groundwater) or the intake name. 26 Timiș communes are typed
   from their own zone here. The summary also splits the 16 large zones into mixed (Timișoara,
   Lugoj, Săcălaz, Giroc, Sânmihaiu Român, Moșnița Nouă, Ghiroda) and deep groundwater (the rest).

3. **DSP Timiș, county drinking-water report 2021** —
   <https://www.dsptimis.ro/info-publice-articole/data_files/content/files/raport-apa-potabila-2021-02-03-2022.pdf>
   Full descriptions of the 15 large zones with localities and source: Timișoara Nord (Bega),
   Timișoara Sud (63 boreholes), Sânnicolau Mare / Jimbolia / Buziaș / Deta / Recaș / Gătaia /
   Giarmata / Dumbrăvița (5–14 boreholes each), Lugoj ("mixtă – suprafață râul Timiș și 27 foraje
   profunzime"), and Săcălaz / Giroc / Moșnița Nouă / Sânmihaiu Român ("mixtă; alimentare cu apă
   potabilă din Timișoara").

4. **Aquatim SA, annual report 2024** — <https://www.aquatim.ro/media/1933/raport-anual-2024_ro.pdf>
   "circa 75%-80% apă din canalul Bega, iar restul din foraje de mare adâncime" for Timișoara, and
   "În restul localităților din aria de operare, apa brută provine, majoritar, din foraje" for the
   rest of the operator's area (not applied commune by commune, because the report does not name
   its 64 UATs).

5. **ABA Banat, water-quality synthesis 2025** —
   <http://banat.rowater.ro/wp-content/uploads/2026/07/Sinteza-privind-protectia-calitatii-apelor-in-Spatiul-Hidrografic-BANAT-2025.pdf>
   Describes the 32 monitored public intakes of the Banat space one by one, with the place, the
   intake type and the operator. It types 24 Caraș-Severin communes and towns (Reșița – Secu
   reservoir, Caransebeș – Zervești, Băile Herculane – Herculane reservoir, Anina – Buhui lake,
   Oțelu Roșu – Bistra Mărului, plus 19 communes with their own stream or spring intake) and
   Nădrag in Timiș. **No groundwater intake of a Caraș-Severin commune is described in it.**

6. **DSP Hunedoara, county drinking-water report 2025** —
   <https://asphd.ro/wp-content/uploads/2026/03/RAPORT-JUDETEAN-CALITATEA-APEI-POTABILE-2025.pdf>
   49 supply zones (12 large, 37 small); every zone with a non-conformity gives
   "Sursa de apă: profunzime/suprafață (nume) …", and the summary counts the 12 large zones as
   "SUPRAFAȚĂ – 8, PROFUNZIME - 4". 17 Hunedoara units are typed from their own zone here (Brad and
   Crișcior – Crișul Alb; Deva, Hațeg, Simeria, Șoimuș, Vețel, Sântămăria-Orlea – Baraj Orlea;
   Hunedoara and Pui – Râul Bărbat; Buceș – Pârâu Tarnița; Rapoltu Mare – Râul Sibișel; Bucureșci –
   Crișul Alb; Certeju de Sus – Lac Făerag; Vața de Jos and Băița – wells/springs; Densuș – dren
   Râul Galbena).
7. **Consiliul Județean Hunedoara, PATJ 2025, vol. "Infrastructurile tehnice majore"** —
   <https://www.cjhunedoara.ro/documente/2025/Urbanism/PATJ%202025/1.d.%20SF%20Infrastructurile%20tehnice%20majore-2025.pdf>
   Gives the locality lists and the source of each Apa Prod zonal system: Orlea–Deva (Hațeg
   reservoir, surface), Hobița–Hunedoara (Râul Bărbat + Cinciș, surface), Brad–Crișcior (Crișul
   Alb, surface), Baniu–Dobra (Baniu spring, groundwater), Geoagiu (Folorat groundwater), plus the
   local systems Doronț–Certeju de Sus / Densuș fed from the Bocșa, Hondol and Densuș springs.
   23 Hunedoara rows.

8. **Apa Serv Valea Jiului, management plan 2022-2026** — <https://asvj.ro/fisiere/plan-management-2022-2026.pdf>
   "9 surse de suprafata: Lacul de acumulare Valea de Pesti … raurile Taia, Jiet si Polatiste" and
   "5 surse subterane". The company is the sole operator of the six Jilei-valley towns, so the six
   rows are `Surface water`, `low`, utility-level.

## What was not searched

150 units (381,062 people) are `no source found` with `notes = not searched (time box)`. The
largest:

- **Caraș-Severin (53 units, 136k):** Bocșa (18.6k), Moldova Nouă (12.8k), Oravița (12.4k) and the
  rural communes outside the ABA Banat intake list (Băuțar, Cornereva, Lăpușnicel, Sichevița,
  Teregova, Ticvaniu Mare, Vărădia…). Aquacaraș's own site lists branches but no sources; the
  county health report was not found on a reachable page.
- **Timiș (58 units, 168k):** Ghiroda, Sânandrei, Variaș, Cărpiniș, Satchinez, Cenad, Orțișoara,
  Șag and the other communes whose supply zone is not described in the DSP report (the report
  lists a zone only when it had a non-conformity) and that are not in Aquatim's 15 large zones.
- **Hunedoara (39 units, 77k):** Orăștie (21.5k, searched: the town site and local press name the
  operator SC Activitatea Goscom SA and a new treatment plant, but no page says whether the intake
  is surface or groundwater), and the 44 communes on local systems that the PATJ does not describe
  (Baia de Criș, Luncoiu de Jos, Ribița, Buceș… — the health report describes a zone only when it had a non-conformity).

## Warnings for the merge

- **`Buceș`, `Vața de Jos`, `Băița`, `Rapoltu Mare`, `Bucureșci`, `Șoimuș`, `Certeju de Sus`** are new
  from the DSP Hunedoara 2025 zone list; `Certeju de Sus` is `Surface water` (Lac Făerag) although the
  PATJ also lists local systems fed from the Bocșa/Hondol springs — the zone statement is the more
  specific one.
- **Arad is a county-level pass.** 46 of the 78 Arad rows (localities of microsystems whose own
  intake is not described: Bocsig, Gurahonț, Tăuț, Păncta, Ineu, Cermei, Șepreuș, Apateu,
  Zăbrani, Vărșand, Felnac, Săvârșin, Semlac, Birchiș, Cărand, Bârzava, Conop, Petriș…) rest on
  one sentence of the county master plan ("supplied in the majority from underground") plus its
  statement that the county has only four surface intakes. `confidence=low`, and `notes` says
  "county-level statement … not a per-commune value". The maintainer may prefer to drop them to
  `needs check`.
- **`needs check` (1 row): Ilia (Hunedoara)** — the PATJ names the commune both in the Baniu–Dobra
  system (groundwater) and as an "Ilia" sector of the Orlea–Deva system (surface).
- **Utility-level rows (6 `low`, Hunedoara):** the six Jilei-valley towns (Petroșani, Lupeni,
  Vulcan, Petrila, Aninoasa, Uricani) use Apa Serv Valea Jiului's system-wide 9-surface/5-underground
  split, not a statement about each town.
- **Network rows (4 `low`, Timiș):** Săcălaz, Giroc, Moșnița Nouă and Sânmihaiu Român are fed from
  the Timișoara network ("alimentare cu apă potabilă din Timișoara"); the category is Timișoara's
  majority kind (75–80% Bega), so it is `Surface water` at `low` confidence.
- **`Mixed` (1 row): Lugoj** — "mixtă – suprafață râul Timiș și 27 foraje profunzime", no share
  given. Under the 2026-12-10 rules this could also be `needs check`; the intake list of ABA Banat
  shows the surface intake (Uzina 2 on the Timiș) is the main one.
- **Zone-level rows:** the 26 Timiș rows typed from DSP Timiș are supply zones (ZAP), not communes;
  the ZAP name is in `notes`. Where a zone is a village, the commune is named in `notes` (Comloșu
  Mic → Comloșu Mare, Grabaț → Jamu Mare, Lugojel / Valea Lungă Română → Coșteiu). Ten other small
  ZAPs named only a village (Diniaș, Dolat, Gad, Hezeriș, Ianova, Oloșag, Pustiniș, Rovinița Mare,
  Vișag, Vucova) and were **left out** rather than guessed into a commune.
- **Dubova and Eșelnița** appear in the ABA Banat intake list but are communes of Mehedinți
  (RO413), outside this file, so their intakes are not used.
- **Population** is GISCO `POP_2021` (1.99 M for the region); the file's own total is what the
  validator reports against.
- No duplicate `lau_id`, all 323 IDs are in `data/search/lau_2021_list.csv`, all populations present.

## Rechecked rows (five random `found`)

| Municipality | Category | Source | What the page says |
|---|---|---|---|
| Oraș Pecica (Arad) | Groundwater | Master Plan Arad 2023 | "Sursa de apă este sursa subterană şi este compusă din 5 puțuri de medie adâncime (100 m)" |
| Oraș Hațeg (Hunedoara) | Surface water | PATJ Hunedoara 2025 | "pentru SZA Orlea - Deva din surse de suprafaţă (lacul de acumulare al Hidrocentralei Haţeg)"; Hațeg is in the system's locality list |
| Buceș (Hunedoara) | Surface water | DSP Hunedoara 2025 | "ZAP afectat Buceș … Sursa de apă: profunzime/suprafață (nume)… suprafață / Pârâu Tarnița" |
| Bozovici (Caraș-Severin) | Surface water | ABA Banat 2025 | "13. Acumulare Tăria (priză potabilizare Tăria – localitate Bozovici) … Tip captare: priză la lacul de acumulare Tăria." |
| Săcălaz (Timiș) | Surface water | DSP Timiș 2021 + Aquatim 2024 | "Sursa de apă: mixtă; Numele sursei: alimentare cu apă potabilă din Timișoara"; Aquatim: "circa 75%-80% apă din canalul Bega" |

All five URLs returned HTTP 200 when re-opened on 2026-12-10.

## Files

- `data/search/RO_RO42.csv` — the table (323 rows)
- `data/search/RO_RO42/municipalities.csv` — LAU list with county code and name
- `data/search/RO_RO42/build_municipalities.py` — NUTS 3 + LAU spatial join
- `data/search/RO_RO42/build_csv.py` — writes the CSV from the per-system and per-zone decision tables

Downloaded PDFs and the DOCX are not committed (git-ignored); their URLs are above.

## Follow-up, 2026-12-22: ANAR drinking-water protection zones

90 `not searched (time box)` rows were typed (248,409 people): **84 Groundwater**, **6 Surface water**, all
`low` confidence, notes starting `region-wide: ANAR drinking-water protection zones`. Script and rule:
`python data/search/RO/apply_anar_intakes.py RO_RO42 <LAU_RG_01M_2021_4326.shp>`, described in `RO_RO12_README.md`
(follow-up section) and `RO/leads.md`. In short: a unit is typed when every public drinking-water protection zone whose
name contains the unit's name, and which lies in it, is of one kind (EU code GW = groundwater, RW/LW = surface); private,
industrial and institutional intakes are dropped first. Agreement with the Romanian rows already typed from other sources
is 92%; the misses are mostly suburban communes that also take a city's surface water.

Largest typed: Oraş Bocşa, Oraş Oraviţa, Ghiroda, Sânandrei (Groundwater); Râu de Mori, Lupac, Baia de Criş, Luncaviţa (Surface water).
Rechecked against the freshly downloaded layer (code and name): Oraş Bocşa (ROAB01GW00119), Oraş Oraviţa (ROAB01GW00185), Ghiroda (ROAB01GW00061), Sânandrei (ROAB01GW00031), Variaş (ROAB01GW00012).

After this pass: found 262 (1,850,953 people), needs check 1,
no source found 60 (132,653 people), of which 59 still `not searched (time box)`.
