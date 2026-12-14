# Slovenia (SI) — main drinking-water source per občina

Output: `data/search/SI.csv` — **212 rows, one per LAU unit, no duplicates**.
Municipality list: `data/search/SI/municipalities.csv` (GISCO LAU 2021, `CNTR_CODE == 'SI'`).
Helpers: `data/search/SI/build_si.py` (join + per-municipality summary), `data/search/SI/write_si_csv.py`
(writes the CSV), `data/search/SI/SIlper_municipality_area.csv` (supply area × municipality pairs),
`data/search/SI/SI_municipality_summary.csv` (per-municipality aggregation).

## Municipality list

212 LAU units, `lau_id` = GISCO `LAU_ID` (three-character string with leading zeros: `001`, `091`, …).
`population` = GISCO `POP_2021` (Eurostat); the 212 values sum to **2,108,977**, which is Eurostat's
1 January 2021 population for Slovenia. No municipality is missing a population.

## Counts

| status | rows |
|---|---|
| found | 202 |
| needs check | 0 |
| no source found | 10 |

| category | rows |
|---|---|
| Groundwater | 199 |
| Surface water | 3 |
| Mixed | 0 |
| blank (no source found) | 10 |

| confidence | rows |
|---|---|
| high | 114 |
| medium | 59 |
| low | 29 (9 utility-level + 20 partial-coverage) |
| blank | 10 |

## The dataset that made this possible

**NLZOH / NIJZ — *Monitoring pitne vode*, results file 2025** — <https://mpv.si/rezultati>
(`https://mpv.si/assets/docs/mpv-rezultati-2025.xlsx`, 3,257 samples, 926 supply areas).

Slovenia monitors drinking water per **supply area** (*oskrbovalno območje*, OO), and the monitoring
register carries, for every area: the operator, the area name, the **number of users**, and the
register's own **water-source type**:

- `Podzemna - brez vpliva površinske vode` — groundwater, no surface influence (431 areas)
- `pod vplivom površinske vode` — under surface influence (394 areas)
- `Izviri podzemne vode s površinskim dotokom` — springs with surface inflow (21 areas)
- `nedoločeno` — undefined (16 areas)

The file also gives the coordinates of every sampling point (D96/TM, written as `x=northing, y=easting`).

**Method.** Each sampling point was reprojected from EPSG:3794 and joined to the GISCO LAU polygons
(point-in-polygon, no buffers, no interpolation). A supply area is treated as serving a municipality
when at least one of its sampling points lies inside it; the municipality's main source is the supply
area with most sampling points in it (ties broken by user count, and undefined-type areas ignored when a
typed area is present). 807 of the 926 supply areas have at least one sampling point in a Slovenian
municipality; 188 municipalities contain sampling points of their own.

**Corroboration for the class definitions.**

- ARSO indicator ZD05 *Dostopnost do pitne vode* — <https://kazalci.arso.gov.si/sl/content/dostopnost-do-pitne-vode-2>
  (2024: 426 areas groundwater without surface influence, 388 surface/surface-influenced, 19 mixed, 16 undefined;
  63.3% of the monitored population from groundwater without surface influence).
  The same indicator's 2018 table names the second class **"Podzemna - pod vplivom površinske vode"** —
  *groundwater* under surface influence — <https://kazalci.arso.gov.si/sl/content/dostop-do-pitne-vode-0>.
- SURS *Javni vodovod* 2024 — <https://www.stat.si/StatWeb/News/Index/13896>: of 169 mio m³ pumped for
  public supply, **166 mio m³ from groundwater (56 mio m³ of that from springs) and 3 mio m³ from surface
  water**. This is the figure behind the 97.6% national average already in the pipeline.

## Category decisions

- `Podzemna - brez vpliva površinske vode` → **Groundwater** (no interpretation needed).
- `pod vplivom površinske vode` → **Groundwater**, because ARSO's own class name is *groundwater under
  surface influence* (karst springs) and because in every case checked the intake is a spring or a well:
  Kranj (spring intakes + wells), Celje (Medlog gravel-aquifer wellfield), Velenje/Šoštanj (Ljubija karst
  spring), Postojna/Pivka (Malenščica karst spring), Novo mesto (Težka voda spring + wells), Slovenska
  Bistrica (springs + wells), Ajdovščina/Renče-Vogrsko (Hubelj karst spring), Koper/Izola/Piran (Rižana
  **spring**, zajetje Zvroček, plus wells), Tolmin (Zadlaščica spring), Bovec (Tomažejk spring + wells),
  Dravograd (springs + one well), Jesenice (Peričnik intake, disinfection only).
