# Ireland (IE): dataset leads

Discovery question: "Which datasets or registers identify the drinking-water source (groundwater, river, lake, which
one) per local electoral area, water supply scheme or supply zone, covering the whole country?" Checked 2026-12-21.

| Lead | URL | Checked | Verdict | What it gives |
|---|---|---|---|---|
| EPA, Drinking Water Monitoring Results and Water Supply Details 2024 (SAFER) | https://eparesearch.epa.ie/safer/displayResource.jsp?rID=72025 | 2026-12-21 | usable | Manual download only. The national register: every public scheme with source type (GR, SP, SU, Mixture), council and population; used by `scripts/build_ie.py` for the county averages. eparesearch.epa.ie answers automated requests with an Azure WAF JS challenge (bot check); a person downloaded the 2024 file (DrinkingWater_All_Data_2024.xlsx, sheet "4. All schemes by County") in a browser, not committed. It names schemes, not the electoral areas they serve; 88% of the population on public supplies is on "Mixture" schemes. Used with the audit reports to find each town's supply (`IE/match_schemes.py`). |
| EPA, drinking-water audit reports (site-visit reports per supply) | https://www.epa.ie/publications/compliance--enforcement/drinking-water/audit-reports/ | 2026-12-21 | usable | One PDF per audit, by council; the introduction gives the supply, its population, its sources ("The supply is sourced from the River Lee") and sometimes the towns served ("including Waterford City, Tramore, Dunmore East"). Used for Cork City and Waterford City, then for 66 electoral areas from the audit of their main town's supply (1,150 reports, first three pages read). |
| Uisce Éireann, project and news pages | https://www.water.ie/projects/national-projects/water-supply-project-east-1 | 2026-12-21 | usable | The utility's statements per supply: "The River Liffey supplies 85% of the water requirements for 1.7 million people in Dublin, Meath, Kildare and Wicklow". Used for Dublin and Galway City. |
| Uisce Éireann, Regional Water Resources Plan Eastern and Midlands (Section 7, Appendix 10) | https://water.ie/sites/default/files/docs/rwrp-easternmidlands/2022/rwrp-em/RWRP_EM-Section-7-Part-1.pdf | 2026-12-21 | wrong level | Options per Water Resource Zone (134 in the region) and supply-demand balances; Section 7 and Appendix 10 give no source type per zone. The PDFs are served from water.widen.net. The Volume 2 study-area reports may describe each zone's sources: not opened. |
| Limerick City and County Council, "Limerick a Green City: Water" | https://www.limerick.ie/node/37023 | 2026-12-21 | usable | "The water supply for Limerick City comes from the River Shannon and is treated at the Clareville Water Works." |
| EPA, WFD Register of Protected Areas, water bodies for drinking water | https://gis.epa.ie/GetData/Download | 2026-12-21 | wrong level | River, lake and groundwater bodies used for drinking water; does not say which area each supplies. |
| GSI, Public Supply Source Protection Areas | https://gsi.geodata.gov.ie/downloads/Groundwater/Data/IE_GSI_Group_Water_Scheme_Public_Water_Supply_Source_Protection_Areas_20K_IE26_ITM.zip | 2026-12-21 | wrong level | Protection zones around groundwater sources (metadata on data.gov.ie); no supply area. |
| CSO, SDG 6.1.1 households water supply | https://data.gov.ie/dataset/g0603-sdg-611-households-water-supply | 2026-12-21 | no source type | Census households by supply type (public mains, group scheme, private well), not by source type. |

## What this means for the search

- No open register links schemes to electoral areas; the EPA register links schemes to councils only, and it is
  behind a bot check (a person downloaded the 2024 file).
- Done: the five cities from supplier and regulator statements (45 areas), then 66 areas from the audit of their main
  town's supply (111 of 166 areas, 72% of the population).
- Next: the 55 areas left (`IE_README.md`). The Kildare regional supplies (Poulaphouca, Leixlip, Barrow) and Bray
  are probably described in Uisce Éireann's project pages or the later pages of their audits; the Regional Water
  Resources Plan Volume 2 study-area reports may give the sources of every water resource zone.
