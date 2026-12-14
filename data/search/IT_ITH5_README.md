# Emilia-Romagna (ITH5) — main drinking-water source per comune

Output: `data/search/IT_ITH5.csv` — **328 rows**, one per GISCO LAU 2021 unit of the
Emilia-Romagna provinces (033 Piacenza, 034 Parma, 035 Reggio Emilia, 036 Modena,
037 Bologna, 038 Ferrara, 039 Ravenna, 040 Forlì-Cesena, 099 Rimini), total population
**4,445,549** (`POP_2021`).
The list is `data/search/IT_ITH5/municipalities.csv`; the generator is
`data/search/IT_ITH5/make_csv.py`.

## Counts

| Status | Rows | Population |
|---|---|---|
| found | 328 | 4,445,549 |
| needs check | 0 | 0 |
| no source found | 0 | 0 |
| **total** | **328** | **4,445,549** |

| `found_category` | Rows | Population |
|---|---|---|
| Groundwater | 240 | 2,610,592 |
| Surface water | 76 | 1,345,312 |
| Mixed | 12 | 489,645 |

| Confidence | Rows |
|---|---|
| high | 0 |
| medium | 1 (Bologna) |
| low | 327 |

By province (`found` rows, category):

| Province | Comuni | Groundwater | Mixed | Surface water |
|---|---|---|---|---|
| Piacenza | 46 | 46 | 0 | 0 |
| Parma | 44 | 44 | 0 | 0 |
| Reggio Emilia | 42 | 42 | 0 | 0 |
| Modena | 47 | 47 | 0 | 0 |
| Bologna | 55 | 54 | 1 | 0 |
| Ferrara | 21 | 0 | 11 | 10 |
| Ravenna | 18 | 0 | 0 | 18 |
| Forlì-Cesena | 30 | 0 | 0 | 30 |
| Rimini | 25 | 7 | 0 | 18 |

## The single most important result

The regional ISTAT figure used today (`data/places_it_average_communes.csv`) applies
"groundwater 66%, surface water 34%" to **every** Emilia-Romagna comune. That is wrong
for the Romagna: Romagna Acque — Società delle Fonti, the wholesale supplier for Ravenna,
Forlì-Cesena and Rimini, takes the great majority of that water from the **Ridracoli
reservoir** on the Bidente and from the Lamone, the Reno and the Emiliano-Romagnolo canal
(Po water). Those **76 comuni (1.35 M people)** are `Surface water`, and the 11 CADF
comuni of the low Ferrarese are close to half-and-half (`Mixed`). In the Po plain
(Piacenza, Parma, Reggio Emilia, Modena, Bologna) groundwater is 60–95% of the volume.

## What the evidence is, and what it is not

There is **no open per-comune table of the drinking-water source** in Emilia-Romagna as
far as this search reached. Every row therefore rests on a statement about the water
**supplied in a sub-ambito (ATO) or by an operator (gestore)**, and is `confidence=low`
with "utility-level" or "ATO-level" in `notes`, except Bologna (city-level, `medium`).

| Area | Rows | What the source says | Category |
|---|---|---|---|
| Piacenza (ATO 1, IRETI) | 46 | 2012: "83% from the aquifer, 8% from surface water and 9% from springs" | Groundwater |
| Parma (ATO 2, IRETI / Emiliambiente / Montagna 2000) | 44 | 2014: IRETI 92% aquifer, 5% surface, 3% springs; Emiliambiente "almost exclusively from the aquifer"; Montagna 2000 74% springs | Groundwater |
| Reggio Emilia (ATO 3, IRETI → ARCA) | 42 | "81% wells, 8% springs, 11% surface" | Groundwater |
| Modena (ATO 4, HERAcquaModena / Aimag / Sorgeaqua / Riolunato) | 47 | "in the plain aquifer intakes, in the mountain mainly mountain springs" | Groundwater |
| Bologna, 54 comuni (ATO 5, Hera / Sorgeaqua) | 54 | 2006: 55% aquifer, 5% springs, 36% surface, 4% bought wholesale | Groundwater |
| Bologna city | 1 | "about 50% from the deep aquifer", the rest surface from Val di Setta | Mixed (`medium`) |
| Ferrara, Hera's 10 comuni | 10 | "85% Pontelagoscuro (Po), 12% Stellata, 3% other" | Surface water |
| Ferrara, CADF's 11 comuni | 11 | "49% deep groundwater at Ro, 51% surface water from the Po at Serravalle" | Mixed |
| Ravenna (18, Hera + Romagna Acque) | 18 | NIP on the Lamone/Reno/CER, Standiana on the CER; only a few wells at Lugo and Cotignola | Surface water |
| Forlì-Cesena (30, Hera + Romagna Acque) | 30 | May 2024 deliveries: 86.33% Ridracoli, 13.67% local sources | Surface water |
| Rimini, 18 plain/coast comuni (Hera + Romagna Acque) | 18 | May 2024 deliveries: 56.20% Ridracoli, 43.80% local sources | Surface water |
| Rimini, 7 Alta Valmarecchia comuni | 7 | The sub-ambito's own sources: sub-riverbed wells 0.89 Mm³/yr, springs 1.29 Mm³/yr, surface diversions of the Senatello "about one third of the volume" | Groundwater |

