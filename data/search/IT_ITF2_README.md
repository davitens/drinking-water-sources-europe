# ITF2 — Molise: drinking-water source search

Molise (NUTS 2 `ITF2`), 136 comuni of the provinces of Campobasso (070, 84 comuni) and
Isernia (094, 52 comuni). Population 296,547 (GISCO LAU 2021, `POP_2021`). One water
ambit for the whole region (`EGAM`, L.R. 4/2017); the bulk supplier is the regional
**ASR Molise Acque**, which delivers to the reservoirs of about 175 comuni in Molise,
Campania and Puglia, and the in-house operator `GRIM S.c.a.r.l.` took over the retail
service from 2022. Termoli is still run by **ACEA Molise** and Conca Casale by
**ACEA ATO 5** (Lazio).

- Table: `data/search/IT_ITF2.csv`
- Municipality list: `data/search/IT_ITF2/municipalities.csv` (filtered from
  `data/search/lau_2021_list.csv` on the prefixes 070 and 094)
- Build: `python data/search/IT_ITF2/build_it_itf2.py`
- Validate: `python data/search/validate_countries.py IT_ITF2`

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 136 | 296,547 |
| `needs check` | 0 | 0 |
| `no source found` | 0 | 0 |
| **Total** | **136** | **296,547** |

Sourced population: **100%** of the file.

| `found_category` (136 rows) | Confidence `medium` | Confidence `low` |
|---|---|---|
| Groundwater | 112 | 24 |
| Surface water / Mixed / Bank filtration / Desalinated | 0 | 0 |

`medium` is a statement that names the comune and the scheme or operator that supplies it,
with the kind of that supply stated. `low` is either a scheme named without the type of the
comune's own intake, or a utility-level statement that covers the comune but does not describe
its tap (always flagged "utility-level" in `notes`).

## Main datasets

### 1. ASR Molise Acque, *H2O* vol. 2 (2010) — the schemes and their comuni

<https://www.moliseacque.com/wp-content/uploads/2021/02/Molise-Acque-2.pdf>

The utility's own brochure, one chapter per scheme. It carries the only **per-comune
lists** found for three schemes, under the heading "I comuni molisani serviti sono":

- **Campate-Forme** (10): "L'acquedotto utilizza le sorgenti Campate e Forme e l'acqua
  emunta dai pozzi di Venafro" — Castel San Vincenzo, Colli al Volturno, Filignano,
  Montaquila, Pizzone, Pozzilli, Rocchetta al Volturno, Scapoli, Sesto Campano, Venafro.
- **Alto Molise** (6): springs Capo d'Acqua, Sant'Angelo di Vastogirardi, Fonte del Trocco
  di Belmonte del Sannio, Pezzella di Agnone, Sant'Erasmo — Agnone, Belmonte del Sannio,
  Castelverrino, Pietrabbondante, Poggio Sannita, Vastogirardi.
- **Basso Molise** (7): "L'acquedotto si avvale delle acque potabilizzate dall'impianto
  collocato appena a valle della diga di ponte Liscione" — Campomarino, Guglionesi, Larino,
  Portocannone, San Martino in Pensilis, Termoli, Ururi. The same chapter adds that
  "il comune di Guglionesi riceve acqua anche dall'Acquedotto Molisano Sinistro; il comune
  di Termoli ne riceve sia dall'Acquedotto Molisano Sinistro, sia dal Nucleo Industriale che
  gestisce un impianto di potabilizzazione di acque della diga del Liscione". This is the
  *former* state of those seven comuni; see dataset 7.
- **Iseretta** (3): Guardiaregia, Campochiaro, San Polo Matese.
- **Bojano** (1): "si serve delle acque di Santa Maria dei Rivoli - Maiella, sorgenti del
  fiume Biferno".
- The **Molisano Destro** chapter gives no list, but describes its intakes (Biferno
  galleries at Rio Freddo and Santa Maria dei Rivoli, Tammaro springs at Sepino) and says
  "circa il 60% delle risorse idriche dell'acquedotto alimenta il comune di Campobasso".

### 2. ASR Molise Acque, *Le strutture* — list of abstraction works

<https://www.moliseacque.com/le-strutture>

