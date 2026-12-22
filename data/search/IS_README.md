# Iceland (IS): drinking-water source search

## Scope

69 GISCO LAU 2021 units, all of Iceland, which was until now covered only by the national average ("about 96% of drinking water from groundwater"). GISCO gives no population for Iceland, so the gain is in area only. Built by `python data/search/IS/apply_sources.py` (needs `pypdf`). The script refetches every source and stops if a quote is missing.

## Result

| | Units |
|---|---|
| `found` Groundwater | 11 |
| `found` Surface water | 1 |
| `needs check` | 57 |

## Sources: the utilities' own statements

- **Veitur** ("Kalt vatn - Vatnsvinnsla 2025" and the distribution page):
  - Reykjavík: Heiðmörk boreholes on two groundwater streams.
  - Mosfellsbær and Seltjarnarnes: Heiðmörk water bought wholesale from Veitur (utility-level, `low`).
  - Akranes: "Berjadalsá, Óslæk og Slögu", a river and two brooks, so **Surface water**.
  - Borgarbyggð (Borgarnes, Bifröst, Hvanneyri, Reykholt): boreholes in Grábrókarhraun and at Seleyri.
  - Stykkishólmur: springs under Svelgsárhraun.
  - Grundarfjörður: boreholes and a well at Grund.
- **Norðurorka:**
  - Akureyri: 75-80% from two spring areas, the rest from the Vaglir protection area.
  - Svalbarðsströnd: Norðurorka runs the supply and states that its water is groundwater (utility-level, `low`).
- **HS Veitur:**
  - Reykjanesbær: a fresh groundwater lens in a lava fissure at Lágar.
  - Suðurnesjabær (Garður) and Vogar: boreholes.

**Recheck (2026-12-22):** all 24 quotes were matched by the script against the freshly fetched documents.

## Still open (57 `needs check`)

- **Municipal utilities with no statement found in the time box:** Kópavogur, Garðabær, Hafnarfjörður (Kaldárbotnar), Árborg (Selfossveitur), Múlaþing (HEF veitur), Fjarðabyggð, Ísafjarðarbær, Skagafjörður, Norðurþing, Hornafjörður and the rural hreppar.
- **Vestmannaeyjar:** water piped from Syðsta-Mörk, but the source kind isn't stated.
- **Partly served:** Eyjafjarðarsveit and Hörgársveit (Norðurorka serves them only in part), and Bláskógabyggð (Veitur at Úthlíð only). Left open.
