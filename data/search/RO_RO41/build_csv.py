#!/usr/bin/env python3
"""Build data/search/RO_RO41.csv (Sud-Vest Oltenia, RO41).

One row per LAU unit of Dolj, Gorj, Mehedinti, Olt and Valcea.

Evidence sources (all opened and quoted):
  CAO   Compania de Apa Oltenia, UAT table                       apaoltenia.ro/.../apa.pdf
  PATJ  Dolj PATJ environmental report                           cjdolj.ro/.../Raport de mediu PATJ.pdf
  SDJ   Dolj county strategy 2021-2027 (communes without a system)
  GDS   Gazeta de Sud, Craiova 60% Izvarna / 40% Jiu
  OLT   DSP Olt, county drinking-water report 2024 (113 supply zones)
  GJ    DSP Gorj, county drinking-water report 2024 (31 zones + 7 large)
  MH25  DSP Mehedinti, county drinking-water report 2025
  MH23  DSP Mehedinti, county drinking-water report 2023
  VL    Valcea county strategy 2023-2030 (source list per UAT)
  VLDSP DSP Valcea, county drinking-water report 2024 (2 named zones)
"""
import csv
import re
import unicodedata
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / "RO_RO41.csv"

URL_CAO = "https://www.apaoltenia.ro/wp-content/uploads/2022/07/apa.pdf"
URL_PATJ = "https://cjdolj.ro/portal/siteweb/documente%202020/Raport%20de%20mediu%20PATJ.pdf"
URL_SDJ = ("https://www.cjdolj.ro/dm_dolj/site.nsf/atasament/"
           "CB36DC3E091B7628422587D5003C21AD/$FILE/SDJ18.01.2022.pdf?Open=")
URL_GDS = "https://www.gds.ro/Local/2019-03-08/cat-de-buna-este-apa-de-la-robinet/"
URL_OLT = "https://dspolt.ro/wp-content/uploads/2025/02/RAPORT-CALITATE-APA-POTABILA-2024.pdf"
URL_GJ = ("https://dsp-gorj.centruldecalcul.ro/wp-content/uploads/2025/03/"
          "Raport-Judetean-Calitatea-Apei-Potabile-2024.pdf")
URL_MH25 = ("https://www.dspmh.ro/data_files/content/raport-calitate-apa-potabila/files/"
            "raport-judetean-calitatea-apei-potabile-2025-mehedinti.pdf")
URL_MH23 = ("https://www.dspmh.ro/data_files/content/raport-calitate-apa-potabila/files/"
            "raport-judetean-apa-2023-mehedinti.pdf")
URL_VL = "https://cjvalcea.ro/images/cjvalcea/anunturi/2024/SIDD_RO_JudValcea.pdf"
URL_VLDSP = ("https://www.aspjvalcea.ro/pdf/rapoarte-calitate-apa/"
             "RAPORT-JUDETEAN-APA-POTABILA-2024.pdf")
URL_APAVIL = "https://anmap.gov.ro/documents/29243/49073707/raport%20la%20bilant.pdf"
URL_OLTMP = "https://www.cjolt.ro/pozearticole/documente/9458.pdf"
URL_CAOOLT = "https://caolt.ro/storage/page/2020/10/23/5f92a4cbae87c6.11717747.pdf"


def norm(s):
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"^(municipiul|oras|orash|comuna)\s+", "", s)
    return re.sub(r"[^a-z]", "", s)


m = pd.read_csv(BASE / "municipalities.csv", dtype={"LAU_ID": str, "county": str})
COUNTIES = {}
for _n, _c in zip(m["LAU_NAME"], m["county"]):
    COUNTIES.setdefault(norm(_n), []).append(_c)

rows = {}


def add(name, category, conf, evidence, source_name, url, year, notes="", status="found",
        county=None):
    """Store one row. The key carries the county: several commune names exist twice in RO41
    (Barbatesti, Voineasa, Ionesti, Stanesti), so a name alone is not unique."""
    if county is None:
        cs = COUNTIES.get(norm(name), [])
        assert len(cs) == 1, f"ambiguous or unknown municipality: {name} {cs}"
        county = cs[0]
    rows[(norm(name), county)] = dict(
        name=name, category=category, conf=conf, evidence=evidence,
        source_name=source_name, url=url, year=year, notes=notes, status=status,
    )


