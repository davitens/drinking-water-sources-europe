# Italy, Veneto (NUTS-2 ITH3): main drinking-water source per comune

Output: `data/search/IT_ITH3.csv`, 563 rows, one per GISCO LAU 2021 unit with `LAU_ID` starting
`023`–`029` (the seven provinces: Verona 023, Vicenza 024, Belluno 025, Treviso 026, Venezia 027,
Padova 028, Rovigo 029). Population 4,852,453 (GISCO `POP_2021`), matching the region's ~4.85 million.

The municipality list is `data/search/IT_ITH3/municipalities.csv`; the builder is
`data/search/IT_ITH3/build_ith3.py` (it holds the municipality–utility lists and the evidence texts).

## Result

After the follow-up pass of 2026-12-14 (next section), which filled all 97 blanks but the 15 Polesine
comuni that receive two kinds of water:

| Status | Comuni | Population |
|---|---|---|
| found | 548 | 4,765,212 |
| needs check | 15 | 87,241 |
| no source found | 0 | 0 |

| Category | Comuni |
|---|---|
| Groundwater | 455 |
| Surface water | 93 |
| Mixed | 0 |
| (blank) | 15 |

| Confidence | Comuni |
|---|---|
| low | 563 |
| (blank) | 0 |

The first pass (PR #7) had 466 found, 53 needs check and 44 no source found; its own result table was
`found 466 / 4,281,042`, `needs check 53 / 240,727`, `no source found 44 / 330,684`, categories
`Groundwater 412 / Surface water 54 / blank 97`.

**Every `found` row is `confidence = low` and `notes` starts with "utility-level"**: the evidence is a
statement by the water utility (or by the ATO that regulates it) about the water *it* supplies, not a
measurement for the single comune. That is the honest level of this pass.

## The datasets and statements used

No dataset gives the source per comune for Veneto. What exists is operator-level: the seven Consigli di
Bacino (one per ATO) list which municipalities each utility serves, and each utility publishes the split
of its own sources. These are the pages, all opened and read on 2026-12-10:

| Utility (comuni in this file) | Evidence used | URL | Year |
|---|---|---|---|
| Acque Veronesi (77) | ~69 million m³ from potable deep aquifers, 33 from non-potable aquifers, 5 from springs; 205 wells, 154 springs; "nel resto della provincia utilizziamo l'acqua presente nelle falde sotterranee" | https://www.heraldo.it/2022/03/21/acque-sotterranee-rendere-visibile-linvisibile/ | 2022 |
| Azienda Gardesana Servizi (20) | "RIEPILOGO FONTI DI APPROVVIGIONAMENTO (24,4 milioni di mc): Pozzi 83%, Sorgenti 8%, Lago 9%" | https://www.ags.vr.it/uploads/files/Bilancio2025.pdf | 2025 |
| Viacqua (68) | "Le fonti di attingimento … sono sostanzialmente due: acqua di sorgente dalle zone montane dell'alto vicentino …; pozzi artesiani dal sistema multifalde dalla zona della media pianura vicentina" | https://atobacchiglione.it/servizio-idrico-integrato/gestori/viacqua-s-p-a/ | undated |
| Acquevenete, ex-CVS area (54) | "Trattandosi di acqua proveniente prevalentemente dall'Adige, necessita di importanti processi di potabilizzazione" | https://atobacchiglione.it/servizio-idrico-integrato/gestori/acquevenete-s-p-a/ | undated |
| AcegasApsAmga (12) | "L'approvvigionamento idrico deriva principalmente da pozzi artesiani … Esiste inoltre un esiguo apporto di acqua di fiume … Adige" | https://atobacchiglione.it/servizio-idrico-integrato/gestori/acegasapsamga-s-p-a/ | undated |
| Acque del Chiampo (10) | "78 punti di prelievo … di cui 27 pozzi nell'area di fondovalle e 51 sorgenti nell'area montana" for the 10 comuni of the ATO Valle del Chiampo | https://www.acquedelchiampospa.it/acquedotto-potabile/ | 2023 |
| ETRA (68) | "prelevando acqua da sorgenti e falde acquifere, senza dover ricorrere alla potabilizzazione di acque superficiali"; 2024: 77% aquifers, 23% springs, 173 intakes (111 wells, 62 springs) | https://www.etraspa.it/sites/etraspa.it/files/BS%20BE%202024_ETRA%20web%20%281%29.pdf | 2024 |
| Alto Trevigiano Servizi (51) | "184 fonti di prelievo: 65 sorgenti … e 119 pozzi … il 69% proviene da falda o da fonti sotterranee interne, il 29% da sorgenti di montagna, il 2% è acquistato all'ingrosso" | https://settimanadellasostenibilita.it/wp-content/uploads/2024/02/Bilancio-Sostenibilita-2021_ATS_Impaginato_rev05-HR.pdf | 2021 |
| Servizi Integrati Bellunesi (61 rows; 59 units per its own list) | "L'acqua della provincia di Belluno … Proviene per il 95% da sorgente" | https://www.sibspa.it/idrico/acqua-di-rubinetto-pura-e-controllata/ | undated |
| Veritas (36) | "L'acqua potabile erogata da Veritas è per la maggior parte di falda … Solo una piccola parte è prelevata dai fiumi Adige, Sile e Livenza" | https://www.gruppoveritas.it/cosa-facciamo/servizio-idrico-integrato | undated |
| Piave Servizi (11) | Fadalto springs and wells at Vittorio Veneto; artesian wells of Rai, Tempio, Lanzago; the report names the municipalities it serves from them | https://www.piaveservizi.eu/dam/jcr:b96c9bf3-be59-44f4-9401-94f9c3642adb/Bilancio%20di%20esercizio%202024.pdf | 2024 |
| Medio Chiampo (3, `needs check`) | "Medio Chiampo è il gestore … dei comuni di Montebello Vicentino, Zermeghedo e Gambellara … L'acqua viene prelevata da 5 fonti" — no kind given | https://www.viveracqua.it/soci/ | undated |
| Acquevenete, Polesine (50, `needs check`) | 2022 volumes: 30.8 million m³ (48%) surface (Adige 39%, Po 9%), 21.8 million m³ (35%) groundwater, 11.1 million m³ (17%) bought in | https://www.osservatoriodnf.it/production/dashboard/pdf5/36.pdf | 2022 |

Municipality lists came from the same pages, except:

- **Acque Veronesi / AGS**: the ATO Veronese list of its 97 comuni and the 20 "Area del Garda" comuni,
  in the Consiglio di Bacino Veronese technical report
  (https://www.atoveronese.it/images/stories/Consiglio_di_Bacino/Delibere_C.I/2025/ACVR_2025.pdf,
  2025). Acque Veronesi = the 97 minus the 20 of AGS.
- **Alto Trevigiano Servizi**: the 52 "comuni soci" listed in its Carta del servizio
  (https://altotrevigianoservizi.it/wp-content/uploads/2025/02/55_Carta-del-SII-2025.pdf, 2025).
- **Servizi Integrati Bellunesi**: the municipal shareholders listed in its 2020 accounts
  (https://sibspa.it/media/64514/gsp_bilancio_esercizio_2020.pdf).
- **ETRA**: the municipal selector on https://www.etraspa.it/servizi-ai-comuni (69 serviti, Mussolente
  excluded — ETRA says it does not run the water service there).
- **Livenza Tagliamento Acque**: the 41 comuni soci on https://www.lta.it/comuni-soci-1 (only the 12
  Venetian ones are in this region).

### Regional figures (README only, never in a row)

- ARPA Veneto: "In Veneto l'acqua che è distribuita da circa 800 reti di acquedotto ha origine per il 90%
  da pozzi e sorgenti, mentre il restante 10% proviene da acque superficiali correnti e dal Lago di
  Garda"; and "in pianura, le acque superficiali opportunamente trattate coprono il 75% della portata
  totale di acqua prelevata nel Polesine e nel sud delle province di Padova e Venezia; inoltre vengono
  utilizzate come portate di soccorso alla distribuzione nel Veneto Orientale"
  (https://www.arpa.veneto.it/temi-ambientali/acque-interne/acque-potabili/gestione-delle-risorse-idriche).
- ARPA Veneto's own table (from I.Stat, 2018) gives, for Veneto: 161,519 thousand m³ from springs, 461,750
  from wells, 62,385 from watercourses, 2,204 from natural lakes, 0 from reservoirs — 687,858 in total.
- Viveracqua (the consortium of the 12 Veneto utilities): 2,081 abstraction sources, 577 comuni, 4.7
  million people served (https://www.viveracqua.it/).
- The existing `data/places_it_average_communes.csv` value for Veneto comes from ISTAT's 2020 water
  census; it was **not** copied into any row.

## What was searched and rejected

- **ISTAT Censimento delle acque 2020** — regional only (already the source of the regional average).
- **Regione Veneto open data (`dati.veneto.it`)** — the keyword pages "acque potabili" and "acqua" hold
  only ARPAV's surface-water potabilisation quality file and a Vicenza consumption dataset; no table of
  supply sources per comune.
- **ARPAV GeoPortale / catasto delle fonti di pressione** — the WFS layer `v_approv_idrico` ("Pozzi di
  approvvigionamento idrico") has 163 point features, mostly private/industrial wells, with no comune
  field and no supply link; the spring cadastre deliberately excludes springs used for drinking water
  ("la localizzazione dei punti di captazione ad uso idropotabile è dato sensibile, DGR n. 3111/2005").
  Not usable.
- **ARPAV "Acque idonee alla produzione di acque destinate al consumo umano"** — a per-comune CSV, but it
  only covers the 12 surface-water stretches designated for potabilisation; presence of a surface intake
  is not the majority of a comune's supply, so it was not used to type any row.
- **ARERA** — operator performance, no source type (as noted in `docs/potential_sources.md`).

## What was not searched (time box)

*(All of these were searched in the follow-up pass of 2026-12-14 — see the section at the end; only
15 Polesine comuni remain `needs check`.)*

44 comuni were `no source found`, `notes = not searched (time box)`, 330,684 people. Mostly Treviso and
Venezia Orientale municipalities for which I could not obtain the list of the utility's municipalities or
its source statement in the time box:

Portogruaro, Oderzo, Marcon, Roncade, Cavarzere, Casale sul Sile, San Stino di Livenza, San Biagio di
Callalta, San Michele al Tagliamento, Caorle*, Casier, Motta di Livenza, Concordia Sagittaria, San
Vendemiano, Mareno di Piave, Ponte di Piave, Quarto d'Altino, San Fior, Vazzola, Salgareda, Meolo, Godega
di Sant'Urbano, Gaiarine, Fossalta di Portogruaro, Fontanelle, Codognè, Colle Umberto, Mansuè, Cappella
Maggiore, Pramaggiore, Monastier di Treviso, Gorgo al Monticano, Orsago, Annone Veneto, Castagnaro,
Chiarano, Cinto Caomaggiore, Sarmede, Meduna di Livenza, Gruaro, Teglio Veneto, Carceri, Vighizzolo
d'Este, Portobuffolè.

\* Caorle is in LTA's shareholder list; LTA's own page on the origin of its water could not be read. The
same applies to the other LTA municipalities above — the row cites LTA's comuni-soci page in
`source_name`/`source_url` but records no category.

Not attempted: the seven Consigli di Bacino "Piano d'Ambito" volumes (per-comune intake tables), the
per-comune ARPAV potabilisation pages, and the municipalities' own sites.

## Notes for the merge

- **All rows are utility-level.** 519 rows are `confidence = low`; a merge that treats them as
  municipality measurements will overstate precision. Alano di Piave and Quero Vas (now the comune of
  Setteville) appear both in ATS's Carta del servizio and in SIB's shareholder list; they are typed with
  ATS here, following the Consiglio di Bacino Dolomiti Bellunesi's statement that Setteville belongs to
  another bacino. Caorle is typed with Veritas, which states that the water delivered there comes from 17
  wells, although LTA lists Caorle among its shareholders.
- Mussolente (VI) is left `no source found`: the ETRA municipal selector lists it but ETRA's own accounts
  say it does not run the water service there, and ATS's Carta del servizio names 52 soci while printing
  51 names (Mussolente is not among them), so neither utility could be confirmed.
- Viacqua's ATO page has a header of "66 comuni" but prints 67 names, two of them run together
  ("Castegnero Nanto"); I read that as the two comuni Castegnero and Nanto, which gives 68 rows.
- **Belluno**: SIB is the only operator of the ATO "Alto Veneto", which covers 59 of the province's 61
  LAU units; the two units it does not cover are not named in the documents I read, so all 61 are typed
  with SIB (category unchanged in practice: the whole province is spring-fed).
- **Surface water** (54 comuni) is Acquevenete's ex-CVS area, where the ATO says the water comes
  "prevalentemente dall'Adige".
- **Piave Servizi**: only the 11 municipalities the utility names in its 2024 report are filled; the rest
  of its 39 shareholders stay `no source found`.
- **Rovigo** (50 comuni) is `needs check`, not `found`: acquevenete runs the Polesine area but I did not
  verify that every Rovigo comune is connected, and the only split available (48% surface, 35%
  groundwater, 17% bought in) is for the whole company.
- `LAU_NAME` "Vodo Cadore" in the GISCO list is "Vodo di Cadore" in SIB's; the ATO Bacchiglione page lists
  a "Santa Caterina d'Este" that is not a LAU 2021 comune (it matched nothing and is not a row).
- No duplicate `lau_id`; every one of the 563 listed municipalities has exactly one row;
  `python data/search/validate_countries.py IT_ITH3` passes.

## Five rows rechecked against the live pages (2026-12-10)

| lau_id | Comune | Category | What was confirmed |
|---|---|---|---|
| 024116 | Vicenza | Groundwater | ATO Bacchiglione page: Viacqua's sources are mountain springs and artesian wells of the middle plain, nothing else; Vicenza is in its list of 66 comuni |
| 023006 | Bardolino | Groundwater | AGS Bilancio 2025, p. 11: "Pozzi 83% / Sorgenti 8% / Lago 9%"; Bardolino is one of the 20 comuni soci |
| 028082 | Sant'Angelo di Piove di Sacco | Groundwater | ATO Bacchiglione page: "deriva principalmente da pozzi artesiani", with an "esiguo apporto" of Adige water; the comune is in the list of 12 |
| 025006 | Belluno | Groundwater | SIB page: "Proviene per il 95% da sorgente"; Belluno is one of the comuni serviti |
| 027042 | Venezia | Groundwater | Gruppo Veritas page: "L'acqua potabile erogata da Veritas è per la maggior parte di falda … Solo una piccola parte è prelevata dai fiumi Adige, Sile e Livenza" |

# Follow-up pass, 2026-12-14: the 97 blanks

The first pass left 97 comuni blank (44 `no source found`, 53 `needs check`). They were four blocks,
and each block was settled from one utility- or ATO-level statement, never from a per-comune
measurement:

| Block | Comuni | Evidence | Result |
|---|---|---|---|
| Piave Servizi (Treviso east + Marcon, Meolo, Quarto d'Altino) | 28 | Bilancio di sostenibilità 2024: 67.99% wells, 31.96% springs and shallow aquifers, 0.05% bought in; 16 springs, 66 wells, no river intake | `Groundwater` |
| Livenza Tagliamento Acque (Venezia orientale) | 11 | "80% da falde artesiane … 13% da sorgenti, limitando al 7% le acque di origine superficiale … o acquistate all'ingrosso" | `Groundwater` |
| Medio Chiampo (Vicentino) | 3 | "L'acqua è prelevata dal sottosuolo", "Fonti di approvvigionamento da pozzi" | `Groundwater` |
| Alto Trevigiano Servizi — **Mussolente** | 1 | Mussolente is the 52nd comune socio in the Carta del SII 2025; the category comes from ATS's 69/29/2 split | `Groundwater` |
| acquevenete, ex-CVS — **Carceri, Vighizzolo d'Este** | 2 | both merged into Santa Caterina d'Este (22/01/2024), the name in the ATO's list; ex-CVS area "prevalentemente dall'Adige" | `Surface water` |
| ATO Polesine — 50 comuni of Rovigo + **Castagnaro** | 37 | "il fiume Adige, principale fonte di approvvigionamento idropotabile del territorio polesano"; 2015 plants: 86% river, 14% wells | `Surface water` |
| ATO Polesine — the 14 delta comuni + **Cavarzere** reached by the SAVEC | 15 | the same comuni receive Camazzole groundwater *and* river water, "la progressiva dismissione delle centrali di Corbola e Ponte Molo", no share | `needs check` |

The three questions the first pass had left open are answered:

- **Mussolente**: ATS, not ETRA (ETRA's accounts exclude it explicitly). ATS's "Chi siamo" page says 51
  comuni but its Carta del SII 2025 prints **52** names, and Mussolente's own site states that the acquedotto meter readings are
  done "come comunicato da ATS (Alto Trevigiano Servizi)".
- **Carceri and Vighizzolo d'Este**: they are the two halves of Santa Caterina d'Este, the "Santa
  Caterina d'Este" that the ATO Bacchiglione page prints and that matched no LAU 2021 unit.
- **Castagnaro (VR)**: it is not in the ATO Veronese — it belongs to the ATO Polesine (with Cavarzere,
  the only two comuni outside the province of Rovigo), so it is typed with the Polesine statement.

## Why 15 Polesine comuni stay `needs check`

The Polesine is the one part of Veneto where two kinds of water reach the same comune and no share is
published. Since 2021 acquevenete feeds the delta comuni with pedemontana **groundwater** from the
Camazzole well field through the SAVEC — "sin da subito i Comuni di Cavarzere, Adria, Rosolina, Porto
Viro, Loreo e Pettorazza … A seguire … Corbola, Taglio di Po, Ariano, Porto Tolle, Papozze, Crespino,
Gavello, Villanova Marchesana, Guarda Veneta" — while the same area was, and partly still is, served by
the Adige and Po **surface** plants (Boara Polesine, Badia Polesine, Occhiobello, Polesella, Corbola,
Ponte Molo). The ATO calls the Adige the *main* source of the territory and the 2015 plant data give
86% river / 14% wells, which is why the other 37 Polesine comuni can be typed `Surface water`; for
these 15 the same pages say both kinds arrive, so the category is left blank rather than guessed.

## What the follow-up searched and rejected

- **acquevenete's per-comune quality tool** (`qualitacqua.mys.it`, embedded in `acquevenete.it`): the
  utility site times out from this machine (curl, the fetch tool, r.jina.ai) and the quality subdomain
  does not resolve; the Wayback copies stop at 2022 and hold no per-comune source field.
- **acquevenete, Dichiarazione non finanziaria 2023**: company volumes and a "Water Supply Zone 2023"
  map of the production points — the map is an image, with no comuni named.
- **ATO Polesine (atopolesine.it)**: a JavaScript portal; the Piano d'Ambito 2014-2038 documents are
  behind `myportal/CBP/api/content/download?id=…` and could not be listed or opened.
- **Veritas's comune selector** on its SII page lists Portogruaro, Gruaro, Meolo, Cavarzere, Cona…
  i.e. comuni run by other utilities, so it is an index of pages, not a service-area statement, and it
  was not used to move any row.
- The municipalities' own sites were opened for Mussolente and Carceri (they carry the manager and the
  merger notice). For the Polesine comuni the municipal sites repeat the ATO statement and add no
  per-comune share.

## Reuse terms (summary)

548 `found` rows: **335 `not stated`**, **213 `not allowed`**. The `not allowed` rows rest on four
publishers whose terms forbid reproduction: Veritas ("Copyright © Veritas spa. All Rights Reserved."),
Acque del Chiampo ("Tutti i diritti riservati"), Azienda Gardesana Servizi (contents "coperti da
copyright … vietato copiare, pubblicare, diffondere") and the Consiglio di Bacino Bacchiglione
("i contenuti informativi non possono essere scaricati od utilizzati salvo diversa e specifica
indicazione"), plus Livenza Tagliamento Acque ("riproduzione … esclusivamente dietro autorizzazione
scritta"). Recorded only; no row was dropped for its terms. The 15 `needs check` rows rest on a news
article that states no licence.

## Five rows rechecked against the live pages (2026-12-14)

| lau_id | Comune | Category | What was confirmed |
|---|---|---|---|
| 029041 | Rovigo | Surface water | Rovigo.News (07/07/2026): "il fiume Adige, principale fonte di approvvigionamento idropotabile del territorio polesano", with the 80 m3/s minimum flow at Boara Pisani; the 2015 Polesine Acque figures (86% river) are in Il Mattino di Padova |
| 026051 | Oderzo | Groundwater | Piave Servizi Bilancio di sostenibilità 2024, "Servizio di acquedotto": "il 67,99% proveniente da falde tramite pozzi, il 31,96% da sorgenti e falde superficiali … 0,05% … da terzi"; Oderzo is in the 39 comuni of "I nostri Comuni" |
| 027029 | Portogruaro | Groundwater | LTA, "Da dove arriva la nostra acqua": "80% da falde artesiane … 13% da sorgenti … 7% … superficiali o acquistate"; Portogruaro is in the comuni soci list |
| 024070 | Mussolente | Groundwater | ATS Carta del SII 2025, §1.2: 52 comuni soci, Mussolente among them; ATS 2021 report: "69% … da falda o da fonti sotterranee interne, 29% da sorgenti di montagna" |
| 027042 | Venezia | Groundwater | Gruppo Veritas, Servizio idrico integrato: "L'acqua potabile erogata da Veritas è per la maggior parte di falda, attinta da pozzi a una profondità che arriva a 300 metri. Solo una piccola parte è prelevata dai fiumi Adige, Sile e Livenza" |

## One correction to a first-pass row (not a category change)

Rebuilding the file from `build_ith3.py` showed that the English gloss of the SIB (Belluno) evidence read
"5% of the water of the province of Belluno comes from springs" while the Italian quote says
"Proviene per il 95% da sorgente". Only Belluno's own row had been corrected by hand in the first pass;
the other 58 Belluno rows carried the wrong gloss. The builder now reads 95% and all 58 rows are
regenerated with it. No category, status, source, URL, year or note changed: the diff on those 58 rows is
the single word "5%" → "95%" inside the English translation.

`build_ith3.py` now reproduces `IT_ITH3.csv` byte for byte (`python data/search/IT_ITH3/build_ith3.py`),
with the follow-up sources (`piave2024`, `lta_water`, `polesine_ato`, `savec`, `carceri`,
`ats_mussolente`, `mediochiampo`) and the `POLESINE_SAVEC` list added to it. Its only warning is
"acquevenete_bacchiglione | Santa Caterina d'Este", the post-2024 comune that is not a LAU 2021 unit —
the row is carried by Carceri and Vighizzolo d'Este, which it replaced.
