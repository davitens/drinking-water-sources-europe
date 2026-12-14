# Italy, Friuli-Venezia Giulia (NUTS-2 ITH4): main drinking-water source per comune

Output: `data/search/IT_ITH4.csv`, 215 rows, one per GISCO LAU 2021 unit with `LAU_ID` starting
`030` (Udine, 134), `031` (Gorizia, 25), `032` (Trieste, 6) or `093` (Pordenone, 50).
Population 1,198,753 (GISCO `POP_2021`), matching the region's ~1.20 million.

The municipality list is `data/search/IT_ITH4/municipalities.csv`; the builder is
`data/search/IT_ITH4/build_ith4.py` (it holds the operator lists and the evidence texts).

## Result

| Status | Comuni | Population |
|---|---|---|
| found | 215 | 1,198,753 |
| needs check | 0 | 0 |
| no source found | 0 | 0 |

| Category | Comuni |
|---|---|
| Groundwater | 215 |
| Surface water | 0 |
| Mixed | 0 |
| (blank) | 0 |

| Confidence | Comuni |
|---|---|
| low | 215 |
| (blank) | 0 |

**Every row is `confidence = low` and `notes` starts with "utility-level"**: the evidence is the
source mix of the operator that serves the comune, not a measurement of that comune's own intake.
That is the honest level of this pass. The categories are nevertheless well founded, because every
operator in the region abstracts 74–100% of its volume from wells and springs (see the table below),
and the regional environment agency says surface water is used "in a few cases only".

## The dataset and the statements used

No public dataset gives the source per comune for Friuli-Venezia Giulia. The regional water
authority **AUSIR** publishes, in its annual report to the Regional Council, the abstraction of
each of the region's operators split into **wells / surface intakes / springs**, with the number of
comuni each operator serves; three operators publish their own split on their own pages. All of
these were opened and read on 2026-12-10.

| Operator (comuni in this file) | Volume split used | URL | Year |
|---|---|---|---|
| CAFC S.p.A. (134, ex-province of Udine) | "il 71,6% da falda, il 26,3% da sorgenti, l'1,4% da acquisto all'ingrosso e lo 0,7% da captazione superficiale" — 98% groundwater | https://cafcspa.com/ProxyVFS.axd/,/r23016?v=18850 (landing page: https://cafcspa.com/it/21684/bilanci-di-sostenibilita) | 2025 |
| HydroGEA S.p.A. (20, ex-province of Pordenone; merged into CAFC on 1 Jan 2026) | 26 wells 9,610,529 m³, 11 surface intakes 5,283,763 m³, 72 springs 5,744,675 m³ — 74% groundwater | https://ausir.fvg.it/media/files/A00411/attachment/Rel._ex_art._14_Anno_2024.pdf (pp. 20–21) | 2024 |
| Irisacqua S.r.l. (25, whole province of Gorizia) | "L'acqua prelevata e immessa in rete proviene da falde idriche profonde"; AUSIR: 36 wells, no springs, no surface intakes — 100% groundwater | https://www.irisacqua.it/azienda/qualita-dellacqua-erogata/ | 2026 |
| AcegasApsAmga S.p.A. (6, whole province of Trieste) | "le acque sotterranee dei Pozzi dell'Isonzo e le risorgive del Sardos e del Timavo"; the Timavo is "usata soltanto come riserva"; AUSIR: 87.9% wells, 12.1% springs — groundwater | https://www.acegasapsamga.it/servizi/acqua/il-ciclo-idrico-integrato/ambito-territoriale-orientale-triestino | undated |
| LTA S.p.A. (30 FVG comuni of the ex-province of Pordenone) | "L'acqua distribuita da LTA proviene per l'80% da falde artesiane … Un altro 13% … da sorgenti, limitando al 7% le acque di origine superficiale (fiumi, torrenti) o acquistate all'ingrosso" — 93% groundwater | https://www.lta.it/da-dove-arriva-la-nostra-acqua | undated |
| Acquedotto del Carso – Kraški Vodovod (3 comuni, aqueduct only) | No own source: AUSIR states it serves Duino Aurisina, Monrupino and Sgonico "unicamente per i servizi acquedottistici" and the AcegasApsAmga page states it draws from AcegasApsAmga's main | https://ausir.fvg.it/media/files/A00411/attachment/Rel._ex_art._14_Anno_2024.pdf (p. 15) | 2024 |

