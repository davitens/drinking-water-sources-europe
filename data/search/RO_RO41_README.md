# Romania — Sud-Vest Oltenia (RO41): drinking-water source search

NUTS 2 **RO41** = the counties **Dolj (RO411), Gorj (RO412), Mehedinți (RO413), Olt (RO414)** and
**Vâlcea (RO415)**.

The municipality list was built with a spatial join: GISCO LAU 2021 representative points against
the GISCO NUTS 2021 level-2 polygon `RO41`, then the county taken from the NUTS 2021 level-3
polygons (`RO_RO41/build_municipalities.py`, `RO_RO41/add_county.py`). Result: **448 LAU units,
2,125,056 inhabitants** (POP_2021). The brief expected about 450 units and about 2.0 million, so
the join matches.

| County | Units | Population | Found | Population with a sourced value |
|---|---|---|---|---|
| Dolj (RO411) | 111 | 681,584 | 77 | 87% |
| Gorj (RO412) | 70 | 351,707 | 29 | 59% |
| Mehedinți (RO413) | 66 | 274,276 | 36 | 74% |
| Olt (RO414) | 112 | 425,595 | 112 | 100% |
| Vâlcea (RO415) | 89 | 391,894 | 15 | 48% |
| **Total** | **448** | **2,125,056** | **269** | **76%** |

## Counts

- Rows: **448** (one per LAU unit, no duplicates)
- `found`: **269**
- `needs check`: **2** (Rovinari — the DSP calls the Izvarna main "surface"; Șimnicu de Sus — springs and the Jiu named with no share)
- `no source found`: **177**, all `notes = "not searched (time box)"`
- Sourced population: **1,616,683 = 76%** of the file's population (target 80% not reached inside the time box)

| Category | high | medium | low | total |
|---|---|---|---|---|
| Groundwater | 0 | 147 | 95 | 248 |
| Surface water | 4 | 13 | 1 | 18 |
| Mixed | 0 | 3 | 0 | 3 |
| **Total** | **10** | **164** | **97** | **269** |

The region is overwhelmingly groundwater: 248 of 269 rows. Surface water appears only along the
Danube (Calafat, Poiana Mare, Drobeta-Turnu Severin), in the Brădișor/Lotru system (Râmnicu Vâlcea,
Brezoi, Băbeni), on the Tismana and Govora systems and on a few Gorj/Mehedinți streams.

## Main datasets used

1. **DSP Olt, county drinking-water report 2024** (113 supply zones, each with its source):
   https://dspolt.ro/wp-content/uploads/2025/02/RAPORT-CALITATE-APA-POTABILA-2024.pdf
   Every zone listed is `profunzime (captare prin foraje)` — deep boreholes. A 2025 edition with
   141 zones exists: https://dspolt.ro/wp-content/uploads/2026/03/RAPORT-CALITATE-APA-POTABILA-JUDETUL-OLT-2025.pdf
   70 Olt rows rest on this report; the other 42 use the county master plan below.
2. **DSP Gorj, county drinking-water report 2024**:
   https://dsp-gorj.centruldecalcul.ro/wp-content/uploads/2025/03/Raport-Judetean-Calitatea-Apei-Potabile-2024.pdf
   The 7 large zones with their source (Târgu Jiu and Bumbești-Jiu "mixtă", Motru and Târgu
   Cărbunești deep boreholes, Rovinari from the Izvarna main, Tismana and Godinești the Tismana
   lake/stream) plus 31 small zones with `profunzime: n foraje` or a named stream.
3. **DSP Mehedinți, county report 2025** (37 zones) and **2023** (56 zones):
   https://www.dspmh.ro/data_files/content/raport-calitate-apa-potabila/files/raport-judetean-calitatea-apei-potabile-2025-mehedinti.pdf
   https://www.dspmh.ro/data_files/content/raport-calitate-apa-potabila/files/raport-judetean-apa-2023-mehedinti.pdf
   Mostly `profunzime – put forat`; Eșelnița and Dubova draw streams; Drobeta-Turnu Severin the
   Danube, Orșova the Topleț-Bârza spring.
