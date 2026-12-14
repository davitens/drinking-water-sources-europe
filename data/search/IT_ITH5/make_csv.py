#!/usr/bin/env python3
"""Build data/search/IT_ITH5.csv (Emilia-Romagna, NUTS 2 ITH5) from
data/search/IT_ITH5/municipalities.csv.

Every row rests on a documented statement about the water *supplied* in the
sub-ambito (ATO) or by the operator (gestore) that serves the comune. No
per-comune source register for drinking water exists in Emilia-Romagna as far
as this search reached, so nearly every row is utility/ATO level with
confidence=low (see IT_ITH5_README.md).

Run from the repository root:  python data/search/IT_ITH5/make_csv.py
"""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
MUNI = BASE / "municipalities.csv"
OUT = BASE.parent / "IT_ITH5.csv"

COLS = ["country", "lau_id", "municipality", "population", "current_category",
        "current_value_type", "found_category", "confidence", "evidence",
        "source_name", "source_url", "year", "status", "notes"]

# --------------------------------------------------------------------------
# One profile per documented statement.  'notes' is a format string that may
# take {gestore}.
# --------------------------------------------------------------------------
P = {}

P["PC"] = dict(
    found_category="Groundwater", confidence="low",
    evidence=(
        "The Piano d'Ambito for the Piacenza sub-ambito reports that of the more than 34 million m3 "
        "abstracted for drinking water in 2012, 83% came from the aquifer, 8% from surface water and 9% from "
        "springs [\"l'83% da falda ... l'8% da acque superficiali ... e il 9% da sorgenti\"], and that intakes "
        "in the plain are \"almost exclusively from the aquifer (93%)\". Springs count as groundwater, so about "
        "92% of the drinking water abstracted in the sub-ambito is groundwater."
    ),
    source_name="ATERSIR — Piano d'Ambito del SII, Sub Ambito Piacenza (Parte A, revisione 2021)",
    source_url="https://atersir.it/sites/default/files/2024-05/ALLEGATO%201_PDA_AGGIORNATO_PC_compressed.pdf",
    year="2021",
    notes=("ATO-level, utility-level: the shares are for the whole Piacenza sub-ambito (ATO 1), whose "
           "gestore unico is IRETI (Iren); they are not a measurement for this comune. Data year 2012."),
)

P["PR"] = dict(
    found_category="Groundwater", confidence="low",
    evidence=(
        "The Piano d'Ambito for the Parma sub-ambito reports that in 2014 the comuni managed by IRETI "
        "abstracted about 40.8 million m3 for drinking water, 92% from the aquifer, 5% from surface water and "
        "3% from springs [\"di cui il 92% da falda ... il 5% da acque superficiali ... e il 3% da sorgenti\"]. "
        "It adds that Emiliambiente \"draws almost exclusively from the aquifer (wells)\" in the low plain and "
        "that in the Montagna 2000 comuni 3,165,570 m3 came from springs, 1,075,030 m3 from surface water and "
        "40,200 m3 from wells. Springs count as groundwater: about 94% of the sub-ambito's drinking water is "
        "groundwater."
    ),
    source_name="ATERSIR — Piano d'Ambito del SII, Sub Ambito Parma (Aggiornamento 2019, Parte A)",
    source_url="https://atersir.it/sites/default/files/2024-04/PDA%20Parma.pdf",
    year="2019",
    notes=("ATO-level, utility-level: the shares are for the whole Parma sub-ambito (ATO 2) and its three "
           "gestori (IRETI 18 comuni, Emiliambiente 11, Montagna 2000 14); they are not a measurement for this "
           "comune. Data year 2014."),
)

