# Italy — Marche (NUTS 2 ITI3): drinking-water source search

Marche = the provinces of Pesaro e Urbino (041), Ancona (042), Macerata (043), Ascoli Piceno (044) and
Fermo (109). **227 municipalities**, 1,501,406 inhabitants (GISCO LAU 2021,
`data/search/lau_2021_list.csv`).

Output: `data/search/IT_ITI3.csv`. Municipality list: `data/search/IT_ITI3/municipalities.csv`.
Helper scripts and the per-comune extract: `data/search/IT_ITI3/` (`parse_libro.py`,
`scripts/build_csv.py`, `libro_bianco_sheets.csv`).

## Counts

| Status | Municipalities | Population |
|---|---|---|
| `found` | 227 | 1,501,406 |
| `needs check` | 0 | 0 |
| `no source found` | 0 | 0 |
| **total** | **227** | **1,501,406** |

Sourced population: **100%** of the file's population.

| `found_category` | Count |
|---|---|
| Groundwater | 200 |
| Mixed | 18 |
| Surface water | 9 |
| Desalinated seawater / Bank filtration | 0 |

| `confidence` | Count |
|---|---|
| high | 3 (Pesaro, Cartoceto, Ancona) |
| medium | 221 |
| low | 3 (Colli al Metauro, Montalto delle Marche, Montappone) |

By province:

| Province | found | main category |
|---|---|---|
| 041 Pesaro e Urbino | 52 | 32 Groundwater, 14 Mixed, 6 Surface water (coastal and Metauro valley comuni mixed or surface-fed, hills and mountains on springs and wells) |
| 042 Ancona | 47 | 42 Groundwater (Gorgovivo springs), 3 Surface water (Castreccioni: Filottrano, Numana, Castelfidardo), 2 Mixed |
| 043 Macerata | 55 | 53 Groundwater, 2 Mixed (Tolentino, Cingoli) |
| 044 Ascoli Piceno | 33 | 33 Groundwater (Pescara, Sibillini and Vettore springs) |
| 109 Fermo | 40 | 40 Groundwater (Sibillini and Tennacola springs) |

## What the file rests on

The whole file comes from one dataset: **ARPA Marche, *Libro bianco sulle acque potabili* (2003)**, the
regional environment agency's provincial drinking-water reports. Each comune has a sheet with the main
aqueduct, its manager and three tick boxes (*pozzi* / *sorgenti* / *acque superficiali*), a "Pozzi e
sorgenti" register of the individual intakes (type `p` = well, `s` = spring) and, for surface supplies,
the abstraction point (reservoir/river, comune and annual volume).

| Province | File | Sheets |
|---|---|---|
| Ancona | <https://www.arpa.marche.it/images/pdf/libro_bianco/Libro-bianco-Ancona.pdf> | 49 |
| Ascoli Piceno (covers today's Ascoli Piceno **and** Fermo) | <https://www.arpa.marche.it/images/pdf/libro_bianco/ascoli_piceno/Libro-bianco-Ascoli.pdf> | 73 |
| Macerata | <https://www.arpa.marche.it/images/pdf/libro_bianco/macerata/Libro-bianco-Macerata.pdf> | 57 |
| Pesaro e Urbino, part 1 | <https://www.arpa.marche.it/images/pdf/pesaro/Libro-bianco-Pesaro-1.pdf> | 20 |
| Pesaro e Urbino, part 2 | <https://www.arpa.marche.it/images/pdf/pesaro/Libro-bianco-Pesaro-2.pdf> | 2 |
| Pesaro e Urbino, part 3 | <https://www.arpa.marche.it/images/pdf/pesaro/Libro-bianco-Pesaro-3.pdf> | 17 |
| Pesaro e Urbino, part 4 | <https://www.arpa.marche.it/images/pdf/pesaro/Libro-bianco-Pesaro-4.pdf> | 10 |
| Pesaro e Urbino, part 5 | <https://www.arpa.marche.it/images/pdf/pesaro/Libro-bianco-Pesaro-5.pdf> | 18 |

Every `source_url` points to the **file that actually contains that comune's sheet** (the Pesaro-Urbino
book is published as five PDFs); the page number is in `notes`. For the six merged comuni the cited file
is the one holding the first of the listed sheets and `notes` names the file and page of each part. The Pesaro-Urbino introduction (provincial
figures only) is <https://www.arpa.marche.it/images/pdf/pesaro/Libro-bianco-Pesaro-Intro.pdf>.

How the ticks were read: the boxes are vector squares with a stroke curve when ticked, not text, so
`parse_libro.py` reads them geometrically with pdfplumber. `libro_bianco_sheets.csv` records what each
sheet says (aqueduct, manager, the three ticks, surface intake, list of pages), so the result can be
audited without re-parsing the PDFs.