### How the comuni were assigned to the operators

- **Udine (134):** the CAFC 2025 sustainability report states that the group serves 154 comuni,
  "di cui 134 dell'ex Provincia di Udine e 20 dell'ex Provincia di Pordenone"; the province has
  exactly 134 LAU units. AUSIR's 2024 list of the region's operators assigns CAFC 134 comuni.
- **Gorizia (25):** Irisacqua states it "opera sull'intera Provincia di Gorizia" and that its
  shareholders are "i 25 Comuni della Provincia di Gorizia"; the province has 25 LAU units.
- **Trieste (6):** AcegasApsAmga states it supplies "l'intera Provincia di Trieste", with direct
  management in Trieste, Muggia and San Dorligo della Valle and capture/transport/adduction also
  for Duino Aurisina, Monrupino and Sgonico; the province has 6 LAU units.
- **Pordenone (50):** LTA's own list of shareholder comuni (`https://www.lta.it/comuni-soci-1`)
  names 30 Friuli comuni of the province; the other 20 are exactly the count AUSIR gives HydroGEA
  ("20 comuni, 105.615 abitanti serviti"). The 20 are Andreis, Arba, Aviano, Barcis, Budoia, Caneva,
  Castelnovo del Friuli, Cimolais, Claut, Clauzetto, Erto e Casso, Montereale Valcellina, Pinzano al
  Tagliamento, Polcenigo, Pordenone, Roveredo in Piano, Sequals, Spilimbergo, Travesio, Vito d'Asio
  — HydroGEA's historic area (Pordenone city, the Valcellina and the Val d'Arzino).

**Population cross-check.** Summing `POP_2021` over the comuni assigned to each operator
reproduces AUSIR's own "popolazione servita al 31.12.2024" column closely, which is independent
confirmation of the assignment: HydroGEA 105,148 vs 105,615 (+0.4%), Irisacqua 136,809 vs 138,314
(+1.1%), AcegasApsAmga 229,470 vs 224,532 (−2.2%; AUSIR counts a 65%-weighted "equivalent"
population for the three comuni), CAFC 523,416 vs 517,143 (−1.2%; 2024 figures for CAFC alone).

### Regional figures (README only, never in a row)

- ARPA FVG: "In Friuli Venezia Giulia le fonti di acqua potabile sono di elevata qualità, infatti la
  maggioranza dell'acqua destinata al consumo umano proviene da fonti sotterranee, spesso profonde e
  naturalmente protette, mentre l'approvvigionamento da acque superficiali è limitato a pochi casi"
  (https://www.arpa.fvg.it/temi/temi/analisi-ambientali-laboratorio/impariamo-insieme/acque-potabili/).
- AUSIR 2024, whole ATO: 245 wells 143,899,785 m³, 45 surface intakes 6,931,726 m³, 640 springs
  36,524,120 m³ — 96.3% of the region's drinking-water abstraction is groundwater by volume.
- AUSIR's 2024 report lists six operators (the five in the table plus Acquedotto del Carso).
  Acquedotto Poiana was absorbed by CAFC on 1 July 2023 (AUSIR 2024, p. 13), Cercivento's own
  management joined CAFC on 1 January 2024, and HydroGEA merged into CAFC on 1 January 2026 (CAFC
  2025 report), so the region now has five.
- The existing `data/places_it_average_communes.csv` value for Friuli-Venezia Giulia comes from
  ISTAT's 2020 water census; it was **not** copied into any row.

## What was searched and rejected

- **ISTAT Censimento delle acque 2020** — regional only; it is the source of the regional average
  already in the map, so it adds nothing per comune.
- **ARPA FVG** — "Acque potabili", "Parametri indicatori nelle acque potabili" and "Acque a
  specifica destinazione": regional qualitative statements and per-comune *quality* maps (mean
  parameter values), never a source type. The page on surface waters designated for potabilisation
  lists river stretches, but a designated stretch is not evidence that a comune's supply is mostly
  surface water, so it was not used to type any row.
- **Regione FVG open-data catalogue** (`https://www.dati.friuliveneziagiulia.it/`) — the catalogue
  is rendered client-side and could not be queried from the command line in the time box; no
  per-comune supply dataset was confirmed or ruled out there.
