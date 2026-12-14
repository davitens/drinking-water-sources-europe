# ITF3 — Campania: drinking-water source search

Campania (NUTS 2 `ITF3`), 550 comuni of the provinces of Caserta (061), Benevento (062),
Napoli (063), Avellino (064) and Salerno (065). Population 5,679,759 (GISCO LAU 2021,
`POP_2021`).

- Table: `data/search/IT_ITF3.csv`
- Municipality list: `data/search/IT_ITF3/municipalities.csv` (filtered from
  `data/search/lau_2021_list.csv`)
- Build: `python data/search/IT_ITF3/build_it_itf3.py`
- Validate: `python data/search/validate_countries.py IT_ITF3`

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 545 | 5,650,507 |
| `needs check` | 5 | 29,252 |
| `no source found` | 0 | 0 |
| **Total** | **550** | **5,679,759** |

| `found_category` | Rows |
|---|---|
| Groundwater | 545 |
| Surface water / Mixed / Bank filtration / Desalinated | 0 |

| Confidence | Rows |
|---|---|
| high | 0 |
| medium | 29 (28 comuni that run their own water works + Napoli) |
| low | 516 (supply-system level, or one utility statement) |

The 5 `needs check` comuni: Capua, Rocca d'Evandro, Morcone, Calvanico, Ceraso. They are
among the plan's 38 "sistemi autonomi" (supply independent of the main systems), but the
works register has no block for their own operator, and the works physically in the comune
belong to other operators or carry no type in their name, so the service link is not
documented. No category is claimed for them.

## Main datasets

The first two are published by **Ente Idrico Campano (EIC)**, the government body of the
single regional water ambit (ATO) created by L.R. 15/2015.

1. **Piano d'Ambito Regionale, Relazione** (approved 22 December 2021, data year 2019)
   <https://www.enteidricocampano.it/wp-content/uploads/2021/12/Relazione-PDA-Regionale_rev1_2021.pdf>
   - §2.9.4 describes the 10 main and 7 secondary supply systems and the 38 autonomous
     systems, and lists the **comuni served by each system** ("Comuni serviti: …").
   - §2.9.3.1 and the "Elenco risorse interne" tables of §2.9.4 give each system's sources
     (springs and well fields) and their 2019 volumes.
   - Table 2.21 gives, per comune, the operator of the aqueduct service.
   - Table 2.68 lists the 38 autonomous systems.
2. **Allegato 1 — Reportistica ricognizione** (Rev1, December 2021)
   <https://www.enteidricocampano.it/wp-content/uploads/2021/12/Allegato-1_rev1.pdf>
   - "Risorse" tables: every water work of every operator, with the comune where it sits,
     its name (`SORGENTE …`, `POZZO …`, `CAMPO POZZI …`) and the 2019 annual volume.
     1,127 works in total. No entry is a river, reservoir or dam intake (no `PRESA`,
     `INVASO` or `DIGA` name); the 595 works that carry a type in their name are 272
     springs and 323 wells, and the remaining 532 are named after a place (e.g. "Collalto",
     "Acqua Spasa"). The plan's own system tables classify every listed resource as
     `sorgente` or `pozzo`.

3. **Ausino S.p.A., Chi siamo** (Amalfi-coast operator)
   <https://www.ausino.it/ausino/chi-siamo.html> — lists the comuni it manages and says its
   main sources are "le sorgenti ubicate nel Comune di Acerno". Used for Agerola and
   Castiglione del Genovesi.

4. **ABC Napoli, Qualità dell'acqua** (city of Naples)
   <https://www.abc.napoli.it/utente/qualita-e-carta-dei-servizi/qualita-acqua> — the page
   links the network scheme `schema_rete_2021.pdf` (December 2021), which lists the sources
   entering Naples: *Sorgenti Serino, Acquedotto Campano, Campo pozzi Cancello, Pozzi AIR,
   Acquedotto Campania Occidentale*.

