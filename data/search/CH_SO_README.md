# Kanton Solothurn (CH-SO): drinking-water source search

Solothurn has no register of supply zones with their intakes, but it does have something better for a third of its
municipalities: the canton's **regional water-supply plan (RWP) Olten Gösgen**, whose annex H holds one *Datenblatt*
per supply that names the municipality's own works by kind (`GW` = groundwater, `QW` = spring) and every works it buys
water from. The rest comes from [trinkwasser.ch](https://trinkwasser.ch/karte) (the SVGW platform where suppliers
publish their shares) and from suppliers' own statements.

`data/search/CH_SO.csv` has one row per Solothurn municipality: **109 rows** (GISCO LAU 2021, built by spatial join,
see `CH_SO/municipalities.csv`).

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 70 | 218,513 (79.4% of 275,247) |
| `needs check` | 1 | 3,806 (1.4%) |
| `no source found` | 38 | 52,928 (19.2%) |
| **total** | **109** | **275,247** |

| Category (`found` rows) | Rows |
|---|---|
| Groundwater | 70 |
| Surface water | 0 |
| Mixed | 0 |

| Confidence (`found` rows) | Rows |
|---|---|
| high | 36 |
| medium | 13 |
| low | 21 |

**Every `found` row is Groundwater**, and the canton's own water balance says why: the `Wasserbilanz` XLSX splits
public supply into "Grundwasser aus Pumpwerken" and "Grundwasser aus Quellen" only — in 2024, 16,685,000 m³ from
pumping works and 8,877,000 m³ from springs, plus 1,008,000 m³ imported from other cantons. No lake or river water is
reported anywhere in Solothurn. So the category is uniform and the work here is evidence, not classification.

## Datasets used

| Dataset | URL | What it gave | Rows |
|---|---|---|---|
| trinkwasser.ch map and supplier pages (SVGW) | https://trinkwasser.ch/karte | Per supply area: spring / ground / lake / bought-in percentages published by the supplier, plus its own description of the intakes and of the municipalities it serves. 39 areas fall inside the 109 municipalities; the file's 27 pre-existing values came from the same source. | 28 |
| Kanton Solothurn, AfU — Regionaler Wasserversorgungsplan Olten Gösgen, **Anhang H Datenblätter Region Gösgen** | https://so.ch/fileadmin/internet/bjd/bjd-afu/pdf/wasser/Reg_WVP_OG/H_4501.01_Datenbaetter_Region_Goesgen.pdf | One Datenblatt per supply: served municipalities, own works by kind and capacity (`GW; Spitzacker`, `QW: Aengi`), the works water is bought from, demand and balance (2012). Covers Däniken, Dulliken, Eppenberg-Wöschnau, Erlinsbach SO, Gretzenbach, Lostorf, Niedergösgen, Obergösgen, Rohr, Schönenwerd, Stüsslingen, Walterswil. | 12 |
| Kanton Solothurn, AfU — same plan, **Anhang H Datenblätter Region Olten** | https://so.ch/fileadmin/internet/bjd/bjd-afu/pdf/wasser/Reg_WVP_OG/H_4501.01_Datenbaetter_Region_Olten.pdf | Same for Hauenstein-Ifenthal, Olten/Trimbach, Rickenbach, Starrkirch-Wil, Wangen b. Olten, Winznau, Wisen. | 5 (the other two are Olten and Wangen, already typed) |
| Wasserversorgung Wasseramt AG, supply area page | https://trinkwasser.ch/de/versorger/682/wasserversorgung-wasseramt-ag/2906/wasserversorgung-wasseramt-ag | "Ab dem Grundwasserpumpwerk werden folgende Gemeinden versorgt. Derendingen, Deitingen, Subingen, Kriegstetten, Halten, Oekingen, Horriwil, Etziken, Aeschi, Bolken, Hüniken, Drei Höfe." 100% groundwater. | 11 (+Derendingen) |
| SWG (Stadtwerke Grenchen), Versorgungsgebiet + Wasser | https://www.swg.ch/netze-versorgung/versorgung | "Gruppenwasserversorgung: Grenchen, Bettlach, Biberist, Buchegg, Lüsslingen-Nennigkofen, Lüterkofen-Ichertswil, Obergerlafingen, Recherswil, Selzach, Wiler bei Utzenstorf"; the water page names springs (Grenchenberg) and wells (Kyburg, Obergerlafingen, Recherswil). | 6 |
| Zweckverband Wasserversorgung Untergäu | https://trinkwasser.ch/de/versorger/931/zweckverband-wasserversorgung-untergau/1247/zweckverband-wasserversorgung-untergau | "versorgt die vier Gemeinden Boningen, Gunzgen, Härkingen und Kappel vollständig mit Wasser. Es ist ausschliesslich Grundwasser aus dem Pumpwerk Zelgli in Kappel." | 4 |
| WHL AG, "Solothurnisches Leimental" | https://trinkwasser.ch/de/versorger/1187/whl-ag/3421/solothurnisches-leimental | Serves Witterswil, Bättwil, Hofstetten-Flüh, Metzerlen-Mariastein, Rodersdorf; 2025 reading spring 64%, ground 36%, bought in 36%. | 3 |
| Gemeinde Lohn-Ammannsegg — Wasserversorgung | https://www.lohn-ammannsegg.ch/verwaltung/wasserversorgung.html/97 | "Das aus einem 'Grundwasserstrom' in Kriegstetten gewonnene Trinkwasser wird … in die Gemeinden Biberist und Lohn-Ammannsegg verteilt." | 1 |
| Gemeinde Oberbuchsiten — Werkkommission | https://www.oberbuchsiten.ch/werkkommission | The waterworks' own facility list: spring catchments, well houses, reservoirs, zone pumping stations; no river or lake intake. | 1 |
| Kanton Solothurn — Wasserbilanz (XLSX) | https://so.ch/fileadmin/internet/bjd/bjd-afu/12_Umweltdaten/08_Wasser/3_Gewaessernutzung/WaSt_Versorgung.xlsx | Canton and 9-region balance 2007–2024 (README only, never a row). | 0 |
| Regio Energie Solothurn — Trinkwasserqualität | https://www.regioenergie.ch/de/trinkwasserqualitaet/ | "Das Trinkwasser wird aus den Grundwasserfassungen Dörnischlag Luterbach und Aarmatt Solothurn/Zuchwil bezogen." Second statement for the city. | 0 (already typed) |

