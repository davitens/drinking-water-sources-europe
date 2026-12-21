# Ireland (IE): main drinking-water source per local electoral area

Output: `data/search/IE.csv`, 166 local electoral areas (GISCO LAU 2021), written by `IE/make_csv.py` (the row
statements are in the script; `IE/municipalities.csv` is the search list).

## Result (2026-12-21)

| Status | Electoral areas |
|---|---|
| found, Surface water (low) | 36: Dublin's four councils (31 areas, River Liffey); Cork City (5 areas, River Lee) |
| found, Surface water (medium) | 9: Galway City (3, River Corrib), Limerick City (3, River Shannon), Waterford City and Tramore (3, Rivers Clodiagh and Mahon, Ballyshunnock impoundment) |
| no source found | 121: `not searched (time box)` |

45 of 166 areas found, 1.8 million of 4.76 million people (38%). The other 121 keep the county averages of
`scripts/build_ie.py` on the map.

## How it was set
- Region-wide pass from supply statements (notes start `region-wide: city supply statements`):
  - Dublin: Uisce Éireann, "The River Liffey supplies 85% of the water requirements for 1.7 million people in Dublin,
    Meath, Kildare and Wicklow" (https://www.water.ie/projects/national-projects/water-supply-project-east-1). Applied to
    all 31 areas of Dublin City, Fingal, South Dublin and Dún Laoghaire-Rathdown: utility-level, low.
  - Cork City: EPA audits of the city's two supplies, both River Lee (Lee Road: 87,265 people; Inniscarra, Cork City and
    Harbour). Which supply serves which area is not stated: utility-level, low.
  - Galway, Limerick, Waterford: a statement naming the city and its source (Uisce Éireann news, the city council, the
    EPA East Waterford audits): medium.
- Every quote was checked against the opened page or PDF text.

## Not covered
- The EPA register of all public schemes (source type, population, county) is behind a bot check
  (eparesearch.epa.ie, Azure WAF JS challenge) and was not read. A person can download it; it names schemes and
  counties, not electoral areas.
- Kildare, Meath and Wicklow areas partly on the Greater Dublin supply: not set, the statement does not say which.
- Cork harbour towns (Carrigaline, Cobh, Midleton) are probably on the Cork City and Harbour supply (River Lee), but
  no page opened names them.
- Group water schemes and private wells (rural) are not public supplies and not counted.

## Reuse terms
All five sources `not checked` (`IE/reuse.csv`).