P["RE"] = dict(
    found_category="Groundwater", confidence="low",
    evidence=(
        "The Piano d'Ambito for the Reggio Emilia sub-ambito states that \"groundwater is used as the main "
        "supply source: through wells in the plain and low hills, from which about 81% of the water used is "
        "drawn (about 38 million m3/yr), and springs in the high hills and mountains, about 8% (about 3.8 "
        "million m3/yr)\" [\"principalmente le acque sotterranee ... circa l'81% ... e sorgenti ... circa l'8%\"]. "
        "Surface diversions are about 11% and limited to two intakes, the Enza at Cerezzola and the Riarbero. "
        "Springs count as groundwater: about 89% is groundwater."
    ),
    source_name="ATERSIR — Piano d'Ambito del SII, Sub Ambito Reggio Emilia (Parte A, maggio 2019)",
    source_url="https://atersir.it/sites/default/files/2024-04/PDA_REGGIO%20EMILIA.pdf",
    year="2019",
    notes=("ATO-level, utility-level: the shares are for the whole Reggio Emilia sub-ambito (ATO 3), managed "
           "by IRETI (Iren) when the plan was written and by ARCA since 2024; they are not a measurement for "
           "this comune. Data years 2009-2013."),
)

P["MO"] = dict(
    found_category="Groundwater", confidence="low",
    evidence=(
        "The Piano d'Ambito of ATO 4 Modena states that in the plain \"the main supply sources are aquifer "
        "intakes, while in the mountain mountain springs are mainly used\" [\"le fonti di approvvigionamento "
        "principali sono rappresentate da captazioni da falda mentre per la montagna sono sfruttate in "
        "prevalenza sorgenti montane\"]. The plan also describes the supply systems of the mountain and the "
        "plain separately, \"with their supply sources respectively springs and aquifer well fields\" [\"con "
        "relative fonti di approvvigionamento rispettivamente sorgenti e pozzi acquedottistici captanti la "
        "falda\"]."
    ),
    source_name="ATERSIR — Piano d'Ambito del SII, ATO 4 Modena (Allegato 5, analisi dello stato attuale)",
    source_url="https://atersir.it/sites/default/files/2024-04/Allegato_5.pdf",
    year="undated",
    notes=("ATO/utility-level: plain comuni are supplied from well fields, mountain comuni mainly from springs; "
           "both are groundwater. Operator of this comune: {gestore}. The plan gives no per-comune share."),
)

P["FE_HERA"] = dict(
    found_category="Surface water", confidence="low",
    evidence=(
        "Hera's manager for the Ferrara water service describes the Ferrara network as \"a sea of water that "
        "comes almost exclusively from the Po\", with \"the demand of the whole network guaranteed for 85% by "
        "the Pontelagoscuro treatment plant, 12% by the Stellata plant (Bondeno) and 3% by other sources\" "
        "[\"Un mare d'acqua che arriva quasi esclusivamente dal Po ... il fabbisogno dell'intera rete è garantito "
        "per l'85% dalla centrale di potabilizzazione di Pontelagoscuro. Il 12% dall'impianto di Stellata "
        "(Bondeno) e il 3% da altre fonti\"]."
    ),
    source_name="Il Resto del Carlino, Ferrara — interview with Marcello Zanella, Hera SII Ferrara (31/07/2026)",
    source_url="https://www.ilrestodelcarlino.it/ferrara/cronaca/zattera-contro-la-siccita-piattaforma-274f1764",
    year="2026",
    notes=("Utility-level: Hera's statement covers the Ferrara aqueduct, which it runs in 10 comuni of the "
           "province; it is not a measurement for this comune."),
)

P["FE_CADF"] = dict(
    found_category="Mixed", confidence="low",
    evidence=(
        "CADF, which runs the service in 11 comuni of the low Ferrarese, states that \"the water distributed is "
        "obtained for 49% by treating deep groundwater abstracted at Ro and for 51% by treating surface water "
        "taken from the river Po at Serravalle\" [\"L'acqua distribuita è ottenuta per il 49% potabilizzando "
        "acqua di falda profonda prelevata a Ro e per il 51% potabilizzando acqua di superficie prelevate dal "
        "fiume Po a Serravalle\"]."
    ),
    source_name="C.A.D.F. S.p.A. — Il territorio",
    source_url="https://www.cadf.it/il-territorio",
    year="2025",
    notes=("Utility-level: the split is for CADF's two plants (Ro wells, Serravalle on the Po), not for this "
           "comune. The 51/49 split is within a point of half, so no kind is above 50%: Mixed. CADF's 2025 "
           "integrated report gives the reverse figure (53% deep aquifer, 47% surface)."),
)

