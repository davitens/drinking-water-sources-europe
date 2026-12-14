# ITF4 — Puglia: drinking-water source search

Puglia (NUTS 2 `ITF4`), 257 comuni of the provinces of Foggia (071), Bari (072),
Taranto (073), Brindisi (074), Lecce (075) and Barletta-Andria-Trani (110).
Population 3,926,931 (GISCO LAU 2021, `POP_2021`).

- Table: `data/search/IT_ITF4.csv`
- Municipality list: `data/search/IT_ITF4/municipalities.csv` (filtered from
  `data/search/lau_2021_list.csv`)
- Build: `python data/search/IT_ITF4/make_csv.py`
- Validate: `python data/search/validate_countries.py IT_ITF4`

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 182 | 1,935,488 |
| `needs check` | 75 | 1,991,443 |
| `no source found` | 0 | 0 |
| **Total** | **257** | **3,926,931** |

| `found_category` | Rows | Population | Confidence |
|---|---|---|---|
| Groundwater | 107 | 790,548 | `medium` 96, `low` 11 |
| Surface water | 75 | 1,144,940 | `low` 75 |
| Mixed / Bank filtration / Desalinated | 0 | 0 | — |
| (none, `needs check`) | 75 | 1,991,443 | — |

By province:

| Province | Comuni | `found` | `needs check` |
|---|---|---|---|
| 071 Foggia | 61 | 57 (Surface water 46, Groundwater 11) | 4 |
| 072 Bari | 41 | 0 | 41 |
| 073 Taranto | 29 | 29 (Surface water) | 0 |
| 074 Brindisi | 20 | 0 | 20 |
| 075 Lecce | 96 | 96 (Groundwater) | 0 |
| 110 Barletta-Andria-Trani | 10 | 0 | 10 |

**Only the 11 `found` rows and none of the others are per-comune.** The 171 rows
of the first pass are province-level: three provinces have a published
*provincial* share (Lecce, Foggia, Taranto). The 11 rows added on 2026-12-14 are
the first per-comune rows in the file: ten Daunian comuni that the ATO plan puts
on the **Schema Molisano Destro** (fed by the Biferno springs) and Celenza
Valfortore, whose municipal aqueduct is served by a well. The other three
provinces only have statements naming the kinds of water without a share, which
is why they stay `needs check`.

The second per-comune pass of 2026-12-14 (see below) did **not** change any
status: it replaced the place-holder text of **12 Bari/BAT `needs check` rows**
with the feeding works that a per-comune document names for each of them
(Bari, Andria, Barletta, Trani, Bisceglie, Molfetta, Giovinazzo, Trinitapoli,
San Ferdinando di Puglia, Margherita di Savoia, Gioia del Colle, Cassano delle
Murge — 793,000 people). Every one of them turned out to receive water of two
kinds with no published share, which is exactly the case the rules say must stay
`needs check`.

## The region in one paragraph

Puglia has essentially no surface water of its own and has been supplied since
1915 by **Acquedotto Pugliese (AQP)**, the sole gestore of the Puglia integrated
water service, which pipes water in from Campania and Basilicata. AQP describes
its own supply as **about 58% from five artificial reservoirs** (Sinni,
Pertusillo, Conza, Occhito, Locone), **28% from the Irpinian springs** of the
Sele and Calore, and **14% from 169 wells** concentrated in southern Puglia,
delivered through six heavily interconnected schemes (Sele-Calore, Pertusillo,
Sinni, Fortore, Locone, Ofanto). Because the schemes are interconnected and AQP
publishes no per-comune or per-supply-zone breakdown, the finest published
statements are *provincial*.

## Main datasets

1. **Acquedotto Pugliese, "Crisi idrica: conosciamola e affrontiamola" (FAQ)**
   <https://www.aqp.it/crisi-idrica>
   Read on 2026-12-10 through the Wayback snapshot
   <https://web.archive.org/web/20260311044853/https://www.aqp.it/crisi-idrica>
   (the live site did not respond from this network). It gives the AQP mix
   (58/28/14), and two provincial statements used in this file:
   - "La provincia di Foggia, oggi alimentata per il 75% dall'invaso di Occhito
     e per il 25% dallo schema Sele-Calore, da quello del Locone/Ofanto e dai
     pozzi" → **Foggia, Surface water, 75%**.
   - "La provincia di Taranto … attualmente è alimentata prevalentemente dallo
     schema idrico extraregionale Sinni-Pertusillo" → **Taranto, Surface water**
     (word "prevalently", no share).

