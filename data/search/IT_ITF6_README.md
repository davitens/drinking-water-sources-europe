# ITF6 — Calabria: drinking-water source search

Calabria (NUTS 2 `ITF6`), 404 comuni of the provinces of Cosenza (078), Catanzaro (079),
Reggio Calabria (080), Crotone (101) and Vibo Valentia (102). Population 1,877,728
(GISCO LAU 2021, `POP_2021`).

- Table: `data/search/IT_ITF6.csv`
- Municipality list: `data/search/IT_ITF6/municipalities.csv` (filtered from
  `data/search/lau_2021_list.csv` on the five province prefixes)
- Build: `python data/search/IT_ITF6/build_it_itf6.py`
  (reads `pda_assets.json`, produced by `pda_parse.py` from the plan's PDF)
- Validate: `python data/search/validate_countries.py IT_ITF6`

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 293 | 1,561,162 |
| `no source found` | 111 | 316,566 |
| **Total** | **404** | **1,877,728** |

Sourced population: **83%** of the file.

| `found_category` | Rows |
|---|---|
| Groundwater | 227 |
| Mixed | 37 |
| Surface water | 29 |
| Bank filtration / Desalinated seawater | 0 |

| Confidence | Rows |
|---|---|
| high | 0 |
| medium | 2 (Cosenza, Lamezia Terme) |
| low | 291 |

## Main datasets

### 1. ARRICAL — Piano d'Ambito del SII, Aggiornamento Marzo 2024, Allegati A1–A5 ("Asset dei comuni")

<https://arrical.it/pianoidrico/pianoidrico.zip> (single ZIP, 174 MB; contains
`Allegati_A1-A5.pdf` and `PdA_Relazione.pdf`)

This is the asset register of the **comuni's own** drinking-water works, one table per
province, one row per comune: number of springs and volume derived (m³/yr), number of
wells/well fields and volume derived. It is the only per-comune register of water works
published for Calabria. Example (Area Cosenza, Tabella 2): "ACRI 13 springs, 2,829,600 m³/yr";
Area Cosenza, Tabella 4: "ACRI 15 wells, 669,600 m³/yr".

- Coverage: 267 of the 404 comuni have at least one municipal intake listed; the other 137
  have none (they buy all their water from the regional bulk supplier).
- `pda_parse.py` extracts the ten tables (springs and wells for the five provinces) into
  `pda_assets.json`; the build script joins them on the comune name.
- **Limitation, stated in every row that uses it:** the register covers the works owned by
  the comune, not the bulk water it buys from So.Ri.Cal. A comune typed `Groundwater` on this
  basis has springs and/or wells only among *its own* intakes.

`PdA_Relazione.pdf` (same ZIP) gives the provincial picture, useful only as context:

- So.Ri.Cal. serves 385 comuni (capture and adduction) with 160 schemes, 434 springs,
  173 wells/well fields and 12 surface derivations (Tabella 9).
- Province of Cosenza: 64.6% of the water put into the network comes from the regional
  So.Ri.Cal. system, 25.6% from municipal springs, 9.7% from municipal well fields.
- Province of Reggio Calabria: 12 comuni are supplied only from their own springs and wells,
  16 only by So.Ri.Cal., 69 by both; 181 municipal springs (650 l/s) and 259 wells (1,535 l/s).
- Province of Crotone: municipal works derive about 12 Mm³/yr, almost all from springs and
  small well fields; the bulk supply comes from the Neto scheme.

### 2. Regione Calabria — DGR n. 430 of 7 August 2024 (water-deficit emergency)

<https://www.regione.calabria.it/wp-content/uploads/2024/10/dgr-430_7-agosto-2024-richiesta-stato-emergenza-nazionale-per-deficit-idrico-1.pdf>

Names the comuni of the eastern Cosenza and Crotone schemes and says what feeds them:

