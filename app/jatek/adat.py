"""A játék adatai: a meglévő terkep.py, orszagok.py és fókuszfa-fájlok beolvasása (csak olvas!)."""
import os, re, sys
JATEK = os.path.dirname(os.path.abspath(__file__))
# PyInstaller egyfájlos build esetén a futáskori adatok a sys._MEIPASS alá kerülnek.
ALAP = sys._MEIPASS if getattr(sys, "frozen", False) else os.path.dirname(JATEK)
sys.path.insert(0, ALAP)
import terkep as _t            # noqa: E402
import orszagok as _o          # noqa: E402

T = _t.T                       # terület: (lat, lon, kezdő tulajdonos, jelek)
S = _t.S                       # tenger: (lat, lon)
XY = _t.xy
NAGY = _o.NAGY
KICSI = {k[0]: dict(nev=k[1], szemely=k[2], szabaly=k[3], egysegek=k[4], ut=k[5]) for k in _o.KICSI}
HONAP = _o.HONAP
UTOLSO_KOR = _o.UTOLSO_KOR
datum = _o.datum
NAGYOK = ("DE", "SU", "IT", "UK", "FR")          # körsorrend
NEV = {**{k: v["nev"] for k, v in NAGY.items()}, **{k: v["nev"] for k, v in KICSI.items()}}
SZIN = {k: v["szin"] for k, v in NAGY.items()}
NAGY_SEMLEGES = {"ES", "SE", "TR", "PT", "CH"}
CSAPAT0 = {"DE": "Tengely", "IT": "Tengely", "UK": "Szövetségesek", "FR": "Szövetségesek", "SU": "Komintern"}
IDEOLOGIA0 = {"DE": "fasizmus", "IT": "fasizmus", "UK": "demokrácia", "FR": "demokrácia", "SU": "kommunizmus"}

# szomszédság
SZOMSZED = {n: set() for n in list(T) + list(S)}
for a, b in _t.edges():
    SZOMSZED[a].add(b); SZOMSZED[b].add(a)
TENGER = set(S)

# egységek: (támadás, védekezés, mozgás, ár, olaj, élet, szárazföldi/tengeri/légi)
EGYSEG = {
    "gyalogság": (1, 2, 1, 2, 0, 1, "f"), "harckocsi": (3, 2, 2, 4, 1, 1, "f"),
    "repülő": (3, 2, 3, 5, 1, 1, "l"), "erőd": (0, 3, 0, 3, 0, 1, "f"),
    "szállító": (0, 1, 2, 3, 0, 1, "t"), "romboló": (2, 2, 2, 4, 0, 1, "t"),
    "tengeralattjáró": (2, 1, 2, 4, 0, 1, "t"), "csatahajó": (4, 4, 2, 8, 1, 2, "t"),
}
EGYSEG_SOR = list(EGYSEG)


def egyseg_szoveg(txt):
    """'2 gyalogság, 1 harckocsi' → {'gyalogság': 2, 'harckocsi': 1}"""
    out = {}
    for db, nev in re.findall(r"(\d+)(?:-\d+)? (gyalogság|harckocsi|repülő|erőd|romboló|csatahajó|szállító|tengeralattjáró)", txt):
        out[nev] = out.get(nev, 0) + int(db)
    return out


def kezdo_egysegek():
    """{terület: {ország: {típus: db}}} a kezdőálláshoz."""
    E = {}
    def tesz(ter, kod, egy):
        if ter in T or ter in S:
            d = E.setdefault(ter, {}).setdefault(kod, {})
            for k, v in egy.items(): d[k] = d.get(k, 0) + v
    for kod, d in NAGY.items():
        kesz = set()
        for terek, txt in d["egysegek"]:
            if terek.startswith("Minden más"):
                for ter, v in T.items():
                    if v[2] == kod and ter not in kesz: tesz(ter, kod, egyseg_szoveg(txt))
                continue
            for ter in [x.strip() for x in terek.split(",")]:
                tesz(ter, kod, egyseg_szoveg(txt)); kesz.add(ter)
    for kod, d in KICSI.items():
        for resz in d["egysegek"].split("·"):
            if ":" in resz:
                ter, txt = resz.split(":", 1)
                for t in ter.split(","):
                    tesz(t.strip(), kod, egyseg_szoveg(txt))
    return E


def kezdo_penz(kod):
    if kod in NAGY:
        p, ol = map(int, re.findall(r"\d+", NAGY[kod]["kezdo"]))
        return p, ol
    return 5, 1


# ---------- fókuszfák ----------
FA_FAJL = {"DE": "fa_de.txt", "IT": "fa_it.txt", "UK": "fa_uk.txt", "FR": "fa_fr.txt", "SU": "fa_su.txt"}