P["BO"] = dict(
    found_category="Groundwater", confidence="low",
    evidence=(
        "The Piano d'Ambito of the former ATO 5 Bologna reports for 2006, on about 106 million m3 put into the "
        "network, \"surface-water abstraction 39 (36%), spring abstraction 5 (5%), aquifer abstraction 58 "
        "(55%), water bought wholesale 4 (4%)\" [\"prelievo da acque superficiali 39 ... prelievo da sorgenti 5 "
        "... prelievo da falda 58\"]."
    ),
    source_name="Agenzia d'Ambito ATO 5 Bologna — Piano d'Ambito del SII, Relazione tecnica (2008)",
    source_url="https://atersir.it/sites/default/files/2024-04/1-Relazione%20PdA.pdf",
    year="2008",
    notes=("ATO-level, utility-level: the shares are for the whole former ATO 5 (Hera serves 53 of the 55 "
           "comuni); they are not a measurement for this comune. Data year 2006. Groundwater (wells + springs) "
           "is 60% of the volume, but the surface share has grown since (see the README)."),
)

P["BOLOGNA"] = dict(
    found_category="Mixed", confidence="medium",
    evidence=(
        "The Comune di Bologna's own water guide says the city's water \"comes for about 50% from the deep "
        "aquifer\" [\"Proviene per circa un 50 % dalla falda profonda\"] and that \"a measured mix of deep-aquifer "
        "water and surface water feeds the city aqueduct\" [\"Un dosato mix di acqua di falde profonde e acque di "
        "superficie alimentano l'acquedotto cittadino\"], the surface part coming from the Val di Setta plant on "
        "the Reno and Setta."
    ),
    source_name="Comune di Bologna — L'acqua di Bologna (guida alla qualità dell'acqua)",
    source_url="https://www.comune.bologna.it/myportal/C_A944/api/content/download?id=65eabfdf01e00400990e4b11",
    year="2023",
    notes=("City-level: the guide describes the aqueduct of the city of Bologna; no kind is above 50%, so "
           "Mixed."),
)

P["BO_SORGEA"] = dict(
    found_category="Groundwater", confidence="low",
    evidence=(
        "The Emilia-Romagna regional water balance lists the Sorgea operator's drinking-water abstraction points "
        "as \"Sorgea 11\" plain wells and no spring and no mountain well [Tabella 4.2: \"Sorgea 11 pozzi\"]; the "
        "register records 11 groundwater points for this operator, all in the plain aquifer."
    ),
    source_name="Regione Emilia-Romagna — Bilanci idrici anno 2021, Allegato 2.1 (Tabella 4.2)",
    source_url=("https://ambiente.regione.emilia-romagna.it/it/acque/consultazione/norme/normativa-regionale/"
                "attuazione-della-direttiva-2000-60-ce-contributo-della-regione-emilia-romagna-ai-fini-"
                "dellaggiornamento-del-quadro-conoscitivo-di-riferimento-per-il-riesame-dei-piani-di-gestione-"
                "distrettuali-2021-2027/allegato2-1-aggiornamento-dati-esigenze-consumi-dispon-idriche_d.pdf/"
                "@@download/file/Allegato2.1%20Aggiornamento%20dati%20esigenze%20consumi%20%20dispon%20idriche_D.pdf"),
    year="2021",
    notes=("Utility-level: Sorgeaqua holds the Bologna sub-ambito of Crevalcore and Sant'Agata Bolognese "
           "(ATERISIR); the register lists only its 11 plain wells, not a measurement for these comuni."),
)

