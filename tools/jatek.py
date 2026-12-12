"""Játékállás-segéd: új játék, bevétel, a gép vásárlása.
  python3 jatek.py uj JATEKOS EN SZAM   – új jatek_allas.json (pl. uj HU DE 12)
  python3 jatek.py bevetel '{"HU":[17,1]}' – bevétel a mostani körre (extra: fókuszok/szerződések)
"""
import json, re, sys, os
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
sys.path.insert(0, ROOT)
from terkep import T
from orszagok import NAGY, KICSI
ALLAS = os.path.join(ROOT, "jatek_allas.json")
NAGYK = ("DE", "IT", "UK", "FR", "SU")
SPOTOK = {"FR": ["Párizs", "Lyon", "Marseille", "Algír"], "IT": ["Milánó", "Róma", "Tripoli", "Nápoly"],
          "SU": ["Moszkva", "Leningrád", "Kijev", "Minszk", "Harkov", "Kazany"], "UK": ["London", "Skócia", "Egyiptom", "Gibraltár"],
          "DE": ["Berlin", "Ruhr", "München", "Königsberg"]}

def tulaj(s, ter): return s["terulet_valtozas"].get(ter, T[ter][2])

def bevetel(s, k):
    p = ol = 0
    for ter, (_, _, _, jel) in T.items():
        if tulaj(s, ter) != k: continue
        p += 1 + 3 * ("g" in jel) + 2 * ("b" in jel) + ("f" in jel)
        ol += ("o" in jel) + ("c" in jel)
    return p, ol

def egyseg_szoveg(txt):
    out = {}
    for db, nev in re.findall(r"(\d+)(?:-\d+)? (gyalogság|harckocsi|repülő|erőd|romboló|csatahajó|szállító|tengeralattjáró)", txt):
        out[nev] = out.get(nev, 0) + int(db)
    return out

def uj(jatekos, en, szam):
    s = {"jatek": szam, "kor": 1, "jatekos": jatekos, "en": en, "szabalymodositas": [], "orszagok": {}, "egysegek": {},
         "kis_orszagok": {}, "szovetsegek": [], "haboruk": [], "babok": {}, "kulon": [],
         "terulet_valtozas": {}, "naplo": [], "tech": {}, "epuletek": {}}
    ideo = {"DE": "fasizmus", "IT": "fasizmus", "UK": "demokrácia", "FR": "demokrácia", "SU": "kommunizmus"}
    for k in NAGYK:
        d = NAGY[k]; p, ol = map(int, re.findall(r"\d+", d["kezdo"]))
        s["orszagok"][k] = {"penz": p, "olaj": ol, "ideologia": ideo[k], "fokuszok": [], "gyartosor": {}}
        E = {}
        for terek, txt in d["egysegek"]:
            if terek.startswith("Minden más"):
                for ter, v in T.items():
                    if v[2] == k and ter not in E: E[ter] = egyseg_szoveg(txt)
                continue
            for ter in [x.strip() for x in terek.split(",")]:
                E[ter] = egyseg_szoveg(txt)
        s["egysegek"][k] = E
        s["tech"][k] = []
    for kod, nev, szem, kul, egy, ut in KICSI:
        E = {}
        for resz in egy.split("·"):
            if ":" in resz:
                ter, txt = resz.split(":", 1); E[ter.strip()] = egyseg_szoveg(txt)
        s["kis_orszagok"][kod] = E
    s["naplo"].append(f"{szam}. játék indul: játékos {jatekos}, Claude {en}.")
    json.dump(s, open(ALLAS, "w"), ensure_ascii=False, indent=1)
    return s

def kor_bevetel(s, extra, kicsi=()):
    o = s["orszagok"]; inc = {}
    for k in o:
        p, ol = bevetel(s, k)
        if k in kicsi: p += 3; ol += 1            # kis ország fővárosa kis gyár
        e = extra.get(k, (0, 0)); p += e[0]; ol += e[1]
        if o[k]["ideologia"] == "fasizmus": ol += 1
        if o[k]["ideologia"] == "demokrácia": p += 2
        if "Ipar II" in s.get("tech", {}).get(k, []): ol += 2
        if k == "SU": p = p * 2 // 3
        o[k]["penz"] += p; o[k]["olaj"] += ol; inc[k] = (p, ol)
    E = s["egysegek"]
    for k, lista in SPOTOK.items():   # a gép mindent elkölt gyalogságra, max. 30 egy helyen
        if k in (s["jatekos"], s["en"]) or k not in o: continue
        spots = [h for h in lista if h in E.get(k, {}) and tulaj(s, h) == k]
        if not spots: continue
        ar = 1 if o[k]["ideologia"] == "kommunizmus" else 2
        n = o[k]["penz"] // ar
        if k == "SU": n = min(n, 10)
        tett = 0
        for i in range(n):
            szabad = [h for h in spots if E[k][h].get("gyalogság", 0) < 30]
            if not szabad: break
            h = szabad[i % len(szabad)]; E[k][h]["gyalogság"] = E[k][h].get("gyalogság", 0) + 1; tett += 1
        o[k]["penz"] -= tett * ar
    s["naplo"].append(f"{s['kor']}. kör: BEVÉTEL. " + ", ".join(f"{k} +{p}💰 +{ol}🛢️" for k, (p, ol) in inc.items()))
    return inc

if __name__ == "__main__":
    if sys.argv[1] == "uj":
        s = uj(sys.argv[2], sys.argv[3], int(sys.argv[4])); print("új játék kész", list(s["egysegek"]))
    elif sys.argv[1] == "bevetel":
        s = json.load(open(ALLAS)); extra = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
        print(kor_bevetel(s, extra)); json.dump(s, open(ALLAS, "w"), ensure_ascii=False, indent=1)
