"""A SOLO-gép (a szabálykönyv szerint) és a történelmi események."""
import re, random
import adat as A
import hatasok as H

SZORZO = {"DE": 1.0, "IT": 2.0, "UK": 1.5, "FR": None, "SU": 1.5}


def orszag_a_szovegben(szoveg):
    """Kikeresi az országkódokat a (ragozott) szövegből, pl. 'Lengyelországot' → PL."""
    talalt = []
    tiszta = re.sub("<[^>]+>", "", szoveg)
    for kod, nev in sorted(A.NEV.items(), key=lambda x: -len(x[1])):
        tozs = nev[:-2] if len(nev) > 6 else nev[:-1]
        if tozs in tiszta and kod not in talalt:
            talalt.append(kod)
    for ter in A.T:                                      # területnév (pl. Egyiptomot → UK)
        t = ter.rstrip(".")
        if len(t) > 4 and t[:-1] in tiszta:
            talalt.append(("TER", ter))
    return talalt


def esemenyek(j):
    """Az aktuális kör történelmi eseményei (a gép országaira kötelező, a játékosé csak javaslat)."""
    for kod, d in list(A.NAGY.items()) + list(A.KICSI.items()):
        for kor, szoveg in d["ut"]:
            if kor != j.kor: continue
            tiszta = re.sub("<[^>]+>", "", szoveg)
            if kod == j.jatekos:
                j.log(f"Javaslat (történelmi út): {tiszta}")
                continue
            if j.orsz.get(kod, {}).get("kapitulalt"): continue
            if kod == "ES": spanyol(j); continue
            esemeny(j, kod, tiszta)


def esemeny(j, kod, tx):
    nev = A.NEV.get(kod, kod)
    celok = orszag_a_szovegben(tx)
    orszagok = [c for c in celok if isinstance(c, str) and c != kod]
    terek = [c[1] for c in celok if isinstance(c, tuple)]
    if "Tengely" in tx and ("Csatlakozik" in tx or "Tengely Berlinnel" in tx):
        j.orsz[kod]["csapat"] = "Tengely"; j.log(f"{nev} csatlakozik a Tengelyhez."); return
    if "Szövetségesekhez" in tx and ("Átáll" in tx or "áll" in tx):
        j.orsz[kod]["csapat"] = "Szövetségesek"; j.haboruk = [h for h in j.haboruk if kod not in h]
        j.log(f"{nev} átáll a Szövetségesekhez."); return
    if re.search(r"(Németországé lesz|Anschluss|annektálja|Annektálja|megszállja|Megszállja|harc nélkül)", tx):
        if kod in A.KICSI and "Németországé" in tx:
            atad(j, kod, "DE"); return
        for c in orszagok:
            if c in A.KICSI: atad(j, c, kod)
        return
    if "Béke" in tx or "béke" in tx:
        for c in orszagok:
            j.haboruk = [h for h in j.haboruk if not (kod in h and c in h)]
        j.log(f"{nev}: {tx}"); return
    if re.search(r"(Megtámad|megtámad|Hadat üzen|hadat üzen|Elfoglalja|lerohan|Lerohan|Barbarossa)", tx):
        if not orszagok and terek:
            orszagok = [j.tulaj[t] for t in terek if j.tulaj[t] != kod]
        for c in dict.fromkeys(orszagok):
            if c in A.NAGY_SEMLEGES or j.baratok(kod, c): continue
            if j.paktum(kod, c):
                d = random.randint(1, 6)
                if d <= 3:
                    j.log(f"{A.NEV.get(kod, kod)} a megnemtámadási szerződés miatt NEM támadja meg: {A.NEV.get(c, c)} (dobás: {d})."); continue
            j.hadat_uzen(kod, c, f"({tx})")
            if c in ("PL",) and kod == "DE":                  # garanciák
                for g in ("UK", "FR"):
                    if g != j.jatekos or True: j.hadat_uzen(g, "DE", "(garancia Lengyelországnak)")
        j.orsz[kod].setdefault("celpont", [])
        j.orsz[kod]["celpont"] = terek or j.orsz[kod]["celpont"]
        return
    j.log(f"{nev}: {tx}")


def spanyol(j):
    """A spanyol polgárháború: 7. kör kitör (Sevilla → Nacionalisták), 40. kör a Nacionalisták nyernek."""
    if j.kor == 7 and j.tulaj["Sevilla"] == "ES":
        j.tulaj["Sevilla"] = "NS"
        j.egys.setdefault("Sevilla", {}).pop("ES", None)
        j.egy("Sevilla", "NS").update({"gyalogság": 3, "harckocsi": 1})
        for ter, n in (("Madrid", 3), ("Barcelona", 2), ("Bilbao", 1)):
            d = j.egy(ter, "ES"); d["gyalogság"] = d.get("gyalogság", 0) + n
        j.hadat_uzen("NS", "ES", "(🔥 kitör a spanyol polgárháború)")
    elif j.kor == 40 and not j.orsz["ES"]["kapitulalt"] and j.jatekos not in ("ES", "NS"):
        if j.jatekos in j.orsz and j.baratok(j.jatekos, "ES") and random.randint(1, 6) >= 4:
            j.log("A Köztársaság a szövetségesei segítségével kitart! A polgárháború folytatódik."); return
        atad(j, "ES", "NS")
        j.haboruk = [h for h in j.haboruk if "ES" not in h]
        j.log("A spanyol polgárháború véget ért: a Nacionalisták győztek. Spanyolország semleges marad.")


