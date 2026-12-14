# Italy — Liguria (NUTS 2 ITC3): drinking-water source search

Liguria = the provinces of Imperia (008), Savona (009), Genova (010) and La Spezia (011).
**234 municipalities**, 1,509,805 inhabitants (GISCO LAU 2021, `data/search/lau_2021_list.csv`).

Output: `data/search/IT_ITC3.csv`. Municipality list: `data/search/IT_ITC3/municipalities.csv`.
Helper scripts, the Savona percentage extract and the per-comune register extract are in `data/search/IT_ITC3/`.

## Counts

| Status | Municipalities | Population |
|---|---|---|
| `found` | 196 | 1,410,103 |
| `needs check` | 34 | 90,000 |
| `no source found` | 4 | 9,702 |
| **total** | **234** | **1,509,805** |

Sourced population (status `found`): **93%** of the file's population.

| `found_category` | Count |
|---|---|
| Groundwater | 178 |
| Mixed | 13 |
| Surface water | 5 |
| blank | 38 |

| `confidence` | Count |
|---|---|
| high | 63 |
| medium | 94 |
| low | 39 |
| blank (not found / needs check) | 38 |

By province:

| Province | found | needs check | no source found | population | found population |
|---|---|---|---|---|---|
| 008 Imperia | 62 | 0 | 4 | 208,585 | 198,883 |
| 009 Savona | 69 | 0 | 0 | 268,766 | 268,766 |
| 010 Genova | 33 | 34 | 0 | 816,916 | 726,916 |
| 011 La Spezia | 32 | 0 | 0 | 215,538 | 215,538 |

## What the file rests on

Liguria has five water authorities (one per province plus a split Savona) and no single regional
*plan* of the source of each comune's water — but it does have a single regional **register of the
abstraction works**, and that register carries the comune and the kind of every work.

| Source | Unit | What it says | URL | Year |
|---|---|---|---|---|
| **Regione Liguria — Derivazioni Idriche, strato "Piccole Derivazioni" (WFS `M1916:L6304`)** | **Comune × work** | **One point per drinking-water abstraction work with `tipo_uso` = `UMANO` and `tipo_presa` = `SORGENTE` / `POZZO` / `PRESA SUPERFICIALE` / `N.D.`, plus `nome_comune_punto` (where the work stands), `nome_comune_conc`, `concessionari` and `portata_media`. 3,903 `UMANO` works in the region; a `CQL_FILTER` returns one comune.** | <https://geoservizi.regione.liguria.it/geoserver/M1916/ows?service=WFS&version=2.0.0&request=GetCapabilities> | 2026 |
| ATO Centro Ovest 1 — Piano d'Ambito, Vol. 2 | Comune | Per-comune sheet `Approvvigionamenti`: % springs / % surface / % wells, for 40 comuni of the Savona province | <https://ato.provincia.savona.it/sites/default/files/allegati/pagina/VOLUME%202%20PDA%20ATO%20CO%201.pdf> | 2018 |
| ATO Centro Ovest 2 — Piano d'Ambito, Vol. 2 | Comune | Same per-comune sheet for the remaining Savona comuni (inland Bormida/Erro valleys) | <https://ato.provincia.savona.it/sites/default/files/allegati/pagina/pa-ato2-vol2.pdf> | 2015 |
| ATO Savonese — Piano d'Ambito, Cap. 2 | Operator | Intake counts and volumes per operator (79 springs, 49 wells and 1 river derivation for Acquedotto di Savona) and the list of comuni each operator serves | <https://ato.provincia.savona.it/sites/default/files/allegati/pagina/Cap2.pdf> | 2003 |
| ATO Ovest Imperiese — Piano d'Ambito 2024, Elaborati Cap. 5 | Intake / comune | Springs inventory (by comune served), well list (2024), and the concession table ("Concessioni") with the object of every derivation, including the Roja river concessions | <https://www.provincia.imperia.it/sites/default/files/allegati/allegato/Elaborati%20allegati%20Capitolo%205.pdf> | 2024 |
| Rivieracqua S.p.A. — Infrastrutture acquedotto | System | Which acqueduct (Rezzo, Lucinasco, Roja, Impero/Prino wells) serves which comune, and the history of the Marsaglia springs | <https://rivieracqua.it/infrastrutture_h2o/> | undated |
| ACAM Acque — Carta del Servizio Idrico Integrato | Utility | 358 intakes for the 31 comuni of the La Spezia province: 106 wells, 242 springs, 10 boreholes | <https://www.provincia.sp.it/flex/cm/pages/ServeAttachment.php/L/IT/D/e%252F7%252F0%252FD.4e9148956eaa00b1fb0a/P/BLOB%3AID%3D4002/E/pdf?mode=download> | 2016 (data 31/12/2015) |
| Regione Liguria / ACAM — VIA postuma "Acquedotto Fornola" | Well field | The Fornola well field (43 wells in the Magra flood plain) serves La Spezia, Lerici, Porto Venere and Vezzano Ligure | <https://docvia.regione.liguria.it/paur/U479/2%20-%20DOCUMENTAZIONE%20PROGETTUALE/2_Documenti_tecnici/Studio%20Impatto%20Ambientale/SIA_AMB.02_Quadro%20Programmatico_Fornola-signed.pdf> | 2024 |
| ATO Genovese — Piano d'Ambito 2009-2032 | System | The Genovese system (Brugneto, Noci, Gorzente, Busalletta reservoirs + Scrivia, Bisagno, Leiro-Cerusa intakes), the Tigullio system (wells in the Entella basin), the ATO intake census (1,005 captazioni: 819 springs, 92 wells, 87 surface intakes) | <https://dati.cittametropolitana.genova.it/sites/default/files/PianificazioneTerritorio/PianoAmbito-2009-2032.pdf> | 2009 |
| ATO Centro-Est — one page per comune | Comune | `Gestore Acquedotto` / `Gestore Fognatura` / `Gestore Depurazione` for the 67 comuni (Ireti, Iren Acqua Tigullio, E.G.U.A.) | <https://ambiente.cittametropolitana.genova.it/it/servizio-idrico-integrato/i-comuni-dell%E2%80%99ato-centro-est> | 2026 |
| Iren Acqua Tigullio — I nostri servizi | Utility | "Le fonti di approvvigionamento sono costituite da 83 sorgenti e 9 campi pozzi" for the Levante of the Genova ATO | <https://www.irenacquatigullio.it/it/i-nostri-servizi.html> | 2026 |

