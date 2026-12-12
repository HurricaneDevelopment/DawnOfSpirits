"""A fókuszok szöveges hatásának automatikus alkalmazása (a gyakori minták). A többi 'különleges hatás' lesz."""
import re
import adat as A

TIPUS = "gyalogság|harckocsi|repülő|romboló|tengeralattjáró|csatahajó|szállító"
TIP_TOBBES = {"gyalogságod": "gyalogság", "gyalogság": "gyalogság", "harckocsik": "harckocsi", "harckocsi": "harckocsi",
              "repülők": "repülő", "repülő": "repülő", "hajók": None, "hajóid": None, "romboló": "romboló",
              "tengeralattjáró": "tengeralattjáró", "csatahajó": "csatahajó", "védőid": None}


def hely_a_szovegben(szoveg, kod, j):
    """Kikeresi a szövegben említett területet (pl. 'Berlinbe', 'Narvikban'); ha nincs, a főváros."""
    for ter in sorted(A.T, key=len, reverse=True):
        alap = ter.rstrip(".")
        if alap[:-1] in szoveg and len(alap) > 3:
            return ter
    fov = [t for t, v in A.T.items() if v[2] == kod and "c" in v[3]]
    sajat = [t for t in j.tulaj if j.tulaj[t] == kod]
    return fov[0] if fov and j.tulaj[fov[0]] == kod else (sajat[0] if sajat else None)


def alkalmaz(j, kod, fokusz):
    """Végrehajtja a fókusz hatását. Visszaad: (automatikus?, leírás)."""
    nev, ar, h, kor = fokusz
    o = j.orsz[kod]
    tett = []
    # félévi pénz / olaj
    for n in re.findall(r"\+(\d+) 💰 félévente", h):
        o["extra_penz"] += int(n); tett.append(f"+{n} 💰 félévente")
    for n in re.findall(r"\+(\d+) 🛢️ félévente", h):
        o["extra_olaj"] += int(n); tett.append(f"+{n} 🛢️ félévente")
    # egyszeri pénz / olaj
    m = re.search(r"[Ee]gyszer \+(\d+) 💰", h)
    if m: o["penz"] += int(m.group(1)); tett.append(f"+{m.group(1)} 💰")
    m = re.search(r"[Ee]gyszer −(\d+) 💰", h)
    if m: o["penz"] = max(0, o["penz"] - int(m.group(1))); tett.append(f"−{m.group(1)} 💰")
    m = re.search(r"[Ee]gyszer \+(\d+) 🛢️", h)
    if m: o["olaj"] += int(m.group(1)); tett.append(f"+{m.group(1)} 🛢️")
    # ingyen egységek
    for db, tipus in re.findall(r"(\d+) ingyen (" + TIPUS + ")", h):
        if "Ha " in h[:4]: break                                      # feltételes: különleges
        ter = hely_a_szovegben(h, kod, j)
        if A.EGYSEG[tipus][6] == "t":
            tengerek = [s for s in A.SZOMSZED.get(ter, []) if s in A.TENGER] if ter else []
            ter = next((s for s in A.S if s.split("-")[0] in h), tengerek[0] if tengerek else None)
        if ter:
            d = j.egy(ter, kod); d[tipus] = d.get(tipus, 0) + int(db); tett.append(f"{db} {tipus} ide: {ter}")
    m = re.search(r"[Ii]ngyen erőd", h)
    if m and not h.startswith("Ha "):
        ter = hely_a_szovegben(h, kod, j)
        if ter: d = j.egy(ter, kod); d["erőd"] = d.get("erőd", 0) + 1; tett.append(f"erőd ide: {ter}")
    # olcsóbb egységek
    for mm in re.finditer(r"(?:Minden |A |a )(" + TIPUS + r"|hajó|egység)\w*[^.]*?(\d) 💰-tal olcsóbb", h):
        t, n = mm.group(1), int(mm.group(2))
        cel = [t] if t in A.EGYSEG else (["romboló", "tengeralattjáró", "csatahajó", "szállító"] if t == "hajó" else list(A.EGYSEG))
        for x in cel: o["olcsobb"][x] = o["olcsobb"].get(x, 0) + n
        tett.append(f"{t} {n} 💰-tal olcsóbb")
    if re.search(r"fókuszok 1 💰-tal olcsóbbak", h):
        o["mod"]["fokusz_olcsobb"] = o["mod"].get("fokusz_olcsobb", 0) + 1; tett.append("a fókuszok 1 💰-tal olcsóbbak")
    if re.search(r"gyár\w* 1 egységgel többet", h):
        o["mod"]["gyar_plusz"] = o["mod"].get("gyar_plusz", 0) + 1; tett.append("a gyárak +1 egységet tehetnek le")
    # harci módosítók: „A gyalogság támadása 2 az első csatakörben”, „A repülők védekezése 3”
    for mm in re.finditer(r"(gyalogság|harckocsi\w*|repülő\w*|hajó\w*)\w* (támadása|védekezése) (\d)( az első csatakörben)?", h):
        t = mm.group(1)
        t = "gyalogság" if t.startswith("gyalog") else "harckocsi" if t.startswith("harckocsi") else "repülő" if t.startswith("repülő") else None
        if not t or re.search(r"\bban\b|ben\b|Télen|ellen", h[:mm.start()] + h[mm.end():mm.end() + 25]):
            continue                                                  # helyhez / helyzethez kötött: különleges
        alap = A.EGYSEG[t][0 if mm.group(2) == "támadása" else 1]
        kulcs = ("elso_" if mm.group(4) else "") + ("tam_" if mm.group(2) == "támadása" else "ved_") + t
        o["mod"][kulcs] = max(o["mod"].get(kulcs, 0), int(mm.group(3)) - alap)
        tett.append(f"{t} {mm.group(2)} {mm.group(3)}" + (" (1. kör)" if mm.group(4) else ""))
    # ág megnyitása
    m = re.search(r"Megnyílik (?:a |az )?„([^”]+)” ág", h)
    if m: o["nyitott_agak"].append(m.group(1)); tett.append(f"megnyílt: {m.group(1)}")
    # ideológia
    for ideo, jel in (("fasizmus", "⚡ Fasizmus"), ("kommunizmus", "☭ Kommunizmus"), ("demokrácia", "🗽 Demokrácia"), ("monarchia", "👑 Monarchia"), ("semlegesség", "🕊️ Semlegesség")):
        if jel in h: o["ideologia"] = ideo; tett.append(f"ideológia: {ideo}")
    teljes = bool(tett) and not re.search(r"\b(Ha |Dobj|amíg|csak akkor|Solo győzelem|ellen )", h)
    if not tett or not teljes:
        j.kulon.append(f"{A.NEV.get(kod, kod)} – {nev}: {h}")
    return teljes, (", ".join(tett) if tett else "különleges hatás (lásd a naplót)")