# ---------------------------------------------------------------- Dolj: CAO table
CAO_PERM = ("The UAT table of the regional operator gives the source as an Izvarna main "
            "adduction: „Aductiunea Isvarna Craiova” — the Izvarna karst spring adduction to Craiova.")
CAO_PERM_NOTE = ("Operator-level: the commune is connected to the Izvarna spring adduction; "
                 "the table gives no volume share.")
for nm in ["Ișalnița", "Podari", "Filiași", "Almăj", "Țânțăreni", "Brădești",
           "Coțofenii din Față"]:
    add(nm, "Groundwater", "medium", CAO_PERM,
        "Compania de Apă Oltenia S.A., tabel UAT „Situația existentă”", URL_CAO, 2021,
        CAO_PERM_NOTE + " The Izvarna spring is in Gorj county.")

# Malu Mare / Carcea are fed from the Gioroc drain + Marica well field
for nm in ["Malu Mare", "Cârcea"]:
    add(nm, "Groundwater", "medium",
        "The UAT table gives „Aductiunea Gioroc - Marica - Craiova”: water from the Gioroc "
        "drain and the Marica boreholes. For Carcea the table adds „3 foraje”.",
        "Compania de Apă Oltenia S.A., tabel UAT „Situația existentă”", URL_CAO, 2021,
        "Operator-level: drains and boreholes in the Jiu floodplain (groundwater).")

for nm, q in [
    ("Breasta", "2 foraje"),
    ("Băilești", "8 foraje"),
    ("Călărași", "total foraje 5 din care 4 foraje in functiune"),
    ("Dăbuleni", "total foraje 10 din care 5 foraje in functiune"),
    ("Oraş Bechet", "3 foraje"),
    ("Caraula", "2 foraje"),
    ("Carpen", "3 foraje"),
    ("Goicea", "2 foraje"),
    ("Bârca", "2 foraje"),
    ("Bistret", "2 foraje"),
    ("Seaca de Câmp", "2 foraje"),
]:
    add(nm, "Groundwater", "medium",
        f"The UAT table of the regional operator lists the source as boreholes: „{q}”.",
        "Compania de Apă Oltenia S.A., tabel UAT „Situația existentă”", URL_CAO, 2021,
        "Operator-level: borehole field of the commune's supply system.")

add("Oraş Şegarcea", "Groundwater", "medium",
    "The UAT table gives „izvor captat prin dren si 3 foraje” (a spring captured by a drain "
    "and 3 boreholes). The county PATJ adds that the town's system is fed „în principal” by "
    "springs collected by a drain.",
    "Compania de Apă Oltenia S.A., tabel UAT; Raport de mediu PATJ Dolj", URL_CAO, 2021,
    "Springs and drains count as groundwater; the boreholes give the same kind.")

add("Pleniţa", "Groundwater", "medium",
    "The UAT table gives „izvor Orodel captat prin dren, 7 foraje” (the Orodel spring "
    "captured by a drain plus 7 boreholes).",
    "Compania de Apă Oltenia S.A., tabel UAT „Situația existentă”", URL_CAO, 2021,
    "Springs and boreholes; no surface intake.")

for nm in ["Municipiul Calafat", "Poiana Mare"]:
    add(nm, "Surface water", "high",
        "The UAT table gives the source as „sursa de suprafata - fluviul Dunarea”; the county "
        "PATJ says of Calafat: „utilizează ca sursă de apă fluviul Dunărea”.",
        "Compania de Apă Oltenia S.A., tabel UAT; Raport de mediu PATJ Dolj", URL_CAO, 2021,
        "Danube intake.")