def atad(j, kis, uj):
    for t, v in A.T.items():
        if j.tulaj[t] == kis:
            j.tulaj[t] = uj
            egy = j.egys.get(t, {}).pop(kis, {})
            if uj in A.NAGY or uj == "NS":
                d = j.egy(t, uj)
                for k, n in egy.items(): d[k] = d.get(k, 0) + n
    j.orsz[kis]["kapitulalt"] = True
    j.log(f"{A.NEV.get(kis, kis)} {A.NEV.get(uj, uj)} része lesz.")


# ---------- a gép köre ----------
def gep_kor(j, kod):
    o = j.orsz[kod]
    if o["kapitulalt"] or kod in A.KICSI: return
    j.gyartas_leszall(kod)
    fokusz(j, kod)
    if j.bevetel_kor() or o["penz"] > 20:
        vasarlas(j, kod)
    tamadas(j, kod)
    szallitok_gyujtese(j, kod)
    gep_partraszallas(j, kod)
    mozgas(j, kod)


def fokusz(j, kod):
    el = H.elerheto_fokuszok(j, kod)
    tort = [(a, f) for a, f in el if f[3]]
    if tort:
        H.felvesz(j, kod, *tort[0]); return
    for agnev in ("Ipar", "Hadsereg", "Honvédség", "Vörös Hadsereg"):
        jo = [(a, f) for a, f in el if a.startswith(agnev) and H.fokusz_ar(j, kod, f) <= j.orsz[kod]["penz"] - 8]
        if jo:
            H.felvesz(j, kod, *jo[0]); return


def vasarlas(j, kod):
    lista = [x.strip() for x in A.NAGY[kod]["lista"].split("(")[0].split("→")]
    if j.kor >= 73 and "1942-től:" in A.NAGY[kod]["lista"]:
        lista = [x.strip(" )") for x in A.NAGY[kod]["lista"].split("1942-től:")[1].split("→")]
    gyarak = sorted(j.gyarak(kod), key=lambda t: front_tav(j, kod, t))
    if not gyarak: return
    if kod in ("UK", "IT") and j.kor >= (73 if kod == "UK" else 50):
        van = sum(d.get(kod, {}).get("szállító", 0) for d in j.egys.values())
        for ter in gyarak:
            if van >= 4: break
            if any(s in A.TENGER for s in A.SZOMSZED[ter]) and j.vesz(kod, ter, "szállító", 2) is None: van += 2
    i = 0; hiba = 0
    while hiba < len(lista) * 2:
        tipus = lista[i % len(lista)]; i += 1
        if tipus not in A.EGYSEG: hiba += 1; continue
        siker = False
        for ter in gyarak:
            if A.EGYSEG[tipus][6] == "t" and not any(s in A.TENGER for s in A.SZOMSZED[ter]): continue
            if gyalog_tele(j, kod, ter) and tipus == "gyalogság": continue
            if j.vesz(kod, ter, tipus) is None:
                siker = True; break
        hiba = 0 if siker else hiba + 1


def gyalog_tele(j, kod, ter):
    return j.egys.get(ter, {}).get(kod, {}).get("gyalogság", 0) >= 30


def front_tav(j, kod, ter):
    """Hány lépésre van a legközelebbi ellenséges terület (0 = a fronton)."""
    tav = {ter: 0}; sor = [ter]
    while sor:
        x = sor.pop(0)
        if x in A.T and j.ellenseg(kod, j.tulaj[x]): return tav[x]
        for y in A.SZOMSZED[x]:
            if y not in tav and y in A.T:
                tav[y] = tav[x] + 1; sor.append(y)
    return 99


def ero(j, kod, egys, tamad):
    return sum(A.EGYSEG[t][0 if tamad else 1] * n for t, n in egys.items())


