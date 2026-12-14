# Italy — Umbria (NUTS 2 ITI2): drinking-water source search

Umbria = the provinces of Perugia (054, 59 comuni) and Terni (055, 33 comuni).
**92 municipalities**, 865,013 inhabitants (GISCO LAU 2021, `data/search/lau_2021_list.csv`).

Output: `data/search/IT_ITI2.csv`. Municipality list: `data/search/IT_ITI2/municipalities.csv`.
Build: `python3 data/search/IT_ITI2/build_csv.py` (writes the CSV from the quotes below; nothing is
downloaded and nothing downloaded is committed).

## Counts

| Status | Municipalities | Population |
|---|---|---|
| `found` | 84 | 815,584 |
| `needs check` | 8 | 49,429 |
| `no source found` | 0 | 0 |
| **total** | **92** | **865,013** |

Sourced population (status `found`): **94%** of the file's population.

| `found_category` | Count | Comuni |
|---|---|---|
| Groundwater | 76 | the 32 SII comuni, the 22 VUS comuni and 22 of the Umbra Acque comuni |
| Surface water | 8 | Citerna, Città di Castello, Monte Santa Maria Tiberina, Montone, San Giustino, Umbertide (Alta Valle del Tevere scheme) and Tuoro sul Trasimeno, Passignano sul Trasimeno (Montedoglio water treated at Tuoro) |
| Mixed | 0 | — |
| blank (`needs check`) | 8 | Castiglione del Lago, Città della Pieve, Magione, Paciano, Panicale, Piegaro, Lisciano Niccone, Pietralunga |

| `confidence` | Count | What it rests on |
|---|---|---|
| high | 29 | SII page names the comune **and** its wells/springs (Amerino, Coppo, Minori, Castel Giorgio/Viscardo, Narni, Arrone, Ferentillo) |
| medium | 11 | SII system statement naming the comune (Terni, Stroncone, San Gemini, Orvieto, Porano); Umbra Acque surface-water statements (AVT group, Tuoro/Passignano) |
| low | 44 | utility-level: the operator's whole network (22 VUS comuni) or a macro-area scheme (22 Umbra Acque comuni) |
| blank | 8 | `needs check` |

## Who supplies what — the whole region is three operators

All 92 comuni are covered exactly by three operators, with no overlap (the three client lists add up
to 92):

| Operator | Sub-ambito | Comuni | Where the list is |
|---|---|---|---|
| Umbra Acque S.p.A. (Acea group) | ATO 1 and 2, province of Perugia | 38 | <https://www.umbraacque.com/territorio-e-sostenibilita/territorio-servito> |
| S.I.I. S.c.p.A. (Acea group) | ATO 2 / "ATI Umbria 4", province of Terni | 32 | <https://www.siiato2.it/territorio-e-sostenibilita/il-nostro-territorio> |
| Valle Umbra Servizi S.p.A. | Sub-ambito 3 (Foligno, Spoleto, Valnerina) | 22 | <https://www.valleumbraservizi.it/il-gruppo/chi-siamo> |

## What the file rests on

Three operator documents, all opened on 2026-12-10:

| Source | Unit | Rows | URL |
|---|---|---|---|
| Umbra Acque, **Bilancio di Sostenibilità 2025** (scheme descriptions pp. 55–56, macro-area table p. 80, abstraction table 11 p. 129) | macro-area / scheme, plus two comuni named individually | 38 | <https://www.umbraacque.com/public/umbraacque/Sostenibilita/Umbra-Acque-SpA_Bilancio-di-Sostenibilita-2025.pdf> |
| S.I.I. S.c.p.A., **I nostri acquedotti** (five systems, each with its comuni and intakes), last updated 10/09/2026 | aqueduct system, comuni named | 32 | <https://www.siiato2.it/territorio-e-sostenibilita/qualita-dellacqua/i-nostri-acquedotti> |
| Valle Umbra Servizi, **Bilancio di Sostenibilità 2023** ("Prelievi idrici", p. 47; "Servizio Idrico Integrato", p. 51) | whole utility | 22 | <https://www.valleumbraservizi.it/public/vus/Trasparenza/Bilanci/bilancio-di-sostenibilita-2023.pdf> |

What the documents actually say:

- **Umbra Acque, 2025 abstraction (tab. 11):** wells 76.8%, springs 16.0% (i.e. 92.8% groundwater),
  plus 3.8 Mm³ (7.2%) **bought from EAUT** as surface water from the Montedoglio reservoir on the
  Tevere. Tab. 12 counts "3 river intakes ... water taken from the Montedoglio basin on the Tevere
  (filter building Città di Castello, treatment plants of Citerna and Tuoro sul Trasimeno)".