"Le disponibilità idriche per l'alimentazione dei sistemi acquedottistici sono sostenute
da captazioni di sorgenti e pozzi", followed by each spring or well field and, in brackets,
the aqueduct it feeds ("La Noce (Acquedotto di Miranda)", "Fonte degli Angeli (Acquedotto
di Pescopennataro)", "Gruppo Biferno (Acquedotto Molisano Destro, ...)"). It also lists
the regional "acquedotti locali", among them one named after almost every comune of the
province of Isernia. Used for 20 rows: the 6 comuni whose own aqueduct has a named spring
(`medium`) and 14 whose local aqueduct is only named (`low`, 12 of those also appear in
other groups).

### 3. Autorità di Bacino dell'Appennino Meridionale, Osservatorio sulle utilizzazioni idriche, 6 October 2026

<https://www.distrettoappenninomeridionale.it/wp-content/uploads/2026//10/OP/Osservatorio_2026_10_06_rev_2PC.pdf>

The Molise section (pp. 40–43) has one table per scheme, each with a **"COMUNI IMPATTATI"**
list and the scheme's **FONTI**: "SORGENTE BIFERNO (acquedotto molisano destro ed
acquedotto molisano centrale)", "SORGENTI SEPINO", "CAMPO POZZI PIETRECADUTE", "SORGENTE
S. ONOFRIO, SORGENTE SAN MAURO, POZZI PINCIO, POZZI SESSANO DEL M., POZZI SANTA MARIA DEL
MOLISE", "SORGENTI LE FORME, SORGENTI CAMPATE, POZZI DI VENAFRO", "SORGENTE CAPO D'ACQUA,
SORGENTI SANT'ANGELO, SORGENTE PEZZELLE, SORGENTE SANT'ERAMO". Its *misure di mitigazione*
column carries the sentence that closes the Basso Molise question: "Grazie alla portata
attualmente disponibile alla sorgente, oltre all'Acquedotto Molisano Destro, anche il Basso
Molise è alimentato quasi completamente dalle sorgenti del Matese." Used for 34 rows.

### 4. La Gazzetta del Mezzogiorno, 30 September 2024 — Molise Acque's notice to 41 comuni

<https://lagazzettadelmezzogiorno.it/news/foggia/1546415/molise-crisi-idrica-si-aggrava-verso-razionamento-acqua-in-10-comuni-del-foggiano.html>

Reproduces the utility's urgent note "ai sindaci di 41 Comuni della provincia di Campobasso"
about the falling yield of the Matese springs, with the full list of the comuni:
Casacalenda, Provvidenti, Bonefro, Santa Croce di Magliano, San Giuliano di Puglia,
Colletorto, Montorio nei Frentani, Montelongo, Rotello, Larino, Baranello, Boiano,
Busso, Campodipietra, Campolieto, Castellino sul Biferno, Cercemaggiore, Cercepiccola,
Ferrazzano, Gildone, Ielsi/Jelsi, Macchia Valfortore, Matrice, Mirabello Sannitico,
Monacilioni, Montagano, Morrone del Sannio, Oratino, Petrella Tifernina, Pietracatella,
Riccia, Ripabottoni, Ripalimosani, Sant'Elia a Pianisi, San Giovanni in Galdo, San Giuliano
del Sannio, Sepino, Toro, Vinchiaturo, Gambatesa, Tufara. This is the 41-comune list of the
Acquedotto Molisano Destro; it is what fills most of the Basso Molise interior. Used for
38 rows.

### 5. isNews, 4 December 2026 — twelve comuni on the Molisano Sinistro

<https://www.isnews.it/2026/12/04/lavori-sullacquedotto-molisano-sinistro-lunedi-acqua-a-singhiozzo-in-dodici-comuni>

Molise Acque's notice, reported by Grim: Trivento, Sant'Elena Sannita, Bojano, Lucito,
Roccavivara, Civitacomarano/Civitacampomarano, Castelmauro, Acquaviva Collecroce, San
Felice del Molise, Montefalcone nel Sannio, San Giacomo degli Schiavoni, Palata. Used for
the 8 comuni of that list that the district bulletin does not name. `isnews.it` timed out
from this machine on 2026-12-14 (also through r.jina.ai); the article was re-read through
the Wayback snapshot <http://web.archive.org/web/20261205090048/https://www.isnews.it/2026/12/04/lavori-sullacquedotto-molisano-sinistro-lunedi-acqua-a-singhiozzo-in-dodici-comuni/>
and still carries "Interessati Trivento, Sant'Elena Sannita, Bojano, Lucito, Roccavivara,
Civitacampomarano, Castelmauro, Acquaviva Collecroce, San Felice del Molise, Montefalcone
nel Sannio, San Giacomo degli Schiavoni e Palata."

