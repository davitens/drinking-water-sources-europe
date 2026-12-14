"""Twelfth follow-up pass (ro31l): the last 67 rows of RO31 (Sud-Muntenia).

Sources read in this pass (each opened and read):

  * Primăria Comunei Lerești, «Actualizare P.U.G. comuna Lerești, județul Argeș, rev. 2020»,
    «Memoriu general», §2.9.2 «Alimentarea cu apa» — the commune's captures, the adductions and
    the authorised volumes per source ("Subteran" only).
    Found through the national planning registry (datelocale.mdlpa.ro).
  * «Studiu de oportunitate pentru fundamentarea și stabilirea soluțiilor optime de delegare a
    gestiunii serviciilor de apă și apă uzată» — one per commune of the Câmpulung water zone,
    published by the Consiliul Județean Argeș (2023): cap. 3 «Descrierea sistemului de alimentare
    cu apă al comunei» and cap. 4, which quotes the 2017 county master plan's water zone.
    Read for Valea Mare Pravăț, Bughea de Jos and (through the zone list) Schitu Golești.
  * Primăria Comunei Bughea de Sus (site hosted by the Consiliul Județean Argeș), page
    «Infrastructura» — «Sursa de apă – Rezervor Oras Campulung Muscel».
  * Comuna Bujoreni (Teleorman), «Raport de mediu» of the PUG (April 2018), chapter «Sistemul de
    alimentare cu apa» — the commune has no centralised system and its households draw from dug
    wells in the phreatic aquifer. Published by the Direcția Județeană de Mediu Teleorman.
  * S.C. Ideal Real Estate S.R.L., «Raport privind impactul asupra mediului» for the fish pond at
    Singureni (Giurgiu, 2025) — the hydrogeological chapter names the aquifers as the water source
    of the zone's localities and the dug wells the inhabitants use.
  * A.D.I. Apa Dâmbovița, «Caiet de sarcini» (HC 429/26.10.2023), ART. 9 — the 67 localities the
    association's systems serve, used to document the seven Dâmbovița gaps as negatives.

Every entry is keyed by lau_id and never overwrites an existing `found` row.
Run: python3 data/search/RO_RO31/apply_ro31l.py
"""
import csv

CSV = "data/search/RO_RO31.csv"

LERESTI_PUG = ("Primăria Comunei Lerești, «Actualizare P.U.G. comuna Lerești, județul Argeș, "
               "rev. 2020» — Memoriu general, cap. 2.9.2 «Alimentarea cu apa»")
URL_LERESTI_PUG = "https://datelocale.mdlpa.ro/media/registru/24092/2_1_Memoriu_general.pdf"

STUDIU_VMP = ("Consiliul Județean Argeș, «Studiu de oportunitate pentru fundamentarea și stabilirea "
              "soluțiilor optime de delegare a gestiunii serviciilor de apă și apă uzată în comuna "
              "Valea Mare Pravăț» (aprilie 2023), cap. 3.2 și cap. 4.1")
URL_STUDIU_VMP = ("https://www.judetularges.ro/documents/193528/2017207/"
                  "Studiu+de+oportunitate+apa+si+apa+uzata_Valea+Mare+Pravat_final.pdf/"
                  "474a44b5-dd29-4d29-8520-da2baf116cff")

STUDIU_BDJ = ("Primăria Comunei Bughea de Jos, «Studiu de oportunitate pentru fundamentarea și "
              "stabilirea soluțiilor optime de delegare a gestiunii serviciilor de apă și apă uzată "
              "în comuna Bughea de Jos» (octombrie 2023), cap. 3.1")
URL_STUDIU_BDJ = ("https://www.primariabugheadejos.ro/userfiles/"
                  "Studiu%20de%20oportunitate%20apa%20si%20apa%20uzata%20Bughea%20de%20Jos%20site.pdf")

BUGHEA_SUS = ("Primăria Comunei Bughea de Sus (site hosted by Consiliul Județean Argeș), "
              "pagina «Infrastructura»")