add("Şimnicu de Sus", "", "medium",
    "The UAT table gives the source as „Aductiunea Isvarna Jiu”, i.e. the Izvarna adduction "
    "and the Jiu; the table does not say in what proportion.",
    "Compania de Apă Oltenia S.A., tabel UAT „Situația existentă”", URL_CAO, 2021,
    "Both a karst spring and a river are named with no share, so the kind cannot be decided.",
    status="needs check")

add("Municipiul Craiova", "Groundwater", "medium",
    "The operator's laboratory head gives the split for the city: „pentru oraş avem 60% din "
    "sursa Izvarna şi 40% din Jiu” (60% from the Izvarna spring, 40% from the Jiu). The UAT "
    "table lists the same sources: Jiu at Ișalnița, the Izvarna springs, the Gioroc drain and "
    "the Marica boreholes.",
    "Compania de Apă Oltenia S.A., quoted by Gazeta de Sud", URL_GDS, 2019,
    "60/40 split: spring water above 50%. Since 2026 the Isvarna II adduction brings more "
    "spring water, so the share may be higher now.")

# ------------------------------------------------- Dolj: PATJ + strategy, rural systems
RURAL_Q = ("The Dolj PATJ environmental report says of the rural supply systems: „Sursa de apă "
           "a sistemelor de alimentare cu apă este apa subterană, captată prin foraje de medie "
           "și mare adâncime și prin drenuri.” (groundwater, from medium and deep boreholes and "
           "drains).")
NO_SYSTEM = """Afumati Amarastiidesus Botosesti-Paia Brabova Calopar Carna Cerat Cernatesti
Ciuperceniinoi Cosoveni Daneti Dobresti Farcas Galiciuica Gangova Gighera Giurgita Gogosu
Intorsura Lipovu Macesudesuss Melinesti Ostroveni Piscuvechi Plesoi Predesti Radovan Rojiste
Salcuta Silisteacrucii Sopot Talpas Terpezita Valeastanciului Vela""".split()
NO_SYSTEM = {norm(x) for x in NO_SYSTEM}

dolj = m[m["county"] == "RO411"]
URBAN = {"Municipiul Craiova", "Municipiul Băileşti", "Oraş Filiaşi", "Municipiul Calafat",
         "Oraş Dăbuleni", "Oraş Şegarcea", "Oraş Bechet"}
for nm in dolj["LAU_NAME"]:
    if (norm(nm), "RO411") in rows or nm in URBAN or norm(nm) in NO_SYSTEM:
        continue
    add(nm, "Groundwater", "low", RURAL_Q,
        "Consiliul Județean Dolj, Raport de mediu PATJ", URL_PATJ, 2020,
        "region-wide: Dolj PATJ. The report states that the rural supply systems draw groundwater "
        "from boreholes and drains; not a commune-specific statement. The commune is one of "
        "the 69 communes with a centralized system (i.e. not among the 35 without one) in the "
        "Dolj strategy 2021-2027: " + URL_SDJ, county="RO411")

# ---------------------------------------------------------------- Gorj: DSP 2024
GJ_HEADER = {
    "Municipiul Târgu Jiu": (
        "Mixed",
        "The county report gives the large zone as „mixtă; Raul Susita Verde si Sohodol, carst "
        "Runcu si foraje Iezureni” — two rivers, the Runcu karst and the Iezureni boreholes.",
        "Two rivers and two groundwater intakes with no share; the report itself calls the zone "
        "„mixtă”."),
    "Municipiul Motru": (
        "Groundwater",
        "The county report gives the large zone as „profunzime; 15 foraje de mare adancime” "
        "(15 deep boreholes).", "Deep borehole field."),
    "Oraş Târgu Cărbuneşti": (
        "Groundwater",
        "The county report gives the large zone as „8 foraje de mare adancime” (8 deep boreholes).",
        "Deep borehole field."),
    "Oraş Bumbeşti-Jiu": (
        "Mixed",
        "The county report gives the large zone as „mixtă: Lac RASTOCI, 4 foraje Birlesti” — "
        "Lake Rastoci and 4 boreholes at Bârlești.",
        "A lake and a borehole field with no share; the report itself calls the zone „mixtă”."),
    "Oraş Tismana": (
        "Surface water",
        "The county report gives the large zone as „suprafaţă, Parau Tismana, Lac Clocotis-tunel "
        "Cioclovina” (the Tismana stream and Lake Clocotiș).", "Surface intakes."),
    "Godineşti": (
        "Surface water",
        "The county report gives the large zone as „suprafaţă, Lac TISMANA aval” (Lake Tismana, "
        "downstream).", "Surface intake."),
}
for nm, (cat, ev, note) in GJ_HEADER.items():
    add(nm, cat, "medium", ev, "DSP Gorj, Raport județean calitatea apei potabile 2024",
        URL_GJ, 2024, "Large supply zone (ZAP mare). " + note)

