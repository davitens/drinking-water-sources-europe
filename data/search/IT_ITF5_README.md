# ITF5 — Basilicata: drinking-water source search

Basilicata (NUTS 2 `ITF5`), 131 comuni of the provinces of Potenza (076, 100 comuni)
and Matera (077, 31 comuni). Population 547,579 (GISCO LAU 2021, `POP_2021`).

- Table: `data/search/IT_ITF5.csv`
- Municipality list: `data/search/IT_ITF5/municipalities.csv` (filtered from
  `data/search/lau_2021_list.csv` on the prefixes `076` and `077`)
- Build: `python data/search/IT_ITF5/build_it_itf5.py` (rewrites the CSV from the group
  assignments in the script; no downloaded file is read)
- Validate: `python data/search/validate_countries.py IT_ITF5`

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 108 | 479,353 |
| `needs check` | 10 | 48,734 |
| `no source found` | 13 | 19,492 |
| **Total** | **131** | **547,579** |

Sourced population (status `found`): **88%** of the file — above the 80% target (it was
20% in the first pass).

| `found_category` | Rows | Population | Confidence |
|---|---|---|---|
| Groundwater | 103 | 372,340 | `low` 103 |
| Surface water | 5 | 107,013 | `low` 5 |
| Mixed / Bank filtration / Desalinated | 0 | 0 | — |

| Confidence | Rows |
|---|---|
| high | 0 |
| medium | 0 |
| low | 108 |

By province:

| Province | Comuni | `found` | `needs check` | `no source found` |
|---|---|---|---|---|
| 076 Potenza | 100 | 86 | 1 | 13 |
| 077 Matera | 31 | 22 (17 groundwater, 5 surface) | 9 | 0 |

**No row is a measurement for a single comune.** Every `found` row rests on a scheme or
operator statement for the supply the comune belongs to; `confidence=low` throughout.

## The region in one paragraph

