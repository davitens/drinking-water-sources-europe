# Lombardia (ITC4) — main drinking-water source per comune

Output: `data/search/IT_ITC4.csv` — **1,506 rows**, one per GISCO LAU 2021 unit of the Lombardy provinces
(`LAU_ID` prefixes 012 Varese, 013 Como, 014 Sondrio, 015 Milano, 016 Bergamo, 017 Brescia, 018 Pavia,
019 Cremona, 020 Mantova, 097 Lecco, 098 Lodi, 108 Monza e Brianza), total population 9,966,992 (POP_2021).
The list is `data/search/IT_ITC4/municipalities.csv`; the generator is `data/search/IT_ITC4/make_csv.py`.

## Counts

| Status | Rows |
|---|---|
| found | 1,419 |
| needs check | 87 |
| no source found | 0 |
| **total** | **1,506** |

| found_category | Rows |
|---|---|
| Groundwater | 1,377 |
| Surface water | 42 (37 Lecco comuni on the Brianteo lake water, San Felice del Benaco on Lake Garda, Como and Brunate on Lake Como, Leggiuno on Lake Maggiore, Monte Isola on Lake Iseo) |
| Mixed | 0 |
| blank (needs check) | 87 |

| Confidence | Rows |
|---|---|
| high | 1 (Milano) |
| medium | 345 (scheme- and comune-level inventories: ATO Varese Tabella 49, Acque Bresciane PSA, Lario Reti prevalent-source map, Brescia, Varese and Monza PGT elaborati, Lereti's plant pages for Como and Brunate, the 17 comuni of round 7 and the 7 of round 8) |
| low | 1,073 (utility- or ATO-level statements) |
| blank (needs check) | 87 |

Found population 9,561,743 of 9,966,992 (**95.9%**). By province: Bergamo 243 found · Pavia 186 found ·
Como 148 found (Como and Brunate closed in round 5) · Varese 134 found + 4 needs check · Cremona 113 found ·
Milano 133 found (CAP) + 1 found (Milano, MM) · Brescia 116 found + 89 needs check · Sondrio 77 found ·
Lecco 84 found · Mantova 64 found · Lodi 60 found · Monza e Brianza 54 found + 1 needs check.

## Round 2 (2026-12-14): the ATO Piani d'Ambito and the Acque Bresciane PSA

The first pass left five provinces unresolved because each operator's *aggregate* mixes kinds (Brescia, Lecco,
Varese, Mantova, Como/Brunate). This round read the **Piani d'Ambito** of the ATOs, which describe the supply
**schemes** and the comuni they serve, plus the Acque Bresciane **Piani di Sicurezza dell'Acqua**. 208 comuni
(1.38 M people) moved from `needs check` to `found`; no `found` row was deleted or overwritten.

### Varese — ATO Varese Piano d'Ambito, Tabella 49 (118 comuni, `medium`)

Tabella 49 "Opere di acquedotto: consistenza attuale" has one line per aqueduct scheme, named by the comuni it
serves (`ACQUEDOTTO di AGRA, DUMENZA e LUINO`), with the number of **Pozzi (n.)**, **Sorgenti (n.)**,
**Capt. Superf. (n.)**, treatment plants and tanks. The 147 scheme rows add up to the plan's own province totals
(399 wells, 348 springs, 2 surface intakes), which is how the table read was checked. A comune takes `Groundwater`
when the scheme(s) that name it have wells and/or springs and **no** surface intake. The transcript is kept in
`IT_ITC4/varese_ato_schemes.csv`; the reading script is `IT_ITC4/apply_round2.py`.

Only two schemes have a surface intake, the two lake intakes Alfa still reports: **Leggiuno** (Lake Maggiore) in
the Besozzo-Gavirate-Leggiuno scheme, and **Ponte Tresa** (Lake Lugano) in the Lavena Ponte Tresa scheme. Their
four comuni (Besozzo, Gavirate, Leggiuno, Lavena Ponte Tresa) stay `needs check`: the scheme has both kinds and the
plan gives no share. The 17 Varese comuni still open are those four, the nine whose scheme line carries no counts
(Ispra, Barasso, Comerio, Bodio Lomnago, Valganna, Ranco, Inarzo, Galliate Lombardo, Cazzago Brabbia) and the four
served by the unnamed "AMSC di Gallarate e Limitrofi" group (Cassano Magnago, Cardano al Campo, Cairate, Cavaria con
Premezzo — the group line gives 62 wells for the whole group, not per comune).

### Mantova — ATO Mantova Piano d'Ambito, Capitolo D (64 comuni, `low`, ATO-level)

Capitolo D is explicit for the whole province: "Le acque sotterranee prelevate per uso potabile derivano
esclusivamente da pozzi" and "Il ricorso alla captazione per sfruttamento idropotabile di deflussi sorgivi è assente
nel territorio dell'ATO di Mantova". The plan's source chapters list wells, no spring intake and **no surface-water
intake for drinking water**; the only import is the Cognento di Modena well field (10 wells) for Moglia, Poggio
Rusco, Quistello, San Giacomo delle Segnate and San Giovanni del Dosso. All 64 comuni are therefore `Groundwater`;
the rows are `low` with "ATO-level (utility-level)" in `notes` because the statement is the plan's, not a
per-comune measurement (Mantova city and the Oltrepò comuni are run by AIMAG, the rest by Tea/AqA).

### Brescia — Acque Bresciane PSA (23 comuni, `medium`) and the ATO surface-intake census

Acque Bresciane publishes one water-safety-plan leaflet per supply system. The 25 leaflets opened here each state
what the system is made of, e.g. "Il sistema idropotabile di Chiari è costituito da 6 pozzi situati nel territorio
comunale che prelevano acqua da falde sotterranee". 22 comuni are `Groundwater` from their own leaflet (Berlingo,
Travagliato, Cazzago San Martino, Erbusco, Rovato, Corte Franca, Leno, Lograto, Maclodio, Palazzolo sull'Oglio,
Pisogne, Zone, Verolavecchia, Chiari, Castegnato, Monticelli Brusati, Paderno Franciacorta, Passirano, Provaglio
d'Iseo, Caino, Calcinato, Capriolo) and **San Felice del Benaco** is `Surface water` (Lake Garda: "si approvvigiona
da un'opera di presa che capta acqua dal lago di Garda"), the only surface-water row of the file.

Two more comuni were documented instead of filled: **Desenzano del Garda** and **Sirmione** share one system with
"cinque pozzi … e tre prese a lago", both kinds and no share, so they stay `needs check` with the quote.

The ATO Brescia Piano d'Ambito census of surface intakes (Tabella 2.D, 2015) names the "Comune servito" of each
intake on Lake Garda, Lake Iseo and three torrents: Manerba, Moniga, San Felice, Desenzano, Gargnano, Limone,
Sirmione, Tremosine, Monte Isola, Collio. Nine of them (all but San Felice) are now `needs check` **with the intake
and water body named**, which is more than the previous generic note. They are not filled because the comune also
has groundwater and no share is published. The table lists 17 of the ATO's 21 surface intakes, so the absence of a
comune from it was **not** used as proof of groundwater for the other 181 Brescia comuni: they stay `needs check`.

### Still open after round 3 (196 rows, 1.00 M people) — see round 4 below

Brescia 174 (767,964), Varese 17 (94,073), Como 2 (Como 84,808 and Brunate; LeReti, 12 wells
and 2 lake intakes, no share), Monza e Brianza 3 (Giussano, Besana in Brianza, Cornate d'Adda: BrianzAcque names
them as its surface-water cases, no share). Lecco is closed in round 3 (below).

## Round 3 (2026-12-14): Lario Reti's prevalent-source map and the Brescia PGT geological reports

### Lecco — all 84 comuni from the operator's "Approvvigionamento Prevalente" map (`medium`)

