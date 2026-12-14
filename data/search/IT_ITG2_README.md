# ITG2 — Sardegna: drinking-water source search

Sardegna (NUTS 2 `ITG2`), 377 comuni of the provinces of Sassari (090), Nuoro (091),
Cagliari (092), Sud Sardegna (111) and Oristano (095). Population 1,598,225
(GISCO LAU 2021, `POP_2021`).

- Table: `data/search/IT_ITG2.csv`
- Municipality list: `data/search/IT_ITG2/municipalities.csv` (filtered from
  `data/search/lau_2021_list.csv` on the five province prefixes, largest population first)
- Build: `python data/search/IT_ITG2/build_it_itg2.py` (writes the table from the scheme
  table in the script)
- Quotes: `python data/search/IT_ITG2/fix_quotes.py <dir with nprga07.txt and ega_rel.txt>`
  re-reads the two PDFs and makes every `[original: …]` fragment verbatim (all 1,031
  fragments check out; the PDFs are not committed, see the script's docstring)
- Validate: `python data/search/validate_countries.py IT_ITG2`

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 375 | 1,597,106 |
| `no source found` | 2 | 1,119 |
| **Total** | **377** | **1,598,225** |

Sourced population: **99.9%** of the file (1,597,106 of 1,598,225).

| `found_category` | Rows | Population |
|---|---|---|
| Surface water | 318 | 1,419,945 |
| Groundwater | 47 | 117,333 |
| Mixed | 10 | 59,828 |
| Bank filtration / Desalinated seawater | 0 | 0 |

| Confidence | Rows |
|---|---|
| high | 0 |
| medium | 1 (Putifigari) |
| low | 374 |

## Main datasets

### 1. Regione Autonoma della Sardegna — Piano Regolatore Generale degli Acquedotti, Revisione 2006, All. 7 "Schemi di adduzione in assetto futuro", Vol. I — Relazioni

<https://autoritadibacino.regione.sardegna.it/wp-content/uploads/2023/12/NPRGA_ALL_07_VOL_I_RELAZIONI.pdf>

The regional water-supply master plan. For each of the **32 supply schemes** it gives, on the
same page, (a) the **list of comuni whose built-up areas the scheme supplies** and (b) the
**availability of sources**: every intake (reservoir, spring, well field) with the discharge in
l/s requested from it. Example, scheme n. 1 "Vignola – Casteldoria – Anglona": the comuni list
(Aglientu, La Maddalena, Palau, Santa Teresa di Gallura, Castelsardo, …) and "La portata
complessiva dello schema n. 1 è pari a 1.145,68 l/s, così ripartita tra le varie fonti: 1/1)
Sistema Coghinas … 1.065,68 l/s … 1/2) Pozzi Liscia … 80,00 l/s".

This is the only document found that maps comuni to their supply scheme **and** names the
intakes of that scheme with quantities. Every row built on it carries
`notes = "supply-scheme level (NPRGA 2006 scheme n. N …), applied to every comune of the scheme"`.