def tamadas(j, kod):
    sz = SZORZO.get(kod)
    if sz is None or j.kor < 45: return
    if kod == "UK" and j.kor < 73: return
    if kod == "SU" and j.kor >= 83: sz = 1.0
    if kod == "SU" and not any(j.haboruban(kod, n) for n in A.NAGY if n != kod) and j.kor < 66:
        celok_csak = set(j.orsz[kod].get("celpont", []))
    else:
        celok_csak = None
    celok = []
    for ter in A.T:
        o = j.tulaj[ter]
        if not j.ellenseg(kod, o): continue
        if celok_csak is not None and ter not in celok_csak: continue
        szomszedok = [s for s in A.SZOMSZED[ter] if s in A.T and j.tulaj[s] == kod and j.egys.get(s, {}).get(kod)]
        if not szomszedok: continue
        tamado = {}
        for s in szomszedok:
            for t, n in j.egys[s][kod].items():
                if A.EGYSEG[t][6] in "fl" and t != "erőd":
                    tamado[t] = tamado.get(t, 0) + n
        vedo = sum(ero(j, k, e, False) for k, e in j.egys.get(ter, {}).items() if j.ellenseg(kod, k))
        if ero(j, kod, tamado, True) >= sz * max(vedo, 1):
            pont = 3 * ("s" in A.T[ter][3]) + 2 * ("g" in A.T[ter][3] or "o" in A.T[ter][3]) - vedo / 10
            celok.append((pont, ter, szomszedok))
    for _, ter, szomszedok in sorted(celok, reverse=True)[:2]:
        for s in szomszedok:
            for t, n in list(j.egys.get(s, {}).get(kod, {}).items()):
                if A.EGYSEG[t][6] not in "fl" or t == "erőd": continue
                marad = 1 if t == "gyalogság" else 0
                db = n - marad
                if db > 0: j.mozgat(kod, s, ter, t, db)
        if any(j.ellenseg(kod, k) for k in j.egys.get(ter, {})) or j.ellenseg(kod, j.tulaj[ter]):
            nyert, _ = j.csata(kod, ter)


def szallitok_gyujtese(j, kod):
    tengerek = [s for s in A.TENGER if j.egys.get(s, {}).get(kod, {}).get("szállító")]
    if len(tengerek) < 2: return
    cel = max(tengerek, key=lambda s: j.egys[s][kod]["szállító"])
    for s in tengerek:
        if s != cel and j.tengeri_ut(kod, s, cel) is not None:
            n = j.egys[s][kod]["szállító"] - j.mozgott.get(f"{s}|{kod}|szállító", 0)
            if n > 0: j.mozgat(kod, s, cel, "szállító", n)


def gep_partraszallas(j, kod):
    """A gép partraszáll, ha van szabad szállítója egy parti területe mellett, és az erőpróba sikerül."""
    sz = SZORZO.get(kod)
    if sz is None or j.kor < 45 or (kod == "UK" and j.kor < 73): return
    for honnan in [t for t in A.T if j.tulaj[t] == kod and j.egys.get(t, {}).get(kod)]:
        sajat = {t: n - j.mozgott.get(f"{honnan}|{kod}|{t}", 0) for t, n in j.egys[honnan][kod].items()
                 if A.EGYSEG[t][6] == "f" and t != "erőd"}
        sajat = {t: n for t, n in sajat.items() if n > 0}
        if sum(sajat.values()) < 2: continue
        for cel in A.T:
            if not j.ellenseg(kod, j.tulaj[cel]): continue
            lehet = j.partraszallas_lehetosegek(kod, honnan, cel)
            if not lehet: continue
            z0, z1, n = lehet[0]
            visz = {}; hely = 2 * n
            for t in ("harckocsi", "gyalogság"):
                db = min(sajat.get(t, 0) - (1 if t == "gyalogság" and "c" in A.T[honnan][3] else 0), hely)
                if db > 0: visz[t] = db; hely -= db
            if sum(visz.values()) < 4: continue                 # kis partraszállást nem kockáztat
            vedo = sum(ero(j, k, e, False) for k, e in j.egys.get(cel, {}).items() if j.ellenseg(kod, k))
            if ero(j, kod, visz, True) >= max(sz, 1.5) * max(vedo, 1):
                j.partraszallas(kod, honnan, z0, z1, cel, visz)
                return


def mozgas(j, kod):
    """A többi egység egy lépést tesz a legveszélyesebb front felé."""
    for ter in [t for t in list(j.egys) if t in A.T and j.tulaj[t] == kod]:
        e = j.egys.get(ter, {}).get(kod, {})
        if not e: continue
        tav = front_tav(j, kod, ter)
        if tav <= 1: continue
        jobb = [s for s in A.SZOMSZED[ter] if s in A.T and j.tulaj[s] == kod and front_tav(j, kod, s) < tav]
        if not jobb: continue
        cel = jobb[0]
        for t, n in list(e.items()):
            if A.EGYSEG[t][6] == "f" and t != "erőd":
                marad = 1 if t == "gyalogság" and "c" in A.T[ter][3] else 0
                db = n - marad - j.mozgott.get(f"{ter}|{kod}|{t}", 0)
                if db > 0: j.mozgat(kod, ter, cel, t, db)


# ---------- a kör menete ----------
def kor_kezdete(j):
    """Új kör: események, bevétel, a játékos előtti gépi országok köre, a játékos gyártása megérkezik."""
    j.kor_eleje()
    esemenyek(j)
    if j.bevetel_kor():
        j.bevetel_osztas()
    for kod in A.NAGYOK:
        if kod == j.jatekos: break
        gep_kor(j, kod)
    j.gyartas_leszall(j.jatekos)


def jatekos_kor_vege(j):
    """A játékos befejezte: a többi gépi ország jön, aztán új kör."""
    utana = False
    for kod in A.NAGYOK:
        if utana: gep_kor(j, kod)
        if kod == j.jatekos: utana = True
    j.kor += 1
    if j.kor <= A.UTOLSO_KOR:
        kor_kezdete(j)