- **Umbra Acque schemes** (pp. 55–56): the *Alta Valle del Tevere* (AVT) scheme takes **surface
  water from the Montedoglio dam** through EAUT's rural aqueduct, with an intake at Paradiso in
  Citerna and a 400 l/s plant, and "off-takes supply all the municipalities of the Alta Valle del
  Tevere, from San Giustino to Umbertide". The *Perugino-Trasimeno* (SPT) scheme, which serves
  Perugia and reaches the Trasimeno comuni through two derivations, integrates the Scirca,
  Bagnara, San Giovenale and Le Cese springs with the Petrignano d'Assisi and Bettona-Cannara well
  fields. The *Media Valle del Tevere* (MVT) scheme runs on the **Pasquarella well field** (Baschi,
  Monti Martani, 250 m deep). The Tuoro sul Trasimeno plant (50 l/s), fed with EAUT/Montedoglio
  water, "is able to meet on its own the supply needs of the two lake municipalities", Tuoro and
  Passignano sul Trasimeno.
- **SII:** "over 2,800 km of aqueducts fed by about 180 supply points among wells and springs" for
  32 comuni. The five systems (Ternano-Narnese, Amerino, Orvietano, Coppo, Minori) are described
  intake by intake — Lupa, Peschiera, Pacce and Pizzofalcone springs, the Argentello, Peschiera,
  Pacce, Fontana di Polo, Terria, Cerasola, Coppo and Tarocco well fields, the Sugano spring and
  the OV1/OV4 and Porano wells. **No river or lake intake appears anywhere on the page.**
- **VUS:** "the Group's water supply comes from abstraction from springs, from extraction from
  underground aquifers and, to a minimal extent (about 2%), purchased from other parties (Umbra
  Acque S.p.A.)"; "the water distributed by VUS ... comes from 288 springs and 39 wells".

## Regional context (README only — never in a row)