## How the file was built

1. **Municipality list** (`CH_SO/build_municipalities.py`): the Solothurn canton polygon from the official swisstopo
   layer `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` (geo.admin.ch MapServer, EPSG:4326), joined to the GISCO
   LAU 2021 CH polygons by **area overlap above 50%** measured in EPSG:2056. No unit sits between 20% and 90% overlap,
   so the cut is not delicate. 109 units, population 275,247. A point-in-polygon test was not used: for Aargau such a
   test put Solothurn's own Olten inside Aargau.
2. **Region-wide pass** (`CH_SO/build_csv.py`): every trinkwasser.ch supply area whose point falls inside a Solothurn
   LAU polygon, with the latest reading that carries a complete split (the four percentages sum to 90 or more). A kind
   above 50% wins; spring and groundwater count as Groundwater. These rows start with
   `region-wide: trinkwasser.ch supplier readings` in `notes`. 28 rows.
3. **Cantonal supply plan**: 17 municipalities typed from the RWP Datenblätter (own works by kind + traced imports).
4. **Utility-level statements** for suppliers that name the municipalities they serve (Wasseramt AG 11, SWG/GWVG 6,
   Untergäu 4, WHL 3): `confidence=low` or `medium`, "utility-level" in `notes`.
5. **Gap pass** largest first: Lohn-Ammannsegg and Oberbuchsiten from their own pages, then the rest (see below).

## What was not found, and why

- **79.4% of the population, not 80%.** The largest remaining gaps are **Oensingen (6,264)** and **Hägendorf (5,140)**,
  then a long tail of small places. Oensingen is not in the RWP (Balsthal only delivers to it "bei Bedarf", i.e. on
  demand, which does not count); Hägendorf's site has no water page at all (home page, sitemap and the obvious paths
  all 404) and the RWP has no Datenblatt for it, only a note that Hägendorf can deliver to Wangen/Rickenbach.
- **Nine documented negatives, 29 `not searched (time box)`.** The documented ones (own page opened, no origin stated)
  are in `notes`; the others were simply not reached.
- **Sites that do not answer this machine.** Several Solothurn municipalities share hosting on `195.65.10.x`
  (Dornach, Hägendorf, Schönenwerd, Niedergösgen, Wolfwil, Büsserach, Oberbuchsiten, Recherswil, Winznau, Matzendorf,
  Kleinlützel, Niederbuchsiten, Fulenbach) and on `194.56.218.19` (Biberist, Riedholz, Laupersdorf); they time out from
  here, and the Internet Archive was offline on 2026-12-10. Some pages were read through the `r.jina.ai` text proxy
  instead (Oberbuchsiten, Büsserach); those notes say so. Schönenwerd, Niedergösgen and Biberist are typed anyway,
  from the cantonal plan and the SWG statement.