add("Oraş Rovinari", "", "low",
    "The county report gives the large zone as „suprafaţă, bransament conducta magistrala "
    "IZVARNA-CRAIOVA” (a connection to the Izvarna–Craiova main).",
    "DSP Gorj, Raport județean calitatea apei potabile 2024", URL_GJ, 2024,
    "The report labels it „suprafaţă”, but Izvarna is a karst spring that DSP Gorj itself calls "
    "a spring elsewhere; the kind cannot be settled from this page.",
    status="needs check")

GJ_MAP = {
    "Matasari": ("Mătăsari", "Surface water",
                 "The county report gives the zone as „profunzime/suprafață : suprafaţă, Lac "
                 "TISMANA aval” (Lake Tismana downstream).",
                 "The report first writes „profunzime/suprafață” but names the lake as the source."),
    "Urdari": ("Urdari", "Groundwater", None, None),
    "Albeni": ("Albeni", "Groundwater", None, None),
    "Stejari": ("Stejari", "Groundwater", None, None),
    "Prigoria": ("Prigoria", "Groundwater", None, None),
    "Ionesti": ("Ioneşti", "Groundwater", None, None),  # Gorj (Vâlcea has one too)
    "Balanesti Canepesti": ("Bălăneşti", "Groundwater", None, None),
    "Bengesti Ciocadia": ("Bengeşti-Ciocadia", "Groundwater", None, None),
    "Stoina": ("Stoina", "Groundwater", None, None),
    "Crasna Aninis": ("Crasna", "Surface water",
                      "The county report gives the zone as „suprafata parau Aninis -priza "
                      "tiroleza” (the Aninis stream, Tyrolean intake).", None),
    "Saulesti": ("Săuleşti", "Groundwater", None, None),
    "Aninoasa": ("Aninoasa", "Groundwater", None, None),
    "Hurezani": ("Hurezani", "Groundwater", None, None),
    "Cruset Miericeaua": ("Cruşeţ", "Groundwater", None, None),
    "Vagiulesti": ("Văgiuleşti", "Groundwater", None, None),
    "Aninoasa Costesti": ("Aninoasa", "Groundwater", None, None),
    "Logresti GA1": ("Logreşti", "Groundwater", None, None),
    "Slivilesti Miculesti": ("Slivileşti", "Groundwater", None, None),
    "Cruset Valuta": ("Cruşeţ", "Groundwater", None, None),
    "Schela Gornacel": ("Schela", "Surface water",
                        "The county report gives the zone as „suprafata paraul Vajoaia” (the "
                        "Văjoaia stream).", None),
    "Saulesti Bibesti": ("Săuleşti", "Groundwater", None, None),
    "Bustuchin Peste Apa": ("Bustuchin", "Groundwater", None, None),
    "Carbunesti Sat": ("Oraş Târgu Cărbuneşti", "Groundwater", None, None),
    "Capreni": ("Căpreni", "Groundwater", None, None),
    "Stanesti": ("Stăneşti", "Groundwater", None, None),
    "Samarinesti": ("Samarineşti", "Groundwater", None, None),
    "Cruset Maiag": ("Cruşeţ", "Groundwater", None, None),
    "Bustuchin Valea Pojarului": ("Bustuchin", "Groundwater", None, None),
    "Bustuchin Cionti Motorgi": ("Bustuchin", "Groundwater", None, None),
    "Bustuchin Zevelcesti": ("Bustuchin", "Groundwater", None, None),
    "Bustuchin Poienita": ("Bustuchin", "Groundwater", None, None),
}