4. **Compania de Apă Oltenia, UAT table "Situația existentă"** (25 Dolj rows):
   https://www.apaoltenia.ro/wp-content/uploads/2022/07/apa.pdf
   Jiu at Ișalnița, the Izvarna spring adduction, the Gioroc and Marica drains, the Danube at
   Calafat and Poiana Mare, borehole counts for the rest.
5. **Dolj PATJ, environmental report** (7 towns + the rural statement + 53 county-level rows):
   https://cjdolj.ro/portal/siteweb/documente%202020/Raport%20de%20mediu%20PATJ.pdf
6. **Vâlcea county strategy 2023-2030** (source list per UAT, ch. 6.2.2.1) and **APAVIL's
   environmental balance** (Râmnicu Vâlcea: 98% Lake Brădișor):
   https://cjvalcea.ro/images/cjvalcea/anunturi/2024/SIDD_RO_JudValcea.pdf
   https://anmap.gov.ro/documents/29243/49073707/raport%20la%20bilant.pdf
7. **Olt county master plan, cap. II** (42 county-level rows):
   https://www.cjolt.ro/pozearticole/documente/9458.pdf
   "apa bruta ... 100% din volumul total de apa captata" is groundwater; also the capture-front
   table per agglomeration.
8. **Gazeta de Sud, 2019** — Craiova's split "60% din sursa Izvarna şi 40% din Jiu", from the
   operator's laboratory head: https://www.gds.ro/Local/2019-03-08/cat-de-buna-este-apa-de-la-robinet/
9. **Dolj county strategy 2021-2027** — names the 35 communes without a water system in 2020, so
   the other 69 have one (used to decide which rural communes the PATJ statement covers):
   https://www.cjdolj.ro/dm_dolj/site.nsf/atasament/CB36DC3E091B7628422587D5003C21AD/$FILE/SDJ18.01.2022.pdf?Open=
10. **DSP Vâlcea, county report 2024** — names only 3 zones (Bărbătești on the Otăsău, Glăvile on
    the Pesceana aquifer, Glăvile-Olteanca); 4 of the 5 large zones are surface water:
    https://www.aspjvalcea.ro/pdf/rapoarte-calitate-apa/RAPORT-JUDETEAN-APA-POTABILA-2024.pdf

`RO_RO41/build_csv.py` regenerates the CSV from `RO_RO41/municipalities.csv` and the ZAP lists
(`olt_zap.tsv`, `gorj_zap.tsv`, `mh2025_zap.tsv`, `mh2023_zap.tsv`) extracted by
`parse_olt_dsp.py` and `parse_zap_reports.py`. No PDFs or crawled pages are committed.

## What was not searched (time box)

The 177 rows without a source are the communes no county document names:

- **Vâlcea — 74 of 89**. Its DSP report names only three zones and the county strategy only the
  APAVIL sources it describes (14 units typed). Băile Olănești, Călimănești, Ocnele Mari, Berbești,
  Bujoreni, Frâncești, Mihăești, Muereasca, Galicea and the other communes are untyped. The
  county environment report (R.S.M. Vâlcea) gives only a county split — 11 surface sources and 69
  boreholes — which names no commune and was not used.
- **Gorj — 41 of 70**. The Gorj report lists only the zones with non-compliances (31) plus the 7
  large ones, which leaves out e.g. Turceni, Țicleni, Novaci, Bălești, Peștișani, Polovragi.
- **Mehedinți — 30 of 66**. The reports use village-level zone names (Comanda, Gornenți, Petra,
  Brebina, Bobaița, Gura Văii, Ostrovu Corbului and others) that cannot be matched to a commune
  without a village → commune list, so those communes were left untyped rather than guessed.
- **Dolj — 34 of 111**: the 35 communes the county strategy lists as having no water system in
  2020 (minus the ones with a CAO row), so there is no public supply to type.

## Merge warnings

