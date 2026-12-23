# Liechtenstein (LI): drinking-water source search

`LI.csv`: 11 rows, one per GISCO LAU 2021 municipality (`CNTR_CODE == 'LI'`). Written by `LI/build_li.py`.
Searched 2026-12-23; every municipality was searched one by one.

## How Liechtenstein is supplied

Liechtenstein drinks spring water and groundwater only: nationally 57.9% spring water and 42.1% groundwater in 2024
([Statistik Liechtenstein, Wasser 2024](https://www.statistikportal.li/de/publikation/wasser-2024/2024/01/v-1/p39672/pdf),
CC BY 4.0; national figure, not used in any row). No surface water is used for drinking water.

- **Oberland:** Balzers, Triesen, Triesenberg, Vaduz and Schaan each run their own water works and exchange water within
  the Gruppenwasserversorgung Liechtensteiner Oberland (GWO). Each publishes a yearly consumer sheet ("Information zum
  Trinkwasser", GWO annex 2.5x) with the origin of the water in percent: own springs, own groundwater pumping
  stations, spring water bought from another GWO municipality. Planken has its own springs.
- **Unterland:** the Wasserversorgung Liechtensteiner Unterland (WLU), the cooperative of Eschen, Gamprin, Mauren,
  Ruggell and Schellenberg, supplies all five from springs and the Oberau groundwater pumping station.

## Result

| Status | Count | Population (2021) |
|---|---|---|
| found | 10 | 36,421 (93.3%) |
| needs check | 1 (Triesenberg) | 2,634 |
| no source found | 0 | |

| Category | Count |
|---|---|
| Groundwater | 10 |

| Confidence | Count | Municipalities |
|---|---|---|
| high | 4 | Vaduz, Triesen, Balzers, Schaan (own water works' 2025/2026 sheet with shares) |
| medium | 1 | Planken (own annual report, 2008: "ausschliesslich" springs) |
| low | 5 | Eschen, Mauren, Gamprin, Ruggell, Schellenberg (utility-level: WLU) |

## Main datasets

| Source | URL | Gives |
|---|---|---|
| Vaduz consumer sheet (GWO annex 2.5d, Stand 31.3.2026) | https://www.vaduz.li/download_file/12858/324 | 98% springs, 2% groundwater |
| Triesen consumer sheet (annex 2.5b) | https://www.triesen.li/files/attachments/2-5b-Wasserqualitaet-Triesen-2026.pdf | 89% springs, 1% groundwater, 10% bought-in spring water |
| Balzers consumer sheet (2025/2026) | https://www.balzers.li/Portal/UserFiles/files/Service/90_Wasserqualitaet.pdf | 22% springs, 28% groundwater, 50% spring water from Triesen |
| Schaan consumer sheet (annex 2.5e) | https://www.schaan.li/application/files/2417/7695/2636/2_5e_Wasserqualitaet_Schaan.pdf | 8% springs, 72% groundwater, 20% spring water from Vaduz |
| Planken, Jahresbericht 2008 | https://www.planken.li/download_file/414/452 | springs only (Alpweg, Wissa Stä) |
| WLU website | https://www.wlu.li/kundenportal/wasserqualitaet, https://www.wlu.li/ueber-uns/die-genossenschaft | spring water and groundwater; springs 30-75%, groundwater 25-70% of the yearly total; the five member municipalities |

Springs and groundwater both count as Groundwater (BRIEF.md), so the bought-in water in Balzers and Schaan does not
change the category: the sheets say it is spring water from another GWO municipality.

## Not resolved

- **Triesenberg (2,634):** its consumer sheet was not reached: www.triesenberg.li answers with a reCAPTCHA bot check,
  and web search did not find the sheet elsewhere. Government ordinances protect its spring intakes ("Bergwald",
  "Wasserchopf"), and Vaduz and Triesen buy spring water from it, but no statement of its own supply was found. A
  person opening triesenberg.li in a browser can probably finish it.
- trinkwasser.ch (SVGW), which may list Liechtenstein suppliers, refused the connection on 2026-12-23.

## Reuse terms

| reuse | found rows | Sources |
|---|---|---|
| not allowed | 7 | WLU (5 rows), Gemeinde Vaduz (1), Gemeinde Planken (1): "Inhalt © Copyright …" in the impressum, no reuse permission |
| not stated | 3 | Gemeinden Triesen, Balzers, Schaan (impressum opened, no terms) |

The `needs check` row (Triesenberg, gesetze.li) is `not checked`. Statistik Liechtenstein (README only) is CC BY 4.0.

## Merge warnings

- Five Unterland rows are utility-level (WLU), confidence low; the WLU pages are undated.
- Planken rests on a 2008 report (medium).
