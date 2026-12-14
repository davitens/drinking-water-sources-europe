# Piemonte (ITC1) — main drinking-water source per comune

Output: `data/search/IT_ITC1.csv` — **1,181 rows**, one per GISCO LAU 2021 unit of the eight
Piemonte provinces (`LAU_ID` prefixes 001 Torino, 002 Vercelli, 003 Novara, 004 Cuneo,
005 Asti, 006 Alessandria, 096 Biella, 103 Verbano-Cusio-Ossola), total population 4,273,210
(POP_2021). The list is `data/search/IT_ITC1/municipalities.csv`.

## Counts

| Status | Rows | Population |
|---|---|---|
| found | 1,137 | 4,212,049 |
| needs check | 13 | 47,114 |
| no source found | 31 | 14,047 |
| **total** | **1,181** | **4,273,210** |

| found_category | Rows |
|---|---|
| Groundwater | 1,105 |
| Surface water | 16 |
| Mixed | 16 |
| blank (needs check / no source found) | 44 |

| Confidence | Rows |
|---|---|
| medium | 267 (264 from the three Piani d'Ambito registers + Alba, Chiaverano, Asti) |
| low | 870 (utility-level operator statements) |
| blank | 44 |

Sessions of 2026-12-14: first pass found 743 → 949, needs check 402 → 196; second pass
949 → **993**, needs check 196 → 152; third pass (this one) 993 → **1,137**, needs check
152 → **13**, no source found 36 → 31, population found 3,917,597 → **4,212,049**
(+294,452). Status changes of this pass: 141 `needs check` → `found`, 3
`no source found` → `found`, 2 `no source found` → `needs check` (Carrega Ligure, Costa
Vescovato and Roccaforte Ligure now have a register line; Mongiardino Ligure and Voltaggio
have works of both kinds and no flow).

### Third pass: the ATO 6 register, and the operators that at last publish a share

This pass did not touch a single `found` row. It added three per-comune registers' worth of
evidence where the previous pass had only the operator's total, and it read four operators'
own statements for the comuni whose works stand in another comune.

**ATO 6 Alessandrino — the register that did not exist last time.** The Ente approved a new
Piano d'Ambito (2027-2056) on 20 April 2026 and published, under the post "Nuovo Piano
d'Ambito dell'Egato6 per gli anni 2027/2056", an annex **A1.2.2 "Tabelle impianti — Fonti di
approvvigionamento"** that the 2007 plan never had: 750 works, 121 comuni, one line per work
with its comune, its `Tipologia` (`Pozzo` 343, `Sorgente` 333, `Presa acqua superficiale` 74),
its flows and its `Gestore` (`GESTIONE ACQUA` 313, `SOGERI` 303, `ECONOMIA` 82, `COMUNI
RIUNITI` 51). It is the same kind of "tank register" as the ATO 2 and ATO 4 annexes, and it
settles 58 comuni of the 152 left open — 51 `Groundwater` (no surface intake registered in the
comune) and 7 `Surface water`: Albera Ligure (t. Albirola), Arquata Scrivia (Scrivia), Belforte
Monferrato (Rio Ceci), Cabella Ligure (the five rii), Carrega Ligure, Fabbrica Curone (Borbera,
Cosorella, Agnellasca) and Gavi (Lemme). Flows are read from the register's own `Portata
massima (l/s)` and `Portata media (l/s)` columns (`data/search/IT_ITC1/ato6_fonti.py`).

**The 16 Gestione Acqua comuni with no work of their own.** Their network is fed by
adduction, so the register cannot type them. The plan's own volume balance for 2023 is quoted
instead (A3.2): "si attesta intorno ai 50.800.000 m3, suddivisi quasi equamente tra i prelievi
da pozzi (24 M m3) e da corsi d'acqua e bacini (25,5 M m3), mentre le sorgenti ... rappresentano
una quota parte molto limitata" — no kind above half, so **Mixed**, `low`, utility-level. This
also contradicts, and is preferred to, the operator's own counts (Gestione Acqua's registered
capacity is 87% wells and springs): the balance is in cubic metres, the counts are not.

**Belforte's two remaining comuni** (Montaldeo, Mornese) are typed from the same register read
as an operator statement: Comuni Riuniti's 51 works are 35 wells and springs (226.18 l/s of
capacity, 60.50 l/s mean) against 16 surface intakes (12.38 l/s, 11.13 l/s) → `Groundwater`,
`low`, utility-level.

**Egea/Aeta — 30 comuni.** Two statements, one per comune and one per operator:
- **Alba**: the comune's own page lists the three sources of the municipal network with their
  flows — ACALAC 47 l/s, the Tanaro potabilisation plant 140 l/s, the Roero well field 55 l/s.
  The Tanaro alone is 58% of the 242 l/s, so **Surface water**, `medium`, water body fiume
  Tanaro.
- **the other 29**: Aeta's written answer to Gazzetta d'Alba (27 March 2018) gives the only
  share ever published for Tecnoedil, the Egea company that runs this network: "l'acqua che
  distribuisce proviene per il 20 per cento dal fiume Tanaro, per il 60 per cento dai pozzi del
  Roero ed altri pozzi comunali e per il 20 per il cento dall'Acquedotto delle Langhe". Wells
  alone are 60%, above half → **Groundwater**, `low`, utility-level. (The ATO 4 register had
  already shown the 54 wells of the three inter-municipal fields and the single Tanaro intake;
  what was missing was the share, and this is it.)

**Idrablu — 16 comuni.** The operator's ISO 14001 scope, declared for every comune it manages
and printed with the list of those comuni, is "Erogazione del servizio idrico integrato:
captazione sorgenti e distribuzione acque per uso potabile …": springs only, no well and no
surface intake. The ATO 1 2024 report adds the scheme sentence for five of them ("l'acquedotto
di valle adduce l'acqua prelevata da sorgenti in quota in val Bondolero (comune di Baceno)
alimentando per caduta le reti acquedottistiche poste a valle", naming Domodossola,
Montecrestese, Masera, Crodo and Premia) → **Groundwater**, `low`, utility-level.

**ATO 2 — 17 comuni with no work of their own** (Cordar Biella 7 of 9, SII 4 of 5, Cordar
Valsesia 2 of 3, and the four comuni whose OrSII operator cell is garbled). The plan's census
of the ATO counts, in use, 929 springs, 196 wells and 45 surface intakes out of 1,167 works
(Tabella 7) and states that "meno del 4% degli acquedotti analizzati utilizza acque superficiali
trattate" → **Groundwater**, `low`, utility-level. The four comuni whose register mixes the two
kinds with contradictory flows (Biella, Donato, Sordevolo, Ailoche) were kept out of this
statement except Biella, which a regional act settles (below).

**Biella.** Two regional acts name the springs that feed the municipal acquedotto: DD
567/A1604C/2023 defines the safeguard areas "di ventiquattro sorgenti potabili … ubicate nel
Comune di Biella (località Valle Oropa), gestite dal CO.R.D.A.R. S.p.A. Biella Servizi e a
servizio dell'acquedotto del medesimo comune", and DD 1231 of 01/08/2024 grants Cordar the
"Concessione di derivazione d'acqua ad uso Potabile, da un gruppo di 24 sorgenti del torrente
Oropa". The register's mean flows agree (29.82 l/s from springs against 6.50 l/s from the two
intakes, 82% groundwater) even though its capacity column does not → **Groundwater**, `low`,
with the disagreement written into the notes.

**Chiaverano.** The president of the Società Cooperativa Acqua Potabile di Chiaverano, the
only operator of the comune: "le nostre risorse idriche che derivano da una decina di sorgenti
nel versante della Serra" → **Groundwater**, `medium` (per-comune, one operator, springs only).

**Druogno, Moransengo, Tonengo — the three unreadable operator cells.** The OrSII 2025 ATO 1
annex reads in full for Druogno: "ECONOMIA (ex comma 5, art. 148, D.lgs. 152/2006)
deliberazione Consiglio Comunale n. 37 del 24/12/2024 gestione Acqua Novara VCO S.p.A. dal
01/01/2026", which Acqua Novara.VCO confirms ("Acqua Novara.VCO diventa gestore a Druogno e
Miazzina") → its network statement (442 springs, 275 wells, 39 surface intakes), `low`. The
ATO 5 annex gives the operator of Moransengo and Tonengo (Consorzio dei Comuni per
l'Acquedotto del Monferrato), whose own plan sheet draws its whole supply from the eleven
Giarrea wells at Saluggia → **Groundwater**, `low`, utility-level.

## What the evidence is, and what it is not

Three kinds of rows, in this order of quality:

1. **Per-comune registers of the abstraction works** (264 rows, `confidence=medium`). The Piani
   d'Ambito of ATO 2 (140), ATO 4 (66) and ATO 6 (58) publish one line per intake with its
   comune, its type (`Sorgente`, `Pozzo`, `Acque superficiali` / `Presa acqua superficiale`) and
   its flow, exactly the "tank register" the country brief asks for. None of them is an
   average: they give the works.
2. **Per-comune or per-operator statements** that name the source of one comune: Alba (its own
   page with three sources and their flows), Chiaverano (the cooperative's springs), Asti (ASP's
   Cantarana well field), and the Biella regional acts.
3. **Utility-level statements** (870 rows, `confidence=low`, "utility-level" in `notes`). The
   operator of the ATO says what its whole network distributes; it is not a measurement for the
   comune. The operator of each comune is read from the per-comune table "DETTAGLIO GESTIONI
   PER COMUNE" of the Regione Piemonte *Osservatorio regionale dei servizi idrici integrati*,
   Anno 2025 (data updated December 2025), one annex per ATO.

### ATO 2 (Biellese-Vercellese-Casalese) — 151 rows

Annex **A1.2.2 "Tabelle impianti - Fonti di approvvigionamento"** of the ATO 2 Piano d'Ambito
2024-2053 (`data/search/IT_ITC1/ato2_fonti.py`): 1,223 works, each with comune, `Tipologia`,
`Portata massima`, `Portata media [l/s]`, `Attuale gestore` and UTM 32N coordinates.
1,212 parse; 146 comuni.

- Works marked "ATTUALMENTE NON IN USO" are dropped (44 of them).
- A comune whose works are all springs and/or wells is **Groundwater** (130 comuni); a comune
  whose works are all `Acque superficiali` is **Surface water** (9 comuni, 8 in the file).
- 4 comuni are still `needs check` because the mean flow and the installed capacity point at
  different kinds: **Donato**, **Sordevolo**, **Ailoche** (Biella was settled this pass, above).
- Only intakes standing in the comune are counted, so a comune fed by another comune's field
  would not appear. That was the case of the 19 ATO 2 comuni still `needs check` at the start of
  this pass (Cordar Biella 9 and Biella with it, SII 5, Cordar Valsesia 3, 4 rows with a garbled
  operator cell); AM+ (9) and ASM Vercelli (2) had been settled by reading the annex as an
  operator-level statement (`operators_ato2_ato4.py`), and 17 of the 19 are now settled on the
  ATO 2 census (Tabella 7 of A3.2) and on the regional acts for Biella.
- The 8 `Surface water` rows carry the water body in the `water_body` columns: Sagliano Micca
  (Presa Cervo), Vocca (ten rii), Caprile (Tassere), Valduggia (Stronella), Coggiola (Rio
  Ardeccia), Tollegno (Rio Stono), Andorno Micca (Rio Sobbia), Muzzano (Presa Janca).
  Coordinates are the annex's own "Coordinate X/Y" (EPSG:32632) converted to WGS84.

### ATO 4 (Cuneese) — 82 rows

Annex **A1.2.3 "TI 1 - Fonti di approvvigionamento"** of the ATO 4 Piano d'Ambito 2018-2047
(`data/search/IT_ITC1/ato4_fonti.py`): 1,531 works with the comune where the work stands, the
**"Comune servito"**, the `Tipo` (`Sorgente` / `Pozzo` / `Presa`), the mean flow and the
`Gestore`. 180 comuni. A work is counted both for the comune where it stands and for the
comune it serves (the `Comune servito` cell is empty on a third of the rows).

- Every `Presa` in the whole province is one: "Presa Tanaro Tefin" in Alba, with no flow, and
  it is the only work registered in Alba — which is why Alba is typed from its own page and not
  from the register.
- The other 66 comuni of the register that were `needs check` are **Groundwater**: springs
  and wells only, mean flows summed in the row.
- ACDA's 980 works dominate the register; the rows still name the `Gestore` the annex gives.
- 16 rows carry the register as an **operator-level** statement (ALSE, SISI, Alpi Acque), and
  the 29 Egea/Aeta comuni are now settled by the Tecnoedil share (see above).

### ATO 6 (Alessandrino) — 76 rows

Annex **A1.2.2 "Tabelle impianti - Fonti di approvvigionamento"** of the ATO 6 Piano d'Ambito
2027-2056 (`data/search/IT_ITC1/ato6_fonti.py`): 750 works, 121 comuni, with `Codice RIL`,
comune, name, locality, `Tipologia`, depth, altitude, the daily and yearly volumes where known,
`Portata massima (l/s)`, `Portata media (l/s)` and `Gestore`.

- 58 comuni are **`medium`**: 51 all-groundwater, 7 all-surface (water bodies in the
  `water_body` columns).
- 10 comuni with works of both kinds and no flow for at least one of them stay `needs check`
  with the counts in the notes: Bosio, Casaleggio Boiro, Francavilla Bisio, Lerma, Molare,
  Mongiardino Ligure, Novi Ligure, Ovada, Pozzol Groppo, Voltaggio.
- 16 Gestione Acqua comuni with no work of their own are **Mixed** at utility level (A3.2);
  2 Belforte comuni are **Groundwater** at utility level (the operator's own works).

### Operator statements (870 rows, all `confidence=low`)

| Operator (comuni) | What the source says | Category |
|---|---|---|
| SMAT (292, ATO 3 Torinese) | "il 64% del volume dell'acqua distribuita proviene da pozzi, il 17% da sorgenti ed il 19% da fonti di origine superficiale" → 81% groundwater | Groundwater |
| Acqua Novara.VCO (136, ATO 1) | "442 sorgenti naturali", "275 pozzi", "39 punti di prelievo (derivazioni) da torrenti e laghi" — 717 of 756 works groundwater | Groundwater |
| ACDA (106, ATO 4 Cuneese) | 2024: 34.51 Mm³ springs + 7.06 Mm³ wells, and "non vi è stato alcun prelievo da corsi d'acqua, laghi o bacini artificiali" | Groundwater |
| Consorzio Comuni Acquedotto Monferrato (96, ATO 5) | "Il sistema acquedottistico del Consorzio è alimentato dal campo pozzi di Cascina Giarrea" (Saluggia, VC) | Groundwater |
| Amag / SoGeRI (59, ATO 6) | 83 wells, 30 springs, 5 intakes from surface watercourses, 1 artificial lake | Groundwater |
| Acquedotto Valtiglione (35, ATO 5) | well field at località Daghina, Ferrere, plus imports from ASP (Cantarana) and CCAM (Cascina Giarrea) | Groundwater |
| Acquedotto della Piana (18, ATO 5) | eleven well fields, no spring or surface intake | Groundwater |
| CALSO (17, ATO 4) | "captazione da falde artesiane e pozzi", water collected "da una serie di sorgenti naturali" | Groundwater |
| AM+ (9, ATO 2) | 35 works in use, all "Pozzo", no spring, no surface intake | Groundwater |
| ASM Vercelli (2, ATO 2) | 28 works in use, all "Pozzo" | Groundwater |
| ALSE (9), SISI (3), Alpi Acque (4) (ATO 4) | 28, 7 and 59 works respectively, springs and wells only, **no "Presa"** | Groundwater |
| Tecnoedil / Egea Aeta (29, ATO 4) | "per il 20 per cento dal fiume Tanaro, per il 60 per cento dai pozzi del Roero ed altri pozzi comunali e per il 20 per il cento dall'Acquedotto delle Langhe" (2018) | Groundwater |
| Idrablu (16, ATO 1) | ISO 14001 scope: "captazione sorgenti e distribuzione acque per uso potabile" over the 18 comuni it serves | Groundwater |
| Comuni Riuniti Belforte (2, ATO 6) | 51 registered works: 35 wells/springs (60.50 l/s mean) against 16 surface intakes (11.13 l/s) | Groundwater |
| ATO 2 census (17, ATO 2) | 929 springs, 196 wells, 45 surface intakes in use; "meno del 4% degli acquedotti analizzati utilizza acque superficiali trattate" | Groundwater |
| Acqua Novara.VCO for Druogno (1) | the operator took over the Druogno network on 01/01/2026; 717 of its 756 works are groundwater | Groundwater |
| CCAM for Moransengo, Tonengo (2) | the Consorzio draws its whole supply "dal campo pozzi ubicato in Cascina Giarrea … 11 pozzi" | Groundwater |
| Gestione Acqua (16, ATO 6) | ATO 6 2023: 24 Mm³ from wells, 25.5 Mm³ from watercourses and basins, springs "una quota parte molto limitata" | Mixed |
| ASP (1, Asti) | "ha origine dal campo pozzi di Cantarana … tredici pozzi" — the utility serves only Asti | Groundwater (city-level) |

`needs check` (13) is used where the operator is known but neither a per-comune register nor a
published share exists:

- **10 ATO 6 comuni** whose registered works are of both kinds and carry no flow for at least
  one of them (Bosio 1 well and 4 surface intakes; Casaleggio Boiro 3 springs and 2 intakes;
  Francavilla Bisio 3 wells and 1 intake; Lerma 3 springs and 2 intakes; Molare 19 and 2;
  Mongiardino Ligure 29 springs and 1 intake; Novi Ligure 12 wells and 2 intakes; Ovada 18
  groundwater works and 3 intakes; Pozzol Groppo 2 and 2; Voltaggio 8 and 12). The count of
  works is not a share, and the register gives no flow for the surface intakes of seven of them.
  **Novi Ligure is the largest single gap left (27,786 people).**
- **3 ATO 2 comuni** whose register's two columns disagree: Donato (16 springs, 24.96 l/s mean,
  against a 40 l/s Viona intake with no mean flow), Sordevolo (8 springs with no flow against
  the Elvo intake at 10.70 l/s), Ailoche (9 springs, 2.49 l/s, against 1 intake at 1.00 l/s).

`no source found` (31): comuni in "gestione in economia" or with no work of their own that were
not searched individually (`not searched (time box)`): Burolo, Fenestrelle, Palazzo Canavese,
Perrero, Prali, Roure, Salza di Pinerolo, Strambinello, Vallo Torinese, Varisella, Battifollo,
Bergolo, Bosia, Casteldelfino, Castelnuovo di Ceva, Lequio Berria, Monasterolo Casotto, Priero,
Rocchetta Belbo, Scagnello, Torre Bormida, Vinadio, Castello di Annone, Carrosio, Anzola
d'Ossola, Baceno, Formazza, Gurro, Miazzina, Trasquera, Vanzone con San Carlo.

## Datasets and pages used

| Source | URL | What it gives |
|---|---|---|
| EGATO 6 Alessandrino, Piano d'Ambito SII 2027-2056, A1.2.2 Tabelle impianti — Fonti di approvvigionamento | https://www.ato6alessandrino.it/wp-content/uploads/2026/04/A1.2.2-Fonti-di-approvvigionamento.pdf (index: https://www.ato6alessandrino.it/2026/04/21/nuovo-piano-dambito-dellegato6-per-gli-anni-2027-2056/) | **Per-comune register of the ATO 6 works**: 750 works, 121 comuni, type + flows + gestore |
| EGATO 6 Alessandrino, Piano d'Ambito 2027-2056, A3.2 Analisi della disponibilità della risorsa idrica | https://www.ato6alessandrino.it/wp-content/uploads/2026/01/A3.2_3493-04-00200_Analisi-disponibilita-risorsa.pdf | ATO 6 balance 2023 (24 Mm³ wells, 25.5 Mm³ watercourses, springs very small) and the surface intakes by torrent and comune |
| EGATO 6 Alessandrino, Piano d'Ambito 2027-2056, A1.1 Ricognizione delle reti e degli impianti | https://www.ato6alessandrino.it/wp-content/uploads/2026/01/A1.1_3493-02-00100_Ricognizione_reti_impianti.pdf | The eleven supply systems with the yearly volume of each capture work, population served (no per-comune list) |
| EGATO 2 Piemonte, Piano d'Ambito SII 2024-2053, A1.2.2 Tabelle impianti — Fonti di approvvigionamento | https://drive.google.com/file/d/1i0V10y-mYJ3RUTAqA1hrjzOsjRCxodjq/view (index: https://www.egato2piemonte.it/piano-dambito-pda/) | **Per-comune register of the ATO 2 works**: 1,223 works, 146 comuni, type + mean flow + gestore |
| EGATO 2 Piemonte, Piano d'Ambito 2024-2053, A3.2 Disponibilità attuale e futura della risorsa idrica | https://drive.google.com/file/d/1JBv0T7MXorB4AZKETxDcv94-3Dy5JibW | Tabella 7: 929 springs, 196 wells, 45 surface intakes in use; Tabella 4: the ten surface intakes with comune and capacity |
| EGATO 4 Cuneese, Piano d'Ambito SII 2018-2047 (aggiornamento), A1.2.3 TI 1 Fonti di approvvigionamento | https://lnx.ato4cuneese.it/wp/wp-content/uploads/2026/12/AggPAmbito18/A1.2_ricognizioneRetiImp_ACQ/A1.2.3_tabelle%20impianti/3247-02-00601_TI%201%20-Fonti%20di%20approvvigionamento.pdf | **Per-comune register of the ATO 4 works**: 1,531 works, 180 comuni, "Comune servito", type, mean flow, gestore |
| Comune di Alba, "Acquedotto" (Lavori pubblici) | https://www.comune.alba.cn.it/it/page/acquedotto-4 | The three sources of the municipal network with their flows (ACALAC 47, Tanaro plant 140, Roero wells 55 l/s) and the zones each serves; page updated 26/07/2023 |
| Gazzetta d'Alba, "Aeta (partner industriale Egea), Acda (società pubblica), due sistemi a confronto" (27/03/2018) | https://www.gazzettadalba.it/2018/03/aeta-partner-industriale-egea-acda-societa-pubblica-due-sistemi-a-confronto/ | Tecnoedil's own split: 20% Tanaro, 60% Roero and municipal wells, 20% Acquedotto delle Langhe |
| Idrablu S.p.A., "Informazioni ambientali" | https://idrablu.it/informazioni-ambientali/ | ISO 14001 scope: "captazione sorgenti e distribuzione acque per uso potabile", with the list of the 18 comuni |
| Autorità d'Ambito n. 1, Relazione tecnico-gestionale SII 2024 (Allegato A, delib. 422/2025) | https://www.ato1acquepiemonte.it/Allegati/News/Relazione%20tecnico-gestionale%20SII%202024.pdf | §4.2 Idrablu; the val Bondolero spring scheme feeding Domodossola, Montecrestese, Masera, Crodo, Premia; the eight ATO 1 comuni in economia |
| Acqua Novara.VCO, "Chi siamo: storia e valori" | https://acquanovaravco.eu/la-nostra-societa/ | 442 springs, 275 wells, 39 surface intakes, 138 comuni; the 2026 takeover of Druogno and Miazzina |
| ATO 5 Astigiano Monferrato, Piano d'Ambito, scheda monografica "Acquedotto del Monferrato" | https://www.ato5astigiano.it/attivita/programmazione/piano_ambito/schede_monografiche/ccam.pdf | CCAM's eleven Giarrea wells and the per-comune reservoirs and volumes (Moransengo, Tonengo) |
| Regione Piemonte, Osservatorio regionale SII, Relazione 2025 — allegato ATO 5 | https://www.regione.piemonte.it/web/media/40431/download | ATO 5: 96 wells, 0 springs, 0 surface intakes, 27.76 Mm³; operator per comune (Moransengo Tonengo → CCAM) |
| Regione Piemonte, DD 567/A1604C/2023 — aree di salvaguardia di 24 sorgenti a Valle Oropa (Biella) | https://trasparenza.regione.piemonte.it/media/8443/download | The 24 Valle Oropa springs that serve Biella's acquedotto, with the holder (Cordar) |
| La Sentinella del Canavese, "Chiaverano, l'acquedotto gestito dalla cooperativa regge contro la siccità" (19/05/2023) | https://lasentinella.it/cronaca/2023/05/19/chiaverano_lacquedotto_gestito_dalla_cooperativa_regge_contro_la_siccita-12816630/ | "una decina di sorgenti nel versante della Serra" |
| Regione Piemonte, Osservatorio regionale SII, Relazione 2025 (ATO 1-6 annexes) | https://www.regione.piemonte.it/web/tematiche/ambiente-territorio/ambiente/acqua/servizio-idrico-integrato (annexes `.../media/documenti/2026-02/02-allegato_ato_1.pdf` … `_ato_6.pdf`) | **Operator per comune** (1,180 comuni) and the ATO abstraction split; the join key of every utility-level row |
| Regione Piemonte, Relazione SII 2025, sintesi | https://www.regione.piemonte.it/web/sites/default/files/media/documenti/2026-02/01_relazione_sii_2025.pdf | Regional totals: 5,356 sources, 131.99 Mm³ springs, 359.02 Mm³ wells, 94.71 Mm³ surface (2024) |
| SMAT, Servizi idrici integrati | https://www.smatorino.it/servizi-idrici-integrati | 64% wells / 17% springs / 19% surface, 293 comuni (rechecked 2026-12-14) |
| SMAT, Bilancio 2024 | https://www.smatorino.it/wp-content/uploads/2025/07/BILANCIO-SMAT-31-12-2024-light.pdf | 2024: pozzi 64%, sorgenti 17%, superficiale 19%; 848 wells, 1,112 springs, 8 draining trenches, 28 surface intakes |
| Acqua Novara.VCO, Gestione acquedotti | https://www.acquanovaravco.eu/gestione-acquedotti | 442 springs, 275 wells, 39 torrent/lake intakes, 140 comuni (rechecked 2026-12-14) |
| ACDA, Bilancio di sostenibilità 2024 | https://www.acda.it/acda122/wp-content/hidden/uploads/2025/09/ACDA-Bilancio-di-Sostenibilita-2024.pdf | 34.51 Mm³ springs, 7.06 Mm³ wells, 0 surface; 740 sources (rechecked 2026-12-14) |
| ACDA, Sorgenti e pozzi per comune | https://www.acda.it/sorgenti-per-comune | Per-comune count of springs and wells — a cross-check, not used as a row value |
| CCAM, Fascicolo di bilancio 2024 | https://ccam.it/wp-content/uploads/2026/03/fascicolo-bilancio-2024.pdf | "alimentato dal campo pozzi di Cascina Giarrea" |
| Gruppo AMAG, Report 2024 | https://www.gruppoamag.it/wp-content/uploads/Report-Gruppo-Amag-2024.pdf | 83 wells, 30 springs, 5 surface intakes, 1 artificial lake, 60 comuni |
| ATO 5, Delibera 22/2022 (Piano d'Ambito, PNRR) | https://ato5astigiano.it/registropubblicazione/delibere/2022/del_2022_10_28_22.pdf | Valtiglione well field at Ferrere; Piana's eleven well fields |
| ASP, Acquedotto Città di Asti | https://asp.asti.it/idrico-integrato/acquedotto | Cantarana well field, thirteen wells |
| SII, L'azienda e lo statuto | https://www.siispa.it/l-azienda/l-azienda-e-lo-statuto | "sorgenti, acque superficiali, invasi e falde profonde" |
| ACOS, Company profile 2025 | https://www.acosspa.it/wp-content/uploads/2026/03/Bochure_Definitiva-2025_compressed.pdf | Gestione Acqua: 98 capture points, 131 wells, 73 comuni |
| ACOS, "Progetto: acqua da bere" (FestACOS 2024) | https://www.acosspa.it/wp-content/uploads/2019/05/FestACOS-presentazione-acqua.pdf | 131 wells, 98 capture points, the three capture types (pozzo, sorgente, subalveo) |
| CALSO, Chi siamo | https://calso.org/azienda/chi-siamo/ | "captazione da falde artesiane e pozzi"; the network collects water "da una serie di sorgenti naturali localizzate tra la Liguria e il Piemonte" |
| SIRI, WFS `decsiraogc_derivazioni:Derivazione` (Regione Piemonte) | https://gisserver.territorio.csi.it/geoserver/decsiraogc_derivazioni/ows | 1,680 drinking-water concessions with flow, holder and point; the linked works are withheld from the public `operecaptazione` layers, so no comune can be attributed |

## Helper scripts

- `data/search/IT_ITC1/ato6_fonti.py` — parses the ATO 6 A1.2.2 annex (`pdfplumber`, 14
  columns), aggregates the works per comune and per gestore, applies the reading rules and fills
  the rows; `--operator` prints the register read as an operator statement.
- `data/search/IT_ITC1/utility_statements.py` — the utility- and ATO-level groups of this pass
  (Alba, the 29 Tecnoedil comuni, the 16 Idrablu, 2 Belforte, 16 Gestione Acqua, 17 ATO 2,
  Biella, Chiaverano, Druogno, Moransengo, Tonengo), one list of comuni per published statement.
- `data/search/IT_ITC1/ato2_fonti.py` — parses the ATO 2 annex (pdftotext `-layout`) and fills
  the rows; documents the reading rules in its docstring.
- `data/search/IT_ITC1/ato4_fonti.py` — reads the ATO 4 annex with `pdfplumber.extract_tables()`.
- `data/search/IT_ITC1/add_water_bodies.py` — adds the `water_body` columns and fills them for
  the ATO 2 surface-water rows (names + UTM32N→WGS84 coordinates from the annex).
- `data/search/IT_ITC1/operators_ato2_ato4.py` — reads the two Piani d'Ambito annexes as an
  **operator-level** statement (works per gestore and per type) and fills the 44 rows whose
  comune has no work of its own.
- `data/search/IT_ITC1/make_csv.py`, `parse_gestori.py`, `dl_wfs.py` — the first pass (operator
  per comune).

## Datasets found but not usable at comune level

- **SIRI — Sistema Informativo delle Risorse Idriche, "opere di captazione"** (Regione
  Piemonte WFS, `https://gisserver.territorio.csi.it/geoserver/decsiraogc_operecaptazione/ows`):
  17,917 wells, 1,628 springs, 4,510 surface intakes, 45 draining trenches and 650 "fontanili",
  **each with the ISTAT code of its comune**, but `flgUsoPotabile` is `"NO"` on all 24,750
  records, so the layer cannot separate drinking-water works from irrigation and industrial
  ones. It was therefore not used. The three Piani d'Ambito registers above supersede it for
  ATO 2, ATO 4 and ATO 6.
- **SIRI — "derivazioni" (water rights)**: 1,680 concessions flagged `flgUsoPotabile = "SI"`
  with mean flow, type of work and holder, but **no comune attribute**; still worth a
  point-in-polygon pass on the LAU layer.
- **ARERA** publishes operator performance, not source type; **ARPA Piemonte** publishes
  drinking-water quality per comune, not the kind of source; **ISTAT Censimento acque 2020** is
  regional only.
- **Egea Acque / Ireti per-comune analysis pages** (`egeacque.it/Qualita-acqua`): DNN
  `__doPostBack` links, no URL per comune, and since 1 December 2026 the company is merged into
  Ireti S.p.A.

## Regional figures (README only, never in the rows)

- ISTAT Censimento delle acque 2020, table 3 (used by `scripts/build_it_average.py`): Piemonte
  abstracts **87% groundwater (springs and wells), 13% surface water**. Every row of
  `data/places_it_average_communes.csv` for these 1,181 comuni is `Groundwater`,
  `value_type=average`; the CSV keeps that in `current_category` / `current_value_type`.
- OrSII 2025, regional total 2024: 585.73 Mm³ abstracted, of which 132.00 Mm³ springs,
  359.02 Mm³ wells, 94.71 Mm³ surface/lakes — 84% groundwater.
- ATO 6 A3.2, 2023: 50.8 Mm³ abstracted, 24 Mm³ wells, 25.5 Mm³ watercourses and basins,
  springs a very small part (the plan writes "quasi equamente" for the first two).
- ATO 5 annex 2025: 25.81 Mm³ abstracted in 2024, all from wells (0 springs, 0 surface).
- ATO 2 annex (June 2023): 73% wells, 15% springs, 12% surface intakes.
- ATO 3 annex 2025 (SMAT): 53.1 Mm³ springs + 202.0 Mm³ wells vs 61.7 Mm³ surface.
- ATO 1 annex 2025: 14.39 Mm³ springs + 50.39 Mm³ wells vs 5.08 Mm³ surface.
- ATO 4 Piano d'Ambito 2018-2047: 95.5 Mm³ abstracted, "il 64 % da sorgente, il 33% da acque
  sotterranee e il restante 3 % prelevato da acque superficiali"; 1,500 capture works "per
  l'87% circa da sorgenti, il 12% circa da pozzi".

## What was not searched

- **The 10 ATO 6 comuni** whose register mixes the two kinds without flow for the surface
  intakes (Novi Ligure above all, 27,786 people): next step is the ATO 6 A1.2.2 rows' missing
  flows from the operator (Gestione Acqua), or the per-comune water-safety plans (PSA).
- **Donato, Sordevolo, Ailoche**: the ATO 2 register's own two columns contradict each other.
  Next step: the ATO 2 A1.2.1 "Reti e impianti" sheets, which are image-only scans.
- **31 comuni in "gestione in economia"** (24 of them in ATO 3/ATO 5 mountain areas and 7 in
  ATO 1: Anzola d'Ossola, Baceno, Formazza, Gurro, Miazzina, Trasquera, Vanzone con San Carlo):
  not searched individually (`not searched (time box)`). The Regione Piemonte "aree di
  salvaguardia" determinations (one act per capture, indexed on
  `trasparenza.regione.piemonte.it`) are the fastest route left — that is how Biella, Premia and
  Malesco could be typed.
- Per-comune water-safety plans were not harvested; the per-comune quality pages that were
  opened (Gestione Acqua, Idrablu, Comuni Riuniti Belforte, BCV Acque) carry no source type.
- No profile of Ireti S.p.A. (the operator of the 30 former Egea comuni since 1 December 2026)
  was found that gives a per-comune source.

## Reuse terms

- 1,137 `found` rows; the 264 register rows come from the three Piani d'Ambito, whose sites
  carry a privacy notice only (`reuse = not stated` in `data/search/IT/reuse.csv`); the 870
  utility-level rows come from operators whose pages are also `not stated` (SMAT, ANVCO, ACDA,
  ASP, ACOS, CALSO, Idrablu), with four exceptions recorded as `not allowed` (Gazzetta d'Alba,
  La Sentinella del Canavese) or `allowed with conditions` (Comune di Alba CC-BY 4.0, ATO 5
  note legali, Regione Piemonte note legali). No `not allowed` source is used beyond short
  quotations with attribution.

## Merge warnings

- **267 rows are `medium`** because they rest on a per-comune register of works or on a
  per-comune statement, not on a measurement of distributed volumes. The share is computed from
  the registers' own "Portata media [l/s]" / "Portata massima (l/s)" columns (arithmetic on the
  source's per-work data, not an average over comuni). Imports from neighbouring comuni are not
  counted, so a comune can draw on a kind the register does not show.
- **870 rows are utility-level** (`low`): they say what the operator distributes, or what its
  registered works are made of, over its whole network — not what a measurement for that comune
  says.
- **Operator boundaries are not provincial.** ATO 2 = Biella + Vercelli + Casale Monferrato;
  ATO 5 = Asti + part of Alessandria; ATO 6 = Alessandria; ATO 1 = Novara + VCO; ATO 3 =
  Torino; ATO 4 = Cuneo. `lau_id` prefix therefore does not identify the operator.
- **The ATO 2 operator changed after the OrSII table was published**: from 1 May 2026 the
  Biellese, Vercellese and Casalese service passed from SII/Cordar/AM+/ASM Vercelli to **BCV
  Acque S.p.A.** (EGATO 2 deliberation 1057/2025). The `notes` of the register rows name the
  `Attuale gestore` of the plan (December 2025) and, where it differs, the OrSII cell.
- **The ATO 4 register is the 2017-2018 ricognizione** and the ATO 2 one the December 2025
  ricognizione: works commissioned or dismissed after them are not in them. The `Tipologia` and
  flows are the plans', not a 2026 measurement. The ATO 6 register is the December 2025
  ricognizione, published April 2026.
- **Egea Acque was merged into Ireti S.p.A. on 1 December 2026** ("fusa per incorporazione"),
  and egeacque.it is now a stub pointing at ireti.it: the 29 comuni typed `Groundwater` rest on
  a 2018 press statement of Tecnoedil, not on an Ireti document.
- **The ATO 6 surface-water rows name their water body from the register's own work names or
  the plan's A3.2**, not from a water-body register; `water_body_lat/lon` is blank for them
  because the annex gives no coordinates.
- `population` is POP_2021 from the GISCO LAU 2021 list, not the operator's figure.
- `lau_id` is the 6-digit ISTAT/GISCO code with leading zeros, untouched; 1,181 of 1,181
  covered. Moransengo (005079) and Tonengo (0050xx) are still two rows although they merged
  into Moransengo-Tonengo on 1 January 2023: the list is the LAU 2021 one.
- No share, year or population was invented; where a source gives only counts (wells, springs,
  intakes) the evidence says so and no percentage is claimed.
