# Valle d'Aosta / Vallée d'Aoste (ITC2) — main drinking-water source per comune

Output: `data/search/IT_ITC2.csv` — **74 rows**, one per GISCO LAU 2021 unit with
`LAU_ID` prefix `007` (the whole region is a single province, Aosta), total population
**123,895** (`POP_2021`). The list is `data/search/IT_ITC2/municipalities.csv`; the
generator is `data/search/IT_ITC2/make_csv.py` with the per-comune extract in
`data/search/IT_ITC2/source_works.json`.

## Counts

| Status | Rows | Population |
|---|---|---|
| found | 59 | 110,783 |
| needs check | 0 | — |
| no source found | 15 | 13,112 |
| **total** | **74** | **123,895** |

Sourced population: **89.4%** of the file (validator: "sourced population (status found):
89% of the file's population").

| found_category | Rows |
|---|---|
| Groundwater | 59 |
| Surface water | 0 |
| Mixed | 0 |
| blank (no source found) | 15 |

| Confidence | Rows |
|---|---|
| medium | 59 |
| blank | 15 |

## The dataset: the operator's own supply-source census

There **is** a per-comune register of drinking-water sources for the whole region, in the
master plan of the Valle d'Aosta water service:

| Document | URL | What it gives |
|---|---|---|
| BIM Valle d'Aosta (EGA del SII), *Piano d'ambito del servizio idrico integrato della Valle d'Aosta — Ricognizione delle reti e degli impianti — Tabelle impianti — Fonti di approvvigionamento*, doc. 3710-01-00700, rev. 00, **December 2021**, 9 pp. | https://www.bimvda.it/wp-content/uploads/2022/06/FONTI-DI-APPROVVIGIONAMENTO-3710-01-00700.pdf | Two tables, **534 spring intakes** ("Denominazione sorgente") and **37 wells** ("Denominazione pozzo"), each with the **comune**, intake name, locality, coordinates and altitude |

The site page that hosts it: `https://www.bimvda.it/piano-dambito-2022/` (the link is in
the Region's own page on the integrated water service,
`https://www.regione.vda.it/territorio/acquaneveghiaccio/gestione_risorse_idriche/servzio_idrico_integr/default_i.asp`).

**How the comuni were typed.** The register has exactly two kinds of works: springs and
wells — both groundwater. For each comune the row quotes the count and the names the
register gives, e.g. Allein "lists 9 spring intakes … Fontanin, Voullentze 1 and
Voullentze 2"; Aosta "lists 8 wells … Cogne 19, Pozzo N. 3/Bis and Solarolo". No surface
intake (river, lake, reservoir) appears anywhere in the 571 rows, so no comune is typed
`Surface water` or `Mixed`. Confidence is `medium`, not `high`: the register is a works
list, it publishes no volume or share per comune.

**The BIM site was unreachable from the search machine on 2026-12-10** (TLS connection to
217.147.144.132 timed out). The document was read from the Internet Archive copy of the
same file:
`https://web.archive.org/web/20231206133100/https://www.bimvda.it/wp-content/uploads/2022/06/FONTI-DI-APPROVVIGIONAMENTO-3710-01-00700.pdf`
(the page `https://web.archive.org/web/20231206133100/https://www.bimvda.it/piano-dambito-2022/`
lists it). The `source_url` in the CSV is the canonical bimvda.it URL; every `found` row
says in `notes` that it was read through the archive. Re-check the canonical URL when the
host is up again.

## Other pages opened

| Source | URL | What it gave |
|---|---|---|
| Regione Autonoma Valle d'Aosta, Servizio idrico integrato | https://www.regione.vda.it/territorio/acquaneveghiaccio/gestione_risorse_idriche/servzio_idrico_integr/default_i.asp | The EGA is the Consorzio dei Comuni della Valle d'Aosta ricadenti nel Bacino Imbrifero Montano (BIM); L.R. 7/2022; link to the Piano d'ambito 2022 |
| BIM, Piano d'ambito 2022 (archived) | https://web.archive.org/web/20231206133100/https://www.bimvda.it/piano-dambito-2022/ | The whole document set; the EGA approved the convention with the operator **SEV** (deliberation of the Assemblea n. 22 of 25/10/2022); the site's own menu calls the service "Services des Eaux Valdôtaines" |
| BIM, Piani sotto ambito (archived) | https://web.archive.org/web/20231206145923/https://www.bimvda.it/piani-sotto-ambito/ | The seven sub-ambiti (Valdigne-Mont-Blanc, Grand-Paradis, Monte Emilius-Piana d'Aosta, Grand Combin, Monte Cervino, Evançon, Mont Rose-Walser). Their 2009/2010 plan PDFs are **not** in the Internet Archive (404), so they could not be read |
| BIM, Rilievo reti (archived) | https://web.archive.org/web/20230926003056/https://www.bimvda.it/servizio-idrico-integrato/rilievo-reti/ | 2012 census instructions only; no per-comune source list |
| Regione VdA, PTA 2030 — Relazione generale (DGR 334/2026) | https://pta.regione.vda.it/wp-content/uploads/doc/PTA_2030_RELAZIONE_GENERALE.pdf | "un primo censimento ne conta 1.698 captate" springs for all uses; the most exploited aquifers are the valley floors of **Aosta (≈44 km²), Verrès-Arnad-Issogne (≈11 km²), Pont-Saint-Martin-Donnas (≈4 km²) and Morgex (≈8 km²)**, worked "tramite pozzi" — exactly the four well groups in the register |
| Regione VdA, PTA 2030 — Registro Aree Protette (DGR 334/2026) | https://pta.regione.vda.it/wp-content/uploads/doc/Registro_Aree_Protette.pdf | Checked for a register of drinking-water protected areas per comune: it does not contain one (only Natura 2000 / fish / bathing areas) |
| ARPA Valle d'Aosta, Acqua | https://www.arpa.vda.it/temi/acqua and https://www.arpa.vda.it/dati/acqua | Monitoring of surface water and of 6 groundwater bodies. **No drinking-water source register**; the agency does not publish the origin of the water supplied per comune |
| Comune di Nus, Comune di Issogne web sections on water | https://comune.nus.ao.it/ (the "Acqua" category returns 404); https://www.comune.issogne.ao.it/it-it/argomenti/acqua | Only service notices (interruzioni idriche); no statement on the source |

Dead ends, to save the next agent the time: **ARERA** publishes operator performance, not
source type; the **ISTAT Censimento acque 2020** is regional only (it is already the
average in the map); **bimvda.it** itself was unreachable; the 74 per-comune cartography
PDFs of the Piano d'ambito (`7001_Allein.pdf` … `7074_Villeneuve.pdf`) and the 2009/2010
sub-ambito plans are **not** in the Internet Archive; `geoportale.regione.vda.it` was not
tried in depth (it would give the same works, as a map, without a per-comune statement);
no search engine was usable from this machine (DuckDuckGo CAPTCHA, Startpage/Mojeek
blocked, Bing returns no results), so no local-news pass was possible.

## Regional figures (README only, never in the rows)

- **ISTAT Censimento delle acque 2020, table 3** (already used by `scripts/build_it_average.py`):
  Valle d'Aosta abstracts **100% groundwater (springs and wells), 0% surface water, 0% sea**
  for drinking water. That is why every row of `data/places_it_average_communes.csv` for
  these 74 comuni is `Groundwater`; the CSV keeps it in `current_category` /
  `current_value_type`, and none of the 59 original values contradicts it.
- The register itself counts **534 spring intakes and 37 wells** for 58 of the 74 comuni.
- PTA 2030: 1,698 springs registered as intakes for all uses (probably >5,000 in total);
  wells are concentrated on the four valley-floor aquifers (Aosta, Verrès-Arnad-Issogne,
  Pont-Saint-Martin-Donnas, Morgex).

## What was not searched

The gap pass reached only the comuni that the register covers. **15 comuni (13,112
people, 10.6% of the region) have no value** and stay on the regional average:

Nus (2,968), Issogne (1,334), Saint-Marcel (1,322), Villeneuve (1,265), Roisan (1,032),
Pré-Saint-Didier (1,006), Pontey (809), Challand-Saint-Anselme (744), Valpelline (603),
Doues (504), Perloz (446), Champorcher (390), Avise (301), Oyace (214), Pontboset (174).

- **Nus** (the only one of the 20 most populous comuni without a value) was checked in the
  SII register (no Nus intake listed) and on its own website (no statement on the source);
  it is `no source found` with that note.
- The other 14 are `no source found`, notes `not searched (time box)`. They are small
  mountain comuni whose acquedotto is either fed by an intercomunal system registered under
  a neighbouring comune, or still run by the comune itself; the register lists no work for
  them. The realistic fix is the seven 2009/2010 sub-ambito plans (one page per comune,
  "fonti di approvvigionamento" tables) — they must be fetched from bimvda.it directly, or
  from the Region, when the host is reachable.
- **Gaby** is `found` on a utility-level statement: the register lists, under
  Gressoney-Saint-Jean, a well at Champsil marked "al servizio acquedotto di Gaby" (at the
  service of Gaby's aqueduct). The intake is outside the comune, hence the note.

## Merge warnings

- **All 59 rows are a works list, not a volume split.** No source gives a share per comune
  or per region; the category rests on the kind of works the operator lists. A comune
  whose supply is complemented by water bought from a neighbour would not show in it. The
  register and the ISTAT 2020 regional split (100% groundwater) agree, so the risk is low.
- **The 15 empty comuni have no original value** and keep the regional average. Do not read
  the blank as "surface water"; the region abstracts no surface water for drinking.
- **Gaby** is the only row where the cited intake lies in another comune (utility-level).
- **Morgex**: four of its 18 intakes are named after the Arpy lakes. They sit in the
  register's *spring* table ("Denominazione sorgente"), so they are counted as groundwater;
  if the maintainer prefers to read them as a lake abstraction, Morgex is the one row to
  revisit (the other 17 intakes are springs).
- `population` is `POP_2021` from the GISCO LAU 2021 list, not the operator's figure.
- `lau_id` is the 6-digit GISCO/ISTAT code with leading zeros, untouched; 74 of 74 covered,
  no duplicates.
- The document year is **2021** (rev. 00, December 2021). The operator named by the EGA in
  October 2022 is **SEV**; the 2021 census may still show some comuni as "gestione in
  economia" — the census does not say which, so no row claims an operator per comune.