- **ARERA** — operator performance and tariffs, no source type (as noted in `docs/potential_sources.md`).
- **HydroGEA's own website** — not found; `hydrogea.it` belongs to an unrelated drilling company. The
  operator is documented through AUSIR instead.
- **Municipal websites** — the home pages of Udine and Pordenone were opened; neither links to a
  page on the origin of the tap water, so the operator statement was used.

## What was not searched (time box)

Nothing: all 215 comuni are covered by an operator statement, so no row is
`no source found` / `not searched (time box)`. What was *not* done is the step below the operator:
the per-comune intake ("which well field or river feeds this village"), which no public document
found in the time box gives. That is why every row is `confidence = low` with "utility-level" in
`notes`, and why an operator's 20–26% surface share (HydroGEA, and CAFC's 0.7%) is not resolved per
comune.

## Notes for the merge

- **All 215 rows are utility-level.** A merge that treats them as municipality measurements will
  overstate precision; they are statements about the water an operator delivers in its area.
- **The 20 HydroGEA comuni** are assigned by complement (the 50 comuni of Pordenone minus LTA's 30
  shareholders, which equals AUSIR's count of 20 and its served population). The category is
  robust — HydroGEA is 74% groundwater and both other operators in the province are 93–98% — but a
  mountain comune fed by one of HydroGEA's 11 surface intakes could locally differ.
- **LTA counts.** AUSIR says LTA serves 41 comuni; LTA's shareholder table lists 42 (30 in
  Friuli-Venezia Giulia + 12 in the Veneto Orientale), so one of them is probably served without
  being a shareholder, or vice versa. Only the 30 Friuli comuni are rows here; all are named in
  LTA's table.
- **Acquedotto del Carso** runs only the distribution in Duino Aurisina, Monrupino and Sgonico and
  buys the water from AcegasApsAmga; those three rows cite AcegasApsAmga's statement and say so in
  `notes`. The same three comuni are also counted inside AcegasApsAmga's six.
- **Names.** The LAU 2021 names of four Trieste comuni are bilingual ("Duino Aurisina-Devin
  Nabrežina", "Monrupino-Repentabor", "San Dorligo della Valle-Dolina", "Sgonico-Zgonik"); they are
  kept verbatim from the LAU list.
- **The CAFC `source_url`** is a document link (`ProxyVFS.axd`); the stable landing page is
  `https://cafcspa.com/it/21684/bilanci-di-sostenibilita`. If the document link rots, the same split
  is in AUSIR 2024 (CAFC: 74 wells, 541 springs, 20 surface intakes; 99% groundwater by volume).
- No duplicate `lau_id`; every one of the 215 listed municipalities has exactly one row;
  `python data/search/validate_countries.py IT_ITH4` passes (215/215, 100% of the population).

## Five rows rechecked against the live pages (2026-12-10)

| lau_id | Comune | Category | What was confirmed |
|---|---|---|---|
| 030129 | Udine | Groundwater | CAFC Bilancio di Sostenibilità 2025, p. 12: "il 71,6% da falda, il 26,3% da sorgenti, l'1,4% da acquisto all'ingrosso e lo 0,7% da captazione superficiale"; Udine is in the CAFC area (134 comuni of the ex-province of Udine) |
| 031007 | Gorizia | Groundwater | Irisacqua "Qualità dell'acqua erogata": "L'acqua prelevata e immessa in rete proviene da falde idriche profonde"; the page states the service covers the 25 comuni of the province of Gorizia |
| 032006 | Trieste | Groundwater | AcegasApsAmga, Ambito orientale Triestino: sources are "le acque sotterranee dei Pozzi dell'Isonzo e le risorgive del Sardos e del Timavo", the Timavo "usata soltanto come riserva" |
| 093037 | Sacile | Groundwater | LTA "Da dove arriva la nostra acqua": 80% artesian aquifers, 13% springs, 7% surface or wholesale; Sacile is in LTA's shareholder table |
| 093033 | Pordenone | Groundwater | AUSIR 2024, pp. 20–21: HydroGEA 26 wells 9,610,529 m³, 11 surface intakes 5,283,763 m³, 72 springs 5,744,675 m³; Pordenone is one of HydroGEA's 20 comuni (not in LTA's shareholder list) |