# ------------------------------------------------------------ Mehedinti: DSP reports
add("Municipiul Drobeta-Turnu Severin", "Surface water", "high",
    "The 2025 county report gives the source of the two large zones as „Drobeta Turnu Severin- "
    "suprafaţă; Orsova- profunzime” (surface water for Drobeta).",
    "DSP Mehedinți, Raport județean calitatea apei potabile 2025", URL_MH25, 2025,
    "Large supply zone (ZAP mare). The 2021 county report names the source „Fluviul Dunarea” "
    "(https://www.dspmh.ro/data_files/content/raport-calitate-apa-potabila/files/"
    "raport-judetean-calitate-apa-potabila-mehedinti2021.pdf).")
add("Municipiul Orşova", "Groundwater", "high",
    "The 2025 county report gives „Orsova- profunzime” (deep groundwater); the 2021 report names "
    "the source as „izvor captat Topleţ - Bîrza”, a captured spring.",
    "DSP Mehedinți, Raport județean calitatea apei potabile 2025", URL_MH25, 2025,
    "Large supply zone (ZAP mare); the spring is groundwater.")

MH_MAP = {
    # report name -> (LAU name, kind, note)
    "Bala": ("Bala", "profunzime – put forat"),
    "Eselnita": ("Eşelniţa", "suprafaţă- paraul Eselnita"),
    "Gruia": ("Gruia", "profunzime – put forat"),
    "Prunisor": ("Prunişor", "profunzime – put forat"),
    "Butoiesti": ("Butoieşti", "profunzime – put forat"),
    "Vinatori": ("Vânători", "profunzime – put forat"),
    "Bistrita": ("Braniştea", "profunzime – put forat"),
    "Pristol": ("Pristol", "profunzime – put forat"),
    "Salcia": ("Salcia", "profunzime – put forat"),
    "Dubova": ("Dubova", "suprafaţă- parau Ponicova"),
    "Balacita": ("Bălăciţa", "profunzime – put forat"),
    "Hinova": ("Hinova", "profunzime – put forat"),
    "Jiana": ("Jiana", "profunzime – put forat"),
    "Burila Mare": ("Burila Mare", "profunzime – put forat"),
    "Danceu": ("Jiana", "profunzime – put forat"),
    "Stangaceaua": ("Stângăceaua", "profunzime – put forat"),
    "Smadovita": ("Bâcleş", "profunzime – put forat"),
    "Comanda": None,
    "Bicles": ("Bâcleş", "profunzime – put forat"),
    "Dumbrava": ("Dumbrava", "profunzime – put forat"),
    "Livezile": ("Livezile", "profunzime – put forat"),
    "Podu Grosului": ("Bâlvăneşti", "profunzime – put forat"),
    "Corlatel": ("Corlăţel", "profunzime – put forat"),
    "Jiana Veche": ("Jiana", "profunzime – put forat"),
    "Malarisca": ("Corlăţel", "profunzime – put forat"),
    "Poroinita": ("Balta", "profunzime – put forat"),
    "Cocorova": ("Broşteni", "profunzime – put forat"),
    "Floreşti": ("Floreşti", "profunzime – put forat"),
    "Brebina": None,
    "Tamna- Valea Ursului": ("Tâmna", "profunzime – put forat"),
    "Tamna -Barzuica": ("Tâmna", "profunzime – put forat"),
    "Tamna- Plopi": ("Tâmna", "profunzime – put forat"),
    "Tamna -Izvoralu": ("Tâmna", "profunzime – put forat"),
    "Gornenti": None,
    "Petra": None,
    "Vinjulet": ("Vânjuleţ", "profunzime – put forat"),
    "Corzu": ("Bâcleş", "profunzime – put forat"),
}
for k, v in MH_MAP.items():
    if v is None:
        continue
    lau, src = v
    if lau is None:
        continue