- **Lese** (Crotone/eastern Cosenza): "a treatment plant that uses the surface water of the
  Lese and Cannavò rivers … and a spring group at Fossiate that feeds Savelli and
  Bocchigliero". Comuni list given: Verzino, Pallagorio, San Nicola dell'Alto, Carfizzi,
  Melissa, Cirò, Casabona, Belvedere Spinello, Strongoli, Rocca di Neto, Campana,
  Mandatoriccio, Scala Coeli, Pietrapaola, Terravecchia, Cariati.
- **Macrocioli** (eastern Cosenza): "the springs that feed the Macrocioli scheme".
  Comuni: Calopezzati, Caloveto, Cariati, Corigliano Rossano, Cropalati, Crosia, Longobucco,
  Mandatoriccio, Paludi, Pietrapaola, Scala Coeli.
- **Tacina Alto** (Crotone): "two spring groups, Pisarello and Differenza".
- **Novito** (Locride): listed among the aqueducts "fed predominantly or exclusively by
  springs"; the decree calls it "the Novito scheme, Siderno side".

### 3. Sorical S.p.A. — Impianti di potabilizzazione

<https://www.soricalspa.com/infrastrutture/impianti-di-potabilizzazione/>

For each of the 13 treatment plants, the raw water and the schemes/comuni it supplies:

| Plant | Raw water | Comuni named on the page |
|---|---|---|
| Menta | Menta torrent reservoir | Reggio Calabria (all reservoirs) |
| Alaco | Alaco river reservoir | Vibo Valentia province, Rosarno, Gioia Tauro |
| Santa Domenica | Passante river reservoir | Catanzaro (S. Maria, Sala, Lido), Simeri Crichi, Sellia Marina, Cropani |
| Corace | Corace riverbed well field + Maricello springs | part of Catanzaro, San Floro, Borgia (Roccelletta) |
| Savelli | not stated | Lese scheme comuni |
| Trionto | Trionto river + floodplain wells | Acri, Bisignano, Luzzi, Rose, S. Cosmo Albanese, S. Giorgio Albanese, S. Sofia d'Epiro, Vaccarizzo, S. Demetrio Corone |
| Neto | Arvo and Ampollino reservoirs | Crotone, Cutro, Isola Capo Rizzuto |
| Medma | Gioia Tauro plain well field | Nicotera, Ricadi, Joppolo, Tropea (Vulcano) |
| Rocca Imperiale | Sinni / Monte Cotugno reservoir | Montegiordano, Rocca Imperiale, Roseto Capo Spulico |
| Casali | Cardone river | Casali del Manco, Spezzano della Sila, Celico, Pietrafitta |
| Cerisano | Accio, Accitello, Calabretta springs | Cerisano, Marano Marchesato, Marano Principato, Castrolibero, Mendicino |
| Piano Lago | Savuto river (plant stopped after 2009) | not used |
| Crocchio | Crocchio river | Cropani (capoluogo), Sersale, Andali, Marcedusa, Belcastro, Cerva, Petronà |
| Gambarie | Telese torrent | Santo Stefano d'Aspromonte |

Also read: <https://www.soricalspa.com/infrastrutture/acquedotti/> — Abatemarco, "the largest
in Calabria", fed by the Favata Alta, Favata Bassa and Nascejume springs, serving Cosenza and
23 comuni of the province; <https://www.soricalspa.com/avvisi/lamezia-per-sorical-ripristinata-la-potabilita-dal-serbatoio-richetti/>
— Lamezia Terme served from the Pian del Duca well field (2026).

### 4. ARPACAL — Vibo Valentia provincial drinking-water report

<https://www.aspvv.it/attachments/category/73/RAPPORTO%20TECNICO%20DELL'ARPACAL.pdf>

Describes the Alaco distribution network branch by branch (2011–2012 data, published 2013) and
names the comuni served by the reservoir: Vibo Valentia (with Vibo Marina and Longobardi),
Stefanaconi, Sant'Onofrio, Brognaturo, Gerocarne, Dinami, Pizzoni, Vazzano, Vallelonga,
San Nicola da Crissa; and the comuni where Alaco water is mixed with municipal water in the
reservoir: Simbario, Soriano Calabro, Sorianello, Serra San Bruno, Fabrizia, Arena. Mongiana is
explicitly **not** served by Alaco.