Lario Reti Holding publishes, in its **Carta di Identità dell'Acqua Servita**, a map that colours **every comune
of the province** by its *prevalent* source. The page states: "L'approvvigionamento idrico nella provincia di
Lecco avviene mediante tre tipologie differenti di fonti: sorgenti, pozzi e acque superficiali. Ciascuna zona del
territorio servito risente di una tipologia di approvvigionamento prevalente"; the map legend is "Impianto di
potabilizzazione di Valmadrera / Brianteo / Pozzi / Sorgenti" (image `wp-content/uploads/2022/07/cartina-3.png`).
The 84 comune polygons were read from that image (37 in the *Brianteo* area, i.e. Lake Como water treated at
Valmadrera → `Surface water`; 47 in the *Pozzi* (15) and *Sorgenti* (32) areas → `Groundwater`). This is the
per-comune statement the search was missing, but it is a **prevalent** source: the rows are `medium`, the notes say
so, and no share is claimed. Spot checks against the map at 4× (Lecco, Malgrate, Pescate, Garlate, Vercurago,
Calco, Imbersago, Paderno d'Adda, Verderio, Moggio, Oliveto Lario) were used to fix the comuni whose colour could
not be read from the label alone.

### Brescia — the PGT geological reports, one comune at a time (`medium`)

The componente geologica of each Brescia PGT normally has a chapter "Fonti di approvvigionamento dell'acquedotto"
that names what feeds the municipal network. Seven comuni were closed this way: Montichiari ("L'acquedotto di
Montichiari è gestito da A2A ciclo idrico ed è alimentato dai pozzi descritti di seguito", nine public wells),
Gussago (the comune's water page: spring Corno + three Staffoli wells + two connections to the Brescia network),
Concesio ("L'approvvigionamento idrico comunale è fornito da 3 pozzi … gestiti da A2a Ciclo idrico"), Rezzato
("la rete idropotabile risulta esclusivamente alimentata dai pozzi comunali", plus the Molinetto spring),
Castelcovati (Acque Bresciane, three wells), Manerbio (A2A, its public wells) and **Marone** (Sebino Servizi,
"L'acqua distribuita presso le utenze del Comune di Marone deriva da 10 sorgenti"). **Lumezzane** is documented
instead of filled: the same kind of report gives "n. 5 pozzi … n. 12 sorgenti … e n. 1 corpo idrico superficiale
(Serpendolo)", both kinds with no share, so it stays `needs check` with the quote.

This is the route for the 174 Brescia comuni still open, but it is one document per comune; they could not all be
read in this round.

## Round 4 (2026-12-14): the PGT geological reports read from PGTWEB, one comune at a time

The Regione Lombardia **PGTWEB** portal (`multiplan.servizirl.it`) archives the PGT of every Lombard comune, and
its public JSON API allows the componente geologica to be read comune by comune: search by `idComune`
(`/public/pgt/getPgtBySearchFiltered`), resolve the `idPgt` (`/public/anag/getVstDettaglioPgtByIdPgt?idPiano=`),
list the elaborati (`/public/schedadoc/getComponenteGeoList?idPgt=`) and download the relazione
(`POST /public/file/downloadFileAtto?idFile=`). The chapter is normally called **"Fonti di approvvigionamento
idrico pubblico"** and names the wells, springs and surface intakes of the municipal aqueduct — the same kind of
statement used for the seven Brescia comuni of round 3, but reachable in bulk.

**34 comuni moved from `needs check` to `found` (189,683 people), all `Groundwater`, `medium`:** 29 in the province
of Brescia and 5 in the province of Varese. Every row is a per-comune statement; Desenzano del Garda was
documented instead (see below). Every row quotes the report's own
sentence, gives the PGTWEB piano number and the name of the elaborato in `notes`, and is `medium` because the
statement is the comune's own, not a measurement. Wells and springs were both typed `Groundwater`; **no comune was
flipped to `Surface water`** in this round.

- **Brescia (28 comuni, `medium`)**: Ghedi (3 wells, from the comune's own Halley portal, 2009), Lonato del Garda
  (7 public wells), Ospitaletto (wells), Gardone Val Trompia (springs + Oneto well), Rodengo Saiano (3 wells),
  Verolanuova (4 wells), Cologne (2 wells), Pontoglio (2 wells), Rudiano (wells), Trenzano (1 well, Acque Bresciane),
  Poncarale (5 wells), Montirone (2 wells), Roccafranca (A2A, wells), San Zeno Naviglio (A2A, wells),
  Comezzano-Cizzago (1 well, A.O.B. DUE), Sabbio Chiese (1 well + springs), Pompiano (the "Noce" well), Urago d'Oglio
  (3 wells), Borno (9 springs), Paitone (the municipal well only), Preseglie (springs), Temù (springs), Cevo
  (springs), Anfo (springs), Valvestino (springs), Magasa (springs), Brandico (consortium well at Mairano) and
  San Paolo (wells).
- **Varese (5 comuni, `medium`)**: **Cassano Magnago** ("n. 5 pozzi comunali") and **Cavaria con Premezzo**
  (3 wells in the Valle del Boia + the Gallarate interconnection) close two of the four comuni of the unnamed
  "AMSC di Gallarate" group of round 2; **Ispra** (4 wells, "non è stata rilevata la presenza di sorgenti ad uso
  idropotabile") and **Valganna** (a well + springs at Ganna, a spring at Boarezzo) close two of the nine comuni whose
  Tabella 49 line carried no counts; **Barasso** is fed by "l'insieme delle risorgive del Fontanone", a group of springs
  which the same report says also feeds the aqueduct of Comerio (Comerio itself was not filled in this round).
- **Desenzano del Garda stays `needs check`**: its 2021 PGT relazione illustrativa says the supply is "6 pozzi
  pubblici", while the Acque Bresciane PSA of the same system (Desenzano + Sirmione) says 5 wells **and 3 lake
  intakes**, and the 2011 VAS quadro conoscitivo of the same comune gave the lake 65% of the volume. Three documents
  of the same comune disagree; the row keeps the operator's composition and the conflict is recorded here.
- **Como, Brunate, Giussano, Besana in Brianza, Cornate d'Adda stay `needs check`**: Como Acqua's 2025 bilancio
  confirms that Como Acqua took over LeReti's aqueduct segment in January 2023 and gives the operator totals
  (316 wells, 519 springs, 73,143 ML groundwater vs 2,047 ML lake), but no per-comune share; the ATO Como Piano
  d'Ambito gives ambito totals only (306 wells, 486 springs); ATS Brianza still gives no share for its three
  surface-water comuni.

After round 4: **1,344 found / 162 needs check**, found population 9,156,180 (92%).

## Round 5 (2026-12-14): the whole PGT read from PGTWEB, not only the geological component

Round 4 called only the componente geologica of the PGTWEB API, which is why many comuni came back with a
microzonation or a "CLE" (clean-up) report where the supply chapter was expected. The portal exposes the other
componenti with the same JSON API, and the chapter that names the wells, the springs and the lake intakes sits
in whichever elaborato the comune wrote it in:

| Componente | Endpoint | What it carries |
|---|---|---|
| componente geologica (`cg`) | `/public/schedadoc/getComponenteGeoList` | the geological relation, often with a chapter "Fonti di approvvigionamento idrico pubblico" |
| documento di piano (`dp`) | `/public/schedadoc/getDocumentoPianoList` | the Documento di Piano relazione, where several Brescia comuni put "L'approvvigionamento idrico comunale è fornito da …" |
| piano dei servizi (`ps`) | `/public/schedadoc/getPianoServiziList` | the Piano dei Servizi relazione, which has the "Analisi conoscitiva delle infrastrutture — Rete acquedotto" paragraph (Padenghe sul Garda, Salò, Coccaglio) |
| piano delle regole (`pr`) | `/public/schedadoc/getPianoRegoleList` | the Piano delle Regole relazione (Sarezzo) |

Every PGT record of a comune is searched (`POST /public/pgt/getPgtBySearchFiltered`), newest first, the elaborati
are downloaded (`POST /public/file/downloadFileAtto`) and their text searched for "approvvigionamento" and
"acquedotto". Two data-format traps cost time and are worth recording: the portal answers **500** when the JSON
endpoints are called with `Accept: application/json` and when paging parameters are omitted, and the download
endpoint answers **500** if the session sends `Accept: application/json`.

**29 comuni moved from `needs check` to `found` (263,093 people)**: 21 in Brescia, 5 in Varese, 2 in Como and 1
in Monza e Brianza. Twenty-eight are `medium` per-comune statements and one (Como) is a `medium` city-level
operator statement. Three of them are typed **Surface water** — Como, Brunate and Leggiuno — the first Surface-water rows
added since the Lecco map.

- **Brescia (21, `medium`)**: Bassano Bresciano ("L'approvvigionamento idrico del Comune di Bassano Bresciano è
  garantito da 2 pozzi comunali che alimentano la rete dell'acquedotto civico"), Berzo Inferiore (two springs plus
  the Tassara compensation well, VAS rapporto ambientale), Bedizzole ("Le fonti di approvvigionamento idropotabile del comune di Bedizzole sono
  attualmente costituite da 3 pozzi pubblici", 2026), Capriano del Colle (the chapter lists the municipal wells,
  Pozzo Bargnanina n.1 and the others), Castenedolo ("L'approvvigionamento idrico comunale è fornito da 3 pozzi:
  Alpino 1, Alpino 2 e Boscone … gestiti dall'A.S.M. Brescia S.p.A."), Coccaglio ("La rete acquedottistica comunale
  è alimentata dal pozzo in via Buscarino e dal pozzo presso Loc. Ingussano", AOB2), Dello (2 wells), Mazzano
  (3 wells, ASM Brescia), Padenghe sul Garda ("La rete dell'acquedotto di Padenghe sul Garda è costituita da 6
  pozzi … serve la quasi totalità della popolazione", GardaUno), Salò (4 wells, GardaUno), Sarezzo (3 wells +
  Sorgente Bassinale, ASVT), Toscolano Maderno (3 wells + 2 springs — no lake intake despite facing Lake Garda),
  Villa Carcina (4 wells, ASVT), Roè Volciano (wells only under "7.4 Opere di captazione per l'approvvigionamento
  idropotabile"), Vestone (three captured springs outside the comune, A2A Ciclo Idrico), Bassano Bresciano (2 wells),
  Berzo Inferiore (two springs + compensation well), Calvagese della Riviera (three wells), Cividate Camuno (the
  aqueduct fed "dalle sorgenti"), Mairano (one well shared with Brandico and Longhena), Pian Camuno (a well and
  springs) and Villanuova sul Clisi (six springs: Fegatone, Polotti, Ziliani, Galleria, Trivella, Mezzane).
- **Varese (5, `medium`)**: **Leggiuno** is `Surface water` — "Nel territorio comunale non sono presenti captazioni
  (pozzi o sorgenti) ad uso idropotabile. L'acquedotto di Leggiuno è alimentato direttamente tramite una derivazione
  di acqua superficiale costituita dal Lago Maggiore" (PGT, 2016): the lake intake of the Besozzo-Gavirate-Leggiuno
  scheme belongs to this comune alone, so the comune is settled even though the scheme is mixed. **Cardano al Campo**
  ("La rete acquedottistica di Cardano al Campo attinge da 6 pozzi … dei quali solo 5 funzionanti", the PGT's
  "Verifica disponibilità idrica" with AMSC data) closes one of the four comuni of the AMSC di Gallarate group.
  **Comerio** ("L'acquedotto di Comerio è alimentato principalmente dalla sorgente Fontanone e dalle sorgenti Molina
  site in Barasso e in misura minore dalle sorgenti Ranco", plus one well at Biciccera) closes the Fontanone group
  with Barasso. **Bodio Lomnago** and **Ranco** are settled by the combination of their own PGT (both state the
  comune is fed by the "acquedotto provinciale del Barza") and the ATO Varese Tabella 49, which records
  "ACQUEDOTTO PROVINCIALE BARZA" as **6 wells, no spring, no surface intake**.
- **Como (2)**: **Como** is `Surface water`, `medium`: Lereti's own plant page says the Baradello plant "trattando
  quasi la totalità dell'acqua destinata agli usi civili (circa 12 milioni di metri cubi all'anno)" and that
  "Dopo aver reso potabile l'acqua del lago di Como … Lereti la distribuisce alla città attraverso le tre reti
  principali dell'acquedotto di Como". **Brunate** is `Surface water`, `medium`: its PGT states
  "L'approvvigionamento idropotabile del Comune di Brunate è garantito da una presa a lago, localizzata in località
  Crotto del Nino (Comune di Blevio)" and that "a tutt'oggi, l'acquedotto comunale attinge esclusivamente dalla presa
  a lago". This closes the Como/Brunate question left open in rounds 2–4; the LeReti operator page also confirms the
  two Varese plants (Bevera: five springs + six wells; Luvinate: the Campo dei Fiori springs) but those comuni were
  already found.
- **Monza e Brianza (1)**: **Cornate d'Adda** ("L'approvvigionamento di acqua potabile per il comune di Cornate
  d'Adda è garantito da n. 2 pozzi pubblici gestiti da Brianzacque", geological report 2024). The ATS Brianza
  statement that BrianzAcque uses surface water "at the Alzaia di Cornate d'Adda" refers to works that stand in the
  comune, not to a published share of its supply; the conflict is recorded in the row's notes.

**Still open after round 5 (133 rows, 546,397 people)**: Brescia 124, Varese 7 (Besozzo, Gavirate, Lavena Ponte
Tresa and Galliate Lombardo, plus Cairate, Inarzo and Cazzago Brabbia), Monza e Brianza 2 (Giussano, Besana in
Brianza). Como is closed.

- **Giussano stays `needs check`**: its PGT geological relation describes 10 active public wells feeding the
  municipal aqueduct, but ATS Brianza states the comune is "partly served by the Brianteo aqueduct" (Lake Como
  water), so both kinds are documented and no share is published.
- **Lumezzane stays `needs check`**: the same PGT now read again gives 5 wells, 12 springs **and** the Serpendolo
  surface body, and says only that the Nona spring "fornisce la maggior parte del fabbisogno idrico
  dell'acquedotto Comunale" — a majority, not a share.
- **Desenzano del Garda stays `needs check`** (three documents disagree, see round 4).
- **Besozzo, Gavirate, Lavena Ponte Tresa stay `needs check`**: their PGTs name wells and springs but the
  Besozzo-Gavirate-Leggiuno scheme also carries the Leggiuno lake intake (Tabella 49: 8 wells, 2 springs, 1 surface
  intake) and Lavena Ponte Tresa's own scheme has 2 wells, 6 springs and 1 surface intake, with no share.
- **Cairate, Inarzo, Cazzago Brabbia, Galliate Lombardo stay `needs check`**: their PGTs were read but do not state
  what feeds the municipal network; the ATO Tabella 49 lines are unnamed or carry no counts.
- **Brescia's remaining 124** are comuni whose PGT elaborati are image-only scans, whose PGT is not deposited in
  PGTWEB, or whose text names only "pozzi dell'acquedotto comunale" in the respect-zone articles without saying
  whether anything else feeds the network. They are not unsearchable, only slower: one comune, several elaborati.

After round 5: **1,373 found / 133 needs check**, found population 9,420,595 (95%).

## Round 6 (2026-12-14): the remaining Brescia comuni, one elaborato at a time

Round 6 re-read the 133 comuni left open, again through the PGTWEB four-componenti API but with a stricter
rule: a row is typed only when the elaborato **states what feeds the municipal aqueduct** (a supply verb — "è
alimentato da", "è fornito da", "dispone di", "si approvvigiona da", "è garantito da" — or a list of the sources
of the aqueduct) **and** names no intake of another kind. A respect-zone article that says "i pozzi dell'acquedotto
comunale" is *not* enough, which is why most of the comuni the earlier rounds had already read stayed open: their
PGT only ever marks the 200 m buffer of a well.

**22 comuni moved from `needs check` to `found` (71,223 people), all per-comune statements, `medium`:** 20 in the
province of Brescia and 2 in the province of Varese. Twenty-one are `Groundwater` and **one is `Surface water`:
Monte Isola**, whose relationship states that "L'approvvigionamento idrico dell'intero territorio comunale è
affidato alla captazione delle acque del lago di Iseo, opportunamente potabilizzate" and that no drinking-water
well is reported in the comune.

- **Brescia (20, `medium`)**: Alfianello ("L'approvvigionamento idrico del Comune di Alfianello è garantito da 2
  pozzi comunali che alimentano la rete dell'acquedotto civico"), Acquafredda (one well), Agnosine (three springs),
  Angolo Terme ("Le 5 sorgenti che servono l'acquedotto comunale di Angolo"), Artogne ("da più sorgenti e pozzi"),
  Capo di Ponte (high-altitude springs, San Carlo supplying "la maggior parte delle acque potabili", plus the
  municipal wells whose respect zones the Piano delle Regole marks), Casto (springs and wells, on data from the
  operator A2A Acque Bresciane), Castrezzato ("Captazioni: 2 pozzi ubicati nel centro abitato", AOB2 2009), Ceto
  ("mediante sorgenti", the five springs listed with their yields), Cigole (three wells), Darfo Boario Terme (2
  wells + 3 springs feeding the municipal aqueduct, distinct from the 8 Ferrarelle mineral-water wells), Flero
  ("L'acquedotto di Flero dispone di 3 pozzi per acqua"), Malegno (the Santa Cristina spring in Lozio), Malonno
  (7 springs), Ome (three wells — Gabetto, Cerezzata, Martignago — plus the Fus spring, unused since 2017), Ossimo
  (springs, the Proline spring being "la fonte principale"), Paratico (a single well at Tengattini), Sellero (two
  perennial springs, Viasola and Val Mala) and Sonico (the operator's 8 captures, each typed "Affioramento
  puntuale").
- **Varese (2, `medium`)**: **Cazzago Brabbia** and **Galliate Lombardo** both state that the comune "è privo nel
  suo territorio di pozzi o sorgenti ad uso idropotabile" and is connected to the provincial "Barza" aqueduct of
  ASPEM. Cross-read with ATO Varese Tabella 49 — re-opened this round: "ACQUEDOTTO PROVINCIALE BARZA" has **6
  wells, no spring and no surface intake** (pdfplumber reads the row as `6` in the Pozzi column, empty Sorgenti and
  Capt. Superf.) — this is the same inference round 5 used for Bodio Lomnago and Ranco.
- **Five comuni were documented instead of filled** (both kinds, no share), and their rows now carry the
  comune's own wording: **Collio** ("l'acquedotto è alimentato sia da alcune sorgenti che da un punto di presa di
  acqua superficiale"), **Manerba del Garda** ("due punti di approvvigionamento: presa a lago 'Pisenze' e la
  sorgente 'Pieve'"), **Moniga del Garda** ("pozzi profondi; lago di Garda", with the lake derivation that
  "integra in questo modo la portata del pozzo" — though the same comune's Piano dei Servizi says the supply "avviene
  completamente tramite un pozzo in località Canestrelli", so the two documents disagree), **Ponte di Legno** ("9 zone di sorgente … 2 pozzi … e 1 presa da
  corso d'acqua superficiale in loc. Cà de Poi") and **Tremosine sul Garda** (springs plus "derivazione di acque
  superficiali" in Valle di Bondo).

**Still open after round 6 (111 rows, 475,174 people)**: Brescia 104, Varese 5 (Besozzo, Gavirate, Lavena Ponte
Tresa, Cairate, Inarzo), Monza e Brianza 2 (Giussano, Besana in Brianza). The 104 Brescia rows are the comuni whose
elaborati are **image-only scans** (Tignale's "9.2 Captazione per l'approvvigionamento idropotabile" exists as a
TOC entry only), whose **PGT is a puntual/SUAP variant** with no supply chapter in PGTWEB, or whose **only
statement is the respect-zone article** ("le fasce di rispetto dei pozzi dell'acquedotto comunale"): Bagnolo
Mella, Orzinuovi, Carpenedolo, Nave, Roncadelle, Castel Mella, Puegnago del Garda, Milzano, Orzivecchi, Corzano,
Seniga, Villachiara, Vallio Terme, Odolo, Berzo Demo, Pavone del Mella, Remedello, Visano, Pralboino, Offlaga and
others. Closing them needs the comune's own site or its Piano dei Servizi as a separate PDF, not PGTWEB.

- **Giussano and Besana in Brianza stay `needs check`**: Giussano's Documento di Piano gives "7 pozzi pubblici più
  1 privato – Feg – collegato alla rete dell'acquedotto" and adds that the interconnection with the neighbouring
  networks supplies "ben il 18 % del volume d'acqua erogato"; ATS Brianza still states the comune is "serviti
  parzialmente dall'Acquedotto Brianteo" (Lake Como water). Both kinds, no share.
- **Besozzo, Gavirate, Lavena Ponte Tresa, Cairate and Inarzo stay `needs check`**: their PGT elaborati in PGTWEB
  carry no supply statement (Gavirate's geological relation never mentions the aqueduct; Besozzo's cites a 2007
  spring-concession study without reproducing it; Lavena's names only an external spring of Brusimpiano; Cairate's
  Piano delle Regole only marks the well buffers; Inarzo's variant has 43 elaborati, none of them a supply
  chapter). LeReti's per-zone leaflet groups "Bodio Lomnago, Cazzago Brabbia, Inarzo - Barza", which points at the
  Barza scheme but is a zone label, not a per-comune statement.
- **Lumezzane and Desenzano del Garda stay `needs check`** for the reasons given in rounds 4 and 5.

**Method notes worth keeping.** The PGTWEB JSON API answers 500 when a request omits the paging parameters or sends
`Accept: application/json`, and the download endpoint answers 500 with that header (round 5); the elaborate names
are unreliable — "Relazione geologica" may be a 3-page cover and "VAS PARTE IV sintesi non tecnica" may hold the
supply sheet, so the text has to be read, not the title. About a third of the Brescia elaborati are image-only
scans, which `pdftotext` returns empty for, or hold only the municipal boundary and zoning maps.
Of the 111 rows still open, 109 have at least one PGTWEB elaborato with a textual hit, but in most of them the only
passages are the respect-zone articles: the search is now limited by the documents, not by the portal.

After round 6: **1,395 found / 111 needs check**, found population 9,491,818 (95%).



## Round 7 (2026-12-14): the PGTWEB endpoints fixed, and seventeen comuni closed

Round 7 first repaired the portal access, which is what had limited rounds 4–6: the search endpoint
**requires `pageCurrent` and `pageLength` as query parameters** (`POST
/public/pgt/getPgtBySearchFiltered?pageCurrent=0&pageLength=200` with body `{"idComune":"017009"}`) and
answers 500 without them; the four componenti endpoints take the **internal `idPgt`** of the search
record (e.g. 732 for Bagnolo Mella), not the `idPiano` of the SPA URL, plus the same two parameters.
With that, every PGT record of a comune can be walked in one pass. The harvester reads at most six prose
elaborati per comune (Piano dei Servizi relazione first, then componente geologica and idrogeologica,
then Documento di Piano / VAS, then Piano delle Regole) and searches the text for the supply verbs.

**17 comuni moved from `needs check` to `found` (69,925 people), all `Groundwater`, all `medium`,
all per-comune statements** (except Giussano, which carries a share): 15 in the province of Brescia,
1 in Varese and 1 in Monza e Brianza. No comune was flipped to `Surface water`; no `found` row was
modified or deleted.

- **Brescia (15)**: Bovegno ("le opere di captazione a scopo idropotabile costituite da sorgenti"),
  Braone (the POIA aqueduct "alimentato dalle sorgenti Coren Miser e Qua de Re" and the Fontana aqueduct
  "alimentato dalla sorgente omonima o Canale Edison"), Brione ("la sorgente Fus che rappresenta l'unica
  fonte di alimentazione dell'acquedotto comunale"), Cerveno (springs above the village and above
  Pratotondo), Gottolengo (two drinking-water wells, one disused, services run by A2A), Losine (the three
  main springs west of the village), Lozio ("La sorgente [Galgaredo] viene interamente utilizzata per
  l'acquedotto comunale"), Monno ("si approvvigiona di acqua potabile mediante quattro sorgenti"),
  Offlaga ("La rete di distribuzione è alimentata da due pozzi"), Orzivecchi ("l'acquedotto comunale è
  alimentato dai due pozzi ad uso idropotabile"), Pertica Alta ("L'acqua potabile è garantita dalle vicine
  sorgenti"), Roncadelle ("L'acquedotto di Roncadelle è alimentato dal pozzo S. Giulia", 70 l/s, A2A since
  2008), San Gervasio Bresciano ("garantito da 1 pozzo comunale"), Torbole Casaglia ("L'acquedotto
  comunale in esercizio è dotato di un unico pozzo, in Via Don Salvoni") and Treviso Bresciano (the list
  of the ten springs "utilizzate dall'acquedotto comunale").
- **Varese (1)**: **Cairate**. The PGT's own "Ridelimitazione della fascia di rispetto dei pozzi comunali"
  relation lists every drinking-water well of the comune (Peveranza, Bolladello, Via Angera, via Palermo,
  via Lucca, ex-Cartiera; three active) and states they are managed by **AMSC di Gallarate**, the operator
  whose ATO Varese scheme Tabella 49 gives 62 wells for the whole Gallarate group. The same PGT's Piano
  dei Servizi schedules the municipal capture works as four "Pozzo idrico" sheets. Document read from the
  comune's PGT portal (`hlservizicloud.it`), not from PGTWEB.
- **Monza e Brianza (1)**: **Giussano**, the first per-comune share of the file outside Milano. Its PGT
  geological relation gives Table 5.3 with the volume pumped by the 8 municipal wells (7 public + the
  private Feg well connected to the network: 2,591,902 mc in 2006) against 569,243 mc bought from the
  neighbouring aqueducts (CIAB 446,236 mc = 14.1%; Mariano Comense-Verano Brianza-Arosio 123,007 mc =
  3.9%) over 3,161,145 mc released into the network — "ben il 18 % del volume d'acqua erogato" purchased,
  i.e. 82% from the comune's own wells. ATS Brianza states the comune is "servito parzialmente
  dall'Acquedotto Brianteo" (Lake Como water) without a share, so the lake share lies inside the 18%
  purchased.

**Four comuni were documented instead of filled** (both kinds, no share), each now carrying its own
wording:

- **Lavena Ponte Tresa**: the PGT says the supply "è garantito da 2 pozzi idropotabili ... e da due gruppi
  sorgentizi denominati Sorgenti Piacco e Sorgenti Prevue", so wells and springs only (groundwater), and
  that a lake capture was a project ("c'è un nuovo progetto di captazione delle acque dal lago Ceresio");
  the ATO Varese Piano d'Ambito, however, lists an **existing** surface intake on the Lago di Lugano at
  Lavena Ponte Tresa and Tabella 49 gives the scheme 2 wells, 6 springs **and 1 surface intake**. The two
  documents disagree, no share is published, so the row stays `needs check`.
- **Gargnano**: one sentence gives the whole composition — 2 wells, 10 springs **and** "due prese su corpo
  idrico superficiale" — both kinds, no share (data from Garda Uno).
- **Besana in Brianza**: the PGT says abstraction for drinking use "è praticamente cessato" because the
  comune delegated the supply to the Consorzio per l'Acqua Potabile di Milano (CAP, wells only), while
  ATS Brianza says the comune is "servito parzialmente dall'Acquedotto Brianteo" (Lake Como water).
- **Lumezzane**: the PUGSS relation of the same PGT states "Il sistema di approvvigionamento è composto da
  10 sorgenti e da 5 pozzi", which adds to the round-3 finding of the Serpendolo surface body.

**Still open after round 7 (94 rows, 405,249 people)**: Brescia 89, Varese 4 (Besozzo, Gavirate, Lavena
Ponte Tresa, Inarzo), Monza e Brianza 1 (Besana in Brianza). The 89 Brescia rows are the hard group the
earlier rounds described (image-only scans, puntual/SUAP variants, respect-zone-only text) plus the
lakeside comuni that need a share; the four Varese rows are the comuni whose PGT names no supply
statement at all (Besozzo, Gavirate, Inarzo) or whose two documents disagree (Lavena Ponte Tresa).

**What the yield says about the remaining 94.** The supply chapter exists in roughly one comune out of
seven even when six prose elaborati per comune are read; the others are image-only, have no supply
chapter, or state only the respect zones of the wells. The route left for them is the comune's own PGT
portal (Halley/Municipium), where Cairate's relation was found, and the operator's per-comune
documentation — not more PGTWEB.


## Round 8 (2026-12-14): the comuni PGTWEB does not carry, and seven closed outside it

Round 8 took the 94 comuni of round 7 to the places the portal does not reach: the comuni's own PGT portals, the
ATO Brescia determinations, the Gazzetta Ufficiale drinking-water concessions and, for two comuni, the Piano dei
Servizi text that round 7's title filter had skipped. A wider second pass over PGTWEB (every prose PDF of the six
PGT records of each comune, including the "PDS_Fascicolo IM – Impianti tecnologici" sheets and the
"inquadramento" relations that round 7 had filtered out) was started but not completed within the round's time
box; the elaborati it had extracted were searched and yielded nothing beyond the respect-zone articles.

**7 comuni moved from `needs check` to `found` (43,973 people), all per-comune statements, all `medium`, all
`Groundwater`**: 4 in the province of Brescia, 3 in Varese. No comune was flipped to `Surface water`; no `found`
row was modified or deleted.

- **Besozzo (VA)**: the geological relation of the 2011 PGT states "Il comune di Besozzo possiede tre pozzi
  pubblici, la gestione degli acquedotti e dei pozzi è garantita dallo stesso Comune. I pozzi attualmente in
  funzione sono tre" and gives each well (Pozzo 4, 5 and 6 at Fornace Cappè, 32/54/50 m). The same system also
  receives the Nord Campo dei Fiori springs (ATO Varese accords of 2020: Besozzo among the "comuni alimentati
  dalle sorgenti Nord Campo dei Fiori"); wells and springs are both groundwater, so no share is needed. The lake
  intake of the ATO scheme is Leggiuno's alone (round 5).
- **Gavirate (VA)**: the VAS Rapporto ambientale of the 2019 variant reproduces the "FONTI DI APPROVVIGIONAMENTO
  DELL'ACQUEDOTTO COMUNALE" chapter of the comune's 2012 geological study: "L'acquedotto comunale ... viene
  alimentato tramite quattro pozzi (n. 3, 5, 6 e 7) e alcune sorgenti del Consorzio Nord Campo dei Fiori", with
  the volumes — wells 65 %, springs 19 % of the water put into the network. No lake or river intake; both kinds
  groundwater.
- **Inarzo (VA)**: its PGT relazione (PGTWEB piano 67440, already cached in round 7 but never read for the supply
  chapter) states "Il Comune non ha sul suo territorio pozzi o sorgenti ad uso idropotabile ... è collegato
  all'acquedotto provinciale del 'Barza'"; Tabella 49 gives that provincial scheme **6 wells, no spring, no
  surface intake** — the same inference round 6 used for Bodio Lomnago, Ranco, Cazzago Brabbia and Galliate
  Lombardo.
- **Calvisano (BS)**: ATO Brescia, determinazione dirigenziale n. 8/2024: "il Comune di Calvisano è privo della
  rete acquedottistica (l'approvvigionamento idrico avviene tramite pozzi privati)"; the new municipal network
  under construction is "alimentato da tre nuovi pozzi" at Viadana, Mezzane and the capoluogo. Wells only.
- **Bione (BS)**: Gazzetta Ufficiale, Parte Seconda n. 298 del 22-12-1998: the comune's thirty-year drinking-water
  concession "per derivare dalle sorgenti di Pore, Pae, Salt de Carne', Santellina, Quabba e Sopaello in comune di
  Bione ... di acqua ad uso potabile" (5.21 l/s). The comune also runs a well at località Piano di Lò (2023 pump
  procurement). Springs and well, groundwater; the concession fixes the source type, not the 2026 volumes.
- **Polaveno (BS)**: the "Captazioni ed acquedotto" section of the Piano dei Servizi names the aqueduct's captured
  springs — "Le sorgenti captate sono 2 (Savino e Madonnina); 3 sorgenti invece risultano dismesse" — with no well
  or surface intake; the same page records the 2010 Accordo di Programma to pump drinking water in from Ome,
  Rodengo Saiano, Gussago and Brione in summer, which does not change the kind.
- **Carpenedolo (BS)**: the Piano dei Servizi reproduces Garda Uno's state-of-fact aqueduct for the comune,
  "con l'individuazione dei pozzi e dei serbatoi": wells and reservoirs, no spring or surface intake anywhere in
  the relation (the comune does not face Lake Garda).

**Six comuni stay `needs check`**: Lavena Ponte Tresa (the PGT's wells and springs against the ATO's existing lake
intake, no share — unchanged from round 7); Besana in Brianza (CAP wells against the Brianteo's lake water for
part of the comune); and the lakeside comuni whose rows already carry the composition but no share — Gargnano
(2 wells + 10 springs + 2 surface intakes), Moniga del Garda, Desenzano del Garda and Sirmione.

**Still open after round 8 (87 rows, 361,276 people)**: Brescia 85, Varese 1 (Lavena Ponte Tresa), Monza e
Brianza 1 (Besana in Brianza). The
remaining Brescia group is the one rounds 6–7 described: image-only scans, puntual/SUAP variants, respect-zone-only
text, plus the lakeside comuni that need a share. The round-7 judgement is confirmed: PGTWEB is exhausted for them,
and the next gain has to come from the comuni's own document portals and from the operators' per-comune sheets.

**Method notes worth keeping.** The comuni's own portals are the richest untapped route: Besozzo's document page
serves the whole PGT (and declares "Pubblico dominio"), and the Halley Lombardia portal (`hlservizicloud.it/pgt/`)
serves the VAS documents that quote the geological study verbatim. The ATO Brescia determinations describe the
"stato di fatto" of each comune in their premises — the only place where a comune *without* an aqueduct is stated
to be so. The Gazzetta Ufficiale publishes every drinking-water derivation with the springs or wells, one comune at
a time. Direct downloads from `hlservizicloud.it` and `webapp.provincia.va.it` are slow or cut by the WAF: the GU
and ATO PDFs came down cleanly, the Halley PDFs needed a long timeout and one 13 MB download.

After round 8: **1,419 found / 87 needs check**, found population 9,605,716 (96%).

## Reuse terms

`data/search/IT/reuse.csv`. Of the 1,419 `found` rows: **not stated** 1,337 (including the 84 PGTWEB rows, whose
portal states no licence, and the Lereti plant pages used for Como) (the ATO Piani d'Ambito of Varese,
Mantova and Brescia, Lario Reti, Sebino Servizi and the utility sites of the first pass, whose pages carry a privacy
notice but no licence or reuse clause), **not allowed** 75 (23 Acque Bresciane PSA rows and 52 ATS Brianza rows:
both publishers state all rights reserved / reproduction forbidden without authorisation — the facts are recorded,
the maintainer decides), **allowed with conditions** 1 (Milano, ATO Città Metropolitana di Milano: "possono essere
riprodotte a condizione che … sia citata la fonte", attribution), **allowed** 6 (Besozzo's PGT, whose document page declares "Pubblico dominio", and Brescia city, Comune di Brescia,
CC-BY 4.0 and the four comuni whose PGT geological relation is used — Montichiari, Concesio, Castelcovati,
Manerbio — whose legal notes release site content under CC-BY 4.0 by open-by-default, art. 52 CAD). Rezzato's and
Gussago's pages carry no licence: their rows count as "not stated". Round 6 added two rows: the MULTIPLAN portal's
footer, re-read this round, is a copyright reservation ("© Copyright Regione Lombardia tutti i diritti riservati")
and not a licence, and the PGTWEB JSON API itself carries no terms — the 22 new rows are therefore "not stated" as
well, with the reservation recorded so the maintainer can decide (same treatment as the Acque Bresciane and ATS
Brianza rows).

## What the evidence is, and what it is not

There is **no open table of the drinking-water source per comune** in Lombardy (see below). Every `found`
row therefore rests on the statement of the **gestore unico of the ATO** the comune belongs to, and is
`confidence=low` with **"utility-level"** in `notes`. Lombardy ATOs coincide with the provincial boundaries:
"ambiti territoriali ottimali (ATO) corrispondenti ai confini amministrativi delle province lombarde"
([Regione Lombardia, Relazione sul servizio idrico integrato 2023-2024](https://www.regione.lombardia.it/content/dam/rl/canali-tematici-servizi/06-ambiente-e-territorio/12-governo-delle-acque/02-servizio-idrico-integrato-sii/red-servizio-idrico-integrato-(sii)/accordion/allegati/Relazione_SII_23-24.pdf)).

Two categories were given only where the operator's own aggregate is a single kind and the operator
covers the ATO: the statement is about **the water the utility distributes**, which is the supply side of
the dataset, not an abstraction statistic.

| ATO | Operator | What the source says | Category given |
|---|---|---|---|
| Città metropolitana di Milano | Gruppo CAP (all comuni except Milano) | "Si tratta di acqua di falda, che viene estratta nel sottosuolo più profondo tramite pozzi" — 722 wells, 133 comuni | Groundwater |
| Milano | MM S.p.A. | "attingendo alla falda sotterranea mediante un sistema di oltre 500 pozzi" — ~584 wells in the second aquifer, 80-100 m | Groundwater (**high**, city-level) |
| Monza e Brianza | BrianzAcque | ATS Brianza: "basato prevalentemente sull'utilizzo di risorse sotterranee provenienti da oltre 400 pozzi autorizzati", 55 comuni | Groundwater |
| Bergamo | Uniacque | "L'intera fornitura d'acqua da noi distribuita proviene esclusivamente da fonti sotterranee" (63% springs, 37% wells, 2024) | Groundwater |
| Como | Como Acqua | 73,143 from wells and springs vs 2,047 from lake intakes, 2025 (≈97%), 316 wells + 519 springs, 141 comuni | Groundwater |
| Sondrio | SECAM | "alcuni pozzi sul fondovalle, ma soprattutto da oltre 950 sorgenti" | Groundwater |
| Pavia | Pavia Acque | "garantito prevalentemente dalle falde sotterranee... anche dalla captazione di sorgenti" — 322 wells, 177 springs, **no surface intake** | Groundwater |
| Cremona | Padania Acque | "L'acqua prelevata da Padania Acque proviene esclusivamente da acqua di falda" — 246 wells, 113 comuni | Groundwater |
| Lodi | SAL | "100% acqua erogata in provincia di Lodi proveniente dalla falda sotterranea" — 180-183 wells, 60 comuni | Groundwater |

`needs check` was used where the operator's own split mixes kinds and the comune-level share is not
published:

- **Brescia** (181 left, 23 filled in round 2): Acque Bresciane draws 67.3 Mm³ from 220 wells + 23.1 Mm³ from 319 springs (≈87%
  groundwater) against 14.0 Mm³ from 29 surface intakes (2024), and states that springs serve the hills,
  wells the plain and **lake intakes the comuni facing Lake Garda and Lake Iseo**. Brescia city is served
  by A2A Ciclo Idrico, not by Acque Bresciane: 41 deep wells and three springs (Mompiano, Cogozzo), so it is
  `found`, Groundwater, `medium` (Comune di Brescia, Osservatorio Acqua Bene Comune, 2nd report, 2019).
- **Lecco** (84): Lario Reti Holding — of 24.78 Mm³/yr, "tra i 12 e i 13 hanno origine dal Lago"; the
  Brianteo aqueduct fed from Lake Como supplies 64 comuni of Lecco, Como and Monza e Brianza.
- **Varese** (17 left, 121 filled in round 2): Alfa — "L'87% del prelievo è avvenuto tramite acque
  sotterranee", 303 wells, 366 springs, **2 active lake intakes** (Leggiuno/Maggiore, Ponte Tresa/Ceresio),
  101 comuni on the aqueduct. The 17 left are the four comuni of the two lake-intake schemes and the
  comuni whose scheme line carries no counts or is not named (round 2, above).
- **Mantova** (0 left, 64 filled in round 2): AqA lists "n. 69 pozzi e n. 15 potabilizzatori" (wells only);
  the ATO Piano d'Ambito then states that all drinking water comes from wells and that spring capture is
  absent in the ATO, which settles the province even though AqA served only 40-45 of the 64 comuni (AIMAG
  the rest until 1/1/2026).
- **Giussano, Besana in Brianza, Cornate d'Adda** (Monza e Brianza): named by ATS Brianza as the local
  surface-water cases (Brianteo lake water; intakes at the Alzaia di Cornate d'Adda).
- **Como and Brunate**: served by LeReti, not Como Acqua; LeReti's system has 12 wells and 2 lake intakes,
  but no LeReti statement on the lake share was opened here.

## Datasets and pages used

| Source | URL | What it gives |
|---|---|---|
| Regione Lombardia, Atto di indirizzi per la politica di tutela delle acque, Tab. 6 (SIRe Acque 30/05/2022) | https://www.regione.lombardia.it/content/dam/rl/canali-tematici-servizi/06-ambiente-e-territorio/12-governo-delle-acque/red-piano-di-tutela-delle-acque-(pta)/allegati/Atto_indirizzi_AllegatoA.pdf | Gestore unico per ATO and the number of further (salvaguardated) gestioni per ATO |
| Regione Lombardia, Relazione sul SII 2023-2024 | https://www.regione.lombardia.it/content/dam/rl/canali-tematici-servizi/06-ambiente-e-territorio/12-governo-delle-acque/02-servizio-idrico-integrato-sii/red-servizio-idrico-integrato-(sii)/accordion/allegati/Relazione_SII_23-24.pdf | ATO = provincial boundaries; regional SII data |
| Gruppo CAP, acquedotto | https://www.gruppocap.it/it/cosa-facciamo/servizio-idrico-integrato/acquedotto | Groundwater from wells, 722 wells, 133 comuni |
| Ufficio d'Ambito Città Metropolitana di Milano / MM, Regolamento SII | https://atocittametropolitanadimilano.it/wp-content/uploads/Allegato-E-Regolamento-del-SII-MM-SpA.pdf | Milano's network draws from groundwater through >500 wells |
| ATS Brianza, Relazione sui controlli delle acque potabili 2025 | https://www.ats-brianza.it/images/Relazione_sui_controlli_delle_acque_potabili_anno_2025_ATS_Brianza.pdf | Province of Monza e Brianza and Lecco supply systems, per-operator and per-zone description |
| Uniacque, Report di sostenibilità 2024 | https://www.uniacque.bg.it/export/sites/default/.galleries/documenti/REPORT-2024_bassa.pdf | "esclusivamente da fonti sotterranee"; 63% springs / 37% wells; 5 inter-municipal aqueducts |
| Como Acqua, Bilancio di sostenibilità 2025 | https://comoacqua.it/wp-content/uploads/2026/04/BilancioSostenibilita2025_ComoAcqua.pdf | Withdrawal by source (groundwater vs lake), wells, springs, comuni served |
| SECAM, Servizio idrico integrato | https://www.secam.net/idrico | >950 springs, a few valley-floor wells |
| Pavia Acque, Acquedotto | https://www.paviaacque.it/attivita/acquedotto | Wells 20-200 m, springs in the Oltrepò, no surface intake |
| Padania Acque, Bilancio di sostenibilità 2025 | https://www.padania-acque.it/allegati/bilancio%20di%20sostenibilit%C3%A0%20padania%20acque%20s.p.a.%202025_260519104944.pdf | "esclusivamente da acqua di falda"; 246 wells |
| SAL, Report di sostenibilità 2023 | https://www.acqualodigiana.it/wp/wp-content/uploads/2025/01/RS2023-1.pdf | "100% acqua erogata in provincia di Lodi proveniente dalla falda sotterranea" |
| Comune di Brescia, Osservatorio Acqua Bene Comune, Secondo rapporto (2019) | https://www.comune.brescia.it/s3/906/allegati/docpubbl/amb/osservatorio-acqua-bene-comune/secondo-rapporto-osservatorio-acqua-bene-comune.pdf | Brescia city aqueduct: 41 wells in deep aquifers + Mompiano and Cogozzo springs |
| Acque Bresciane, Relazione annuale integrata 2024 (sintesi) | https://www.acquebresciane.it/sites/default/files/bilancio-sostenibilita/2025/AB_report_2025_SINTESI_WEB.pdf | Withdrawal by source; wells / springs / lake intakes; 113 comuni |
| Lario Reti Holding, Acquedotto | https://www.larioreti.it/servizio-idrico/ciclo-idrico-integrato/acquedotto | 24.78 Mm³/yr, 12-13 Mm³ from Lake Como; 83 wells, 437 springs |
| Lario Reti Holding, Carta di Identità dell'Acqua Servita — map "Approvvigionamento Prevalente" | https://www.larioreti.it/qualita-dellacqua/carta-identita-acqua/ (image: https://www.larioreti.it/wp-content/uploads/2022/07/cartina-3.png) | One colour per comune of the province: Brianteo (Lake Como water) / Pozzi / Sorgenti. Used for all 84 Lecco comuni (round 3) |
| Comune PGT geological relations of the province of Brescia, chapter "Fonti di approvvigionamento dell'acquedotto" | e.g. https://sportellotelematico.comune.montichiari.bs.it/sites/default/files/Relazone_GEO_Montichiari_rev01.pdf | What feeds each municipal aqueduct, with the wells/springs named. Used for Montichiari, Gussago, Concesio, Rezzato, Castelcovati, Manerbio (found) and Lumezzane (documented, mixed) |
| Sebino Servizi S.r.l., Sistema Idrico Integrato | https://sebinoservizi.it/sistema-idrico-integrato/ | "L'acqua distribuita presso le utenze del Comune di Marone deriva da 10 sorgenti" |
| Alfa, Bilancio di sostenibilità 2024 | https://www.alfavarese.it/sites/default/files/2025-10/Bilancio-di-sostenibilita-2024-CAP3.pdf | "87%" groundwater; 303 wells, 366 springs, 2 lake intakes |
| AqA, Carta dei servizi idrici | https://teaspa.it/irj/go/km/docs/AQA/CLIENTI/carta-dei-servizi-idrici-aqa.pdf | 69 wells, 15 potabilizzatori, 40 comuni |
| Como Acqua, note on the LeReti acquisition | https://comoacqua.it/comunicati-stampa/como-acqua-lassemblea-dei-soci-approva-il-percorso-per-lacquisizione-del-ramo-idrico-di-lereti/ | Como and Brunate are LeReti's; 12 wells + 2 lake intakes |
| ATO Varese, Piano d'Ambito, R01 Relazione Generale, Tabella 49 (2014) | https://www.atovarese.it/wp-content/uploads/2021/03/R01-RELAZIONE-GENERALE_rev01-BIS-al-26-marzo.pdf | One row per aqueduct scheme, named by the comuni served, with Pozzi/Sorgenti/Capt. Superf. counts (399/348/2 in total) |
| ATO Mantova, Piano d'Ambito, Revisione 2018, Capitolo D | https://www.atomantova.it/wp-content/uploads/2025/12/capitolo_D_rev01.pdf | "esclusivamente da pozzi", spring capture absent in the ATO, only import the Cognento well field; Table D.2 lists the drinking-water wells per comune |
| ATO Brescia, Piano d'Ambito 2016-2045, Capitolo 2, Tabella 2.D | https://aato.brescia.it/wp-content/uploads/2024/07/2_consistenza_delle_infrastrutture_del_servizio_idrico_integrato_nellato_di_brescia.pdf | The ATO's surface-water intakes with the "Comune servito" of each; province totals 398 wells, 452 springs, 21 surface intakes |
| ARPA Lombardia / ISPRA, captazioni by ATO (PTUA 2006), cross-check only | https://www.isprambiente.gov.it/contentfiles/00003100/3175-relazione-arpa-lombardia.pdf | 3,090 spring intakes, 3,545 wells, 45 surface intakes; 84% of the abstracted volume from wells |

## Regional figures (README only, never in the rows)

- ISTAT Censimento delle acque 2020, table 3 (already used by `scripts/build_it_average.py`): Lombardy abstracts
  **97% groundwater, 3% surface water** for drinking water. Every row of `data/places_it_average_communes.csv`
  for these 1,506 comuni is therefore `Groundwater`, `value_type=average`; the CSV keeps that in
  `current_category` / `current_value_type`.
- PTUA 2006 (ARPA/ISPRA, table 6): region-wide, the volume abstracted for drinking water from wells was
  "84% of the total", with 3,090 spring intakes, 3,545 wells and 45 surface-water intakes.

## What was not searched

- **No open per-comune dataset exists** as far as this search reached: ISTAT publishes the Censimento delle
  acque at regional level only; ARERA publishes operator performance, not source type; ARPA Lombardia's open
  data are monitoring networks (groundwater/surface-water quality and piezometry), not supply; the
  regional geoportal's "captazioni ad uso potabile" layer (PTUA) and the "Acque di Lombardia" WebGIS are
  not open (WebGIS needs an account, the PTUA ArcGIS service did not answer). The only per-comune
  intake dataset on `dati.lombardia.it` is the SIPIUI extract for the **Città metropolitana di Milano**
  ("CITTA METROPOLITANA MILANO - Dati Pozzi, Piezometri e Punti di presa", 8fi9-ur23), which lists
  concessions by `uso`/`tipo_punto`; it was not used because concessions include non-drinking uses and
  the dataset covers only that province.
- **Per-comune supply plans were only partly harvested.** The 25 Acque Bresciane PSA leaflets on
  `acquebresciane.it/qualita-acqua` were all opened and read (round 2); they cover 25 comuni. **Round 3
  checked that the per-comune quality labels of the same site (the `ab_maps` JSON behind the quality map, 100
  comuni with a `Qualita_Acqua_<Comune>.pdf` label) carry the chemical parameters only**, never the origin of
  the water, and that the Acque Bresciane WebGIS (works, intakes, schemes) needs an accreditation. Lario Reti's
  "L'Acqua di Casa Tua" and its per-comune analysis tool (`box.larioreti.it/Box7`, a Vaadin app), AqA
  (`aqamantova.it` behind `teaspa.it`), the A2A portal (`qualitaacqua.a2acicloidrico.eu`) and Como Acqua
  publish per-comune quality pages; none of these states the **origin** of the water per comune. The Lecco ATO's
  intake census (one row per well/spring with the comune of the intake) gives the intakes of a comune, not the
  water a comune receives, and **Lario Reti's prevalent-source map was preferred to it**.
- **The national AnTeA platform (D.Lgs. 18/2023, art. 19) is not usable yet**: its per-comune risk assessments
  and control data become public from 12/07/2027 and 12/01/2029 respectively.
- **The 89 Brescia comuni left are not unsearchable**: each comune's PGT elaborati (geological relation, Documento
  di Piano, Piano dei Servizi) normally state what feeds its aqueduct, and PGTWEB serves them in bulk — but it is
  one comune at a time, a third of the elaborati are image-only scans that need OCR, and for a further group the
  portal holds only a puntual or SUAP variant with no supply chapter. Round 7 read six prose elaborati for each of
  the 111 open comuni and closed 15 of the 89; the next route for the rest is the comune's own site (Halley or
  Municipium portals often publish the Piano dei Servizi and the "fascia di rispetto dei pozzi" relation as
  separate PDFs, which is where Cairate's well census was found) rather than PGTWEB.
- Municipal and local-news pages were not searched comune by comune (1,506 comuni).

## Merge warnings

- **1,073 `found` rows are utility- or ATO-level** (`confidence=low`, "utility-level"/"ATO-level" in
  `notes`); 345 are scheme- or comune-level (`medium`: the ATO Varese Tabella 49 schemes that name the comune,
  the Acque Bresciane PSA of the comune's own system, the Lario Reti prevalent-source map, the PGT elaborati read
  in rounds 4–7 and Lereti's plant pages for Como) and 1 is city-level (`high`, Milano). None is a measurement
  in the comune. Giussano's `medium` rests on the PGT's own 2006 volumes (82% from its wells, 18% purchased),
  not on a measurement either.
- **The 37 `Surface water` Lecco rows depend on the word "prevalente".** The operator's map colours each
  comune by its prevalent source; a comune in the *Brianteo* area may still receive some local well or spring
  water, and vice versa. The rows say so in `notes`; the maintainer may prefer to keep those 37 rows as
  `needs check` if a prevalent source is not enough for the map. This is the only place where the file departs
  from the Groundwater majority on the strength of a prevalent source; the four rows added in rounds 5–6 that are
  `Surface water` (Como, Brunate, Leggiuno, Monte Isola) each rest on a per-comune statement that the supply comes
  from the lake, not on a prevalent-source map.
- **The ATO is not a perfect proxy for the operator.** Further gestioni per ATO at 30/05/2022 (Regione
  Lombardia Tab. 6): Bergamo 18, Brescia 51, Como 9, Pavia 11, Varese 2, Mantova 2, Cremona 1, Lecco 1,
  Lodi 0, Monza 0, Città metropolitana di Milano 0, Sondrio 0. The Bergamo, Como and Pavia rows are given
  under that caveat; the exceptions are stated in each row's `notes`.
- **No `no source found` row**: every comune is covered either by a utility statement applied at ATO level
  (`found`, low) or by a documented `needs check`.
- `population` is POP_2021 from the GISCO LAU 2021 list, not the operator's figure.
- `lau_id` is the 6-digit ISTAT/GISCO code with leading zeros, untouched.
- No share, year or population was invented; where a source gives only a count (wells, springs, intakes) the
  evidence says so and no percentage is claimed.