# ---------------------------------------------------------------- Valcea: county strategy
VL = [
    ("Municipiul Drăgăşani", "Groundwater", "high",
     "The county strategy describes the town's water source as „Surse subterane – există două "
     "zone de captare – Rudari și Olt ... apa este extrasă din corpul de apă subterană al "
     "râului Olt”, with 16 deep wells at Rudari and 7 at Olt.",
     "Two well fields in the Olt aquifer."),
    ("Oraş Brezoi", "Surface water", "medium",
     "The county strategy lists „Sursa Valea Satului – sursa de suprafață pârâul Valea Satului. "
     "Cele două surse, împreună cu sursa Brădișor sunt utilizate la alimentarea cu apă potabilă "
     "a orașului Brezoi.”", "Brădișor reservoir and the Valea Satului stream."),
    ("Oraş Horezu", "Surface water", "medium",
     "The county strategy: „Sursa Rimești - surse de suprafață ce asigură alimentarea orașului "
     "Horezu și a localităților limitrofe.”", "Surface intakes on the Râmești."),
    ("Oraş Băile Govora", "Surface water", "medium",
     "The county strategy: „Sursa Bârcanele – sursa de suprafață pârâul Govora asigură "
     "alimentarea localităților Băile Govora și Păușești Otăsău.”",
     "Surface intake on the Govora stream; the same paragraph also lists 3 wells."),
    ("Păuşeşti", "Surface water", "medium",
     "The county strategy: „Sursa Bârcanele – sursa de suprafață pârâul Govora asigură "
     "alimentarea localităților Băile Govora și Păușești Otăsău.”",
     "Surface intake on the Govora stream."),
    ("Oraş Bălceşti", "Groundwater", "high",
     "The county strategy: „Sursa de apă a orașului Bălcești este o zonă de captare formată "
     "din trei puțuri de la care apă subterană este pompată către Stația de tratare nr. 1” "
     "(three wells).", "Three wells."),
    ("Nicolae Bălcescu", "Groundwater", "high",
     "The county strategy: „Sursa pârâul Topolog – sursa subterană constituită din 2 drenuri "
     "amplasate în sat Predești și sat Corbi asigură alimentarea comunei Nicolae Bălcescu.”",
     "Two drains in the Topolog floodplain (groundwater)."),
    ("Vlădeşti", "Groundwater", "high",
     "The county strategy: „Sursa Vlădești ... este o captare subterană ... constituită din "
     "două drenuri și șase puțuri forate” (two drains and six boreholes).",
     "Drains and boreholes."),
    ("Buneşti", "Groundwater", "medium",
     "The county strategy lists, among the sources of APAVIL, „Sursa Bunești – sursa subterană "
     "3 puțuri.”", "Three wells."),
    ("Perişani", "Mixed", "medium",
     "The county strategy lists for Perișani „o Subterană pârâul Dosu, o Suprafață pârâul Valea "
     "Câmpului (Fata Bradului), Captare izvoare pârâul Rece I, Captare izvoare pârâul Rece II” "
     "— underground, surface and spring intakes together.",
     "Surface and underground intakes with no share."),
    ("Voineasa", "Surface water", "medium",
     "The county strategy: „Sursa Mănăileasa – sursa de suprafață pârâul Mănăileasa, alimentare "
     "comuna Voineasa.”", "Surface intake."),
    ("Bărbăteşti", "Surface water", "medium",
     "The 2024 county drinking-water report names the zone's source: „ZAP afectat: ROVL_S_001 "
     "BĂRBĂTEȘTI. Sursa de apă: suprafață - pârau Otăsău.”",
     "Surface intake on the Otăsău stream."),
    ("Glăvile", "Groundwater", "high",
     "The 2024 county drinking-water report names the zone's source: „Sursa de apă: profunzime "
     "– foraje in acvifer pârâu Pesceana.”", "Boreholes in the Pesceana aquifer."),
]
add("Municipiul Râmnicu Vâlcea", "Surface water", "high",
    "APAVIL's environmental balance for the city's water system states that the authorised "
    "volumes are „asigurate in proportie de 98% din sursa de suprafata pr. Lotru—Ac. "
    "Bradisor” (98% from the surface source Lotru–Brădișor reservoir). The county strategy "
    "adds: „Cea mai mare parte din cantitatea de apă distribuită în rețeaua municipiului "
    "Râmnicului Vâlcea provine din sursa Brădișor.”",
    "APAVIL SA, Raport la bilanțul de mediu (published by ANPM)", URL_APAVIL, 2019,
    "98% surface (Lake Brădișor on the Lotru); the rest comes from the Olănești drain at "
    "Vlădești. The county strategy: " + URL_VL)