Category mapping: springs and wells both count as **Groundwater** (BRIEF: "Springs count as
Groundwater"). A comune whose sheet ticks surface water **and** groundwater is **Mixed**, unless the
sheet states a share above 50% (Pesaro 80% surface, Cartoceto about 70% surface) — those are typed
Surface water.

Rows that do not come from a plain tick:

- **Pesaro (041044)** — "È alimentato per l'80% da acqua superficiale proveniente dal fiume Metauro e
  per il 20% da acque sotterranee" (Metauro at S. Lazzaro, 16.7 Mm³/year, Potabilizzatore di S. Francesco
  di Saltara). `Surface water`, `high`.
- **Cartoceto (041010)** — "Importante (circa il 70%) il contributo delle acque superficiali ... pozzi di
  subalveo ... (circa il 25% del totale)". `Surface water`, `high`.
- **Ancona (042002)** — Gorgovivo springs; "L'uso dell'acqua dei pozzi avviene in casi eccezionali come
  integrazione dell'acqua di Gorgovivo". `Groundwater`, `high`.
- **Gradara, Montelabbate** — "Il comune è integralmente servito dall'Acquedotto di Pesaro" (80% surface).
  `Surface water`, `medium`.
- **Tavullia** — Pesaro aqueduct, "integrato, solo saltuariamente, da un pozzo". `Surface water`, `medium`.
- **Castelfidardo** — main aqueduct from the Castreccioni reservoir; "L'acqua dei pozzi situati in località
  Albanacci ... è usata come riserva". `Surface water`, `medium`.
- **Montecalvo in Foglia** — "L'eroga principalmente acqua superficiale proveniente dal potabilizzatore di
  Mercatale". `Surface water`, `medium`.
- **Montalto delle Marche, Montappone** — the sheet ticks nothing and says "vedi Comune di Montemonaco" /
  "vedi Comune di Montegiorgio"; both parents are spring-fed. `Groundwater`, `low`, `notes` say the link
  is a cross-reference.

Merged comuni (the 2003 book still has one sheet per former comune; the row combines them):

| Present comune | Sheets combined | Result |
|---|---|---|
| Vallefoglia (041068) | Colbordolo, Sant'Angelo in Lizzola | Mixed |
| Terre Roveresche (041070) | Barchi, Orciano di Pesaro, Piagge, San Giorgio di Pesaro | Groundwater |
| Colli al Metauro (041069) | Montemaggiore al Metauro, Saltara, Serrungarina | Mixed, `low` (parts differ) |
| Sassocorvaro Auditore (041071) | Sassocorvaro, Auditore | Mixed |
| Trecastelli (042049) | Castel Colonna, Monterado, Ripe | Groundwater |
| Valfornace (043058) | Pievebovigliana, Fiordimonte | Groundwater |

Comuni that left Marche or were absorbed before 2021 and therefore have no row: Pennabilli, Novafeltria,
Sant'Agata Feltria, San Leo, Casteldelci, Maiolo, Talamello (to Emilia-Romagna in 2009), Monteciccardo
(into Pesaro 2019), Acquacanina (into Fiastra).

## Current corroboration (README only, not row evidence)

Opened on 2026-12-10; they describe today's operators and agree with the direction of the 2003 sheets:

- **Viva Servizi** (ATO 2, Ancona): 87 springs and 35 wells, Gorgovivo the main source, 93.7% of the
  2024 withdrawal from springs — <https://www.vivaservizi.it/images/bilanci/BILANCIO%202024%20interattivo%20Definitivo.pdf>
  and <https://www.vivaservizi.it/acqua-potabile/fonti-di-approvvigionamento>.
- **CIIP** (ATO 5, Ascoli Piceno and Fermo): "Il sistema è alimentato da tre principali acquedotti:
  Pescara d'Arquata, Monti Sibillini e Vettore", the Pescara fed by the Capodacqua, Pescara del Tronto and
  Forca Canapine springs — <https://www.ciip.it/la-nostra-rete/>.
- **Marche Multiservizi** (ATO 1): "La provincia di Pesaro e Urbino si caratterizza per una prevalenza di
  approvvigionamento da acque superficiali (57,7%)" — <https://www.gruppomarchemultiservizi.it/servizi/acqua/in-buone-acque>.

## What was tried and gave no per-municipality source

- **ISTAT Censimento delle acque per uso civile 2020** — abstraction by kind of source by region and river
  basin only; it is the table behind the existing regional average, not a source for these rows.