2. **ASL Lecce with ARPA Puglia, "Report Ambiente e Salute in provincia di Lecce
   — Aggiornamento 2020"** (published 2021)
   <https://www.snpambiente.it/wp-content/uploads/2021/07/REPORT-AMBIENTESALUTE-IN-PROVINCIA-DI-LECCE_2020.pdf>
   - "l'80% dell'acqua potabile fornita ai cittadini della provincia di Lecce
     proviene dalla nostra falda … si approvvigiona dalla falda autoctona
     sotterranea profonda per l'80% delle proprie esigenze di acqua potabile" →
     **Lecce, Groundwater, 80%**.
   - Also describes the AQP wells that supply the comuni of the province, and
     notes that "l'AQP emunge gran parte dell'acqua destinata al consumo umano
     dalla falda profonda".
   - The same site (snpambiente.it) reposts the report; it is the ASL Lecce /
     ARPA Puglia publication, not a news article.

3. **Provincia di Brindisi, PTCP — Relazione di settore: Geologia e
   Idrogeologia** (July 2011), §7.2
   <http://sit.provincia.brindisi.it/ptcp/elaborati-del-ptcp/schema-ptcp/relazioni-di-settore/relazione-idrogeologica/RELAZIONE%20SETTORE%20IDROGEOLOGIA.pdf>
   - "Il fabbisogno idropotabile della Provincia di Brindisi è soddisfatto
     attraverso le acque derivate dagli acquedotti del Sele e del Pertusillo,
     quest'ultimo integrato con le acque dell'Acquedotto del Sinni." →
     **Brindisi, springs + reservoirs, no share → `needs check`**.

4. **Autorità Idrica Pugliese, Piano d'Ambito Puglia 2020-2045** (Relazione,
   23/11/2021), published as a ZIP on the regional open-data portal
   <https://dati.puglia.it/ckan/dataset/04ca61f4-f857-4a31-98b9-eeb3b68ab821/resource/91833f1c-2619-4797-b57f-b2738a9ad861/download/pda.zip>
   File inside: `PdA+VAS/PdA/Relazioni/Relazione_PDA_agg_23112021.pdf`.
   - §2.2 (pp. 88-93): the five/six schemes, the five reservoirs, the springs,
     "circa 200 pozzi in uso continuo", and the trunk mains — including "la
     diramazione per Bari" from the Sele-Calore Canale Principale and the
     Pertusillo water sent "verso il capoluogo attraverso la Gioia–Bari".
   - §2.5 (pp. 149-151): the comuni outside the ordinary AQP arrangement
     (Biccari and Volturara Appula autonomous; Carlantino, Celenza Valfortore,
     San Marco La Catola, Accadia, Volturino, Panni with municipal networks;
     Alberona, Celle di San Vito, Faeto, Castelluccio Valmaggiore, Roseto
     Valfortore, Motta Montecorvino, Anzano di Puglia, Monteleone di Puglia on
     the "Schema Molisano Destro").
    - Sezione 3, §3.1 (pp. 187-188), used for the 10 new rows: the two branches
      of the Schema Molisano Destro with their comuni, "a servizio dei Comuni di
      Anzano di Puglia, Monteleone di Puglia, Panni, Accadia, Sant'Agata di
      Puglia, Deliceto e Bovino" (ramo meridionale) and "a servizio dei Comuni di
      Alberona, Biccari, Castelluccio Valmaggiore, Celle San Vito, Faeto, Roseto
      Valfortore" (ramo settentrionale).