## How the category was derived

- **Groundwater (227).** Either (a) the comune's own intakes in the regional plan are springs
  and/or wells and no surface scheme is documented for it, or (b) the comune is on a scheme
  the source calls spring-fed (Macrocioli, Fossiate, Medma wells, Cerisano springs, Abatemarco,
  Novito, Pian del Duca).
- **Surface water (29).** The comune is on a scheme whose intake the source names as a
  reservoir or river (Neto/Arvo-Ampollino, Alaco, Menta, Passante, Crocchio, Cardone,
  Trionto, Sinni/Monte Cotugno, Telese) and has no municipal groundwater works registered.
- **Mixed (37).** Both a surface-water scheme and groundwater works are documented and no
  share is published.
- No row is a measured share for a comune, and none carries `confidence=high`.

## What was not searched

111 comuni, 316,566 people (17% of the region). The largest are Palmi (18,069),
Cassano all'Ionio (16,670), Villa San Giovanni (13,052), Scalea (11,232), Bovalino (8,781),
Soverato (8,760), Trebisacce (8,723). They are `no source found` with
`notes = "not reached in the per-comune pass (time box)"` and an `evidence` text that records
what was checked (the plan's register has no works for them, and neither the Sorical pages nor
the drought decree names their intake).

Not done, in order of value for a later pass:

- **The So.Ri.Cal. scheme-to-comune mapping.** Sorical publishes the comuni of only a few
  schemes (see the table above). The 160 schemes serve 385 comuni; a per-scheme list with
  the intake of each would fill most of the 111 gaps. Candidates: the Sorical service
  charter, the district pages, the ARRICAL tariff files, and the old ATO Piani d'Ambito
  (ATO 1–5, 2005–2010), which contain per-comune aqueduct sheets.
- **The remaining Sorical plants' comuni.** The Savelli (Lese) page does not state its raw
  water; the Lese intake is taken from the DGR instead.
- **ARPACAL reports for the other four provinces.** Only the Vibo Valentia one was found.
- **Per-comune pages of the larger comuni** (Palmi, Soverato, Trebisacce, Scalea …): the
  comune site or its "carta del servizio idrico" often names the intake.
- **ISTAT Censimento delle acque 2020** is regional only (it is the current average:
  Calabria 82% groundwater, 18% surface) and was not used for any row. ARERA open data has
  operator performance, not source type.

## Warnings for the merge

- **All 293 found rows are `low` confidence.** They are scheme-level, municipal-works-level or
  utility-level, never a measurement for the comune's tap. If the merge prefers the labelled
  regional average, the whole file can be read as `low`.
- **"Municipal works only" rows.** 200-odd rows type the comune from the works it owns
  (springs and wells) while it also buys bulk water from So.Ri.Cal.; the notes say so. Those
  rows can understate surface water in comuni that mostly drink reservoir water.
- **Mixed is a statement of ignorance, not of a 50/50 split.** Every `Mixed` row names both
  kinds and says that no share is published.
- **`current_category` / `current_value_type`** are blank: this file contains no averages. The
  existing ISTAT regional average (Calabria 82% groundwater) is for the maintainer to apply.
- **Population** is GISCO `POP_2021` for every row; no blanks.
- **IDs** are GISCO LAU 2021 with leading zeros (`078001` … `102050`); 404 unique, all in
  `lau_2021_list.csv`.
- **Name join.** The plan uses the pre-2018 names: "Corigliano Calabro" and "Rossano" are
  merged into `Corigliano-Rossano`, and "Reggio Calabria" is `Reggio di Calabria` in GISCO.
  Consorzio and impresa rows of the plan's tables ("Consorzio Acquedotto VINA", "Impresa
  Restuccia", the Bonifica consortia) are not comuni and were not used.