- **ARERA** — operator performance and quality indicators; no source type.
- **Regione Marche open data / WFS** — the "Aree di salvaguardia delle captazioni idropotabili" service
  (<https://contenuti.regione.marche.it/Regione-Utile/Ambiente/Tutela-delle-acque/Aree-di-salvaguardia-delle-captazioni-idropotabili>)
  maps capture works and lists the comuni they interest, but the layer is per capture, not per supply, and
  a comune normally has several; it was not used for rows. `dati.regione.marche.it` has no supply-source
  table per comune.
- **VeSA / ASUR Marche analytical reports** — one report per sample point from 2018 on; they give the
  point name (often the aqueduct) but not the source type.
- **Utility pages (ASET, Marche Multiservizi, Centro Marche Acque, ASTEA, Tennacola)** — company-level
  figures or service charters, no per-comune source type; not used for rows.

## What was not searched

Nothing: every one of the 227 municipalities has a sheet in the ARPA book, so no row is
`not searched (time box)`. The gap is not coverage but **age** (see the first merge warning).

## Merge warnings

1. **The whole file is a 2002 snapshot.** The ARPA book reports the 2001-2002 survey, printed in 2003.
   It describes the aqueducts as they were before the present ATO operators (Viva Servizi, CIIP,
   Marche Multiservizi, ASET, Tennacola, ASTA/ASTEA, Centro Marche Acque) took over. The categories agree
   with what the operators say today, but a re-check against current operator pages is worthwhile before
   treating any single row as current. Confidence is `medium` for exactly this reason; it is not a
   statement about the quality of the evidence.
2. **221 `medium` rows rest on tick boxes.** For them the sheet only says which kinds feed the main
   aqueduct, not their shares. Where both groundwater and surface water are ticked the row is `Mixed`
   by the "no kind above 50%" rule; that is a reading of the ticks, not a published share.
3. **`Mixed` rows (18)** — Acqualagna, Fano, Fermignano, Gabicce Mare, Macerata Feltria, Mercatello sul
   Metauro, Mombaroccio, San Costanzo, Sant'Angelo in Vado, Urbania, Urbino, Vallefoglia, Colli al Metauro,
   Sassocorvaro Auditore, Osimo, Sirolo, Cingoli, Tolentino. Fano in particular is fed from the Metauro at
   Ponte degli Alberi/Tavernelle plus wells and springs, with no share given.
4. **Three `low` rows** — Colli al Metauro (merged parts disagree) and Montalto delle Marche, Montappone
   (sheet cross-refers to another comune's aqueduct).
5. **Merged comuni** — the six rows in the table above combine sheets of comuni abolished after 2003.
   `notes` lists the sheet and page of each part.
6. **Pesaro-Urbino is split over five PDFs.** Each row cites the part that holds its sheet; do not assume
   `Libro-bianco-Pesaro-1.pdf` covers the whole province.
7. **Population** is `POP_2021` from the LAU file for all 227 rows; none missing.
8. **`current_category` / `current_value_type` are blank** on purpose: the existing pipeline value for
   Marche is the ISTAT regional average in `data/places_it_average_communes.csv`, which is not a source
   for these rows.
9. **Name spellings.** The book uses 2003 spellings: MONTECAVALLO (Monte Cavallo), MONTEFANO (Montefano),
   MONTELUPONE (Montelupone), MONTEPORZIO (Monte Porzio), MONTEGRIMANO (Monte Grimano Terme), BORGOPACE
   (Borgo Pace), FRATTEROSA (Fratte Rosa), PIEVETORINA (Pieve Torina), SERRAVALLE DEL CHIENTI (Serravalle di
   Chienti), MONTE CALVO IN FOGLIA (Montecalvo in Foglia), and the merged names above. All mapped in
   `scripts/build_csv.py`.

## Re-checked before committing

Five `found` rows were drawn at random on 2026-12-10, their PDF page reopened and the tick, category and
file confirmed:

| Municipality | Category | Sheet | What it shows |
|---|---|---|---|
| Montottone (109027) | Groundwater | Ascoli p. 136, code 44052 | main aqueduct "Monte Sibilini (Foce)", CIIP; only *sorgenti* ticked |
| San Ginesio (043046) | Groundwater | Macerata p. 124, code 43046 | "COMUNITARIO DEL FARGNO"; only *sorgenti* ticked |
| Montemarciano (042027) | Groundwater | Ancona p. 87, code 42027 | "gorgovivo"; only *sorgenti* ticked |
| Monte Cavallo (043027) | Groundwater | Macerata p. 84, code 43027 | "COL DEL LUPO"; only *sorgenti* ticked |
| Matelica (043024) | Groundwater | Macerata p. 77, code 43024 | "POZZI CAPRIGLIA" E "SORGENTI"; *pozzi* and *sorgenti* ticked |

All eight PDF URLs in the table above were requested on 2026-12-10 and returned a valid PDF (the
Pesaro-Urbino files needed no repair; the mis-named `Libro-bianco-Pesaro.pdf` on the same server is a
different, broken file and is not cited).

## Reproducing

```bash
mkdir -p /tmp/opencode/iti3 && cd /tmp/opencode/iti3
curl -O https://www.arpa.marche.it/images/pdf/libro_bianco/Libro-bianco-Ancona.pdf
curl -O https://www.arpa.marche.it/images/pdf/libro_bianco/ascoli_piceno/Libro-bianco-Ascoli.pdf
curl -O https://www.arpa.marche.it/images/pdf/libro_bianco/macerata/Libro-bianco-Macerata.pdf
for i in 1 2 3 4 5; do curl -o pesaro$i.pdf \
  https://www.arpa.marche.it/images/pdf/pesaro/Libro-bianco-Pesaro-$i.pdf; done
python3 data/search/IT_ITI3/parse_libro.py     # -> libro_bianco.json, libro_bianco_sheets.csv
python3 data/search/IT_ITI3/build_csv.py       # -> data/search/IT_ITI3.csv
python3 data/search/validate_countries.py IT_ITI3
```

Nothing downloaded is committed.