add("Oraş Băbeni", "Surface water", "low",
    "The county strategy says the Brădișor main provides water to „localitățile situate de-a "
    "lungul magistralei (de la Brezoi până la Băbeni actualmente)”, and that Brădișor is the "
    "operator's most important source.",
    "Consiliul Județean Vâlcea, Strategia integrată de dezvoltare durabilă 2023-2030",
    URL_VL, 2023,
    "Utility-level: Băbeni is named as the downstream end of the Brădișor main, but the text "
    "does not say whether the town has another source.", county="RO415")

for nm, cat, conf, ev, note in VL:
    add(nm, cat, conf, ev, "Consiliul Județean Vâlcea, Strategia integrată de dezvoltare durabilă "
        "2023-2030" if "drinking-water report" not in ev else
        "DSP Vâlcea, Raport județean calitatea apei potabile 2024",
        URL_VL if "drinking-water report" not in ev else URL_VLDSP,
        "2023" if "drinking-water report" not in ev else "2024", note, county="RO415")

# ------------------------------------------------------------------ parsed ZAP tables
def zap_rows(path):
    out = {}
    for line in (BASE / path).read_text().splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) >= 2:
            out[parts[0].strip()] = parts[1].strip()
    return out


def kind(src):
    s = norm(src)
    if "suprafat" in s or "lac" in s or "parau" in s or "rau" in s or "dunare" in s or "fluviu" in s:
        if "profunzime" in s and "suprafat" in s:
            return "Mixed"
        return "Surface water"
    if "profunzime" in s or "foraj" in s or "put" in s or "adancime" in s or "izvor" in s:
        return "Groundwater"
    return ""


OLT_MAP = {}  # filled by name matching below
for zname, src in zap_rows("olt_zap.tsv").items():
    base = norm(re.split(r"(?i)zap", zname)[0]).rstrip("0123456789")
    OLT_MAP.setdefault(base, []).append((zname, src))

for zname, src in zap_rows("gorj_zap.tsv").items():
    v = GJ_MAP.get(zname)
    if not v:
        print("GORJ unmapped:", zname)
        continue
    lau, cat, ev, note = v
    if (norm(lau), "RO412") in rows:
        continue
    if ev is None:
        ev = f"The county report gives the source of the zone as „{src}”."
        note = "ZAP-level (supply zone) statement of the county drinking-water report."
    add(lau, cat, "medium", ev, "DSP Gorj, Raport județean calitatea apei potabile 2024",
        URL_GJ, 2024, note, county="RO412")

for zname, src in zap_rows("mh2025_zap.tsv").items():
    v = MH_MAP.get(zname)
    if not v:
        print("MH unmapped:", zname)
        continue
    lau, _ = v
    if lau is None or (norm(lau), "RO413") in rows:
        continue
    cat = "Surface water" if "suprafa" in norm(src) else "Groundwater"
    add(lau, cat, "medium",
        f"The 2025 county report gives the source of the zone as „{src}”.",
        "DSP Mehedinți, Raport județean calitatea apei potabile 2025", URL_MH25, 2025,
        "ZAP-level (supply zone) statement of the county drinking-water report.")

# unmatched report zones: Gorj / Mehedinti names that are villages, not LAU names
print("rows before Olt:", len(rows))