- **County-level (low-confidence) blocks: 95 rows.** 53 Dolj rows rest on one sentence of the Dolj
  PATJ ("the rural supply systems draw groundwater from boreholes and drains") and 42 Olt rows on
  one sentence of the Olt master plan ("100% of the abstracted raw water is groundwater"). They are
  `confidence=low` and start with `region-wide: Dolj PATJ` / `region-wide: Olt master plan`. They
  are a county statement, not a commune measurement; if the maintainer prefers only per-place
  evidence, delete those blocks and the map falls back to the average for those units.
- **`needs check` rows (2):** Rovinari (DSP Gorj labels the Izvarna main "suprafață", but Izvarna is
  a karst spring) and Șimnicu de Sus (the CAO table names both the Izvarna adduction and the Jiu
  with no share).
- **Duplicate commune names across counties** — Voineasa (Olt and Vâlcea), Bărbătești (Gorj and
  Vâlcea), Ionești and Stănești (Gorj and Vâlcea), Teslui (Dolj and Olt), Slătioara and Stoenești
  (Olt and Vâlcea). `scripts/build_csv.py` keys every row on `(name, county)`; do not key on the name alone.
- **Utility-/county-level rows** are `confidence=low` and say so in `notes` (Compania de Apă
  Oltenia UAT table, the two county statements, Băbeni).
- **Craiova** rests on a 2019 press quote from the operator's laboratory (60% Izvarna / 40% Jiu).
  The Isvarna II adduction was inaugurated in 2026, so the spring share is probably higher today.
- **Population** is GISCO POP_2021 for every row; no population was invented.
- **No averages** were written into the CSV.

## Five found rows rechecked (URL opened, quote and category checked)

| Municipality | Category | Source | Check |
|---|---|---|---|
| Municipiul Caracal | Groundwater / medium | DSP Olt 2024 | The PDF has "ZAP afectat: CARACAL / Sursa de apă: profunzime (captari prin foraje-Front Redea-Deveselu si Front Redea-Celaru)"; boreholes = groundwater. |
| Municipiul Drobeta-Turnu Severin | Surface water / high | DSP Mehedinți 2025 | Line 4 reads "Sursa de apă ZAP Mari: Drobeta Turnu Severin- suprafaţă; Orsova- profunzime"; the 2021 report names "Fluviul Dunarea" for the same zone. |
| Municipiul Motru | Groundwater / medium | DSP Gorj 2024 | "MOTRU : profunzime;15 foraje de mare adancime" present; deep boreholes = groundwater. |
| Municipiul Calafat | Surface water / high | CAO UAT table + Dolj PATJ | CAO table row 11: "sursa de suprafata- fluviul Dunarea"; PATJ: "utilizează ca sursă de apă fluviul Dunărea". |
| Oraș Horezu | Surface water / medium | Vâlcea strategy 2023-2030 | "Sursa Rimești - surse de suprafață ce asigură alimentarea orașului Horezu și a localităților limitrofe" present; surface intakes. |

## Follow-up, 2026-12-22: ANAR drinking-water protection zones

76 `not searched (time box)` rows were typed (234,888 people): **70 Groundwater**, **6 Surface water**, all
`low` confidence, notes starting `region-wide: ANAR drinking-water protection zones`. Script and rule:
`python data/search/RO/apply_anar_intakes.py RO_RO41 <LAU_RG_01M_2021_4326.shp>`, described in `RO_RO12_README.md`
(follow-up section) and `RO/leads.md`. In short: a unit is typed when every public drinking-water protection zone whose
name contains the unit's name, and which lies in it, is of one kind (EU code GW = groundwater, RW/LW = surface); private,
industrial and institutional intakes are dropped first. Agreement with the Romanian rows already typed from other sources
is 92%; the misses are mostly suburban communes that also take a city's surface water.

Largest typed: Şimian, Oraş Turceni, Bâlteni, Băleşti (Groundwater); Padeş, Baia de Fier, Alunu, Peştişani (Surface water).
Rechecked against the freshly downloaded layer (code and name): Şimian (ROAB02GW00090), Oraş Turceni (ROAB02GW00009), Bâlteni (ROAB02GW00014), Băleşti (ROAB02GW00157), Mihăeşti (ROAB03GW00083).

After this pass: found 345 (1,851,571 people), needs check 2,
no source found 101 (255,181 people), of which 101 still `not searched (time box)`.