### 6. EGAM, Piano d'Ambito, Relazione (aggiornamento 2021)

<https://www.egam.it/wp-content/uploads/2023/10/0_PIANO-D-AMBITO-RELAZIONE-AGGIORNAMENTO-2021_compressed.pdf>

Institutional and technical description of the region's schemes (§5.7). Its scheme list is
what dates the Basso Molise switch: "Acquedotto Basso Molise: serve le località della costa
molisana attraverso le acque dell'invaso del Liscione, **in via di dismissione a seguito
dell'entrata in servizio dell'Acquedotto Molisano Centrale**"; "Acquedotto Molisano Centrale:
in fase di ultimazione e alimentato dalle sorgenti del Fiume Biferno, servirà una volta
consegnato, tutti e 20 comuni rivieraschi da Guardialfiera a Termoli a Campomarino alto ...
affiancandosi e progressivamente sostituendo il vecchio acquedotto del Basso Molise". Used
for the two rows it supplies directly (Conca Casale's supplier, and the comune's own
derivation below) and for the regional statements quoted in the notes.

### 7. Primonumero, 19 October 2019 — the Molisano Centrale reaches the coast

<https://www.primonumero.it/2019/10/lacqua-delle-sorgenti-di-rio-freddo-arriva-a-termoli-giornata-storica-il-molisano-centrale-e-in-funzione/1530580752>

The per-comune statement that closes the seven former `needs check` rows. Quoting the
president of Molise Acque:

- "Dopo i comuni di Larino, Guardialfiera, Ururi, San Martino in Pensilis e Portocannone,
  l'acqua di sorgente arriva anche a Campomarino e Termoli."
- "Da ieri i due comuni costieri sono riforniti al 100% dalle sorgenti di Rio Freddo."
- of the Difesa Grande plant: "rifornisce il 100% del totale di approvvigionamento idrico.
  Come dire: l'acqua della diga non entra nemmeno per una piccola percentuale nelle condotte."
- for the comuni still to come: "Dopo Termoli i prossimi Comuni che saranno riforniti dal
  Matese dovrebbero essere Guglionesi e San Giacomo degli Schiavoni."

Used for the seven Basso Molise rows: `medium` for the six the article names as already
supplied, `low` for Guglionesi.

### 8. Regione Molise, "Acquedotto Molisano Centrale, oltre 5 milioni di euro per la sua piena operatività" (July 2012)

<https://www.regione.molise.it/flex/cm/pages/ServeBLOB.php/L/IT/IDPagina/6283>
(read on 2026-12-14 through the Wayback snapshot
<http://web.archive.org/web/20250114014306/https://www.regione.molise.it/flex/cm/pages/ServeBLOB.php/L/IT/IDPagina/6283>)

The region's own statement of the *pre-switch* state and of the eleven comuni concerned:
"garantirà acqua potabile direttamente dalle sorgenti matesine a undici Comuni della fascia
costiera (Guardialfiera, Larino, San Martino in Pensilis, Ururi, Portocannone, Campomarino,
Termoli, San Giacomo degli Schiavoni, Guglionesi, Petacciato e Montenero di Bisaccia), che
oggi usufruiscono di acqua potabilizzata della Diga di Ponte Liscione". Kept as the
counter-statement for the 2012 baseline; not used in any row.

### 9. EGAM, Piano d'Ambito — **Allegato 4**, "Il Segmento Idrico e Fognario Depurativo" (Tabella 2 and Tabella 3)

<https://www.egam.it/wp-content/uploads/2023/10/Allegato_4_-Il-Segmento-Idrico-e-Fognario-Depurativo_.pdf>

A **per-comune census of the drinking-water derivations**: Tabella 2 gives, one line per
comune-operator, the "Volume derivabile da sorgenti [mc]" and the "Volume derivabile Totale
[mc]"; Tabella 3 does the same for wells. Where the two totals coincide and the well figure
is absent, the comune's own derivations are springs only (Civitanova del Sannio 597,144 =
597,144; Tavenna 471 = 471; Isernia 2,208,520 = 2,208,520; Fornelli 236,520 = 236,520);
where they differ, the comune holds both (Cercemaggiore 63,072 springs of 88,301 total;
Trivento 68,072 of 173,072; Vinchiaturo 31,000 of 126,000). 72 comuni are listed; the rest
declare no derivation of their own. Used for one row (Civitanova del Sannio) and as a
cross-check on the local aqueducts.