- The existing pipeline value for Umbria is the ISTAT regional average:
  `data/places_it_average_communes.csv` gives **Groundwater 100%** (springs and wells), surface 0%,
  from ISTAT *Censimento delle acque per uso civile 2020*, table 3
  (<https://www.istat.it/tavole-di-dati/censimento-delle-acque-per-uso-civile-anno-2020/>).
- ARPA Umbria / Regione Umbria, portal *L'acquachebevo*
  (<https://www.lacquachebevo.it/p/qualita>): "the chemical-physical characteristics of the
  groundwater from which, through wells or springs, about 3,600 litres per second are abstracted to
  guarantee drinking water for the citizens of our region".
- The three operators run 422 (Umbra Acque), ~180 (SII) and ~327 (VUS: 288 springs + 39 wells)
  intake points; AURI is the regional authority (its site could not be reached today, see below).

## What was tried and gave no per-comune source

- **ISTAT Censimento delle acque 2020** — abstraction by kind of source by region and river basin
  only; it is the table behind the existing regional average, so it cannot be a row source.
- **ARERA** — operator performance and quality indicators, no source type.
- **Regione Umbria / ARPA Umbria *L'acquachebevo*** (<https://www.lacquachebevo.it>) — the official
  regional drinking-water portal, but its search (<https://www.lacquachebevo.it/p/ricerca>) is a
  Google-Maps app that returns analyses per monitoring point; no table of acqueduct → source per
  comune, and no server-rendered page to quote. Its quality page gives the regional qualitative
  statement above only.
- **AURI** (Autorità Umbra Rifiuti e Idrico) — the authority that owns the *Piano Regolatore
  Regionale degli Acquedotti* (DCR 120/2007); its website did not resolve on 2026-12-10 from this
  machine (`auri.umbria.it`, `www.auri.umbria.it` → no response), and no mirror of the plan with a
  per-comune source table was found. The Umbra Acque report summarises that plan's schemes, which
  is what the Umbra Acque rows rest on.
- **ARPA Umbria "acque destinate al consumo umano"** — the site's web application firewall returned
  "request blocked" for every URL tried.
- **Municipal websites** — not used: none of those opened gave an intake, and the operators' pages
  already name the comuni.

## What was not searched

Nothing was left as `not searched (time box)`. Eight comuni are `needs check` because the evidence
stops short of a category, not because they were skipped (see warnings 2 and 3).

## Merge warnings

1. **44 rows are utility-level (`low`).** 22 VUS comuni rest on one sentence about the whole
   company ("288 springs and 39 wells", ~2% bought), and 22 Umbra Acque comuni rest on the
   macro-area scheme they belong to (Perugino-Assisano = SPT, Medio Tevere = MVT, Alto Chiascio =
   local Apennine springs). They are not measurements for the comune. If the map treats `low` as
   too weak for an original value, these fall back to the ISTAT regional average, which is also
   Groundwater, so the colour does not change.
2. **Six Trasimeno comuni are `needs check`, and the regional average would call them
   Groundwater.** Castiglione del Lago, Città della Pieve, Magione, Paciano, Panicale and Piegaro
   receive the Perugino-Trasimeno scheme (springs and wells), but the same report says "the Lake
   Trasimeno area is characterised by the absence of water resources usable for drinking water,
   with the exception of the waters of Lake Trasimeno itself following specific regulatory
   derogations". Lake water is therefore in the mix for these comuni and no share is published. No
   category is given rather than guessing one.
3. **Two Alto Tevere comuni are `needs check`.** Lisciano Niccone and Pietralunga sit in Umbra
   Acque's "Alto Tevere" macro-area, which is the surface-water AVT scheme, but the report names
   off-takes only "from San Giustino to Umbertide" and 61,000 of the macro-area's 73,770
   inhabitants are on AVT, so their own supply is probably local springs/wells.
4. **Eight `Surface water` rows contradict the existing regional average (Groundwater 100%).**
   These are the six AVT comuni (Citerna, San Giustino, Città di Castello, Monte Santa Maria
   Tiberina, Montone, Umbertide) and Tuoro/Passignano sul Trasimeno. They rest on Umbra Acque's own
   scheme descriptions, not on a per-comune volume split: the AVT statement is a group statement
   covering the "Alta Valle del Tevere from San Giustino to Umbertide", and the two lake comuni are
   covered "on their own" by the Montedoglio plant. If the map prefers a measured value, these 8
   rows should fall back to the regional average.
5. **Utility-level, not supply-measured, for the whole file.** No Italian region publishes, for
   Umbria, a supply register like SISE-Eaux: every row here is an operator statement about the
   scheme or the company that serves the comune. SII's page is the closest to a per-comune
   statement (it names the comune and its intakes), which is why 29 rows are `high`.
6. **No duplicate IDs, no missing population.** `lau_id` is the GISCO `LAU_ID`; population is
   `POP_2021` for all 92 rows. Umbra Acque's client list writes "Scheggia", the LAU unit is
   "Scheggia e Pascelupo" (054046) — matched by hand, so join on `lau_id`, never on the name.
7. **Names.** Operator lists use current names; they match the LAU 2021 list except Scheggia above.
   San Venanzo (055030) and Castel Giorgio (055009) are Terni-province comuni served by Umbra Acque
   and SII respectively, not by the province's other operator.
8. **`current_category` / `current_value_type` are blank** on purpose: the pipeline value for
   Umbria is the ISTAT regional average, which is not a source for these rows.

## Re-checked before committing

Five `found` rows were drawn at random on 2026-12-10, the page/PDF reopened and the quote and
category confirmed:

| Municipality | Category / confidence | Source | What the reopened source says |
|---|---|---|---|
| Terni (055032) | Groundwater / high | SII, I nostri acquedotti | "fed by the Lupa springs, with a maximum recorded flow above 220 l/s, Peschiera and Pacce, and by the Peschiera, Pacce, Fontana di Polo and the recently built Terria well fields ... as well as various other wells in the Terni basin" |
| Orvieto (055023) | Groundwater / medium | SII, I nostri acquedotti | "the main system supplying the city of Orvieto and the hamlets on the slopes of the cliff is mainly fed by the Sugano spring and marginally by some local resources" |
| Tuoro sul Trasimeno (054055) | Surface water / medium | Umbra Acque, Bilancio 2025, p. 56 | plant "between the reservoirs of Tuoro and Passignano ... treats water taken from the EAUT aqueduct and coming from the Montedoglio reservoir ... able to meet on its own the supply needs of the two lake municipalities" |
| Norcia (054035) | Groundwater / low | VUS, Bilancio 2023, p. 51 | "the water distributed by VUS ... comes from 288 springs and 39 wells"; supply "from springs, from extraction from underground aquifers and, to a minimal extent (about 2%), purchased from other parties" |
| Gubbio (054024) | Groundwater / low | Umbra Acque, Bilancio 2025, p. 56 | "the Apennine belt is characterised by a high availability of drinking water, mostly of spring origin"; the supply map marks the Scirca spring at Gubbio |

All six URLs quoted in this README and in the CSV returned HTTP 200 on 2026-12-10 (three PDFs,
three HTML pages).