URL_BUGHEA_SUS = "https://www.cjarges.ro/web/bughea-de-sus/infrastructura"

BUJORENI_PUG = ("Comuna Bujoreni, «Raport de mediu» al actualizării PUG (aprilie 2018), capitolul "
                "«Sistemul de alimentare cu apa» (publicat de Direcția Județeană de Mediu Teleorman)")
URL_BUJORENI_PUG = "https://anmap.gov.ro/documents/27905/37801345/raport+de+mediu.pdf"

SINGURENI_RIM = ("S.C. Ideal Real Estate S.R.L., «Raport privind impactul asupra mediului» pentru "
                 "«Amenajare bazin piscicol realizat prin exploatarea agregatelor minerale în loc. "
                 "Singureni, jud. Giurgiu» (publicat de Direcția Județeană de Mediu Giurgiu, 2025)")
URL_SINGURENI_RIM = ("https://djmgr.anmap.gov.ro/wp-content/uploads/sites/36/2025/11/"
                     "RIM-Singureni-GR.pdf")

HC429 = ("A.D.I. Apa Dâmbovița, «Caiet de sarcini actualizat al serviciului de alimentare cu apă "
         "și de canalizare județul Dâmbovița» (anexă la Hotărârea nr. 429/26.10.2023)")
URL_HC429 = ("https://www.adiapadb.ro/public/upload/manager/files/"
             "Hotarare%20nr_%20429%20din%2026_10_2023.pdf")


def row(lau, cat, conf, ev, notes, src, url, year, status="found", wb=""):
    return dict(lau_id=lau, cat=cat, conf=conf, ev=ev, notes=notes, src=src, url=url,
                year=year, status=status, wb=wb)