def elerheto_fokuszok(j, kod):
    """A most felvehető fókuszok: [(ág, fókusz)] a fa sorrendje és az ágfeltételek szerint."""
    o = j.orsz[kod]; kesz = set(o["fokuszok"])
    out = []
    agak = A.fa_beolvas(kod)
    for ag in agak:
        felt = ag["felt"]
        m = re.search(r"Csak (?:a |az )?„([^”]+)”", felt)
        if m and m.group(1) not in kesz and ag["nev"] not in o["nyitott_agak"]:
            continue
        for tip, lista in ag["lepesek"]:
            if tip == "n":
                f = lista[0]
                if f[0] in kesz: continue
                out.append((ag["nev"], f)); break
            nevek = [f[0] for f in lista]
            if tip == "vagy":
                if any(n in kesz for n in nevek): continue
                out += [(ag["nev"], f) for f in lista]; break
            else:  # és: egy elég a továbblépéshez, de mind felvehető
                hatra = [f for f in lista if f[0] not in kesz]
                if len(hatra) < len(lista):
                    out += [(ag["nev"], f) for f in hatra]
                    continue
                out += [(ag["nev"], f) for f in lista]; break
    # történelmi fókusz csak a megadott körtől
    return [(a, f) for a, f in out if not f[3] or f[3] <= j.kor]


def fokusz_ar(j, kod, f):
    if f[1] in ("–", "-", ""): return 0
    a = A.ar_szam(f[1]) - j.orsz[kod]["mod"].get("fokusz_olcsobb", 0)
    if j.orsz[kod]["ideologia"] == "fasizmus": a -= 1
    return max(0, a)


def felvesz(j, kod, ag, f):
    ar = fokusz_ar(j, kod, f)
    if j.orsz[kod]["penz"] < ar: return "Nincs elég pénzed."
    if f[0] in j.orsz[kod]["fokuszok"]: return "Ezt már felvetted."
    j.orsz[kod]["penz"] -= ar
    j.orsz[kod]["fokuszok"].append(f[0])
    auto, leiras = alkalmaz(j, kod, f)
    j.log(f"{A.NEV.get(kod, kod)} fókusz: {f[0]} ({ar} 💰) – {leiras}")
    return None