### The regional register is the new backbone

The Regione Liguria register was reached from the geoportal viewer "Derivazioni Idriche"
(<https://geoportale.regione.liguria.it/geoviewer/pages/apps/ambienteinliguria/mappa.html?id=1916&ambiente=I>):
its viewer configuration names the GeoServer workspace `M1916`, whose WFS exposes `L6303` ("Grandi
Derivazioni", 181 features) and `L6304` ("Piccole Derivazioni", 12,779 features). The 3,903 features
with `tipo_uso` = `UMANO` are the drinking-water works. The metadata record
(<http://srvcarto.regione.liguria.it/geoservices/REST/metadata/scheda_xml/1916>) licenses the dataset
**CC BY 4.0**.

Each row built from it cites a `CQL_FILTER` query that returns exactly the works it counts, e.g.
`...&typeNames=M1916:L6304&outputFormat=application/json&CQL_FILTER=nome_comune_punto%3D%27MENDATICA%27%20AND%20tipo_uso%3D%27UMANO%27`
→ 12 features, all `SORGENTE`. All 77 such URLs in the CSV were re-opened on 2026-12-14 and each
returned the count printed in its `evidence`.

The rule applied is:

- at least one `UMANO` work in the comune and **no** `PRESA SUPERFICIALE` → `Groundwater`
  (springs and wells are both groundwater), `confidence=medium`;
- springs/wells **and** surface intakes both present → `needs check`: the register publishes no
  volume per work, so no kind can be shown to supply more than half;
- no `UMANO` work in the comune → the row keeps its previous status.

**Validation against the ATO percentages.** The same register was run over the 130 `found` comuni of
the file that it also covers: it reproduces the recorded category for **88** of them, shows *both*
kinds where the row already says `needs check` or `Mixed` for **29**, and disagrees on **13**. The 13
are the Imperia coastal comuni fed by the Roja (Imperia, Sanremo, Ventimiglia, Ospedaletti, the Diano
comuni, Andora, Cipressa, Costarainera, San Bartolomeo al Mare, San Lorenzo al Mare) plus Alassio:
in those cases the **surface** derivation is missing from the register (Alassio's ATO sheet says 100%
surface water, the register lists one well). That is why the register is used here only to type
comuni where it records **no** surface intake at all, and why the row's `confidence` is `medium`, not
`high`.

### What changed in this pass

- **77 gap comuni** now carry a per-comune statement from the register: **45 promoted to `found`**
  (`Groundwater`, +97,331 inhabitants) and **32 moved to `needs check`** with the counts of springs,
  wells and surface intakes in `evidence`.
- The **six `needs check` comuni of the Tigullio** were resolved on the operator side: the ATO
  Centro-Est sheet for each of Casarza Ligure, Cogorno, Coreglia Ligure, Moneglia, Sestri Levante and
  Zoagli gives `Gestore Acquedotto: IRETI S.P. A.`, so Iren Acqua Tigullio's "(fognatura e
  depurazione)" note was not the acquedotto after all. Four of them are now `found`; Coreglia Ligure
  (springs + wells + surface intakes) and Zoagli (no potable work in the comune) stay `needs check`.
- **Maissana (011018)**, the only La Spezia comune outside ACAM, is `found`: 25 springs, no well, no
  surface intake.
- **Imperia province** went from 38 to **62 of 66** found.

### Savona (69 comuni, `confidence=high`)

Both ATO plans print one sheet per comune with the `Approvvigionamenti` split. Springs and wells both
count as groundwater, so a comune is `Groundwater` when springs + wells exceed 50%, `Surface water`
when surface water exceeds 50%, `Mixed` otherwise (no comune in Savona is exactly 50/50). Examples:
Alassio 0/100/0 → Surface water; Savona 3/0/97 → Groundwater; Vezzi Portio 52/48/0 → Groundwater;
Noli 96/0/4 → Groundwater.

### Imperia (62 of 66 comuni)

The 2024 Piano d'Ambito inventories every spring and well by comune served, and the concession table
gives the object of each derivation. Comuni fed by the Roja main plus local springs/wells are `Mixed`
(no share published); comuni with springs/wells only are `Groundwater`. The register then typed the
inland villages the ATO documents do not describe source by source (Mendatica 12 springs, Triora 15,
Molini di Triora 15, Caravonica 10, Montebruno 12, Prelà, Pietrabruna, Vasia, Airole, Aurigo,
Rocchetta Nervina, Seborga, Cesio, Castel Vittorio, Fontanigorda, Olivetta San Michele, Montegrosso
Pian Latte, Armo, Apricale, Perinaldo, Vallebona, Dolceacqua, Pompeiana, Ranzo, Aquila d'Arroscia,
Crocefieschi, Fascia).

### La Spezia (32 of 32 comuni)

ACAM Acque serves 31 comuni; its Carta del Servizio itemises all 358 intakes as 106 wells, 242 springs
and 10 boreholes, i.e. groundwater. La Spezia, Lerici, Porto Venere and Vezzano Ligure additionally
have the site-specific Fornola well-field statement (`medium`). Maissana, which ACAM does not serve,
is typed from the register.

### Genova (33 found, 34 needs check)

Genova city on the reservoir/river system (`Surface water`); the four main Tigullio towns on the
Entella wells (`Groundwater`); eight smaller Tigullio comuni on the operator's 83 springs + 9 well
fields (`low`, utility-level); and 22 comuni on the regional register. The remaining 34 are the
Apennine comuni where the register documents springs, wells **and** surface intakes in the same
comune: Arenzano, Cogoleto, Campomorone, Busalla, Camogli, Carasco, Ceranesi, Mignanego, Masone,
Savignone, Mele, Moconesi, Torriglia, Ne, Montoggio, Borzonasca, Davagna, Mezzanego, Lumarzo, Isola
del Cantone, Rezzoaglio, Neirone, Valbrevenna, Tribogna, Rovegno, Tiglieto, Vobbia, Propata, Gorreto,
Rondanina, Coreglia Ligure, plus Serra Riccò and Zoagli (no potable work recorded) and Santo Stefano
d'Aveto (27 springs + 2 surface intakes). The ATO plan describes the same pattern in words: the
mountain comuni "utilizzano per il loro approvvigionamento sia le acque sotterranee (pozzi e sorgenti)
che localmente le acque superficiali derivate da torrenti minori".

## Rows that are not plain groundwater

- **Alassio (009001)** — `Surface water`, high: the ATO sheet gives 100% surface water.
- **Orco Feglino (009044)** — `Surface water`, high: 15% springs, 69% surface water, 17% wells.
- **Andora (009006)** — `Mixed`: Roja water plus wells and springs in the comune.
- **Genova (010025)** — `Surface water`, medium: the Genovese system uses four reservoirs and the
  Scrivia, Bisagno, Leiro-Cerusa intakes; wells are a local integration.
- **The 12 Imperia coastal comuni** (Imperia, Sanremo, Ventimiglia, Cervo, Cipressa, Costarainera,
  Diano Arentino, Diano Castello, Diano Marina, Diano San Pietro, San Bartolomeo al Mare,
  San Lorenzo al Mare) — `Mixed`: Roja water plus local springs and/or wells. The Roja is abstracted
  through radial wells in the riverbed ("subalveo") but the operator describes the acqueduct as
  taking water from the river ("capta acqua dall'omonimo fiume"); surface water and groundwater are
  both documented and no per-comune share is published.
- **Ospedaletti (008039)** — `Surface water`: on the Roja main, no well field or spring of its own.
- **Pigna (008042)** — `Surface water`, low: the only documented intake is a concession on the
  Tenarda dam.
- All the other Savona comuni are `Groundwater`: the coastal ones (Albenga, Loano, Laigueglia,
  Borghetto Santo Spirito, Borgio Verezzi, Celle Ligure, Ceriale, Finale Ligure, Pietra Ligure)
  draw from wells in the coastal alluvial aquifers (Centa, Varatella, Maremola, Pora, Quiliano,
  Letimbro, Sansobbia), the inland ones from springs.

## Still open, and why

- **32 comuni of the Genova province** are `needs check` with the register's own counts in `evidence`
  (springs, wells and surface intakes all present, no volume per work). Lifting them needs a
  per-comune volume split, which neither the ATO plan nor the register publishes.
- **Serra Riccò (010058)** and **Zoagli (010067)** — the register records no drinking-water
  abstraction in either comune; the ATO sheet gives Ireti S.p.A. as acquedotto operator, so the water
  is imported, but from where is not stated.
- **Vallecrosia (008063), San Biagio della Cima (008053), Soldano (008058), Isolabona (008032)** —
  no `UMANO` work in the register and no statement in the Imperia ATO documents; these are the four
  comuni the Rivieracqua documents leave out.
- **Santo Stefano d'Aveto (010056)** stays `needs check` (27 springs + 2 surface intakes), although
  the ATO works programme names a "sorgente Foglia" being abandoned at Propata — not at Aveto.

## What was tried and did not give a per-comune source

- **The ATO Centro-Est "Carta del Servizio Idrico Integrato"** (54 pp.) — no source field at all.
- **The ATO Centro-Est "Piano d'Ambito"** — the Ente publishes the 2009-2032 relation and nothing
  else; the "ricognizione delle infrastrutture" annex that would list the works per comune is not
  online.
- **Gruppo Iren, "Acqua potabile"** — the group's source kinds (invasi, sorgenti, corsi d'acqua,
  pozzi) for 265 comuni in six provinces; no comune, no share.
- **E.G.U.A. S.r.l.** — the smallest operator in the region (Cogorno alone) and the right pattern for
  the municipal operators, but its site states no source.
- **ISTAT Censimento delle acque 2020** — abstraction by kind of source by region and river-basin
  district only; it is the table behind the existing regional average, not a source for these rows.
- **Regione Liguria open data (`dati.regione.liguria.it`)** — a CKAN search for *acquedotto*,
  *acquedotti*, *captazioni*, *derivazioni* and *acqua potabile* returns only the ATO boundaries
  (ds-345) and the PTA water-body layers; the derivations register lives on the geoportal, not there.
- **ARPAL** drinking-water pages — a landing page for the Water Safety Plans, a numeric dashboard
  behind a login and a GIS viewer; the public pages carry sampling points, not source types.
- **ASL 1/3/4 pages** — counts of acqueducts per province (e.g. ASL4 controls "252 reti di
  acquedotto"), but no per-comune source.
- **Iren and ACAM per-comune quality tools** — the "territorio servito" search and the quality
  sections are JavaScript applications/PDFs of analytical results, with no source field.

## Merge warnings

1. **Utility-level and system-level rows, confidence `low`.** 30 ACAM comuni (ACAM's intake mix is
   company-wide), 8 Iren Acqua Tigullio comuni (83 springs + 9 well fields company-wide) and
   Albissola Marina / Bergeggi (Acquedotto di Savona network) carry a utility-level statement and say
   so in `notes`. They must not outrank a per-comune source if one appears later.
2. **The 45 register rows are per-comune but not per-volume.** `confidence=medium`: the register
   gives the works that stand in the comune and their kind, not the volume each delivers, and it can
   miss a surface derivation (13 disagreements, see above). They must not outrank an ATO sheet with a
   printed percentage — no Savona or Imperia row was overwritten by the register.
3. **Savona percentages are from 2015 and 2018 plans.** They are the most recent per-comune split
   published by the two Savona ATOs; the operator (IRETI/Iren) has since absorbed most of them.
   Category is computed from the printed percentages, not re-estimated.
4. **Three Savona comuni have no percentages in the plan.** Albissola Marina and Bergeggi have a
   blank `Approvvigionamenti` sheet (they are served by the consortium acqueduct, typed `low` from
   the 2003 operator figures); Pietra Ligure has springs + wells with no percentage and is typed
   `Groundwater` from the source-type table.
5. **Onzo (009043) conflicts with the 2003 plan.** The 2003 ATO Savona plan records the region's only
   lake derivation at Onzo; the 2018 per-comune sheet gives 100% springs. The row uses the 2018
   sheet (`Groundwater`, high).
6. **Roja rows are `Mixed`/`Surface water` on the operator's wording.** The Roja is a river
   abstraction through radial wells in the riverbed. If the maintainer prefers `Bank filtration`,
   the 13 Roja comuni are the only rows to change.
7. **Genova city is a system-level statement.** The ATO plan says the Genovese system supplies
   "il Comune di Genova e i comuni limitrofi ad esso interconnessi" but does not name the
   interconnected comuni, so only Genova itself is typed from it.
8. **Population** is `POP_2021` from the LAU file for all 234 rows; none is missing.
9. **`current_category` / `current_value_type` are blank** on purpose: the existing pipeline value for
   Liguria is the ISTAT regional average in `data/places_it_average_communes.csv`, which is not a
   source for these rows.
10. **Name aliases.** ACAM writes "Porto Venere" (LAU: Portovenere), "Monterosso" (Monterosso al
    Mare), "Riccò del Golfo" (Riccò del Golfo di Spezia), "Rocchetta di Vara" (Rocchetta di Vara);
    the ATO plans write "S. Bartolomeo al mare", "S. Lorenzo al mare", "Albisola Marina" (Albissola
    Marina); the regional register writes "S. STEFANO D'AVETO" (Santo Stefano d'Aveto), "AQUILA DI
    ARROSCIA" (Aquila d'Arroscia), "S. MARGHERITA LIGURE" (Santa Margherita Ligure) and "SAN COLOMBANO
    CERT." (San Colombano Certenoli). All are mapped in `scripts/build_rows.py` and in `fetch_derivazioni.py`;
    a rerun needs those aliases.
11. **Andora, Stellanello and Testico** are Savona-province comuni but are supplied within the
    Imperia ATO, so their rows rest on the Imperia documents, not the Savona ones.

## Reuse terms

Recorded in `data/search/IT/reuse.csv` (11 rows added for this region). Of the 196 `found` rows:

| `reuse` | Rows |
|---|---|
| `allowed with conditions` | 109 |
| `allowed` | 45 |
| `not stated` | 42 |

- `allowed` — the 45 rows resting on the Regione Liguria derivations register, whose metadata record
  carries the use constraint **CC BY 4.0** ("Creative Commons Attribuzione 4.0 Internazionale").
- `allowed with conditions` — the ATO Piani d'Ambito of Savona, Imperia and Genova and the per-comune
  sheets of the ATO Centro-Est: integrity respected and the source cited with the site address; the
  Liguria regional note legali limits use to personal, non-commercial purposes and allows citation
  with the source "Regione Liguria" and its URL.
- `not stated` — ACAM Acque's Carta del Servizio (PDF served from `provincia.sp.it`), Iren Acqua
  Tigullio and Rivieracqua: no licence or terms page found for any of them.

No source is recorded as `not allowed`.

## Re-checked before committing

Five `found` rows were reopened on 2026-12-14 and the URL, quote and category confirmed:

| Municipality | Category | Source | What it says |
|---|---|---|---|
| Alassio (009001) | Surface water | [ATO CO1, Vol. 2](https://ato.provincia.savona.it/sites/default/files/allegati/pagina/VOLUME%202%20PDA%20ATO%20CO%201.pdf) | p. 1 of the Alassio sheet: "% sorgenti 0% / % acque sup. 100% / % acque sotterannee 0%" |
| Genova (010025) | Surface water | [ATO Genovese PdA](https://dati.cittametropolitana.genova.it/sites/default/files/PianificazioneTerritorio/PianoAmbito-2009-2032.pdf) | "Il sistema idrico Genovese … garantisce l'approvvigionamento idrico del Comune di Genova e dei comuni limitrofi ad esso interconnessi. Utilizza principalmente il sistema degli invasi artificiali del Brugneto, Noci, Gorzente e Busalletta e le prese dei torrenti Scrivia, Bisagno, Leiro-Cerusa." |
| La Spezia (011015) | Groundwater | [VIA Fornola](https://docvia.regione.liguria.it/paur/U479/2%20-%20DOCUMENTAZIONE%20PROGETTUALE/2_Documenti_tecnici/Studio%20Impatto%20Ambientale/SIA_AMB.02_Quadro%20Programmatico_Fornola-signed.pdf) | "Acquedotto «Fornola» a servizio dei comuni di La Spezia, Lerici, Porto Venere … n. 43 pozzi" |
| Sestri Levante (010059) | Groundwater | [Regione Liguria derivazioni, L6304](https://geoservizi.regione.liguria.it/geoserver/M1916/ows?service=WFS&version=2.0.0&request=GetFeature&typeNames=M1916:L6304&outputFormat=application/json&CQL_FILTER=nome_comune_punto%3D%27SESTRI%20LEVANTE%27%20AND%20tipo_uso%3D%27UMANO%27) | the query returns 29 `UMANO` works in the comune: 20 `SORGENTE`, 9 `POZZO`, 0 `PRESA SUPERFICIALE` |
| Maissana (011018) | Groundwater | [Regione Liguria derivazioni, L6304](https://geoservizi.regione.liguria.it/geoserver/M1916/ows?service=WFS&version=2.0.0&request=GetFeature&typeNames=M1916:L6304&outputFormat=application/json&CQL_FILTER=nome_comune_punto%3D%27MAISSANA%27%20AND%20tipo_uso%3D%27UMANO%27) | the query returns 25 `UMANO` works in the comune: 25 `SORGENTE`, 0 `POZZO`, 0 `PRESA SUPERFICIALE` |

All nine distinct ATO/operator URLs in the CSV were requested on 2026-12-10 and again on 2026-12-14;
every one returned a PDF or an HTML page with the quoted text (the Fornola PDF answers `HEAD` with
500 but downloads normally with `GET`). The 77 register URLs were all requested on 2026-12-14 and each
returned the number of features its row states.

## Reproducing

```bash
# 1. download the sources into /tmp/opencode/itc3 (not committed)
cd /tmp/opencode/itc3
curl -sLO https://ato.provincia.savona.it/sites/default/files/allegati/pagina/Cap2.pdf
curl -sL -o co1.pdf "https://ato.provincia.savona.it/sites/default/files/allegati/pagina/VOLUME%202%20PDA%20ATO%20CO%201.pdf"
curl -sL -o co2.pdf "https://ato.provincia.savona.it/sites/default/files/allegati/pagina/pa-ato2-vol2.pdf"
curl -sL -o imperia.pdf "https://www.provincia.imperia.it/sites/default/files/allegati/allegato/Elaborati%20allegati%20Capitolo%205.pdf"
curl -sL -o genova.pdf "https://dati.cittametropolitana.genova.it/sites/default/files/PianificazioneTerritorio/PianoAmbito-2009-2032.pdf"
pdftotext -layout co1.pdf co1.txt && pdftotext -layout co2.pdf co2.txt
# 2. rebuild the ATO-based rows
python3 data/search/IT_ITC3/build_rows.py
# 3. refresh the derivations register extract and apply it to the gap rows
python3 data/search/IT_ITC3/fetch_derivazioni.py
python3 data/search/IT_ITC3/apply_liguria_derivazioni.py
# 4. validate
python data/search/validate_countries.py --require-leads IT_ITC3
```

Step 3 is idempotent: it only touches rows whose status is not `found`, and it promotes a row only
when the register places a drinking-water work in the comune and none of them is a surface intake.

`data/search/IT_ITC3/savona_ato_splits.csv` holds the per-comune percentages extracted from the two
Savona PDFs and `data/search/IT_ITC3/liguria_derivazioni_umano.csv` the per-comune counts of the
register (text, not the PDFs or the GeoJSON themselves).
