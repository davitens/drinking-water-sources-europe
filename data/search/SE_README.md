# Sweden (SE): main drinking-water source per municipality

Output: `data/search/SE.csv`, 290 rows, one per GISCO LAU 2021 kommun. Build: `python3 data/search/SE/build_se.py`
(all statements, quotes and URLs are in that script; edit it, not the CSV). Leads: `SE/leads.md`. Reuse terms:
`SE/reuse.csv`.

Before this file, Sweden on the map was 4 city statements plus the SCB county averages (`scripts/build_regional_average.py`).
Second pass (2026-12-10): SGU's groundwater-dependence classes per kommun, and 5 more own statements.

## Result

| Status | Count |
|---|---|
| found | 253 |
| needs check | 37 (35 SGU class 3 "both", Skurup, Båstad) |
| no source found | 0 |

Sourced population: **93%** (9.67 M of 10.38 M); sourced surface: **85%** of Sweden's area.

| Category | high | medium | low | Total |
|---|---|---|---|---|
| Surface water | 5 | 12 | 103 | **120** |
| Groundwater | 2 | 3 | 122 | **127** |

215 rows are region-wide (notes start with `region-wide:`; the map hatches them):

- **SGU groundwater-dependence class, 173 kommuner (59 surface, 114 groundwater).** SGU rapport RR 2025:01, figure 8,
  classes every kommun by how much its public supply depends on groundwater (table 4: 0-5%, 5-25%, 25-75%, 75-95%,
  95-100%), computed from abstraction volumes in Vattentäktsarkivet plus transfers between kommuner, with artificial
  groundwater counted as 50% groundwater. Under the project rule (artificial recharge = surface water) classes 1-2
  still mean a surface majority and classes 4-5 still mean natural groundwater above 50%, so they are typed; class 3 has
  no majority and is `needs check`. The values are published only as a map: `SE/read_sgu_fig8.py` registers the figure
  to the LAU polygons (SWEREF 99 TM) and takes the class held by most of each kommun's pixels
  (`SE/sgu_rr2501_fig8_classes.csv`). The counts it reads (101 / 69 / 120) are the report's own counts. Confidence
  `low`: SGU warns that values for single kommuner are uncertain. Used only where no own statement was found.
- **Stockholm county, 26 kommuner (2.4 M people).** Regional vattenförsörjningsplan för Stockholms län (Region
  Stockholm, 2023), section 8.1: producers Norrvatten, Stockholm Vatten och Avfall and Telge Nät, raw water mainly
  Östra Mälaren. Surface water, `low`, utility-level.
- **Sydvatten, 15 owner municipalities in western Skåne.** Annual report 2025, p. 5: Bolmen and Vombsjön. Surface
  water, `low`, utility-level. Skurup and Båstad (also owners) are `needs check`: SGU classes them 95-100% groundwater.

The other 32 `found` rows are one municipality each: the municipality's or utility's own statement (water-services
plan, utility page, council minutes, county plan, SGU aquifer report).

## Main datasets

| Dataset | URL | Used for |
|---|---|---|
| SGU rapport RR 2025:01 (figure 8, groundwater dependence per kommun) | https://resource.sgu.se/dokument/publikation/rr/rr202501rapport/RR2501.pdf | 173 kommuner, 41 `needs check` |
| Regional vattenförsörjningsplan för Stockholms län (2023) | https://www.regionstockholm.se/4a8912/siteassets/regional-utveckling/regional-utveckling/regional-vattenforsorjningsplan.pdf | 26 kommuner |
| Sydvatten, Hållbarhets- och årsredovisning 2025 | https://sydvatten.se//app/uploads/2026/04/Sydvatten_Hallbarhets_Arsredovisning_2025_lankad.pdf | 15 kommuner |
| Municipal vattentjänstplaner and utility pages | one per municipality (e.g. Uddevalla, Borås, Västerås, Karlstad) | 32 kommuner |

SGU's Vattentäktsarkivet (behind figure 8) and Svenskt Vatten's VASS need an account and would give shares per
waterworks.

## Merge warnings

- **SGU figure read by script.** The 173 SGU rows come from a map image, not a table. Small kommuner near Stockholm
  and in Skåne cover a few dozen pixels; rows where less than 75% of the pixels share one class are not used. Five
  random SGU rows (Vadstena, Norsjö, Strömsund, Bollnäs, Laxå) were checked by eye against the figure.
- **Agreement with own statements.** Where both exist, SGU's decisive classes (1-2, 4-5) agree with 45 of 48 own
  statements. The 3 that differ: Skurup and Båstad (Sydvatten owners, now `needs check`) and Falun (own statement
  "groundwater" kept; SGU class 2, probably artificial recharge).