Two judgement calls worth flagging:

- **Ferrara, CADF (11 comuni).** CADF's site gives 49% groundwater / 51% surface; its
  2025 integrated report gives the reverse (53% / 47%). The split is within a couple of
  points of half in both documents, so `Mixed` is used rather than picking a side.
- **Rimini (18 comuni).** Surface water rests on 56.20% of the wholesale volume coming
  from Ridracoli. The margin over 50% is thin and the other 43.80% is largely the
  Marecchia and Conca well fields; a reviewer who prefers `Mixed` here is not
  contradicted by the source, which is why the figure is in `evidence`.

## Main datasets and pages

| Source | URL | What it gives |
|---|---|---|
| ATERSIR, Piano d'Ambito SII — Sub Ambito Piacenza | https://atersir.it/sites/default/files/2024-05/ALLEGATO%201_PDA_AGGIORNATO_PC_compressed.pdf | 2012 volumes by source for the sub-ambito (83% aquifer / 8% surface / 9% springs) |
| ATERSIR, Piano d'Ambito SII — Sub Ambito Parma (Agg. 2019) | https://atersir.it/sites/default/files/2024-04/PDA%20Parma.pdf | 2014 volumes by gestore and by source |
| ATERSIR, Piano d'Ambito SII — Sub Ambito Reggio Emilia | https://atersir.it/sites/default/files/2024-04/PDA_REGGIO%20EMILIA.pdf | 81% wells / 8% springs / 11% surface; the two surface intakes |
| ATERSIR, Piano d'Ambito SII — ATO 4 Modena, Allegato 5 | https://atersir.it/sites/default/files/2024-04/Allegato_5.pdf | Plain = well fields, mountain = springs; per-gestore well volumes |
| ATERSIR, Piano d'Ambito SII — ex ATO 5 Bologna (2008) | https://atersir.it/sites/default/files/2024-04/1-Relazione%20PdA.pdf | 2005-2006 abstraction by source (55% aquifer, 5% springs, 36% surface) |
| ATERSIR, Piano d'Ambito SII — Sub Ambito Rimini, Parte A-I | https://www.atersir.it/sites/default/files/2024-05/atti-documenti/PA_PARTE%20A-I.pdf | Alta Valmarecchia sources: sub-riverbed wells, springs, Senatello diversion; Romagna Acque as wholesale supplier of 59 comuni |
| Romagna Acque, Fonti idriche: Ravenna | https://www.romagnacque.it/fonti-idriche/ravenna/ | Standiana (CER/Po), NIP (Lamone, Reno, CER), few wells at Cotignola and Lugo |
| Romagna Acque, Fonti idriche: Forlì-Cesena | https://www.romagnacque.it/fonti-idriche/forli-cesena/ | Ridracoli "satisfies 50% of Romagna's water demand"; local groundwater 10% (not used for a row) |
| Romagna Acque, Fonti idriche: Rimini | https://www.romagnacque.it/fonti-idriche/rimini/ | Marecchia and Conca conoids, Conca dam, ~90 wells in 13 water centres (not used for a row) |
| Romagna Acque, Acqua: distribuzione | https://www.romagnacque.it/acqua/distribuzione/ | Monthly wholesale deliveries per province, Ridracoli vs local sources (May 2024) |
| CADF, Il territorio | https://www.cadf.it/il-territorio | "49% deep groundwater at Ro, 51% surface water from the Po"; the 11 comuni |
| Comune di Bologna, L'acqua di Bologna (guida) | https://www.comune.bologna.it/myportal/C_A944/api/content/download?id=65eabfdf01e00400990e4b11 | "about 50% from the deep aquifer"; Val di Setta surface water |
| Regione Emilia-Romagna, Bilanci idrici anno 2021, Allegato 2.1 | https://ambiente.regione.emilia-romagna.it/it/acque/consultazione/norme/normativa-regionale/attuazione-della-direttiva-2000-60-ce-contributo-della-regione-emilia-romagna-ai-fini-dellaggiornamento-del-quadro-conoscitivo-di-riferimento-per-il-riesame-dei-piani-di-gestione-distrettuali-2021-2027/allegato2-1-aggiornamento-dati-esigenze-consumi-dispon-idriche_d.pdf/@@download/file/Allegato2.1%20Aggiornamento%20dati%20esigenze%20consumi%20%20dispon%20idriche_D.pdf | Per-gestore drinking-water intake register (Tab. 4.2: Sorgea 11 wells, Aimag 42 wells, Riolunato 9 springs…) and the provincial abstraction split (Tab. 4.7) — the latter is **not** used in any row |
| Il Resto del Carlino, 31/07/2026 (interview with Hera's Ferrara water manager) | https://www.ilrestodelcarlino.it/ferrara/cronaca/zattera-contro-la-siccita-piattaforma-274f1764 | Ferrara: "almost exclusively from the Po", 85% Pontelagoscuro / 12% Stellata / 3% other |

## Regional figures (README only, never in the rows)

- **ISTAT Censimento delle acque 2020, table 3** (already used by `scripts/build_it_average.py`):
  Emilia-Romagna abstracts **66% groundwater (springs and wells), 34% surface water, 0%
  sea** for drinking water. This is the current `value_type=average` for all 328 comuni.
- **Regione Emilia-Romagna, Bilanci idrici anno 2021, Tabella 4.7** (abstraction 2018, Mm³/yr
  by province): Piacenza 2.37 surface / 4.31 springs / 25.49 wells; Parma 2.84 / 12.17 /
  48.20; Reggio Emilia 4.70 / 2.62 / 42.49; Modena 2.30 / 4.03 / 67.35; Bologna 47.59 /
  2.90 / 51.94; Ferrara 49.80 / 0.00 / 21.32; Ravenna 7.28 / 0.001 / 1.62; Forlì-Cesena
  54.68 / 3.75 / 6.25; Rimini 0.57 / 2.67 / 22.69. These are **abstraction by location of
  the intake**, not supply: Romagna Acque's Ridracoli water is counted in Forlì-Cesena but
  delivered to Ravenna and Rimini, so the provincial table must not be read as a supply
  split. It is therefore not used in any row.
- **Tabella 4.1** of the same document: Aimag 14 comuni (MO), CADF 12 (FE, 2018),
  Emiliambiente 11 (PR), Hera 161 (MO, BO, FE, RA, FC, RN), IRETI 105 (PC, PR, RE),
  Montagna 2000 14 (PR), Sorgea 3 (MO) + 2 (BO), plus Toano, Maiolo and Riolunato as
  single-comune operators. This is what the "operator of this comune" notes are built on.

## What was not searched

- **No per-comune register was harvested.** The obvious next step (as in Lombardy) is the
  operators' per-comune water-quality pages and "piani di sicurezza dell'acqua": Hera's
  per-comune reports, IRETI's per-comune quality pages, Romagna Acque's delivery-point
  quality database, Aimag, CADF (which already publishes a per-comune quality page) and
  Sorgeaqua. That is where a `high`/`medium` per-comune file would come from.
- **The ~200 PSA / "Piano di sicurezza dell'acqua" PDFs** published comune by comune by
  some operators were not fetched.
- **No municipality site was opened** for the 328 comuni (the time box was spent on the
  datasets); the 20 most populous comuni are covered by the ATO/operator statement of
  their area, not by their own site. Bologna is the only city with a city-level source.
- **ARERA** publishes operator performance, not source type; not usable.
- **ARPAE Emilia-Romagna** publishes monitoring networks, groundwater bodies and drinking
  water *quality* per comune, but no source-type register was found in its open data.
- **`dati.emilia-romagna.it` / minERva** has spring and well *geological* layers
  ("Sorgenti e unità geologiche sede di acquiferi"), not the supply links.
- The **Gruppo Hera website (gruppohera.it) blocks non-browser clients** (AWS WAF, HTTP 405),
  so Hera's own sustainability report and its Bologna press release could not be opened and
  are not cited. Hera's share data were replaced by the ATO plans and by the CADF/Romagna
  Acque/Comune di Bologna pages above.

## Re-checked rows

Five random `found` rows were re-opened after the file was written and checked against
the page/PDF in `source_url` (URL loads, quote present, category follows from the quote):

| Row | Source opened | Result |
|---|---|---|
| 040014 Galeata | https://www.romagnacque.it/acqua/distribuzione/ | "3.050.985 (mc) … 86,33 (%)" present; Surface water ✓ |
| 036023 Modena | https://atersir.it/sites/default/files/2024-04/Allegato_5.pdf | "in prevalenza sorgenti montane" and "rispettivamente sorgenti e pozzi acquedottistici captanti la falda" present; Groundwater ✓ |
| 038019 Portomaggiore | Il Resto del Carlino article | "l'85% dalla centrale di potabilizzazione di Pontelagoscuro. Il 12% … e il 3% da altre fonti" present; Surface water ✓ |
| 038008 Ferrara | Il Resto del Carlino article | same statement; Surface water ✓ |
| 035042 Vetto | https://atersir.it/sites/default/files/2024-04/PDA_REGGIO%20EMILIA.pdf | "l'81% del totale di acque utilizzate", "l'8%", "due punti di derivazione … Torrente Enza … Cerezzola" present; Groundwater ✓ |

Two more were checked because their quotes are the most consequential: 037006 Bologna
("Proviene per circa un 50 % dalla falda profonda"; "Un dosato mix di acqua di falde
profonde e acque di superficie alimentano l'acquedotto cittadino"; Mixed ✓) and every
Rimini Alta Valmarecchia row ("forniscono circa un terzo del volume prelevato";
Groundwater ✓). All 12 distinct `source_url` values in the file returned HTTP 200.

## Merge warnings

- **327 of 328 rows are utility-level or ATO-level** (`confidence=low`). They say what the
  operator distributes in its sub-ambito, not what a measurement for that comune says. If
  the merge prefers the labelled regional average over these, the whole file can be
  treated as `low`; the information added is *which* system supplies each comune and,
  crucially, that the Romagna is surface-water country while the Po plain is groundwater.
- **The 76 `Surface water` rows are the real gain** and they disagree with the regional
  average. They are the rows to check first if any of this is promoted to `original`.
- **Operator ≠ comune.** Aimag's 14 comuni, Sorgeaqua's 5, CADF's 11 and Hera's 10 Ferrara
  comuni come from the ATERSIR pages and the Regione Table 4.1; the Modena mountain
  operators (Riolunato, and Maiolo in Rimini) run their own systems. Where a comune changes
  operator (Reggio Emilia passed from IRETI to ARCA in 2024; HERAcquaModena took over
  29 Modena comuni on 1 July 2025) the row names the operator as of the latest ATERSIR
  document, not of the plan's data year.
- **Bologna is inconsistent by design**: the city is `Mixed` from its own guide
  (`medium`), while the other 54 comuni are `Groundwater` from the 2006 ATO total. The
  2018 regional balance puts the province at 50.7% wells / 46.5% surface / 2.8% springs,
  so the whole-province margin has narrowed since 2006; the ATO-level row should not be
  read as a strong claim.
- **Rimini** is `Surface water` on a 56.2% / 43.8% split. Thin.
- **`current_category` / `current_value_type`** are left blank; this file contains no
  averages (the ISTAT regional split is described above for the maintainer to apply).
- **Population** is GISCO `POP_2021` for every row; no blanks. **IDs** are GISCO LAU 2021
  with leading zeros (033001 … 099023); 328 unique, all in `lau_2021_list.csv`.
- The 2021 LAU list has 328 comuni; several ATO documents still use the pre-merger names
  (44 comuni in Reggio Emilia, "Castelnovo Rangone", "Prignano", "Marano", "Pavullo").
  Rows use the LAU 2021 names.