Basilicata has one water operator, **Acquedotto Lucano S.p.A.**, gestore unico of the
regional integrated water service. Its own page says it serves **130 comuni, 562,869
inhabitants and 295,840 users** with **2 potabilizzatori, 46 wells, 265 spring groups fed by
412 springs and 842 reservoirs**, and that the water is drawn "from spring systems, wells,
potabilizzatori and adduction systems of other water-service operators"
(<https://www.acquedottolucano.it/infrastrutture-gestite>). The region's supply is organised
in schemes — Basento-Camastra, Alta Val d'Agri, Pollino-Lagonegrese, Marmo-Platano,
Vulture-Melfese, Fascia Jonica, Collina Materana, Matera — and the **ATO's Piano d'Ambito
2013** gives, for each large scheme, the intakes and a table of the litres per second
delivered **to every comune**, plus a census of springs and wells per comune. The **district
water observatory** publishes the current source mix of each scheme every few months.

## Main sources

1. **EGRIB (ATO Basilicata), Piano d'Ambito 2013** — zip with the plan and its annexes:
   <https://www.egrib.it/PianoAmbito/PianoAmbito2013.zip>
   - `01 - PIANO 2013-2032.pdf`, §2 "Schemi idrici" (pp. 49–58): the seven large schemes,
     their intakes and one bilancio idropotabile table per scheme with the l/s and m³/year
     delivered to each comune, and the three-way bilancio idrico of the whole region
     (third-party purchases from AQP; springs and wells of the main schemes; "sorgenti e
     pozzi locali").
   - `02 - SORGENTI.pdf`: census of the springs and wells managed by Acquedotto Lucano,
     comune by comune, with the capture points, the places served and the maximum flow.
   - **This is the source of the 24 Torbido-Maratea, Sinni and census rows**, and the
     membership source of every Basento and Vulture row. Data year 2011–2012.

2. **Autorità di Bacino Distrettuale dell'Appennino Meridionale, Osservatorio permanente
   sugli utilizzi idrici, bollettino aggiornato al 3 febbraio 2026**
   <https://www.distrettoappenninomeridionale.it/wp-content/uploads/2026/02/OP/BOLLETTINO%20OSSERVATORIO%203%20febbraio%202026.pdf>
   — the current source mix of each scheme (quotes below). **Source URL of the 60 Basento
   and Vulture rows.**

3. **Acquedotto Lucano, press releases on the Frida spring outage (22–23/12/2019)**
   <https://www.acquedottolucano.it/problemi-nellerogazione-idrica-per-intorbidimento-sorgenti-frida-e-san-giovanni>
   and <https://www.acquedottolucano.it/nuovo-aggiornamento-erogazione-idrica-comuni-serviti-dal-frida>
   — the comuni served by the Frida spring. **Source URL of the 20 Frida rows.**

4. **Regione Basilicata, "Crisi idrica — relazione del Presidente Bardi al Consiglio
   regionale", July 2025 (PDF, 18 pp.)**
   <https://agr.regione.basilicata.it/wp-content/uploads/2025/07/CRISI-IDRICA-LUGLIO.pdf>
   — comuni counts and source mix per scheme; names only Matera and Montescaglioso.
   **Source URL of the 2 Matera rows and of the 10 `needs check` rows.**

5. **Acquedotto Lucano, "Con il pozzo MALTA migliora il servizio a Muro Lucano e Bella"
   (31/07/2020)**
   <https://www.acquedottolucano.it/con-il-pozzo-malta-migliora-il-servizio-a-muro-lucano-e-bella>
   — the new 30 l/s well on the Marmo scheme, "nel Comuni di Muro Lucano e Bella".

6. **EGRIB, "Gestore"** <https://www.egrib.it/gestore/> — the 131 comuni of each Acquedotto
   Lucano operational centre. Says nothing about source type; used to place a comune.

7. **Acquedotto Lucano, zone pages under "Uffici"** (e.g.
   <https://www.acquedottolucano.it/zona-11-melfi>, "Comprende i comuni di: …") — operational
   zones, no source type.

Background, read but used for no row:

- **Acquedotto Lucano, "La potabilizzazione: cos'è, come avviene"**
  <https://www.acquedottolucano.it/la-potabilizzazione-cose-come-avviene>.
- **Acquedotto Lucano, "Infrastrutture gestite"** <https://www.acquedottolucano.it/infrastrutture-gestite>.
- **Acquedotto Lucano per-comune lab reports (RDP 2024)**, listed at
  <https://www.acquedottolucano.it/comuni-dalla-a-alla-i> — sampling point ("Serbatoio …")
  and chemistry only, never the source type.
- **ARPA Basilicata, "Acque dolci destinate alla produzione di acqua potabile"**
  <https://www.arpab.it/temi-ambientali/acqua/acque-dolci-destinate-alla-produzione-di-acqua-potabile/>.
- **Acquedotto Pugliese, "Il Canale principale"** <https://www.aqp.it/scopri-acquedotto/il-canale-principale>
  — **could not be opened** (403 to every automated request); the district bulletin quotes
  the same facts and is used instead.

## The schemes and their source mix

| Scheme | Comuni / people | Sources | Kind |
|---|---|---|---|
| Basento-Camastra (-Agri) | 29 comuni in the 2024-26 rotation notices; the 2013 balance covers 47 (it includes the Agri and Alto Basento groups) | 2026: "gruppi sorgentizi (circa il 61%)", "invaso del Camastra, circa il 36%", "sorgenti locali (circa il 3%)" | Groundwater (≈64%) |
| Alta Val d'Agri | 17 comuni, 37,000 | "springs and wells of the Val d'Agri itself" | Groundwater |
| Pollino-Lagonegrese | 6 comuni, 40,000 | "Sorgenti locali in quota" | Groundwater |
| Marmo-Platano | 10 comuni, 24,000 | Marmo: the Laviano spring (Campania); Melandro: local wells | Groundwater |
| Vulture-Melfese | 13 comuni, ~74,000 | 86% "Canale Principale del Sele" (AQP), rest local springs | Groundwater (Sele-Calore is a spring scheme) |
| Fascia Jonica | 8 comuni, ~40,000 | Monte Cotugno plant 72%, Missanello (Pertusillo) 18%, Pertusillo direct | Surface water |
| Collina Materana | 33 comuni, 130,000 | Frida spring + low springs (73/27) | Groundwater |
| Matera | Matera + Montescaglioso, 69,000 | Monte Cotugno, Pertusillo, Sele via Altamura | Surface water |
| Torbido-Maratea | 6 comuni (the Pollino-Lagonegrese six) | seven spring groups + the Sorgimpiano and Monaca wells, no surface intake | Groundwater |
| Sinni (Acquedotti Metapontini) | the Ionic coast | Sinni reservoir, treated at Montalbano Ionico | Surface water |
| Pertusillo | Bernalda, Pisticci (Marconia, Tinchi), Tursi | Pertusillo reservoir, treated at Missanello | Surface water |

## How the category was derived

The ATO's bilancio idrico 2011 accounts for the whole regional supply under exactly three
headings — volumes bought from Acquedotto Pugliese (Pertusillo, Sinni, Sele), volumes from
the **springs and wells** of the main schemes, and "**sorgenti e pozzi locali**"
(247.28 l/s). There is no other source in the region. That makes the division simple:

- **Groundwater (103).**
  - **Frida / Collina Materana (20, unchanged from the first pass).** The 2019 Acquedotto
    Lucano notice names the comune as served by the Frida spring; the Collina Materana
    scheme is "73% Frida + 27% low springs" (2025 report) and the 2026 bulletin says its
    comuni "hanno come prevalente fonte di approvvigionamento le sorgenti del Frida".
  - **Basento-Camastra (47).** The bulletin covers the scheme as the plan defines it (47 comuni, the Agri
    and Alto Basento groups included; Acquedotto Lucano’s 2024-26 rotation notices speak of 29). The 2026
    bulletin gives 61% spring groups + 3% local springs
    against 36% Camastra, and the ATO's table lists each comune with its delivery. This
    includes **Potenza** (309.34 l/s for the town, 42.16 rural, 5.91 industrial).
  - **Vulture-Melfese (13).** 86% of the scheme's water is the "Canale Principale del Sele"
    and the rest local springs; the bulletin says the Sele-Calore scheme — "le sorgenti di
    Cassano Irpino e la sorgente Sanità di Caposele" — is the "prevalente fonte di
    approvvigionamento" of these comuni, and its Conza-reservoir integration is capped at
    70 l/s of 480–550 l/s.
  - **Torbido-Maratea (6: Lauria, Maratea, Lagonegro, Nemoli, Rivello, Trecchina).** The ATO
    describes the scheme as spring-fed, "integrate da quelle rivenienti dai pozzi
    Sorgimpiano … Monaca"; all 152.47 l/s are springs or wells.
  - **Muro Lucano and Bella (2).** The new Malta well (30 l/s, 250 m deep) feeds "le reti di
    adduzione di Muro Lucano e Bella" on a scheme that has "assenza di sorgenti".
  - **Local springs and wells (15).** The ATO spring/well census names the springs that feed
    the town itself (Rotonda, Castelluccio Inferiore and Superiore, San Severino Lucano,
    Viggianello, Castelsaraceno, San Chirico Raparo, Terranova di Pollino, Latronico,
    Episcopia, Teana, Fardella, Moliterno, Paterno, Tramutola), and none of them appears in
    any surface scheme of the same plan.
- **Surface water (5).**
  - **Matera and Montescaglioso**, unchanged: the 2025 report names them and their three
    external sources, 300 of 350 l/s being reservoir water.
  - **Policoro and Scanzano Jonico.** The ATO's Sinni scheme delivers 54.72 l/s and 36.00 +
    4.25 l/s to them and has no spring or well intake; the 2026 bulletin gives the same
    scheme 72% Monte Cotugno + 18% Missanello.
  - **Bernalda.** 33.38 l/s from the Pertusillo, 5.99 at Metaponto Borgo and 9.00 at
    Metaponto lido from the Sinni, against 13.35 l/s from the Frida springs — about 78%
    reservoir water.
- **`needs check` (10), the Ionic/Sinni side.** Senise, Pisticci, Craco, Montalbano Jonico,
  Tursi, Rotondella, Nova Siri, Colobraro, Valsinni, San Giorgio Lucano. Both a surface
  scheme (Monte Cotugno/Montalbano Ionico, Pertusillo/Missanello) and the Frida springs are
  documented for them, and the two sources disagree: the ATO's 2011 balance gives the Frida
  the larger share (up to 93% at Tursi, 99% at Montalbano), while the 2026 bulletin gives
  the Fascia Jonica scheme 90% reservoir water without naming its eight comuni. No current
  per-comune share exists, so no kind is claimed.
- **`Mixed` is not used anywhere.** No source gives two kinds with no share above 50%.

## What was not found

**13 comuni, 19,492 people (3.6%)** are `no source found`, each with a note saying what was
checked (they are not time-box gaps): Balvano, Calvello, Calvera, Carbone, Castelgrande,
Grumento Nova, Rapolla, Rapone, Ruvo del Monte, Sant'Angelo Le Fratte, Sarconi, Savoia di
Lucania, Vietri di Potenza. For all of them the ATO's balance shows a delivery that comes
from no surface scheme — i.e. it is booked under "sorgenti e pozzi locali" — but no
document names the spring or well, so the row stays untyped rather than being inferred from
the balance alone. Rapolla, Rapone and Ruvo del Monte are in the Vulture-Melfese operational
area but are **not** among the 13 comuni of the Vulture scheme, so the 86/14 share does not
apply to them.

## Warnings for the merge

- **No `high` or `medium` confidence anywhere.** All 108 `found` rows are `low`: every
  category is a scheme-level or operator-level statement applied to the comuni the scheme
  serves. If the maintainer prefers the labelled ISTAT regional average over a scheme
  figure, the whole file can be treated as `low`.
- **The Basento category depends on the year.** The 2012 balance put the Camastra at 52% of
  the scheme (493.74 l/s against 456.22 l/s of springs and wells); the February 2026
  bulletin puts springs at 61% + 3% local against 36% Camastra. The 2026 figures are used.
  Anyone re-reading only the Piano d'Ambito would get `Surface water` for the same 47
  comuni.
- **Vulture: the 13 comuni are inferred.** The bulletin and the 2025 report give 13 comuni
  (and "n. 11 comuni della provincia di Potenza" on p. 9 of the bulletin) without naming
  them; the 13 used here are the ones the ATO's Vulture table supplies, whose combined 2021
  population (75,984) matches the stated ~74,000. If the maintainer has a named list, this
  is the place to check it.
- **The 60 Basento/Vulture rows cite two documents**: the 2026 bulletin for the source mix
  and the Piano d'Ambito zip for the comune's membership (the zip URL is in `notes`).
- **The `region-wide:` prefix** is on the 60 Basento/Vulture rows and the 24 Torbido/Sinni
  and census rows; the 22 rows kept from the first pass use their original wording
  ("Utility-level: …"). The map hatches the former.
- **Groundwater rows can understate surface water** in the Ionic belt, where the 2026
  Fascia Jonica scheme (90% reservoir water) overlaps the Frida-fed comuni; that is exactly
  why the 10 Ionic rows are `needs check` and not `found`.
- **The ISTAT regional average for Basilicata is Surface water (81% surface, 19% groundwater,
  2020).** This file carries **no** average: `current_category` and `current_value_type` are
  blank in every row, as required. The 88% groundwater in this file is a per-scheme reading,
  not a regional share, and it disagrees with ISTAT's 81% surface — worth a second look by
  the maintainer.
- **Population** is GISCO `POP_2021` for every row; no blanks, total 547,579.
- **IDs** are GISCO LAU 2021 with leading zeros (`076001`…`077031`); 131 unique, all in
  `lau_2021_list.csv`, all matching `IT_ITF5/municipalities.csv` (131 covered, 0 missing,
  0 extra).
- **Acquedotto Lucano says 130 comuni, the LAU list has 131.** The difference is not
  documented on the pages read; no row was dropped for it (the EGRIB list does include
  Rotonda, which the company profile excludes).
- **Name joins.** GISCO writes "Sant'Angelo Le Fratte" while sources write "S. Amgelo le F.",
  "S. Angelo le Fratte"; "Brindisi Montagna" vs "Brindisi di M."; "Castronuovo di
  Sant'Andrea" vs "Castronuovo S. A."; "Corleto Perticara" vs "Corleto P."; "Satriano di
  Lucania" vs "Satriano"; "Vaglio Basilicata" vs "Vaglio di B."; "Genzano di Lucania" vs
  "Genzano di L.". All matches were made on the GISCO spelling.
- **No downloaded file is committed.** The 2026 bulletin, the 2025 report, the Piano
  d'Ambito zip, the press releases and one RDP lab report were read in `/tmp` only; their
  URLs are above.

## Five rows rechecked (2026-12-10)

| lau_id | Comune | Category | URL opened | Check |
|---|---|---|---|---|
| 076063 | Potenza | Groundwater, low | <https://www.distrettoappenninomeridionale.it/wp-content/uploads/2026/02/OP/BOLLETTINO%20OSSERVATORIO%203%20febbraio%202026.pdf> | "gruppi sorgentizi (circa il 61%)", "invaso del Camastra, circa il 36%", "sorgenti locali (circa il 3%)" present on p. 22 ✔; "L'invaso del Camastra è destinato all'approvvigionamento potabile di aree lucane, tra le quali la città di Potenza" on p. 22 ✔; "Potenza centro 309,34" in the Piano d'Ambito table ✔ |
| 076048 | Melfi | Groundwater, low | same bulletin | "Comuni serviti n. 13; circa 74.000 ab." and "apporti del Canale Principale del Sele gestito da AQP (circa l'86%)" present on p. 24 ✔; "Le fonti di alimentazione dello schema potabile Sele-Calore sono le sorgenti di Cassano Irpino e la sorgente Sanità di Caposele" on p. 32 ✔ |
| 076042 | Lauria | Groundwater, low | <https://www.egrib.it/PianoAmbito/PianoAmbito2013.zip> | "Lauria e fraz. 34,75" and "Le portate addotte dallo schema sorgentizio sono integrate da quelle rivenienti dai pozzi: Sorgimpiano … Monaca" both in `01 - PIANO 2013-2032.pdf`, pp. 57–58 ✔ |
| 077003 | Bernalda | Surface water, low | same zip | "Bernalda 33,38" (Pertusillo), "Metaponto borgo (Fraz. di Bernalda) 5,99", "Metaponto lido (Fraz. di Bernalda) 9,00" and "Bernalda 13,35" (Frida) all present ✔; 48.37 of 61.72 l/s = 78% ✔ |
| 076053 | Muro Lucano | Groundwater, low | <https://www.acquedottolucano.it/con-il-pozzo-malta-migliora-il-servizio-a-muro-lucano-e-bella> | "30 litri di acqua al secondo", "reti di adduzione di Muro Lucano e Bella" and "assenza di sorgenti" all on the page ✔ |
| 077008 | Ferrandina (old row) | Groundwater, low | <https://www.acquedottolucano.it/nuovo-aggiornamento-erogazione-idrica-comuni-serviti-dal-frida> | "comuni serviti dalla sorgente del Frida" and "Ferrandina (abitato e zona industriale)" both on the page ✔ |

Also re-read while rechecking: the 2019 first notice (22/12/2019), the EGRIB "Gestore" page
(the 131 comuni of the six operational centres), and `02 - SORGENTI.pdf` for the local-spring
rows.