- **Esker groundwater with artificial infiltration.** Eskilstuna, Gävle, Kungsbacka, Luleå, Umeå and Uppsala are typed
  Groundwater, `low`, because their own sources call the supply groundwater; SGU puts all six in class 3 ("both"). The
  maintainer may want to treat them differently. Where the source says the water comes from a lake or river
  (Västerås, Kungälv, Karlstad, Nyköping 80% from Yngaren), the row is Surface water.
- **Utility-level rows.** The Stockholm and Sydvatten rows, and Öckerö, Timrå, Skövde, Hammarö and Oxelösund apply a
  bulk supplier's statement to the municipalities it supplies.
- **Norrtälje** is now from SGU (class 1, surface), consistent with its Norrvatten membership.
- **Water bodies:** named for the own-statement surface rows where the source names them; none for SGU rows. No
  coordinates were added.

## Needs check

43 kommuner (0.71 M people). The largest: Falkenberg, Hudiksvall, Strängnäs, Karlskoga, Ronneby, Mjölby, Vetlanda,
Ludvika, Köping, Laholm, Kristinehamn, Kumla, Tranås, Sollefteå, Älmhult, Eksjö, Hallstahammar, Skurup, Hallsberg,
Söderköping. Each needs the municipality's own statement (vattentjänstplan) with a share. Partial findings:
Hudiksvall uses Hallstaåsen/Edstahög groundwater and Södra Dellen; Karlskoga and Kumla use artificial infiltration
(Örebro county plan).

## Reuse terms

`SE/reuse.csv`: the two SGU sources are `allowed with conditions` (SGU information may be used in reports, credited
"© Geological Survey of Sweden"; SGU asks for permission to use its illustrations and graphics, and the 173 SGU rows
are read from figure 8: the figure is not republished, but the maintainer may want SGU's OK). The other 31 sources are
`not checked`, so 72 `found` rows rest on `not checked` terms (175 on `allowed with conditions`). They are mostly Swedish public authorities' documents
and municipal companies' pages. No `not allowed` source found.

## Checks

`python data/search/validate_countries.py --require-leads SE`: ALL OK. First pass: five random `found` rows (Malmö,
Borås, Göteborg, Örebro, Kalmar) re-opened on 2026-12-10, each quote found. Second pass: five random SGU rows (Vadstena,
Norsjö, Strömsund, Bollnäs, Laxå) checked against figure 8 with the kommun outline drawn on it; each lies in one class,
the one read.

## Third pass (2026-12-22): SGU class-3 kommuner

Six of the 41 class-3 kommuner now have their own statement:

- Jokkmokk, Surface water: 63% of the people connected are on surface-water works (VA plan table).
- Strängnäs, Surface water: Stockholm regional plan; bulk water from Mälaren.
- Kumla and Hallsberg, Surface water: Tisaren via Blacksta vattenverk.
- Mjölby, Groundwater: five grundvattenverk, with Högby recharged from Svartån (esker rule).
- Eksjö, Surface water: the permitted artificial infiltration from Norra Vixen (40 l/s) exceeds natural recharge
  (13 l/s).

Every quote was checked by script against the documents as downloaded on 2026-12-22.

Searched but left `needs check`:

- Vetlanda: the town takes water from Emån/Grumlan, the smaller towns from groundwater; no connected numbers.
- Hudiksvall: "en stor del grundvatten" plus Södra Dellen; no shares.
- Falkenberg, Karlskoga, Ludvika, Sollefteå, Älmhult, Ronneby, Tranås and Kristinehamn: no statement on the kind,
  or the plan returned 404.

## Follow-up, 2026-12-22: five class-3 kommuner typed

Rows added to `SINGLE` in `SE/build_se.py`:

| Kommun | Type | Confidence | Basis |
|---|---|---|---|
| Årjäng | Surface water | high | VA-översikt waterworks table; surface works make about 1,620 of 1,640 m³/d |
| Söderköping | Surface water | medium | Östergötland regional plan: Hällaån with artificial infiltration serves about 9,000 of 14,600 residents |
| Gnesta | Groundwater | medium | vattentjänstplan; the existing groundwater works supplies the town until the Klämmingen works opens, planned for 2027 |
| Surahammar | Groundwater | low | one esker works, partly from induced infiltration |
| Ånge | Bank filtration | low | most intakes induce Ljungan water |

Still open: Älmhult, Tingsryd and Lessebo. The Kronoberg plan, 2012, gives their main works as groundwater strengthened by artificial infiltration, with no shares. Kinda, Valdemarsvik and Boxholm get only part of their supply from the regional table.