Other pages read (not used for a row): EIC ambito-distrettuale pages (comune lists and
gestori: Acquedotti S.c.p.a. and ITL in Caserta; Sistemi Salerno, ASIS, Ausino, Consac in
Sele; GORI in Sarnese-Vesuviano; Alto Calore in Irpino; Gesesa in Sannita), ARPA Campania
"Consumi idrici" (<https://rsa.arpacampania.it/consumi-idrici>).

## How the category was derived

The register and the plan are a **supply-infrastructure** source, not a measurement of the
water delivered to a single tap:

- **System-level rows (516, confidence low).** The comune appears in the "Comuni serviti"
  list of one of the plan's supply systems; the category comes from that system's own
  sources, which the plan lists as springs and well fields only. Springs count as
  Groundwater.
- **Municipal-utility rows (28, confidence medium).** The comune is one of the 38
  autonomous systems and its own operator's works are listed in the register (e.g. Serino:
  4 springs and 2 wells; Acerno, Avella, Baiano, …).
- **Napoli (confidence medium).** ABC Napoli names its sources itself.

No row is a measured share per comune and none carries `confidence=high`.

The one place where the plan mentions surface water is the Sele Cilento system: the Carmine
and Alento reservoirs are used "in condizioni di necessità" (21 and 19 l/s) and the
Angellara treatment plant only in summer. That is far below 50%, so those comuni stay
Groundwater; the note is in the evidence text of the 93 comuni of that system.

## What was not searched

Every comune has a row; none was left as `not searched (time box)`.

Not done, in order of value for a later pass:

- **Per-utility statements for the large distributors.** GORI (Sarnese-Vesuviano), ASIS,
  Ausino, Consac, Sistemi Salerno, Alto Calore, Acquedotti S.c.p.a./ITL, Gesesa and ASIA
  Benevento publish water-quality pages and service charters that may confirm (or refine)
  the system-level category for their comuni. Only ABC Napoli was read.
- **The 5 `needs check` comuni.** Their operator could be pinned down from the district
  tariff files (ARERA "Schema Regolatorio" attachments on the EIC district pages) or from
  the utilities' own sites.
- **Regione Campania, "Pertinenze acquedottistiche"** (BURC special issue, Decreto
  dirigenziale 347/2009, Allegato M) seems to list each acqueduct with the kind of water it
  uses per comune (`ACQUE SORGENTI`, …). The host
  `sito.regione.campania.it` did not respond to a direct download, so it was not read.
- **The 2021 Piano d'Ambito district documents** (800 MB–1 GB ZIPs per district) were not
  downloaded; only the regional Relazione and Allegato 1 were.
- **ARERA** open data has operator performance, not source type; not used.
- **ISTAT Censimento delle acque 2020** is regional only (it is the current average:
  Campania 97% groundwater, 3% surface, 0% sea) and was not used for any row.

## Warnings for the merge

- **No `high` confidence.** All 545 found rows are system-level or utility-level. If the
  merge prefers to keep the labelled regional average over these, the whole file can be
  treated as `low`. The information added is *which system* supplies each comune.
- **Groundwater everywhere.** The file says Groundwater for all 545 found comuni. That is
  consistent with the ISTAT regional split (97% groundwater) and with the register, which
  has no surface-water intake, but the 3% surface share of the regional figure is not
  represented at comune level — it is probably industrial/other use or minor local schemes
  outside the SII.
- **Overlaps between systems.** Some comuni are listed under two systems (e.g. Serino's 10
  comuni also appear in Alto Calore). The first system is used and the others are named in
  `notes`.
- **`current_category` / `current_value_type`.** Left blank: this file contains no averages. The existing
  ISTAT/PDA regional average is described above and is for the maintainer to apply.
- **Population** is GISCO `POP_2021` for every row; no blanks.
- **IDs** are GISCO LAU 2021 with leading zeros (`061001` … `065152`); 550 unique, all in
  `lau_2021_list.csv`.