5. **Autorità di Bacino Distrettuale dell'Appennino Meridionale, "Rapporto Crisi
   Idrica anni 2024-2025 — Allegato 2: dati e grafici disponibilità e deficit,
   schemi idrici serviti da sorgenti"**
   <https://distrettoappenninomeridionale.it/wp-content/uploads/2026/03/OP/Rapporto%20Crisi%20idrica%202024-25_Allegato%202%20Sorgenti.pdf>
   The district authority's observatory files each scheme under the kind of
   source that feeds it. Used for the 10 Schema Molisano Destro comuni: the
   section is headed "SCHEMA MOLISANO DESTRO- Gestore Molise Acque" and names
   its source as "Sorgenti del Biferno (Molise)". The same document files the
   Sele-Calore scheme under "Sorgente Sanità (Campania)" (springs).

6. **Comune di Celenza Valfortore / ASMECOMM, esito di gara n. 55743**
   <https://piattaforma.asmecomm.it/gare/id55782-dettaglio> (published 04/02/2025)
   "Attivazione pozzo a servizio dell'acquedotto comunale – Affidamento incarico
   al laboratorio di analisi per verifica conformità della potabilità ai sensi
   del D.Lgs. 18/23", beneficiary "CELENZA VALFORTORE" → the comune's aqueduct
   is served by a well.

Read for background, not used for a row:

- ARPA Puglia, *Acque destinate al consumo umano*
  <https://www.arpa.puglia.it/pagina2878_acque-destinate-al-consumo-umano.html>
  — the four source types, the named springs and reservoirs, "AQP utilizza
  mediamente da 180 a 200 pozzi".
- ARPA Puglia, *Acque destinate alla produzione di acqua potabile*
  <https://www.arpa.puglia.it/pagina3438_acque-destinate-alla-produzione-di-acqua-potabile.html>
  — only two reservoirs in Puglia are classified for potable production
  (Occhito/Fortore and Monte Melillo/Locone); Pertusillo, Sinni and Conza are
  outside the region.
- AQP, *Gli impianti* and *Sorgenti* (read through the Wayback Machine):
  the reservoirs "forniscono i due terzi della portata complessiva"; the springs
  are Sanità di Caposele and the Cassano Irpino/Montella group.
- AQP, *Report integrato 2024* and the 2015 presentation by G. Valentini
  (Ordine dei Chimici di Bari): per-source volumes (2013: Sele-Calore 28.5%,
  Sinni 19.8%+0.1%, Pertusillo 17.9%, Fortore 10.5%, Locone 7.0%, wells 16.3%).
- Regione Puglia press release on the Fortore–Locone–Ofanto interconnection
  (2023): it will let the Fortore scheme feed "i popolosi comuni della fascia
  costiera sino a Bari (capoluogo compreso)".

## How the category was derived

- **Lecce (96, `medium`).** A published provincial share: 80% of the drinking
  water supplied to the province's residents comes from the deep local aquifer.
  Wells and springs both count as Groundwater.
- **Foggia (46, `low`).** A published provincial share: 75% from the Occhito
  reservoir, i.e. surface water. The remaining 25% is springs, Locone/Ofanto and
  wells, all well below half.
- **Taranto (29, `low`).** AQP calls the Sinni–Pertusillo reservoirs the
  prevalent source for the province; no share is given and wells are a secondary
  source, so the category rests on the word "prevalentemente".
- **Bari (41), Brindisi (20), BAT (10): `needs check`, no category.** For each,
  the sources name *both* a spring-fed and a reservoir-fed supply line (Bari:
  Sele-Calore branch + Pertusillo; Brindisi: Sele + Pertusillo/Sinni; BAT:
  Canale Principale + Locone/Ofanto) and give no share. Under the majority rule
  no kind can be claimed.
- **10 Foggia comuni on the Schema Molisano Destro (11 rows including Celenza
  Valfortore), `low`, added 2026-12-14.** The ATO plan names the comuni of the
  scheme's two branches; the district authority files the scheme under the
  "Sorgenti del Biferno (Molise)", i.e. springs, so the category is Groundwater.
  For Celenza Valfortore the evidence is a 2025 procurement record for the
  analytical checks of the well serving the municipal aqueduct.
- **4 Foggia comuni: `needs check`.** Volturino, Motta Montecorvino, Carlantino
  and Volturara Appula are still outside the ordinary AQP mix or on the Molisano
  Destro only through the 2019 handover minutes, and no source type is published
  for them.