- **Surface water — the only three rows**: Ormož, Središče ob Dravi and Sveti Tomaž. KP Ormož obtains
  water *"s črpanjem podtalnice na območju Mihovcev pri Veliki Nedelji in z umetnim bogatenjem podtalnice
  iz kanala reke Drave"* — 16 wells artificially recharged with water diverted from the Drava canal
  (<https://svet24.si/lokalno/podravje/novice/gospodarstvo/ormoz-pitna-voda-podtalnica-kanal-drava-1911286>).
  Artificial recharge counts as surface water under the brief's rule.
- No `Mixed` municipality was found: no municipality has two source kinds each above 50%, and every
  municipality with a split register profile has groundwater on both sides of the split.
- **needs check: 0.** One municipality (Nazarje) initially had only an undefined-type area; the typed
  LETOŠČ–ŠMARTNO OB DRETI area in the same municipality was used instead, so it is `found`.

This is a **supply-side** dataset (the source type of the water actually delivered to each supply area),
so it ranks with the strongest sources in the project, not with abstraction statistics.

## What else was checked and not usable

| Source | Why not |
|---|---|
| SURS SiStat *Javni vodovod* (`2750106S`, `2750110S`) | Methodology says data are collected "na ravni vodnih virov, občin" but the published tables are only national / cohesion-region / river-basin. No municipality table exists in SiStat (checked the full table list, 4,832 tables). |
| DRSV *Vodna knjiga* (water-rights register, intake-level with ground/surface type) | Public by law, but no online query interface was found; access is by written request to the Direkcija RS za vode. |
| ARSO *Atlas okolja* (`gis.arso.gov.si`) — intakes / protected areas layers | The whole ArcGIS server returned "Nekateri deli GIS portala na ARSO so začasno nedostopni" on 2026-12-10. |
| GURS INSPIRE water-network WFS (`storitve.eprostor.gov.si`) | Feature type is `WaterPipe` (mains only, no intakes); the endpoint also answered 407/blocked. |
| `podatki.gov.si` / `odprti podatki` | No dataset with a source type per municipality or supply area. |
| Municipal *Program oskrbe s pitno vodo* (212 PDFs) | Would give the same answer with more work; used only to resolve municipalities without a sampling area. |

## Coverage caveats

- 93 of the 188 municipalities with sampling points have the largest sampled area at ≥50% of their
  population; 20 municipalities have it below 25% (small village systems whose big regional system is
  sampled in a neighbouring municipality). Those rows are downgraded to `low` and say so in `notes`.
- Regional systems (Murska Sobota "SISTEM B" 41,781 users, Rižanski vodovod 89,433, Domžale–Trzin–Mengeš
  36,909, Celje 55,177, Maribor 84,503) carry their whole user count in every municipality where they are
  sampled, so the `population`-vs-users ratio in `notes` can exceed 100%.
- 10 municipalities have no sampling point of the national register inside them and no statement found:
  Črenšovci, Dobrovnik/Dobronak, Grad, Kobilje, Križevci, Log - Dragomer, Odranci, Razkrižje,
  Šempeter - Vrtojba, Veržej. These are mostly small Prekmurje / Prlekija systems below the 50-user
  monitoring threshold. They are recorded as documented negatives, not researched one by one.
- 14 municipalities were attributed without a sampling point inside them (Ankaran, Šmartno ob Paki,
  Miren - Kostanjevica, Gornja Radgona, Dornava, Trzin, Tabor, Kidričevo, Kungota, Markovci, Podlehnik,
  Trnovska vas, Sveta Trojica v Slov. goricah, Sveti Jurij v Slov. goricah). Nine of these are
  **utility-level** (confidence `low`) and say `UTILITY-LEVEL` in `notes`.

## Merge warnings

1. `lau_id` is a **string with leading zeros** (`001`…`213`). Joining as an integer will drop them; the
   GISCO join key is `SI` + `lau_id`.
2. `population` is GISCO/Eurostat 2021, not the census; sum 2,108,977.
3. 29 rows are `low`, in two groups, and must not outrank a municipal statement if one is added later:
   - 9 utility-level rows (no sampling point in the municipality): Kidričevo, Kungota, Šmartno ob Paki,
     Markovci, Podlehnik, Trnovska vas, Sveta Trojica v Slov. goricah, Sveti Jurij v Slov. goricah,
     Ankaran;
   - 20 partial-coverage rows, where the most-sampled supply area covers <25% of the municipal
     population (Cerkno, Gornji Petrovci, Kozje, Lenart, Muta, Nazarje, Nova Gorica, Podvelka, Puconci,
     Ruše, Šentjur, Kostel, Solčava, Sveti Andraž v Slov. goricah, Vransko, Šmartno pri Litiji, Poljčane,
     Šmarješke Toplice, Gorje, Šentrupert).
4. The three `Surface water` rows (Ormož, Središče ob Dravi, Sveti Tomaž) all rest on **one** newspaper
   interview with the operator (Svet24), quoting the artificial recharge from the Drava canal. A better
   source would be the operator's own program oskrbe; treat them as one evidence unit.
5. Slovenia currently has a **national average** in `data/places_national_average_communes.csv`
   (Groundwater, 97.6%). These 202 original rows should replace it; 5.4% of the population
   (10 municipalities) would then fall back to the average.
6. `current_category` / `current_value_type` are left blank on purpose — this file is not the pipeline
   table and no pipeline value was re-recorded.

## Remaining work

Nothing left in the 212-municipality list. The only soft spots, in order of value:

- the 10 `no source found` municipalities (ask their utilities directly, or the DRSV *vodna knjiga*);
- the 62 `medium` rows whose dominant area is `pod vplivom površinske vode` and whose intake was not
  checked against an operator statement (they rest on ARSO's class name plus the national picture);
- the 20 rows with <25% sampled coverage, where the municipality's real main system is sampled elsewhere.