### 10. EGAM, Piano d'Ambito — **Allegato 6**, "Censimento sorgenti ASR Molise Acque"

<https://www.egam.it/wp-content/uploads/2023/10/Allegato_6_-Censimento-sorgenti-ASR-Molise-Acque_.pdf>

One line per abstraction work of the regional utility: denomination, altitude, **comune of
location**, province, "Tipo di captazione" (Galleria drenante / pozzi / Fonte Sorgivo
localizzato / Invaso artificiale), regime, **"Denominazione Acquedotto servito"** and the
minimum, maximum and mean yield in l/s. 50 works. It is the document that quantifies the
Basso Molise question: "Diga Liscione, 80 m, Guardialfiera, Invaso artificiale, perenne,
Acquedotto Basso Molise, 170 / 326 / 217" against "Sorgente Palantiello, 618 m,
Montefalcone del Sannio, Fonte Sorgivo localizzato, perenne, Acquedotto Basso Molise,
1 / 4 / 2" — i.e. when this census was taken the coastal scheme was fed by the reservoir
almost to the exclusion of any spring, which is why the 2019 switch is the relevant fact.
It also names the "Gruppo Biferno" galleries as feeding "Acquedotto molisano
Destro/Centrale/Campano", and lists the "Acquedotto locale di X" springs of Cercemaggiore,
Forlì del Sannio (Riaina), Longano (Acquabona), Montelongo (Fontanile, of the Rotello
aqueduct), Miranda, Pescopennataro, Rionero Sannitico, Busso and San Massimo.

### 11. GRIM S.c.a.r.l., "Qualità dell'acqua" — the operator of the whole ambit

<https://grimolise.it/qualita-dellacqua/>