## Second per-comune pass (2026-12-14): the feeding works of 12 Bari/BAT comuni

Nothing new could be *typed*, but the 12 largest `needs check` rows of Bari and
BAT now say which works feed them and why that still is not enough. The source
is the environmental impact study of the second lot of the **Acquedotto del
Locone** (AQP, deposited on the national VIA portal,
<https://va.mite.gov.it/File/Documento/395278>, read 2026-12-14), which is the
only document found that names the feeding vector of each abitato of the
Bari–BAT coast.

| Comune | Feeding works named by the source | Why `needs check` |
|---|---|---|
| 110002 Barletta | «alimentate dal solo vettore denominato "Andria – Bari"», which «ha origine dall'opera di presa sul "Canale Principale" denominata "Opera 1"» — plus Locone reservoir water: «è stato erogato all'abitato di Barletta … un volume idrico complessivo di circa 43,4 Mmc» (2009–2015) | springs **and** reservoir water, no share |
| 110009 Trani | branch «"Opera 5"» of the same vector | same |
| 110003 Bisceglie | offtake on the same vector | same |
| 072029 Molfetta | offtake on the same vector; the vector's «Torrino di disconnessione» stands in Molfetta | same |
| 072022 Giovinazzo | offtake on the same vector | same |
| 072006 Bari | the vector «è a servizio anche del capoluogo di regione»; Pertusillo water is «addotta, in parte, verso il capoluogo attraverso la Gioia–Bari» (PdA Relazione, §2.2) | springs **and** Pertusillo, no share |
| 110001 Andria | fed from «"Opera 2"», where «sfociano le acque» of the Ofanto-Locone, Sinni-Pertusillo and Sele-Calore schemes | three schemes, two kinds, no share |
| 110010 Trinitapoli, 110007 San Ferdinando di Puglia, 110005 Margherita di Savoia | fed «anche attraverso la condotta denominata Casamassima - Canosa», which carries «le acque dello schema Sinni - Pertusillo e /o Ofanto e Sele-Calore» | same |
| 072021 Gioia del Colle | per-comune shares exist: «alimentato per l'80% dalla "Presa per Gioia" … e dal 20% dalla "Presa per Gioia-Laterza-Ginosa"» (PdA Appendice S2A) | a split between two **intakes**, not between source kinds; the Pertusillo joins the Canale Principale at Gioia |
| 072016 Cassano delle Murge | per-comune shares: 40% Serbatoio di Fradiavolo / 60% Cassano Zippo Zippo, both «vettore Canale Principale» (same appendix) | same |

**Why the other 63 `needs check` rows did not move** (36 Bari, 3 BAT, 20
Brindisi, 4 Foggia). No document was found that gives a comune a single source
kind. AQP publishes a regional mix (58% invasi / 28% sorgenti / 14% pozzi), two
*provincial* sentences (Foggia, Taranto) and nothing for Bari, BAT or Brindisi;
the per-comune quality lookup returns analytical parameters only; the ATO plan's
per-comune tables give demand, not origin. The per-comune register of potable
groundwater works (Regione Puglia, DGR 1192/2024, Allegato A1) names wells with
their owner and flow for a number of these comuni (Poggiorsini 7.5 l/s owned by
the comune, Cellamare 18.5 l/s, Monopoli 4.5 and 8.7 l/s, Bitonto 19 l/s,
Alberobello 8 l/s) but gives no share of the volume supplied, so it cannot carry
a category either. The one artefact that would settle the file — the **Aquator
assignment table**, in which AIP recorded, from AQP telemetry, the percentage
with which each intake feeds each comune — is described in the plan («partendo
dai dati forniti da AQP indicando la percentuale con cui ciascuna presa alimenta
un singolo comune») but only two rows of it are printed. Asking AIP (or AQP's
DIRAP) for that table is the single highest-value action left for this region.

## What was not searched

- **No comune was searched one by one.** The dataset-first pass took the whole
  time box: the AQP per-comune water-quality lookup
  (`aqp.it/scopri-acquedotto/qualita-acqua`) is a dynamic POST/autocomplete form,
  not per-comune pages with stable URLs, and aqp.it did not respond from this
  network on 2026-12-10 (its pages were read through the Wayback Machine).
  No row is marked `not searched (time box)` because every comune does have a
  documented operator and a documented set of source kinds; the ones without a
  share are `needs check`.
- **Per-comune or per-zone shares** for Bari, Brindisi and BAT are the main
  gap. The next places to look: AQP's Water Safety Plan documents (AQP says
  controls will move from "base comunale" to "zone di fornitura"), the ATO
  tariff files on autoritaidrica.puglia.it (unreachable for the plan's district
  ZIPs here), and the DGR 1192/2024 / DGR 85/2021 well lists (per-comune wells,
  but capacity, not delivered share).