- **No cantonal register of supply zones exists** (checked: AfU Wasserversorgung and GWP, the RWP annexes, the
  Wasserbilanz, the geo.so.ch WMS/WFS catchment layers, opendata.swiss, the Lebensmittelkontrolle, SVGW, BAFU — see
  `data/search/CH/leads.md`). The ~130 Solothurn utilities publish their shares voluntarily on trinkwasser.ch; 27 of
  the 109 municipalities take part.

## Warnings for the merge

1. **`current_category` is preserved.** 27 municipalities already had a trinkwasser.ch value in
   `data/places_ch_communes.csv`; the same category was written to `found_category` and the old value kept in
   `current_category`/`current_value_type`. Nothing was re-researched.
2. **Egerkingen's point is another municipality's area.** The only supply area whose point falls in Egerkingen is
   "Aarburg" of tba energie ag (Aargau). The existing value (Groundwater) is recorded, with a warning in `notes`; the
   point is probably misplaced. `scripts/build_ch.py` has no such filter.
3. **Dornach: "Grundwasser (100%)" and "Zugekauft (100%)".** The supplier states both. The kind is taken from the
   supplier's own origin line, `confidence=medium`, and the note says the supply it buys from is not named.
   `scripts/build_ch.py` leaves Dornach untyped because bought-in ≥ 50%.
4. **Langendorf is `needs check`.** Its single reading (spring 100%, bought in 58%) sums to 158%: own production and
   bought-in share are entered separately, so no kind reaches 50% of the delivered volume.
5. **Büren (SO) uses the 2022 reading** (spring 100%); the 2025 reading is empty, which is why `scripts/build_ch.py` left it
   untyped.
6. **24 `found` rows are utility-level** (Wasseramt 11, SWG/GWVG 6, Untergäu 4, WHL 3). They rest on the supplier
   naming the municipality as served, not on a measurement for it.
7. **Utility-level rows are not mixed with municipality-level ones silently**: the Wasseramt and Untergäu statements
   are for the whole supply ("vollständig"), the SWG/GWVG list is the association's member municipalities, and WHL
   names five municipalities in one sentence.
8. **LAU 2021 is not today's municipality list.** Welschenrohr and Gänsbrunnen appear as two LAU 2021 units (82 and
   1,076 people) but form one municipality, Welschenrohr-Gänsbrunnen, since 2021; its single utility serves both and
   both rows come from the same supply area.
9. **Eppenberg-Wöschnau** is a Solothurn municipality supplied with Aargau water (Eniwa/Aarau); the RWP Datenblatt
   records 17 m³/d from Schönenwerd and 68 m³/d from Aarau.
10. **`population`** is GISCO LAU 2021 `POP_2021`, not a current figure.
11. **Two municipalities have more than one area** (Derendingen, Zuchwil, Grenchen, Breitenbach, Bellach, Buchegg); the
    `evidence` cell lists every area with its shares and year, the `source_url` is the newest one used.
12. **All rows are `Groundwater`**, so no `water_body` is filled and no water-body task follows from this file.

## Reuse terms

| `reuse` | `found` rows |
|---|---|
| `allowed with conditions` (trinkwasser.ch, attribution) | 47 |
| `not allowed` | 23 |
| **total** | **70** |

`not allowed` sources: **Kanton Solothurn** (so.ch "Rechtliches": all rights reserved, reuse of published material only
with written consent of the Staatskanzlei except for brochures and media releases — 15 rows), **SWG** (Impressum: all
rights with SWG, written consent required — 6 rows), **Gemeinde Lohn-Ammannsegg** (1) and **Gemeinde Oberbuchsiten** (1).
trinkwasser.ch allows quoting with correct citation (47 rows); the supplier entries themselves are the utilities'. All
36 sources are in `data/search/CH/reuse.csv`.

## Reproducing

```bash
python data/search/CH_SO/build_municipalities.py   # needs the LAU 2021 shapefile in the main checkout
python data/search/CH_SO/build_csv.py              # needs data/raw/ch_trinkwasser/karte.html (build_ch.py's download)
python data/search/validate_countries.py --require-leads CH_SO
```

`CH_SO/getpage.py` is the helper used to open municipal pages from this machine (DNS-over-HTTPS fallback). No
downloaded page, PDF or spreadsheet is committed.