ROWS = [
    # ===== Argeș: commune PUG names its own boreholes and their volumes =====
    row("16908", "Groundwater", "high",
        "§2.9.2 «Alimentarea cu apa» gives the commune's captures one by one: «Captarea din subteran "
        "Leresti — Este constituita din 3 foraje care asigura necesarul de apa pentru Leresti si Voinesti "
        "prin intermediul retelei noi de distribute» (F1–F3, 16–19 m, 225 mm casing), and «Captarea din "
        "subteran Leresti-Pojorata», whose «Forajul P4 asigura necesarul de apa pentru Pojorata». The "
        "authorised-volumes table lists the commune's intake under «Subteran» only: «Total 1097 (12,7)» "
        "mc/day, «Leresti-Pojorata 734 (8,5)» and «Leresti 363 (4,2)». Drilled wells = Groundwater.",
        "Replaces a time-box gap. The third capture on the commune's territory, «Magura-Leresti», is "
        "«sursa de rezerva» and «in prezent … in conservare» (7 wells without pumps), so it does not count. "
        "The Voinești surface capture of the same chapter feeds the Câmpulung treatment plant, not this "
        "commune's network: the distribution text runs «sursa forajul P4 Pojorata a comunei Leresti» and "
        "«sursa Leresti a comunei Leresti». Operator: S.C. EDILUL CGA S.A. Câmpulung.",
        LERESTI_PUG, URL_LERESTI_PUG, "2020"),
    # ===== Argeș: the Câmpulung zone's water, from the commune's own page =====
    row("20063", "Surface water", "low",
        "The commune's infrastructure page describes its system: «În prezent Comuna Bughea de Sus dispune "
        "de un sistem centralizat de alimentare cu apă constituit din: Sursa de apă – Rezervor Oras "
        "Campulung Muscel. Conductă aducţiune L = 1516 m; Conducta distributie L= 20170 m», with one "
        "reservoir and 724 subscribed households. The commune is therefore supplied from the Câmpulung "
        "zone, for which the municipality states that «un procent de peste 80% din volumul de apă captat "
        "de stația de tratare a municipiului Câmpulung este asigurat din Râul Târgului» (HCL 141/2017).",
        "Replaces a time-box gap. Utility-level: the only source the commune names is the Câmpulung "
        "reservoir; the >80% figure is the Câmpulung municipality's for the plant that feeds it, and the "
        "county master plan also lists six boreholes for that zone. A commune-level intake would replace "
        "this row.",
        BUGHEA_SUS, URL_BUGHEA_SUS, "undated", wb="Râul Târgului"),
    # ===== Argeș: on the Câmpulung zonal system by the county master plan =====
    row("18670", "Surface water", "low",
        "The study quotes the county master plan: «Zona de alimentare cu apă Câmpulung conform Master "
        "Planului cuprinde municipiul Câmpulung-Muscel şi comunele Schitu-Goleşti, Lereşti, Valea Mare "
        "Pravăţ, Bughea de Sus şi Bughea de Jos», and one of the two options is judged on «necesitatea "
        "reabilitării conductelor de aducțiune care face legătura cu localitatea Schitu Goleşti (L = 10 "
        "km)» — an existing adduction to the commune. The zone's plant takes «peste 80% din volumul de apă "
        "captat … din Râul Târgului» (Primăria Câmpulung, HCL 141/2017).",
        "Replaces a time-box gap. Utility-level: a zonal statement, not a commune intake. The master plan "
        "gives the Câmpulung system surface sources (the Voinești gallery, Polder Pojorâta) and six "
        "boreholes; the majority figure is the municipality's for the treatment plant. low.",
        STUDIU_VMP, URL_STUDIU_VMP, "2023", wb="Râul Târgului"),
    # ===== Teleorman: PUG report says the households use dug wells =====
    row("152270", "Groundwater", "medium",
        "The PUG environmental report's chapter «Sistemul de alimentare cu apa» states: «Comuna Bujoreni "
        "nu beneficiaza de alimentare cu apa potabila in sistem centralizat. Gospodariile utilizeaza "
        "sisteme individuale de alimentare cu apa. Sursa de apa este reprezentata de fantani/ puturi "
        "sapate in acviferul freatic (de mica adancime)», and «Toate sursele proprii de alimentare cu apa "
        "sunt exploatate in sistem neorganizat». Dug wells in the phreatic aquifer = Groundwater.",
        "Replaces a time-box gap. The commune has no centralised system, so the households' dug wells are "
        "its drinking-water source — the same rule already applied in this file to Ciocănești, Văcărești, "
        "Butimanu, Cornățelu (Dâmbovița) and the twelve Prahova UATs «aprovizionate exclusiv din surse "
        "locale». The borehole system proposed by the commune's 2024 water project is not counted (a "
        "project is not a source). Document dated aprilie 2018.",
        BUJORENI_PUG, URL_BUJORENI_PUG, "2018"),
    # ===== Giurgiu: the zone's aquifers, from the fish-pond EIA =====
    row("105106", "Groundwater", "low",
        "The report's hydrogeological chapter states that «Acviferul freatic si de medie adancime "
        "constituie surse de alimentare cu apa pentru localitatile si unele obiective economice din "
        "zona», and that «in cazurile in care pentru alimentare, localnicii folosesc fantani care de regula "
        "deschid primul strat freatic». Wells in the phreatic aquifer = Groundwater.",
        "Replaces a documented negative with a low, area-level row: the county's 2019 inventory records no "
        "centralised system for Singureni, so the inhabitants' own wells are the commune's source, but the "
        "statement is about the Neajlov valley in an EIA for a fish pond, not a commune register. Replace "
        "it with a commune permit or PUG when one is published.",
        SINGURENI_RIM, URL_SINGURENI_RIM, "2025"),
    # ===== Argeș: two kinds named, no share =====
    row("13524", None, "low",
        "§3.2 «Sistemul de alimentare cu apă al comunei Valea Mare Pravăț» opens with «Comuna Valea Mare "
        "Pravăț este alimentată cu apă din surse de apă de adâncime și de suprafață» and then describes the "
        "«Captarea din subteran Izvorul Topliţa» (a karst spring above the Argeșel, 20 l/s) and the "
        "«Captarea de suprafaţă Voineşti»; the commune's need «este asigurat din Staţia de Tratare Calea "
        "Pietroasă», whose adduction comes from the Voinești surface capture.",
        "needs check: both kinds are named without a share. The Toplița spring now feeds S.C. HOLCIM's "
        "cement plant, while the potable demand is stated to come from the Calea Pietroasă plant, but the "
        "document calls the commune's supply both deep and surface in the same sentence, so neither kind "
        "reaches the majority the rules need.",
        STUDIU_VMP, URL_STUDIU_VMP, "2023", status="needs check"),
    # ===== Argeș: own spring plus the Câmpulung network, no share =====
    row("14922", None, "low",
        "§3.1 «Sistemul de alimentare cu apă al comunei Bughea de Jos» reads «Captarea apei se realizează "
        "din sursa subterană Mlăci-Bughea de Jos, din drenul Valea Măcelarului. Captarea este un izvor de "
        "coastă … situat în partea vestică a cătunului Mlăci», while the distribution text says «Necesarul "
        "de apă este asigurat din rezervorul Grui-Măgura» and that the Calea Pietroasă plant «alimentează "
        "municipiul Câmpulung și comunele limitrofe, inclusiv comuna Bughea de Jos».",
        "needs check: two sources — the commune's own Mlăci coastal spring and drain, and the Câmpulung "
        "network — with no share between them. The same study says a reservoir project under way will "
        "leave the commune «numai din surse proprii», which would then make it groundwater.",
        STUDIU_BDJ, URL_STUDIU_BDJ, "2023", status="needs check"),
]