P["RA"] = dict(
    found_category="Surface water", confidence="low",
    evidence=(
        "Romagna Acque — Società delle Fonti, the wholesale supplier of the Ravenna water sources, describes the "
        "Ravenna plants: the water treated at the NIP \"comes mainly from the Lamone river (integrated, in "
        "particularly dry periods, by the Reno) and from the CER, the Emiliano-Romagnolo canal\" [\"Le acque "
        "trattate dal NIP provengono prevalentemente dal fiume Lamone (integrato, in periodi particolarmente "
        "siccitosi, dal Reno) e dal CER\"], and the Standiana plant treats water from the Canale Emiliano "
        "Romagnolo; \"a not particularly significant source is given by some wells near Cotignola\"."
    ),
    source_name="Romagna Acque — Società delle Fonti S.p.A., Fonti idriche: Ravenna",
    source_url="https://www.romagnacque.it/fonti-idriche/ravenna/",
    year="2026",
    notes=("Utility-level: Romagna Acque's own delivery table for May 2024 gives 49.47% of the Ravenna volume "
           "from the Ridracoli reservoir and 50.53% from local sources, which for Ravenna are the Lamone, the "
           "Reno and the Emiliano-Romagnolo canal (https://www.romagnacque.it/acqua/distribuzione/); the few "
           "Lugo and Cotignola wells are marginal. Not a measurement for this comune."),
)

P["FC"] = dict(
    found_category="Surface water", confidence="low",
    evidence=(
        "Romagna Acque — Società delle Fonti, the wholesale supplier of the Forlì-Cesena water sources, reports "
        "that in May 2024 it delivered 3,050,985 m3 to the province, of which 2,634,045 m3 (86.33%) from the "
        "Ridracoli reservoir and 416,940 m3 (13.67%) from local sources [\"Fornitura Ridracoli 2.634.045 (mc) "
        "86,33 (%)\"]. Ridracoli is an artificial reservoir on the Bidente river."
    ),
    source_name="Romagna Acque — Società delle Fonti S.p.A., Acqua: distribuzione (forniture usi civili)",
    source_url="https://www.romagnacque.it/acqua/distribuzione/",
    year="2024",
    notes=("Utility-level, province-level: the share is for the whole province of Forlì-Cesena, which Hera "
           "distributes; it is not a measurement for this comune."),
)

P["RN"] = dict(
    found_category="Surface water", confidence="low",
    evidence=(
        "Romagna Acque — Società delle Fonti, the wholesale supplier of the Rimini water sources, reports that "
        "in May 2024 it delivered 2,803,008 m3 to the province, of which 1,575,333 m3 (56.20%) from the "
        "Ridracoli reservoir and 1,227,675 m3 (43.80%) from local sources [\"Fornitura Ridracoli 1.575.333 (mc) "
        "56,20 (%)\"]. Ridracoli is an artificial reservoir on the Bidente river; the local sources are the "
        "Marecchia and Conca well fields."
    ),
    source_name="Romagna Acque — Società delle Fonti S.p.A., Acqua: distribuzione (forniture usi civili)",
    source_url="https://www.romagnacque.it/acqua/distribuzione/",
    year="2024",
    notes=("Utility-level, province-level: the reservoir share is above half of the wholesale deliveries to the "
           "province, so Surface water; 43.8% of the volume comes from local sources, largely the Marecchia and "
           "Conca well fields, so the margin is thin. Not a measurement for this comune. The 7 comuni of the "
           "Alta Valmarecchia have their own sources and are in separate rows."),
)

P["RN_VALMA"] = dict(
    found_category="Groundwater", confidence="low",
    evidence=(
        "The Rimini sub-ambito plan describes the water sources inside the ambit as \"diversions of different "
        "kinds located in the territories of the Alta Valmarecchia that fall among those entrusted to the "
        "operator of the integrated water service\" [\"derivazioni di differenti tipologie ubicate presso i "
        "territori dell'Alta Valmarecchia che rientrano tra quelle affidate al gestore del servizio idrico "
        "integrato\"], and lists them: sub-riverbed wells with 0.89 million m3/yr of concession, springs with "
        "1.29 million m3/yr, and surface diversions from the Torrente Senatello which \"supply about one third of "
        "the abstracted volume\" [\"forniscono circa un terzo del volume prelevato\"]. Springs and sub-riverbed "
        "wells are therefore about two thirds of the volume."
    ),
    source_name="ATERSIR — Piano d'Ambito del SII, Sub Ambito Rimini (Parte A, §I.3.4)",
    source_url="https://www.atersir.it/sites/default/files/2024-05/atti-documenti/PA_PARTE%20A-I.pdf",
    year="2015",
    notes=("Utility-level: the register is for the Alta Valmarecchia sources of the Rimini sub-ambito (data "
           "2015, source Hera); it is not a measurement for this comune. The sub-riverbed wells are not claimed "
           "as Bank filtration because the source does not use that term."),
)