- **The per-comune pass of 2026-12-14 could not assign Bari, Brindisi or BAT.**
  The AQP quality lookup now answers per comune (a POST to
  `aqp.it/scopri-acquedotto/qualita-acqua`; the autocomplete is
  `/xls/autocomplete/list?q=`), but the page returns only the analytical
  parameters, never the origin of the water, and the site has no per-comune
  "fonti" page. The per-comune monographs of the 2002 Piano d'Ambito (Volume II,
  inside the CC-BY 4.0 ZIP `allegato_335_392.zip`) give volumes, networks and
  leaks for every comune but no source type. AQP's "Informazioni al pubblico"
  says only that the supply is "alimentato da fonti multiple" and that AQP runs
  the acquedotto in 246 Puglia comuni.
- **The 2011 Brindisi statement is the oldest source in the file**; a newer
  provincial statement would be worth replacing it.
- Not used: ISTAT Censimento delle acque 2020 (regional only; it is the current
  regional average, Puglia 45% groundwater / 55% surface), ARERA (no source
  type), Eurostat (excluded by the rules), EEA WISE DWD supply zones (no
  source-type field).

## Warnings for the merge

- **171 of the 182 `found` rows are province-level, not per-comune.** Lecce is
  `medium` (a published 80% share), Foggia and Taranto are `low` (a published
  75% share and a qualitative "prevalently"). If the maintainer prefers to keep
  the labelled ISTAT regional average over an area figure, these rows can be
  treated as `average`-like. Only the 11 rows added on 2026-12-14 are
  comune-specific.
- **The three Foggia comuni already found as Surface water are on the Molisano
  Destro too.** The ATO plan lists Sant'Agata di Puglia, Deliceto and Bovino
  among the comuni of the southern branch of the Schema Molisano Destro
  (Biferno springs), which contradicts their inherited provincial "75% Occhito"
  label. They were left as they are (found rows are preserved); the maintainer
  may want to re-examine them.
- **Bari province (41 comuni, 1.22 M people) and BAT (10 comuni, 0.38 M) have no
  category.** They will fall back to the ISTAT regional average. That is the
  largest remaining gap in the file, together with Brindisi (20 comuni). Twelve
  of them (the second pass of 2026-12-14) now name the works that feed them in
  the `evidence` column, so the remaining work is a share, not a search.