# The seven Dâmbovița gaps: the association's current register of the systems it delegates does
# not include them. Appended to the existing notes, never replacing them.
DAMBOVITA_NOTE = (
    " The association's current register of the systems it delegates (caiet de sarcini, HC "
    "429/26.10.2023, ART. 9, " + URL_HC429 + ") lists the 67 localities those systems serve and this "
    "commune is not among them, which confirms that it has no system in the ADI's operation."
)

NOTES_ONLY = {lau: DAMBOVITA_NOTE for lau in
              ("105534",   # Tărtăşeşti
               "68716",    # Runcu
               "68976",    # Ulieşti
               "68789",    # Sălcioara
               "179711",   # Vlădeni
               "179908",   # Pietrari
               "68565")}   # Pucheni


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    fields = list(rows[0].keys())
    index = {r["lau_id"]: r for r in rows}
    changed, skipped, noted = [], [], []
    for spec in ROWS:
        r = index.get(spec["lau_id"])
        if r is None:
            skipped.append((spec["lau_id"], "no such lau_id"))
            continue
        if r["status"] == "found":
            skipped.append((r["municipality"], "already found"))
            continue
        r["found_category"] = spec["cat"] or ""
        r["confidence"] = spec["conf"]
        r["evidence"] = spec["ev"]
        r["source_name"] = spec["src"]
        r["source_url"] = spec["url"]
        r["year"] = spec["year"]
        r["status"] = spec["status"]
        r["notes"] = spec["notes"]
        r["water_body"] = spec["wb"]
        r["water_body_lat"] = ""
        r["water_body_lon"] = ""
        changed.append((r["municipality"], r["population"], spec["status"]))
    for lau, note in NOTES_ONLY.items():
        r = index.get(lau)
        if r is None or r["status"] == "found":
            skipped.append((lau, "no such lau_id or already found"))
            continue
        if note.strip() in (r["notes"] or ""):
            skipped.append((r["municipality"], "note already there"))
            continue
        r["notes"] = (r["notes"] or "").rstrip() + note
        noted.append(r["municipality"])
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print("changed:", len(changed))
    tot = 0
    for name, pop, status in changed:
        print("  ", name, pop, status)
        tot += int(float(pop or 0))
    print("people:", tot)
    print("notes updated:", noted)
    print("skipped:", skipped)


if __name__ == "__main__":
    main()