def fa_beolvas(kod):
    """Ágak listája: {nev, ikon, felt, lepesek: [("n"|"vagy"|"es", [(nev, ar, hatas, kor)])]}"""
    fajl = os.path.join(ALAP, FA_FAJL[kod]) if kod in FA_FAJL else os.path.join(ALAP, "kis_fak", f"{kod}.txt")
    if not os.path.exists(fajl):
        return []
    agak, csop = [], None
    for sor in open(fajl, encoding="utf-8"):
        sor = sor.rstrip()
        if not sor.strip():
            continue
        if sor.startswith("## "):
            nev, ikon, felt = [x.strip() for x in sor[3:].split("|")]
            agak.append(dict(nev=nev, ikon=ikon, felt=felt, lepesek=[]))
        elif sor.strip() in ("VAGY", "ÉS"):
            csop = ("vagy" if sor.strip() == "VAGY" else "es", [])
        elif sor.strip() == "VÉGE":
            agak[-1]["lepesek"].append(csop); csop = None
        else:
            r = [x.strip() for x in sor.split("|")]
            f = (r[0], r[1], r[2], int(r[3]) if len(r) > 3 and r[3] else None)
            (csop[1] if csop else agak[-1]["lepesek"]).append(f if csop else ("n", [f]))
    return agak


def ar_szam(ar):
    m = re.search(r"\d+", ar)
    return int(m.group()) if m else 0


# ---------- két Spanyolország, színek, zászlók, ideológiák (2. fejlesztés) ----------
NEV["ES"] = "Köztársasági Spanyolország"
NEV["NS"] = "Nacionalista Spanyolország"
SZIN.update({"ES": "#8e44ad", "NS": "#e0662a"})          # lila · sárgás-piros

IDEOLOGIA0.update({"ES": "demokrácia", "NS": "fasizmus", "HU": "monarchia", "RO": "monarchia", "BG": "monarchia",
                   "YU": "monarchia", "GR": "monarchia", "AL": "monarchia", "BE": "monarchia", "NL": "monarchia",
                   "DK": "monarchia", "NO": "monarchia", "SE": "semlegesség", "CH": "semlegesség", "PT": "fasizmus",
                   "CS": "demokrácia", "FI": "demokrácia", "PL": "fasizmus" if False else "semlegesség"})

IDEO_BONUSZ = {
    "fasizmus": "bárkinek hadat üzenhet · a fókuszok 1 💰-tal olcsóbbak · harckocsi +1 az 1. csatakörben",
    "demokrácia": "+2 💰 félévente · csak akkor üzenhet hadat, ha megtámadták",
    "kommunizmus": "a gyalogság csak 1 💰",
    "monarchia": "a főváros védői +1",
    "semlegesség": "+1 💰 félévente",
}
IDEO_JEL = {"fasizmus": "⚡", "demokrácia": "🗽", "kommunizmus": "☭", "monarchia": "👑", "semlegesség": "🕊️"}

# zászló: (irány h=vízszintes / v=függőleges / k=skandináv kereszt / u=brit / s=egyszínű+jel, színek, jel)
ZASZLO = {
    "DE": ("h", ["#111", "#fff", "#c8102e"], ""), "IT": ("v", ["#009246", "#fff", "#ce2b37"], ""),
    "UK": ("u", ["#012169", "#fff", "#c8102e"], ""), "FR": ("v", ["#0055a4", "#fff", "#ef4135"], ""),
    "SU": ("s", ["#cc0000"], "☭"), "ES": ("h", ["#c60b1e", "#ffc400", "#6a2c8c"], ""),
    "NS": ("h", ["#c60b1e", "#ffc400", "#ffc400", "#c60b1e"], ""), "PL": ("h", ["#fff", "#dc143c"], ""),
    "HU": ("h", ["#ce2939", "#fff", "#477050"], ""), "RO": ("v", ["#002b7f", "#fcd116", "#ce1126"], ""),
    "BG": ("h", ["#fff", "#00966e", "#d62612"], ""), "AT": ("h", ["#ed2939", "#fff", "#ed2939"], ""),
    "CS": ("h", ["#fff", "#d7141a"], "◀"), "YU": ("h", ["#003893", "#fff", "#de0000"], ""),
    "GR": ("h", ["#0d5eaf", "#fff", "#0d5eaf", "#fff", "#0d5eaf"], ""), "AL": ("s", ["#e41e20"], "🦅"),
    "FI": ("k", ["#fff", "#003580"], ""), "BA": ("h", ["#0072ce", "#000", "#fff"], ""),
    "BE": ("v", ["#000", "#fdda24", "#ef3340"], ""), "NL": ("h", ["#ae1c28", "#fff", "#21468b"], ""),
    "DK": ("k", ["#c8102e", "#fff"], ""), "NO": ("k", ["#ba0c2f", "#00205b"], ""), "SE": ("k", ["#006aa7", "#fecc00"], ""),
    "TR": ("s", ["#e30a17"], "☪"), "PT": ("v", ["#006600", "#ff0000", "#ff0000"], ""), "CH": ("s", ["#d52b1e"], "✚"),
}