# --------------------------------------------------------------------------
# Assignment of comuni (LAU 2021 names) to a profile.
# --------------------------------------------------------------------------
MO_HERA = """Castelfranco Emilia|Castelnuovo Rangone|Castelvetro di Modena|Fanano|Fiorano Modenese|Fiumalbo|
Formigine|Frassinoro|Guiglia|Lama Mocogno|Maranello|Marano sul Panaro|Modena|Montecreto|Montefiorino|Montese|
Palagano|Pavullo nel Frignano|Pievepelago|Polinago|Prignano sulla Secchia|San Cesario sul Panaro|Sassuolo|
Savignano sul Panaro|Serramazzoni|Sestola|Spilamberto|Vignola|Zocca"""
MO_SORGEA = "Finale Emilia|Nonantola|Ravarino"
MO_RIOLUNATO = "Riolunato"
BO_SORGEA = "Crevalcore|Sant'Agata Bolognese"
FE_HERA = "Argenta|Bondeno|Cento|Ferrara|Masi Torello|Poggio Renatico|Portomaggiore|Terre del Reno|Vigarano Mainarda|Voghiera"
RN_VALMA = "Casteldelci|Maiolo|Novafeltria|Pennabilli|San Leo|Sant'Agata Feltria|Talamello"

BY_NAME = {}
for name in MO_HERA.replace("\n", "").split("|"):
    BY_NAME[("036", name.strip())] = ("MO", "HERAcquaModena (Hera group)")
for name in MO_SORGEA.split("|"):
    BY_NAME[("036", name.strip())] = ("MO", "Sorgeaqua")
BY_NAME[("036", "Riolunato")] = ("MO", "Comune di Riolunato (gestione in economia)")
for name in BO_SORGEA.split("|"):
    BY_NAME[("037", name.strip())] = ("BO_SORGEA", None)
for name in FE_HERA.split("|"):
    BY_NAME[("038", name.strip())] = ("FE_HERA", None)
for name in RN_VALMA.split("|"):
    BY_NAME[("099", name.strip())] = ("RN_VALMA", None)

PROV_DEFAULT = {"033": "PC", "034": "PR", "035": "RE", "036": "MO",
                "038": "FE_CADF", "037": "BO", "039": "RA", "040": "FC", "099": "RN"}
# 036: everything not listed above is Aimag
# 037: BOLOGNA city is its own profile
BY_NAME[("037", "Bologna")] = ("BOLOGNA", None)

rows = []
with MUNI.open() as f:
    for m in csv.DictReader(f):
        lau = m["LAU_ID"]
        prov = lau[:3]
        name = m["LAU_NAME"]
        key = (prov, name)
        if key in BY_NAME:
            prof, gestore = BY_NAME[key]
        else:
            prof, gestore = PROV_DEFAULT[prov], None
            if prov == "036":
                prof, gestore = "MO", "Aimag"
        p = P[prof]
        notes = p["notes"]
        if "{gestore}" in notes:
            notes = notes.format(gestore=gestore)
        rows.append({
            "country": "IT",
            "lau_id": lau,
            "municipality": name,
            "population": m["POP_2021"].split(".")[0],
            "current_category": "",
            "current_value_type": "",
            "found_category": p["found_category"],
            "confidence": p["confidence"],
            "evidence": p["evidence"],
            "source_name": p["source_name"],
            "source_url": p["source_url"],
            "year": p["year"],
            "status": "found",
            "notes": notes,
        })

rows.sort(key=lambda r: r["lau_id"])
with OUT.open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
print(f"wrote {OUT} with {len(rows)} rows")