# Mehedinti 2023 report: communes that the 2025 report does not list. Only names that are
# exactly the LAU name are used; the 2023 report writes the kind as "suprafaţă/adâncime:
# adâncime", i.e. deep groundwater.
MH23 = {"STREHAIA": "Oraş Strehaia", "MALOVAT": "Malovăţ", "GARLA MARE": "Gârla Mare",
        "DEVESEL": "Devesel", "VRATA": "Vrata", "IZVORUL BARZII": "Izvoru Bârzii",
        "ISVERNA": "Isverna", "PUNGHINA": "Punghina", "SISESTI": "Şişeşti"}
for zname, src in zap_rows("mh2023_zap.tsv").items():
    lau = MH23.get(zname.strip(" ,").upper())
    if not lau or (norm(lau), "RO413") in rows:
        continue
    add(lau, "Groundwater", "medium",
        f"The 2023 county report gives the source of the zone as „{src}” (deep groundwater; "
        "the field is written „suprafaţă/adâncime: adâncime”).",
        "DSP Mehedinți, Raport județean calitatea apei potabile 2023", URL_MH23, 2023,
        "ZAP-level (supply zone) statement of the county drinking-water report.")

for base, lst in OLT_MAP.items():
    # match ZAP name to a LAU unit of Olt by normalised name
    hit = None
    for nm in m[m["county"] == "RO414"]["LAU_NAME"]:
        if norm(nm) == base or (base == "birza" and nm == "Bârza"):
            hit = nm
            break
    if hit is None:
        print("OLT unmapped:", base, len(lst))
        continue
    zname, src = lst[0]
    cat = "Surface water" if "suprafata" in norm(src) else "Groundwater"
    add(hit, cat, "medium",
        f"The county drinking-water report gives the source of the supply zone „{zname}” as "
        f"„{src}” ({'deep groundwater from boreholes' if cat == 'Groundwater' else 'surface water'}).",
        "DSP Olt, Raport județean calitatea apei potabile 2024", URL_OLT, 2024,
        "ZAP-level (supply zone) statement of the county drinking-water report.",
        county="RO414")


# ---------------------------------------------------- Olt: county-wide fill (low confidence)
OLT_Q = ("The Olt county master plan states: „In Judetul Olt apa bruta este, de regula captata din "
         "resurse subterane. Resursele de apa subterana ... reprezinta 100% din volumul total de "
         "apa captata.” (raw water in Olt is as a rule taken from underground; groundwater is "
         "100% of the total volume abstracted).")
for nm in m[m["county"] == "RO414"]["LAU_NAME"]:
    if (norm(nm), "RO414") in rows:
        continue
    add(nm, "Groundwater", "low", OLT_Q,
        "Consiliul Județean Olt, Master Plan județul Olt (cap. II)", URL_OLTMP, 2011,
        "region-wide: Olt master plan. The plan gives 100% of the county's abstracted raw water as "
        "groundwater; this is not a commune-specific statement.", county="RO414")


# ------------------------------------------------------------------------- write CSV
COLS = ["country", "lau_id", "municipality", "population", "current_category",
        "current_value_type", "found_category", "confidence", "evidence", "source_name",
        "source_url", "year", "status", "notes"]

mandatory = {"Municipiul Craiova", "Municipiul Râmnicu Vâlcea", "Municipiul Drobeta-Turnu Severin",
             "Municipiul Târgu Jiu", "Municipiul Slatina", "Municipiul Caracal"}
with OUT.open("w", newline="") as fh:
    w = csv.writer(fh, quoting=csv.QUOTE_MINIMAL)
    w.writerow(COLS)
    for _, r in m.iterrows():
        k = (norm(r["LAU_NAME"]), r["county"])
        d = rows.get(k)
        if d:
            w.writerow(["RO", r["LAU_ID"], r["LAU_NAME"], int(r["POP_2021"]), "", "",
                        d["category"], d["conf"], d["evidence"], d["source_name"], d["url"],
                        d["year"], d.get("status") or "found", d["notes"]])
        else:
            w.writerow(["RO", r["LAU_ID"], r["LAU_NAME"], int(r["POP_2021"]), "", "", "", "",
                        "", "", "", "", "no source found", "not searched (time box)"])
print("wrote", OUT)