- **AIP holds a per-comune intake table that is not published.** The PdA
  Appendix S2A says the assignment was made «partendo dai dati forniti da AQP
  indicando la percentuale con cui ciascuna presa alimenta un singolo comune».
  Only the Gioia del Colle and Cassano delle Murge rows are printed. A public
  request to AIP (or AQP's Approvvigionamento Idrico unit) for the Aquator
  assignment table would type most of Bari and BAT in one go — worth doing
  before any further PDF hunting.
- **No `high` confidence anywhere.** The 11 new rows are `low` and their notes
  start with "utility-level".
- **No `high` confidence anywhere.**
- **Mixed is not used.** Where two kinds are documented without a share the row
  is `needs check` rather than `Mixed`, because "Mixed" would itself be a claim
  (no kind above 50%) that the sources do not make.
- **`current_category` / `current_value_type` are blank** for every row: no
  averages are stored in this file.
- **Population** is GISCO `POP_2021` for every row; no blanks.
- **IDs** are GISCO LAU 2021 with leading zeros (`071001`…`110001`); 257 unique,
  all present in `lau_2021_list.csv`, all matching `IT_ITF4/municipalities.csv`.
- **Source URLs.** The first-pass AQP rows cite a Wayback snapshot because the
  live site did not answer on 2026-12-10; on 2026-12-14 `aqp.it` answered and the
  live FAQ carries the same three sentences, so the snapshot and the live page
  agree. The other first-pass sources were opened live. Every URL in the CSV was
  opened and its wording checked against the `evidence` text.

## Five rows rechecked (2026-12-14, second pass)

| lau_id | Comune | Category | URL opened | Quote found |
|---|---|---|---|---|
| 071002 | Alberona | Groundwater, low | district report PDF (re-downloaded, 10.1 MB) | "SCHEMA MOLISANO DESTRO- Gestore Molise Acque" / "Sorgenti del Biferno (Molise)" ✔ |
| 071001 | Accadia | Groundwater, low | PdA ZIP, `Relazione_PDA_agg_23112021.pdf` §3.1 | "a servizio dei Comuni di Anzano di Puglia, Monteleone di Puglia, Panni, Accadia, Sant'Agata di Puglia, Deliceto e Bovino" ✔ |
| 071018 | Celenza Valfortore | Groundwater, low | ASMECOMM gara #55743 | "Attivazione pozzo a servizio dell'acquedotto comunale" / "Beneficiario CELENZA VALFORTORE" ✔ |
| 071024 | Foggia | Surface water, low | AQP crisis FAQ (Wayback 2026-03-11, live page 403 here) | "La provincia di Foggia, oggi alimentata per il 75% dall'invaso di Occhito" ✔ |
| 075035 | Lecce | Groundwater, medium | ASL Lecce/ARPA report PDF (re-downloaded, 32 MB), p. 61 | "ancor oggi l'80% dell'acqua potabile fornita ai cittadini della provincia di Lecce proviene dalla nostra falda" ✔ |
| 073027 | Taranto | Surface water, low | same AQP FAQ snapshot | "attualmente è alimentata prevalentemente dallo schema idrico extraregionale Sinni-Pertusillo" ✔ |

## Five rows rechecked (2026-12-14)

| lau_id | Comune | Category | URL opened | Quote found |
|---|---|---|---|---|
| 071002 | Alberona | Groundwater, low | district report PDF, p. 3 | "SCHEMA MOLISANO DESTRO- Gestore Molise Acque" / "Sorgenti del Biferno (Molise)" ✔ |
| 071037 | Panni | Groundwater, low | same | same headings ✔ |
| 071018 | Celenza Valfortore | Groundwater, low | ASMECOMM tender page | "Attivazione pozzo a servizio dell'acquedotto comunale" / "CELENZA VALFORTORE" ✔ |
| 071024 | Foggia | Surface water, low | AQP crisis FAQ (live) | "La provincia di Foggia, oggi alimentata per il 75% dall'invaso di Occhito" ✔ |
| 075035 | Lecce | Groundwater, medium | ASL Lecce/ARPA report PDF | "l'80% dell'acqua potabile fornita ai cittadini della provincia di Lecce proviene dalla nostra falda" ✔ |

## Five rows rechecked (2026-12-10)

| lau_id | Comune | Category | URL opened | Quote found |
|---|---|---|---|---|
| 071024 | Foggia | Surface water, low | AQP crisis FAQ (snapshot) | "La provincia di Foggia, oggi alimentata per il 75% dall'invaso di Occhito…" ✔ |
| 071029 | Manfredonia | Surface water, low | same | same paragraph ✔ |
| 075035 | Lecce | Groundwater, medium | ASL Lecce/ARPA report PDF | "l'80% dell'acqua potabile fornita ai cittadini della provincia di Lecce proviene dalla nostra falda" ✔ |
| 075031 | Gallipoli | Groundwater, medium | same | same paragraph ✔ |
| 073027 | Taranto | Surface water, low | AQP crisis FAQ (snapshot) | "alimentata prevalentemente dallo schema idrico extraregionale Sinni-Pertusillo" ✔ |

Also rechecked: 074001 Brindisi (`needs check`; PTCP §7.2 quote present in the
downloaded PDF) and 072006 Bari (`needs check`; the PdA Relazione carries both
"la diramazione per Bari" and "verso il capoluogo attraverso la Gioia–Bari").