- 352 of the 375 found rows are scheme-level.
- The category is the majority kind of the scheme's documented intakes (springs and wells →
  Groundwater; reservoirs, rivers and diversions → Surface water; both with no published share
  → Mixed). The share used is written into `notes` (e.g. "93% of the scheme discharge comes
  from the Coghinas reservoirs").
- Scheme n. 23 "Marina di Arbus" covers only coastal hamlets (frazioni) of Arbus; the town of
  Arbus is on scheme n. 26 "Villacidro", which is the row used.

### 2. EGAS — Piano d'Ambito 2026-2055, Allegato C "Ricognizione delle infrastrutture" (DCIA n. 64 del 20.12.2024)

<https://www.egas.sardegna.it/trasparenza/ente_3/upload/trasp/20241220_DCIA_n._64_all.to_Relazione_PdA.pdf>

174 pages. Used for two things:

1. **Confirmation that the 2006 schemes are still the operating ones in 2024.** Table 35 lists
   the 43 treatment plants in service with the NPRGA scheme number of each (Pedra Maiore,
   Truncu Reale, Monte Agnese, Temo, Bau Pressiu, Simbirizzi, San Michele, Sarroch …), and
   §2.6.1.1 counts 4,128 km of adduction mains across the same 49 (1988-numbered) schemes.
2. **The municipal supplies that are not part of the regional scheme** ("gestioni comunali
   salvaguardate", Table 29 p. 108–110). Where the plan names a comune, its own springs/wells
   are used instead of the scheme: Aggius (11 springs, 11 wells), Bessude, Cheremule and Siligo
   (2 wells, 6 springs), Anela, Bultei, Bottidda, Burgos and Esporlatu (10 wells, 28 springs),
   Modolo, Arzana, Villagrande Strisaili and Seulo (20 wells, 21 springs), Tertenia (8 wells,
   21 springs), Gadoni, Lotzorai, San Vero Milis, Nuxis, Domusnovas, Teulada, Fluminimaggiore
   (own Pubusinu plant on the Pubusinu spring, 15 l/s). 22 rows.

### 3. Abbanoa S.p.A. — notices (two rows)

- **Porto Torres** — "PORTO TORRES: nessuna interruzione grazie alla fornitura tramite i pozzi
  di Li Pidriazzi", in
  <https://www.abbanoa.it/Notizie/Avvisi/ENAS-LUNEDI-INTERRUZIONE-NEGLI-IMPIANTI-DI-POTABILIZZAZIONE-DI-SASSARI-E-ALGHERO-SERVITI-DAL-COGHINAS>
  (27 November 2026). Groundwater, overriding the scheme-level value of scheme n. 4.
- **Putifigari** — "Il Comune di Putifigari è stato fino a oggi alimentato attraverso una
  derivazione dalla rete di distribuzione del comune di Villanova Monteleone … derivato dalla
  linea di adduzione principale che trae origine dall'impianto di potabilizzazione Temo", in
  <https://www.abbanoa.it/Notizie/Notizie/PUTIFIGARI-COMPLETAMENTO-DEI-COLLEGAMENTI-PER-LA-NUOVA-RETE-IDRICA>
  (23 March 2026). Surface water, `confidence = medium` (the only per-comune supply statement
  in the file).

### Checked but not used for any row

- **Abbanoa open data, "Tutti gli impianti di potabilizzazione"** —
  <https://www.abbanoa.it/Documenti-e-dati/Dataset/Tutti-gli-impianti-di-potabilizzazione>
  (CSV at <https://abbanoa.openpa.opencontent.io/exportas/custom/csv_search/classes+%5Bplace%5D+and+type+in+%5B%22Impianto%20potabilizzazione%22%5D>,
  CC0). 29 plants with coordinates, district and macro-area, **but no comuni served and no raw
  water**, so it cannot type a comune on its own.
- **Abbanoa, "Il Servizio Idrico in Sardegna"** —
  <https://www.abbanoa.it/ocmultibinary/download/1608/37266/9/3092b2583324ddfe354f7a10a265d86e.pdf/file/Il+Servizio+Idrico+in+Sardegna.pdf>
  — "ABBANOA utilizza come risorsa primaria l'acqua proveniente dalle dighe ma anche, seppure in
  piccola parte (circa il 15%), l'acqua di alcune sorgenti": regional, README only.
- **ENAS telecontrol bulletins** (<https://sitpit.enas.sardegna.it/telecontrollo/documenti/rapporto.pdf>,
  monthly) — reservoir levels per dam, no comuni.
- **Autorità di Bacino, PSURI** (<https://autoritadibacino.regione.sardegna.it/monitoraggio/psuri>) —
  scheme monographs and water balances, no comuni lists beyond the NPRGA.
- **ISTAT Censimento delle acque 2020** — regional split only (it is the existing average).

## Cross-checks

- ISTAT 2020 for Sardegna (the current labelled average, `data/places_it_average_communes.csv`):
  **78% surface, 22% groundwater**. This file: 85% of comuni surface, 12% groundwater,
  3% mixed (84.4% / 12.5% / 2.7% by rows). Same direction, no contradiction.
- EGAS 2024 (same document, §2.6.1.4): of the water used for drinking in Sardegna, **76% surface,
  11% wells, 13% springs**; the 244 wells and 309 springs in service give 2.30 m³/s.
- Abbanoa's own brochure: "l'85% dell'acqua proviene da invasi artificiali" and "circa il 15%
  … da sorgenti".
- The surface-heavy result is also what the plan says per scheme: 23 of the 32 schemes draw
  above 70% of their discharge from reservoirs.

## How the category was derived

- **Surface water (318).** The comune's scheme takes the majority of its discharge from
  reservoirs, river intakes or the Flumendosa–Mulargia canal (e.g. Coghinas, Bidighinzu,
  Monte Lerno, Su Calamaiu, Temo, Pedra e Othoni, Govossai/Olai/Gusana, Tirso-Cantoniera,
  Is Barrocus, Bau Muggeris, Mulargia, Bau Pressiu, Monti Nieddu).
- **Groundwater (47).** Either the scheme is fed only by springs and wells (Luzzanas,
  S. Antioco, S. Lussurgiu, Bau Pirastu, Bortigali, Fluminimaggiore–Buggerru, Oristano), or the
  comune runs its own safeguarded municipal supply on its springs/wells (22 rows), or a utility
  statement names wells (Porto Torres).
- **Mixed (10).** The scheme documents both reservoirs and springs/wells with no published
  share (Siniscola, Iglesias) or the comune is listed under two schemes of different kinds
  (Tresnuraghes and Magomadas: Temo reservoir + Luzzanas springs).
- No row is a measured share for the comune and none is `high`: the evidence is a **supply
  scheme** with its intake mix, not a measurement at the comune's tap.

## What was not searched

2 comuni, 1,119 people: **Siamanna** (782) and **Villa Sant'Antonio** (337). Neither appears in
any of the 32 schemes of the 2006 plan and neither was reached in the per-comune pass; they are
`no source found` with `notes = "not searched (time box) …"`.

Not done, in order of value for a later pass:

- **Per-comune pages of the 20 largest comuni.** Only Putifigari and Porto Torres were closed
  with a utility statement. The Abbanoa notices and the comune sites name the plant or well
  field for many others (Sassari: Truncu Reale and Bidighinzu; Alghero: Monte Agnese;
  Cagliari: San Michele and Simbirizzi; Olbia: Pedra Maiore / Liscia; Nuoro: Govossai /
  Janna e Ferru; Oristano: Silì; Carbonia: Bau Pressiu; Iglesias: Caput Acquas). Doing this
  would raise those rows to `medium`.
- **The 2024 scheme numbering.** EGAS Table 29 uses the 49 schemes of the 1988 revision, the
  NPRGA 2006 text uses the 32 merged schemes. A table joining the two numbering systems (the
  merger is stated in each 2006 scheme description, e.g. "deriva dall'accorpamento degli Schemi
  n° 45 Sulcis Nord e 49 Sulcis Sud") would let the 2024 well/spring counts and the 2024
  treatment-plant volumes replace the 2006 planning figures.
- **ARPA Sardegna / Sardegna Ambiente.** The regional environment portal
  (<https://portal.sardegnasira.it/web/sardegnaambiente/captazioni-idriche>) publishes a
  "captazioni idriche" layer that was not downloaded; it would give intake points per comune.
- **ARERA open data** — operator performance, not source type; not used.
- **The 49 EGAS scheme monographs** (SharePoint links inside the PdA: plant sheets and
  per-scheme geodatabases) were not opened.

## How the quotes were checked

Every `[original: …]` fragment in the `evidence` column was re-read from the two PDFs: the
script `fix_quotes.py` flattens the PDF text and replaces each fragment by the exact character
run it occupies there, so accents, apostrophes, dashes and spacing are the source's own. All
**1,031** fragments (NPRGA prose and EGAS prose) are contiguous runs of the respective PDF.
Where the EGAS document gives the facts as **table cells** (Table 29, the safeguarded municipal
managements) the evidence describes the cells in English instead of quoting a sentence, because
the column layout interleaves the cells in the extracted text.

## Warnings for the merge

- **All but one row are `confidence = low`.** They are supply-scheme level (352), municipal
  safeguarded-supply level (22) or utility level (1). None is a measurement for the comune's
  tap. If the merge prefers the labelled regional average, the whole file can be read as `low`;
  it is more specific than the ISTAT average because the scheme is a real supply unit and its
  intakes are named.
- **The source document is a 2006 plan** ("assetto futuro" for 2041), not a 2024 register.
  It is the current plan of the region (the 2024 EGAS plan still uses its schemes and plants),
  but some figures are forecast withdrawals. The `year` column says 2006 for those rows.
- **Municipal-works rows can understate the bulk supply.** The 22 "gestione comunale
  salvaguardata" rows type the comune by its own springs and wells; several of those comuni also
  receive regional scheme water. EgAS says the safeguarded supplies are outside the regional
  scheme, but the split is not published.
- **`Mixed` is a statement of ignorance, not a 50/50 split.** Every `Mixed` row names both kinds
  and says that no share is published.
- **`current_category` / `current_value_type` are blank:** this file contains no averages. The
  existing ISTAT regional average (Sardegna 78% surface) is for the maintainer to apply.
- **Population** is GISCO `POP_2021` for every row; no blanks. **IDs** are GISCO LAU 2021 with
  leading zeros (`090001` … `111111`); 377 unique, all in `lau_2021_list.csv`.
- **Name joins.** The plan uses short or pre-2016 names that were mapped to GISCO:
  Tempio → Tempio Pausania, S. Teodoro → San Teodoro, S. Teresa di Gallura → Santa Teresa
  Gallura, Trinità d'Agultu → Trinità d'Agultu e Vignola, S. M. Coghinas → Santa Maria Coghinas,
  Loiri → Loiri Porto San Paolo, Barisardo → Bari Sardo, Ierzu → Jerzu, Scano Montiferro → Scano
  di Montiferro, Monteleone Roccadoria → Monteleone Rocca Doria, Villagrande Strisaili →
  Villagrande Strisaili, Codrongianus → Codrongianos, S. Vero Milis → San Vero Milis,
  S. Gavino Monreale → San Gavino Monreale, S. Nicolò Arcidano → San Nicolò d'Arcidano,
  Nughedu S. Nicolò → Nughedu San Nicolò, Nughedu S. Vittoria → Nughedu Santa Vittoria,
  Gonnosnò-Figu → Gonnosnò, Gairo Taquisara / Gairo S. Elena → Gairo, S. Basilio → San Basilio,
  S. Antonio Ruinas → Sant'Antonio Ruinas, Villa S. Pietro → Villa San Pietro,
  S. Antonio di Gallura → Sant'Antonio di Gallura. Frazioni named in the plan lists were mapped
  to their parent comune (Cala Gonone → Dorgali, the Arbus coastal hamlets, the Iglesias
  hamlets, Pula's S. Margherita 1/2 and Forte Village, Chia/Teulada hamlets).
- 9 comuni are listed in more than one scheme (Sassari, Sorso, Ittiri, Sinnai, Tempio Pausania,
  Dorgali, Gairo, Tresnuraghes, Magomadas); their `evidence` quotes both schemes and `notes`
  say so.