"La Grim scarl preleva la risorsa idropotabile direttamente dalle sorgenti naturali e da
pozzi, appartenenti all'Ambito Territoriale." GRIM has been the in-house operator of the
single Molise ambit since 1 July 2022 (134 comuni; "il grossista-fornitore dell'acqua è
l'Azienda Speciale Molise Acque"). Cross-read with ARPA Molise's statement in dataset 12
that the region's only surface drinking-water source is the Liscione reservoir, this is the
utility-level basis for the seven comuni that no scheme list names. Every one of them is
named in a GRIM notice addressed to its users: the reading notice of 6 October 2026
(<https://grimolise.it/grim-scarl-660/>) for Castelbottaccio, Montemitro, Pescolanciano and
Tavenna, the billing notice of 3 November 2026 (<https://grimolise.it/grim-scarl-712/>) for
Lupara, Mafalda and Montecilfone. The notices themselves are about meter reading and
invoices, never about the source; the rows that rest on them are `low` and say
"utility-level".

### 12. ARPA Molise, Piano di Tutela delle Acque, R6 *Registro delle aree protette* (2016)

<https://www.arpamolise2.it/pianiacquemolise/pta/pdf/relazioni/R6.pdf>

- "le acque superficiali attualmente utilizzate a tale scopo sono solo quelle dell'invaso
  del Liscione, mentre le altre acque impiegate a scopo potabile vengono derivate tramite
  pozzi e sorgenti" (the only surface water used for drinking water is the Liscione
  reservoir; everything else comes from wells and springs).
- "solo poco più del 9,3% di questi sono prelevati da derivazioni di acque superficiali ed
  in particolare dalla diga del Liscione" — of about 64.5 Mm³/yr abstracted for drinking
  water, 9.3% from surface water, the Liscione dam.
- "Le fonti di approvvigionamento sono gestite per circa l'85% da Molise Acque, che si serve
  in prevalenza di pozzi (48%) e sorgenti (45%), mentre gli acquedotti locali in capo ad
  altri gestori sono alimentati al 90% mediante 199 piccole sorgenti ed il rimanente 10% da
  33 pozzi."
- The same report carries a table of the springs and wells censused per comune with their
  use ("pot.", "pub.", "non utilizz.", "ind."): e.g. "F.te BUONA, Mafalda, pot.",
  "F.te GIUSTO, Montemitro, pot.", "CAPO D'ACQUA, Pescolanciano, pot", "Gruppo Pincio,
  Civitanova d. Sannio, pot". All four springs listed for Tavenna are marked "non utilizz."
  and Lupara's are "ind." and "non utilizz." — the census is usable as a cross-check, but it
  names the works that stand in a comune, not the comuni they serve, so it is **not** used to
  type any row.

### 13. Acea Ato 5, Relazione di Sostenibilità 2025 — Conca Casale's supplier

<https://www.aceaato5.it/content/dam/acea-ato5/pdf/chi-siamo/2025/relazione-sostenibilita-acea-ato-5-2025.pdf>

The Lazio operator that sells water to Conca Casale (dataset 6) publishes its own water
balance for 2025: "Da pozzi 61.851,44 ML ... Da sorgenti 28.752,88 ML ... Acqua prelevata da
altri sistemi di acquedotto 12.152,53 ML", with "Superficiale -" (no surface water at all),
and "la Società gestisce 80 fonti di approvvigionamento, di cui 75 attive, distinte tra
pozzi, campi pozzi e sorgenti". The comune is listed on the operator's "Dove operiamo" page
as the one Molise comune it serves ("Provincia di Isernia — Conca Casale").

### 14. Acea Molise, "Dove operiamo" — Termoli

<https://www.aceamolise.a-acqua.it/dove-operiamo>

The other operator's per-comune factsheet for Termoli gives its supply as a purchase:
"Fonti di approvvigionamento — Molise Acque 3.758.633 mc/anno (dati riferiti al 2021);
CO.S.I.B. mc/ann 0". It confirms who sells the water and how much, not what kind of water
it is; consistent with dataset 7 and not used in any row.

## How the category was derived

- **No row is a measured share.** Every `found` row rests on which works supply the comune
  or its aqueduct. All the sources named in the region are springs and well fields, with two
  exceptions: the Liscione reservoir, and the surface share that the PTA reports regionally
  (9.3%) but never per comune.
- **`medium` (112 rows).** The comune is named in a list attached to a scheme whose sources
  are stated: Molise Acque's per-scheme lists (brochure), Molise Acque's 41-comune list
  (2024), the district bulletin's "Comuni impattati" tables (2026), Molise Acque's notice
  of 4 December 2026, Molise Acque's own per-comune switch statement of 19 October 2019
  (dataset 7), and the 6 comuni whose local aqueduct has a named spring.
- **`low` (24 rows).** (a) 14 comuni whose own local aqueduct is named by the utility but
  the type of its intake is not given; (b) Guglionesi, named as the *next* comune to be
  switched to the Matese springs in 2019 and covered only by the 2026 "quasi completamente"
  sentence; (c) the 7 comuni with no scheme statement at all, typed from GRIM's own "sorgenti
  naturali e pozzi" statement (dataset 11); (d) Civitanova del Sannio, from the per-comune
  spring derivation of the Piano d'Ambito (dataset 9); (e) Conca Casale, from the supplier's
  water balance (dataset 13).
- **Springs are Groundwater** (project rule). Every one of the 136 `found` rows is
  Groundwater.

### The seven Basso Molise comuni — what changed

Until this pass they were `needs check`, because two official statements looked
irreconcilable: the 2010 brochure placed them on the Liscione reservoir (surface water),
and the October 2026 bulletin said the Basso Molise is fed "quasi completamente dalle
sorgenti del Matese". The missing link is a *date*: the 2021 Piano d'Ambito already
described the Liscione supply as "in via di dismissione a seguito dell'entrata in servizio
dell'Acquedotto Molisano Centrale", and the 2019 press account of that commissioning names
the comuni one by one — Larino, Guardialfiera, Ururi, San Martino in Pensilis and
Portocannone first, then Campomarino and Termoli "al 100% dalle sorgenti di Rio Freddo",
with "l'acqua della diga" no longer entering the pipes. The 2010 brochure is therefore a
superseded baseline, not a competing statement. Guglionesi, which the 2019 article names as
the *next* comune, keeps `low`.

## What was not searched / remains open

- **No `needs check` and no `no source found` row is left**, but that is not the same as
  full certainty: 24 rows are `low`, and 7 of them (Montecilfone, Mafalda, Tavenna,
  Montemitro, Castelbottaccio, Pescolanciano, Lupara) rest on an operator-level statement
  rather than on a per-comune one. A reviewer who rejects utility-level attribution should
  set those 7 back to `needs check`.
- **Not done, in order of value for a later pass:**
  - a per-comune withdrawal or delivery figure from ASR Molise Acque's own billing (the
    EGAM Allegato 7 gives volumes per comune, but only for the retail gestore, not by scheme);
  - the regional PTA *Allegato 1, Tabelle A e B* (census of the drinking-water abstractions
    with comune of location and type), quoted by R6 but not downloaded: it would give an
    independent, official per-comune work census with type, and would let the 7 utility-level
    rows rest on a municipal document;
  - ASREM/ARPA Molise drinking-water quality reports naming the supply zone of each sample:
    the 2024 Campobasso archive (<https://www.arpamolise.it/WP/wp-content/uploads/2025/12/Potabili-_Campobasso_2024.zip>,
    92 signed reports) was opened and contains **only samples in the city of Campobasso**
    (serbatoio comunale, public fountains, "F.P. c/o Sorgente Foce"), so it types nothing
    outside the capoluogo;
  - the EGAM cartography (Allegato 5 e, captazione e adduzione) and the Molise Acque
    "mappe dei comuni serviti" (three JPG maps, no comuni or legend readable at their size);
  - the Molise Acque *Carta dei servizi* (2009, 190 pp.) — opened, no per-comune source
    list, no comuni per scheme.

## Warnings for the merge

- **No `high` confidence and no measured share anywhere.** If the merge prefers the labelled
  ISTAT regional average over utility- and aqueduct-level evidence, the whole file can be
  treated as `low`. The value it adds is *which scheme* supplies each comune.
- **Groundwater everywhere in `found`.** That matches the ARPA Molise statement that the
  Liscione is the region's only surface source. The regional 9.3% surface share is not
  represented at comune level: the seven comuni that received it until 2019 are now on the
  Biferno springs, which is why no row is typed surface water.
- **The Basso Molise transition is dated by press sources.** The 100% and per-comune
  sentences come from a local daily quoting Molise Acque's president, not from a utility
  document. They are corroborated by the region's 2012 statement of the eleven comuni
  concerned, by the 2021 Piano d'Ambito's "in via di dismissione" and by the October 2026
  bulletin's "quasi completamente"; the exact percentages are the newspaper's, not an
  official measurement, and the rows therefore say `medium`, never `high`.
- **Utility-level rows**: 7 rows (GRIM) plus 2 (Civitanova del Sannio, Conca Casale) rest on
  operator or derivation statements that cover a whole perimeter or a whole water balance.
  They say which kind of water the operator moves, not what reaches the single tap.
- **Two source types in one row.** Busso, Rotello, Guardiaregia, Campochiaro and San Polo
  Matese are named both in the Molisano Destro list and in a scheme of their own (Busso and
  Rotello local aqueducts, Iseretta for the other three); both give groundwater.
- **Petacciato and Montenero di Bisaccia** take Basso Molise water in summer, on top of the
  Molisano Sinistro (2010 brochure: "si avvale dell'integrazione, per i mesi estivi, di una
  concessione con l'Acquedotto Basso Molise"); they are typed Groundwater because the
  Sinistro springs are the base supply. They are also among the eleven coastal comuni of the
  Molisano Centrale (dataset 8), so the summer integration is now spring water as well.
- **`current_category` / `current_value_type`** are left blank: this file contains no
  averages.
- **Population** is GISCO `POP_2021` for every row, no blanks; the sum is 296,547.
- **IDs** are GISCO LAU 2021 with leading zeros (070001 … 094052); 136 unique, all in
  `lau_2021_list.csv`, none duplicated.
- **Name spelling**: the sources write Boiano for Bojano, Ielsi for Jelsi, "Santa Croce del
  Sannio" (a Campania comune) next to Santa Croce di Magliano, "Rocchetta al V." for
  Rocchetta a Volturno, "Pettoranello del M." for Pettoranello del Molise, "Gugòlionesi" and
  "Civitacomarano" in the bulletin; the mapping is in `build_it_itf2.py`.
