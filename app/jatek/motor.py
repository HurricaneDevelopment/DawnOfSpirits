"""A játék motorja: állapot, mentés, bevétel, gyártás, mozgás, csata, háború, kapituláció."""
import json, os, random, sys
import adat as A

if getattr(sys, "frozen", False):
    # Telepített csomagban a mentések a felhasználó saját mappájába kerülnek,
    # nem a (read-only, csomagolt) program mellé.
    _config_home = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    MENTES = os.path.join(_config_home, "dawn-of-spirits", "mentesek")
else:
    MENTES = os.path.join(A.JATEK, "mentesek")
HAB_KOR = 45                      # 1939. szeptember: a háború kezdete


class Jatek:
    def __init__(self, jatekos=None, adat=None):
        if adat:
            self.__dict__.update(adat)
            self.haboruk = [tuple(x) for x in self.haboruk]
            self.paktumok = [tuple(x) for x in adat.get("paktumok", [])]
            self.kapcsolat = adat.get("kapcsolat", {})
            self.orsz.setdefault("NS", self.uj_orszag("NS", 4, 1))
            return
        self.kor = 1
        self.jatekos = jatekos
        self.tulaj = {t: v[2] for t, v in A.T.items()}
        self.egys = A.kezdo_egysegek()
        self.orsz = {}
        for kod in list(A.NAGY) + list(A.KICSI):
            self.orsz[kod] = self.uj_orszag(kod, *A.kezdo_penz(kod))
        self.orsz["NS"] = self.uj_orszag("NS", 4, 1)
        self.paktumok = []                        # megnemtámadási szerződések (a, b)
        self.kapcsolat = {}                       # a játékos kapcsolata országonként (−5 … +5)
        self.haboruk = []                         # (a, b) párok, rendezve
        self.epuletek = {}                        # terület → [épületek]
        self.gyartosor = {}                       # ország → {terület: {típus: db}}
        self.mozgott = {}                         # f"{ter}|{kod}|{tipus}" → db, csak az aktuális körben
        self.naplo = [f"Új játék: {A.NEV.get(jatekos, jatekos)} (1936. január)."]
        self.kulon = []                           # különleges (nem automatikus) hatások listája

    def uj_orszag(self, kod, p, ol):
        return dict(penz=p, olaj=ol, ideologia=A.IDEOLOGIA0.get(kod, "semlegesség"),
                    csapat=A.CSAPAT0.get(kod), fokuszok=[], tech=[], extra_penz=0, extra_olaj=0,
                    olcsobb={}, mod={}, nyitott_agak=[], kapitulalt=False)

    # ---------- mentés ----------
    def ment(self, nev="mentes"):
        os.makedirs(MENTES, exist_ok=True)
        d = dict(self.__dict__); d["haboruk"] = [list(x) for x in self.haboruk]
        d["paktumok"] = [list(x) for x in self.paktumok]
        json.dump(d, open(os.path.join(MENTES, nev + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    @classmethod
    def betolt(cls, nev="mentes"):
        return cls(adat=json.load(open(os.path.join(MENTES, nev + ".json"), encoding="utf-8")))

    def log(self, s):
        self.naplo.append(f"{self.kor}. kör ({A.datum(self.kor, True)}): {s}")

    # ---------- segédek ----------
    def egy(self, ter, kod):
        return self.egys.setdefault(ter, {}).setdefault(kod, {})

    def tisztit(self):
        for ter in list(self.egys):
            for kod in list(self.egys[ter]):
                self.egys[ter][kod] = {k: v for k, v in self.egys[ter][kod].items() if v > 0}
                if not self.egys[ter][kod]: del self.egys[ter][kod]
            if not self.egys[ter]: del self.egys[ter]

    def haboruban(self, a, b):
        return tuple(sorted((a, b))) in self.haboruk

    def hadat_uzen(self, a, b, ok=""):
        if a == b or self.haboruban(a, b):
            return
        self.haboruk.append(tuple(sorted((a, b))))
        if tuple(sorted((a, b))) in self.paktumok:
            self.paktumok.remove(tuple(sorted((a, b)))); ok += " (felrúgja a megnemtámadási szerződést!)"
        self.log(f"{A.NEV.get(a, a)} hadat üzen: {A.NEV.get(b, b)}. {ok}")

    def baratok(self, a, b):
        if a == b: return True
        ca, cb = self.orsz[a]["csapat"], self.orsz[b]["csapat"]
        return ca is not None and ca == cb

    def ellenseg(self, a, b):
        """Igaz, ha a és b (vagy a csapataik) háborúban állnak."""
        return self.haboruban(a, b)

    def gyarak(self, kod):
        out = []
        for ter, v in A.T.items():
            if self.tulaj[ter] != kod: continue
            if "g" in v[3] or "gyár" in self.epuletek.get(ter, []) or ("c" in v[3] and kod in A.KICSI):
                out.append(ter)
        return out

    def gyar_korlat(self, kod, ter):
        k = 2 if (kod in A.KICSI and "g" not in A.T[ter][3]) else 4
        return k + self.orsz[kod]["mod"].get("gyar_plusz", 0) + ("Ipar I" in self.orsz[kod]["tech"])

    def ar(self, kod, tipus):
        t = A.EGYSEG[tipus]
        p = t[3] - self.orsz[kod]["olcsobb"].get(tipus, 0)
        if tipus == "gyalogság" and self.orsz[kod]["ideologia"] == "kommunizmus": p = 1
        return max(1, p), t[4]

    # ---------- technológia ----------
    TECH = {"Gyalogság": ["Félautomata puska", "Géppuskák", "Rohampuska"], "Harckocsi": ["Közepes harckocsi", "Nehéz harckocsi", "Modern harckocsi"],
            "Repülő": ["Fém vadászgép", "Nehézbombázó", "Sugárhajtású gép"], "Hajó": ["Radar", "Szonár", "Modern flotta"],
            "Ipar": ["Futószalag", "Szintetikus olaj", "Tömeggyártás"]}

    def tech_kovetkezo(self, kod, sav):
        meglevo = [t for t in self.orsz[kod]["tech"] if t.startswith(sav + " ")]
        return len(meglevo)               # 0, 1, 2 = a következő szint indexe; 3 = kész

    def tech_vesz(self, kod, sav):
        o = self.orsz[kod]; szint = self.tech_kovetkezo(kod, sav)
        if szint >= 3: return "Ez a sáv már kész."
        if o.get("tech_kor") == self.kor: return "Körönként csak 1 technológia."
        if szint == 1 and self.kor < 37: return "A II. szint 1939-től (37. kör) vehető."
        if szint == 2 and self.kor < 73: return "A III. szint 1942-től (73. kör) vehető."
        ar = (6, 8, 10)[szint]
        if o["penz"] < ar: return "Nincs elég pénzed."
        o["penz"] -= ar; o["tech_kor"] = self.kor
        nev = f"{sav} {'I' * (szint + 1)}"; o["tech"].append(nev)
        m = o["mod"]
        def plusz(k, n=1): m[k] = m.get(k, 0) + n
        hatas = {"Gyalogság I": lambda: plusz("elso_tam_gyalogság"), "Gyalogság II": lambda: plusz("elso_ved_gyalogság"),
                 "Gyalogság III": lambda: plusz("tam_gyalogság"), "Harckocsi I": lambda: plusz("ved_harckocsi"),
                 "Harckocsi II": lambda: plusz("elso_tam_harckocsi"), "Harckocsi III": lambda: plusz("tam_harckocsi"),
                 "Repülő I": lambda: plusz("mozgas_repülő"), "Repülő II": lambda: plusz("elso_tam_repülő"),
                 "Repülő III": lambda: (plusz("tam_repülő"), plusz("ved_repülő")),
                 "Hajó I": lambda: [plusz("elso_ved_" + x) for x in ("romboló", "tengeralattjáró", "csatahajó", "szállító")],
                 "Hajó II": lambda: plusz("tam_romboló"), "Hajó III": lambda: [plusz("tam_" + x) for x in ("romboló", "tengeralattjáró", "csatahajó")],
                 "Ipar I": lambda: None, "Ipar II": lambda: None,
                 "Ipar III": lambda: [o["olcsobb"].__setitem__(x, o["olcsobb"].get(x, 0) + 1) for x in ("gyalogság", "harckocsi")]}
        hatas[nev]()
        self.log(f"{A.NEV[kod]} technológia: {self.TECH[sav][szint]} ({nev}, {ar} 💰).")
        return None

    # ---------- bevétel ----------
    def bevetel_kor(self):
        return (self.kor - 1) % 6 == 0           # január és július

    def bevetel(self, kod):
        p = ol = 0
        o = self.orsz[kod]
        for ter, v in A.T.items():
            if self.tulaj[ter] != kod: continue
            j = v[3]
            p += 1 + 3 * ("g" in j) + 2 * ("b" in j) + ("f" in j)
            ol += ("o" in j) + ("c" in j)
            for e in self.epuletek.get(ter, []):
                p += {"gyár": 3, "mezőgazdasági üzem": 1}.get(e, 0); ol += (e == "olajfinomító")
        if kod in A.KICSI: p += 3; ol += 1                       # kis ország fővárosa kis gyár
        p += o["extra_penz"]; ol += o["extra_olaj"]
        ideo = o["ideologia"]
        if ideo == "demokrácia": p += 2
        if ideo == "semlegesség": p += 1
        if "Ipar II" in o["tech"]: ol += 2
        if kod == "UK" and self.kor >= 63: p += 4                # kölcsönbérlet
        if kod == "SU" and self.kor >= 70: p += 3; ol += 1
        return p, ol

    def bevetel_osztas(self):
        for kod in self.orsz:
            if self.orsz[kod]["kapitulalt"]: continue
            p, ol = self.bevetel(kod)
            self.orsz[kod]["penz"] += p; self.orsz[kod]["olaj"] += ol
        self.log("Bevétel (január/július).")

    # ---------- gyártás ----------
    def vesz(self, kod, ter, tipus, db=1):
        """Vásárlás: a következő körben érkezik. Hibánál szöveget ad vissza."""
        o = self.orsz[kod]
        if ter not in self.gyarak(kod):
            return "Ide nem tehetsz egységet (nincs gyárad)."
        sor = self.gyartosor.setdefault(kod, {}).setdefault(ter, {})
        if sum(sor.values()) + db > self.gyar_korlat(kod, ter):
            return f"Ez a gyár körönként legfeljebb {self.gyar_korlat(kod, ter)} egységet tud letenni."
        p, ol = self.ar(kod, tipus)
        if o["penz"] < p * db or o["olaj"] < ol * db:
            return "Nincs elég pénzed vagy olajad."
        if A.EGYSEG[tipus][6] == "t" and "k" not in A.T[ter][3] and "kikötő" not in self.epuletek.get(ter, []):
            return "Hajót csak kikötőben építhetsz."
        o["penz"] -= p * db; o["olaj"] -= ol * db
        sor[tipus] = sor.get(tipus, 0) + db
        return None

    def gyartas_leszall(self, kod):
        for ter, sor in self.gyartosor.pop(kod, {}).items():
            for tipus, db in sor.items():
                hova = ter
                if A.EGYSEG[tipus][6] == "t":
                    tengerek = [s for s in A.SZOMSZED[ter] if s in A.TENGER]
                    if not tengerek: continue
                    hova = tengerek[0]
                d = self.egy(hova, kod); d[tipus] = d.get(tipus, 0) + db

    def epit(self, kod, ter, epulet):
        arak = {"gyár": 12, "olajfinomító": 8, "mezőgazdasági üzem": 5, "kikötő": 6, "erőd": 3}
        if self.tulaj[ter] != kod: return "Csak saját területen építhetsz."
        if epulet in self.epuletek.get(ter, []): return "Itt már van ilyen."
        j = A.T[ter][3]
        if epulet == "olajfinomító" and "o" not in j: return "Csak olajmezőn."
        if epulet == "mezőgazdasági üzem" and "f" not in j: return "Csak farmon."
        if epulet == "kikötő" and not any(s in A.TENGER for s in A.SZOMSZED[ter]): return "Csak tengerparton."
        if self.orsz[kod]["penz"] < arak[epulet]: return "Nincs elég pénzed."
        self.orsz[kod]["penz"] -= arak[epulet]
        if epulet == "erőd":
            d = self.egy(ter, kod); d["erőd"] = d.get("erőd", 0) + 1
        else:
            self.epuletek.setdefault(ter, []).append(epulet)
        self.log(f"{A.NEV[kod]}: {epulet} épül itt: {ter}.")
        return None

    # ---------- mozgás ----------
    def mozgas_pont(self, tipus, kod=None):
        return A.EGYSEG[tipus][2] + (self.orsz[kod]["mod"].get("mozgas_" + tipus, 0) if kod else 0)

    def elerheto(self, kod, honnan, tipus):
        """Ahová egy egység ebben a körben eljuthat: {cél: lépésszám}. Ellenséges területen megáll."""
        maxl = self.mozgas_pont(tipus, kod)
        faj = A.EGYSEG[tipus][6]
        if maxl == 0: return {}
        ut = {honnan: 0}; sor = [honnan]
        while sor:
            x = sor.pop(0)
            if ut[x] >= maxl: continue
            if x != honnan and self.ellenseges_hely(kod, x) and faj != "l": continue
            for y in A.SZOMSZED[x]:
                if y in ut: continue
                if faj == "f" and y in A.TENGER: continue
                if faj == "t" and y not in A.TENGER: continue
                if y in A.T and (self.tilos(kod, y) or (faj != "l" and self.semleges_hely(kod, y))):
                    if faj != "t": ut[y] = ut[x] + 1          # cél lehet (hadüzenettel), átmenni nem
                    continue
                ut[y] = ut[x] + 1; sor.append(y)
        ut.pop(honnan)
        return ut

    def tilos(self, kod, ter):
        o = self.tulaj[ter]
        return o in A.NAGY_SEMLEGES and not self.ellenseg(kod, o) and o != kod

    def ellenseges_hely(self, kod, hely):
        if hely in A.T and self.ellenseg(kod, self.tulaj[hely]): return True
        return any(self.ellenseg(kod, k) for k in self.egys.get(hely, {}))

    def semleges_hely(self, kod, hely):
        """Más, nem baráti ország területe, akivel nincs háború (nem léphetsz be)."""
        if hely not in A.T: return False
        o = self.tulaj[hely]
        return not self.baratok(kod, o) and not self.ellenseg(kod, o)

    def mozgat(self, kod, honnan, hova, tipus, db):
        d = self.egys.get(honnan, {}).get(kod, {})
        szabad = d.get(tipus, 0) - self.mozgott.get(f"{honnan}|{kod}|{tipus}", 0)
        if db > szabad: return "Nincs ennyi mozgatható egységed (ebben a körben már mozogtak)."
        if hova not in self.elerheto(kod, honnan, tipus): return "Oda nem jut el ebben a körben."
        if self.semleges_hely(kod, hova): return "Oda nem léphetsz be (nem állsz vele háborúban)."
        d[tipus] -= db
        c = self.egy(hova, kod); c[tipus] = c.get(tipus, 0) + db
        self.mozgott[f"{hova}|{kod}|{tipus}"] = self.mozgott.get(f"{hova}|{kod}|{tipus}", 0) + db
        self.tisztit()
        return None

    # ---------- partraszállás ----------
    def szabad_szallitok(self, kod, tenger):
        n = self.egys.get(tenger, {}).get(kod, {}).get("szállító", 0)
        return n - self.mozgott.get(f"{tenger}|{kod}|szállító", 0)

    def ellenseges_hajo(self, kod, tenger):
        return any(self.ellenseg(kod, k) and any(A.EGYSEG[t][6] == "t" for t in d) for k, d in self.egys.get(tenger, {}).items())

    def tengeri_ut(self, kod, honnan, hova, maxl=2):
        """Tengeri mezők közti legrövidebb út (ellenséges hadihajón nem lehet átmenni). Lépésszám vagy None."""
        if honnan == hova: return 0
        tav = {honnan: 0}; sor = [honnan]
        while sor:
            x = sor.pop(0)
            if tav[x] >= maxl: continue
            for y in A.SZOMSZED[x]:
                if y in A.TENGER and y not in tav:
                    tav[y] = tav[x] + 1
                    if y == hova: return tav[y]
                    if not self.ellenseges_hajo(kod, y): sor.append(y)
        return None

    def partraszallas_lehetosegek(self, kod, honnan, cel):
        """[(indulási tenger, érkezési tenger, szabad szállítók)] – honnan: saját parti terület, cel: másik parti terület."""
        if honnan not in A.T or cel not in A.T or honnan == cel: return []
        out = []
        for z0 in A.SZOMSZED[honnan]:
            if z0 not in A.TENGER: continue
            n = self.szabad_szallitok(kod, z0)
            if n <= 0: continue
            for z1 in A.SZOMSZED[cel]:
                if z1 in A.TENGER and self.tengeri_ut(kod, z0, z1) is not None:
                    out.append((z0, z1, n))
        return out

    def partraszallas(self, kod, honnan, z0, z1, cel, egysegek):
        """Felvesz egységeket honnan-ból a z0 tengeren álló szállítókkal, elhajózik z1-be, és kiszáll cel-ra.
        Visszaad: (hiba vagy None, csata-napló vagy None)."""
        n_egys = sum(egysegek.values())
        szall = -(-n_egys // 2)                                   # 2 egység / szállító
        if szall > self.szabad_szallitok(kod, z0): return f"Ehhez {szall} szabad szállító kell itt: {z0}.", None
        if self.ellenseges_hajo(kod, z1): return f"Ellenséges hadihajók vannak itt: {z1}. Előbb győzd le őket tengeri csatában!", None
        if self.tengeri_ut(kod, z0, z1) is None: return "A szállítók nem érnek el oda ebben a körben.", None
        if self.semleges_hely(kod, cel): return "Oda nem szállhatsz partra (nem állsz vele háborúban).", None
        d = self.egys.get(honnan, {}).get(kod, {})
        for t, db in egysegek.items():
            if A.EGYSEG[t][6] != "f" or t == "erőd": return "Csak szárazföldi egység szállhat partra.", None
            if db > d.get(t, 0) - self.mozgott.get(f"{honnan}|{kod}|{t}", 0): return f"Nincs ennyi mozgatható {t}.", None
        # a szállítók átmennek z1-be
        dz0 = self.egy(z0, kod); dz0["szállító"] -= szall
        dz1 = self.egy(z1, kod); dz1["szállító"] = dz1.get("szállító", 0) + szall
        self.mozgott[f"{z1}|{kod}|szállító"] = self.mozgott.get(f"{z1}|{kod}|szállító", 0) + szall
        # az egységek kiszállnak
        for t, db in egysegek.items():
            d[t] -= db
            c = self.egy(cel, kod); c[t] = c.get(t, 0) + db
            self.mozgott[f"{cel}|{kod}|{t}"] = self.mozgott.get(f"{cel}|{kod}|{t}", 0) + db
        self.tisztit()
        if not self.ellenseges_hely(kod, cel):
            if self.ellenseg(kod, self.tulaj[cel]) or self.tulaj[cel] == kod or self.baratok(kod, self.tulaj[cel]):
                pass
            self.log(f"{A.NEV.get(kod, kod)}: {n_egys} egység partra szállt itt: {cel} ({z1}).")
            return None, None
        # partra lövés: a z1-ben álló csatahajók egyszer lőnek (4 vagy kevesebb = találat)
        sor = []
        csh = self.egys.get(z1, {}).get(kod, {}).get("csatahajó", 0)
        if csh:
            dob = [random.randint(1, 6) for _ in range(csh)]
            tal = sum(1 for x in dob if x <= A.EGYSEG["csatahajó"][0])
            vedok = [[k, t, A.EGYSEG[t][5]] for k, dd in self.egys.get(cel, {}).items() if self.ellenseg(kod, k) for t, n in dd.items() for _ in range(n)]
            self.veszteseg(vedok, tal)
            for k in list(self.egys.get(cel, {})):
                if self.ellenseg(kod, k): self.egys[cel][k] = {}
            for k, t, h in vedok:
                dd = self.egy(cel, k); dd[t] = dd.get(t, 0) + 1
            self.tisztit()
            sor.append(f"Partra lövés: {csh} csatahajó dob {dob} → {tal} találat a védőkre.")
        self.log(f"{A.NEV.get(kod, kod)} PARTRASZÁLLÁS itt: {cel} ({z1}-ből), {n_egys} egység.")
        nyert, csata = self.csata(kod, cel)
        return None, sor + csata

    # ---------- diplomácia ----------
    def paktum(self, a, b):
        return tuple(sorted((a, b))) in self.paktumok

    def rang(self, kod):
        """Erősorrend: (helyezés, összes ország)."""
        def pont(k):
            return self.becsult_ero(k, pontos=True) + 3 * self.bevetel(k)[0]
        elok = [k for k in self.orsz if not self.orsz[k]["kapitulalt"] and any(v == k for v in self.tulaj.values())]
        elok.sort(key=pont, reverse=True)
        return (elok.index(kod) + 1 if kod in elok else len(elok)), len(elok)

    def becsult_ero(self, kod, pontos=False):
        n = sum(sum(d.get(kod, {}).values()) for d in self.egys.values())
        if pontos: return n
        if n == 0: return "nincs hadsereg"
        lo = max(0, int(n * 0.8)); hi = int(n * 1.2 + 0.99)
        return f"kb. {lo}–{hi} egység"

    def kapcs(self, kod):
        """A játékos kapcsolata egy országgal (−5 … +5); először az ideológiákból számolva."""
        if kod not in self.kapcsolat:
            a, b = self.orsz[self.jatekos]["ideologia"], self.orsz[kod]["ideologia"]
            ellen = {frozenset(("fasizmus", "kommunizmus")), frozenset(("fasizmus", "demokrácia")), frozenset(("kommunizmus", "monarchia"))}
            self.kapcsolat[kod] = 1 if a == b else (-2 if frozenset((a, b)) in ellen else 0)
        return self.kapcsolat[kod]

    def kapcs_valt(self, kod, n):
        self.kapcsolat[kod] = max(-5, min(5, self.kapcs(kod) + n))

    def megtamadtak(self, kod):
        """Demokráciának: háborúzhat, ha már háborúban áll (megtámadták), vagy a cél egy barátját támadta."""
        return any(kod in h for h in self.haboruk)

    def diplo_esely(self, kod, mi):
        """Hány kell a kockán (d6) – ennyit vagy többet kell dobni. 7 = lehetetlen."""
        en = self.jatekos; k = self.kapcs(kod)
        azonos = self.orsz[en]["ideologia"] == self.orsz[kod]["ideologia"]
        alap = {"paktum": 4, "szovetseg": 6}[mi]
        if mi == "szovetseg" and (kod in A.NAGY and self.orsz[kod]["csapat"] and self.orsz[kod]["csapat"] != self.orsz[en]["csapat"]):
            return 7
        if self.ellenseg(en, kod): return 7
        return max(2, alap - k - (1 if azonos else 0) + (1 if kod in A.NAGY else 0))

    def kor_eleje(self):
        self.mozgott = {}

    # ---------- csata ----------
    def ertek(self, kod, tipus, tamad, elso, hely):
        t = A.EGYSEG[tipus]
        v = t[0] if tamad else t[1]
        m = self.orsz[kod]["mod"]
        v += m.get(f"{'tam' if tamad else 'ved'}_{tipus}", 0)
        if elso: v += m.get(f"elso_{'tam' if tamad else 'ved'}_{tipus}", 0)
        if tamad and elso and tipus == "harckocsi" and self.orsz[kod]["ideologia"] == "fasizmus": v += 1
        if not tamad and hely in A.T and "c" in A.T[hely][3] and self.tulaj[hely] == kod and self.orsz[kod]["ideologia"] == "monarchia": v += 1
        if hely in A.T and self.tulaj[hely] in ("SU", "FI") and (self.kor - 1) % 12 in (10, 11, 0, 1) and tamad: v -= 1   # orosz tél
        return max(0, v)

    def csata(self, tamado, hely):
        """Csata a helyen: a támadó (és barátai) a hely összes ellenséges egysége ellen. Részletes naplót ad vissza."""
        tam = {k: dict(v) for k, v in self.egys.get(hely, {}).items() if self.baratok(k, tamado)}
        ved = {k: dict(v) for k, v in self.egys.get(hely, {}).items() if self.ellenseg(tamado, k)}
        if hely in A.T:
            o = self.tulaj[hely]
            if self.ellenseg(tamado, o) and o not in ved: ved[o] = {}
        sor = []
        hp = {}
        def lista(oldal):
            L = []
            for k, d in oldal.items():
                for t, n in d.items():
                    for i in range(n): L.append([k, t, A.EGYSEG[t][5]])
            return L
        TL, VL = lista(tam), lista(ved)
        kr = 0
        while TL and VL and kr < 30:
            kr += 1
            td = [(random.randint(1, 6), e) for e in TL if A.EGYSEG[e[1]][0] > 0 or True]
            vd = [(random.randint(1, 6), e) for e in VL]
            ttal = sum(1 for d, e in td if d <= self.ertek(e[0], e[1], True, kr == 1, hely))
            vtal = sum(1 for d, e in vd if d <= self.ertek(e[0], e[1], False, kr == 1, hely))
            sor.append(f"{kr}. csatakör: támadó dob {[d for d, _ in td]} → {ttal} találat · védő dob {[d for d, _ in vd]} → {vtal} találat")
            self.veszteseg(VL, ttal); self.veszteseg(TL, vtal)
        nyert = bool(TL) and not VL
        # eredmény visszaírása
        for k in list(self.egys.get(hely, {})):
            if self.baratok(k, tamado) or self.ellenseg(tamado, k): self.egys[hely][k] = {}
        for L in (TL, VL):
            for k, t, h in L:
                d = self.egy(hely, k); d[t] = d.get(t, 0) + 1
        if nyert and hely in A.T and any(A.EGYSEG[t][6] == "f" and t != "erőd" for k, t, h in TL):
            regi = self.tulaj[hely]
            self.tulaj[hely] = tamado
            # a szárazföldi támadó repülői visszaszállnak a legközelebbi saját területre (egyszerűsítés: maradnak)
            self.log(f"{A.NEV.get(tamado, tamado)} elfoglalja: {hely} (korábban: {A.NEV.get(regi, regi)}).")
            self.kapitulacio_ellenor(regi)
        self.tisztit()
        sor.append("EREDMÉNY: " + ("a támadó győzött" if nyert else ("a védő győzött" if VL else "mindkét fél elpusztult")))
        return nyert, sor

    def veszteseg(self, L, n):
        for _ in range(n):
            if not L: return
            sebz = [e for e in L if e[1] == "csatahajó" and e[2] == 2]
            if sebz: sebz[0][2] = 1; continue
            L.sort(key=lambda e: (A.EGYSEG[e[1]][3], e[1] == "erőd"))
            L.pop(0)

    # ---------- kapituláció ----------
    def kapitulacio_ellenor(self, kod):
        if kod not in self.orsz or self.orsz[kod]["kapitulalt"]: return
        fovaros = [t for t, v in A.T.items() if v[2] == kod and "c" in v[3]]
        kezdo = [t for t, v in A.T.items() if v[2] == kod]
        if not fovaros: return
        if self.tulaj[fovaros[0]] == kod: return
        if kod in A.NAGY and sum(self.tulaj[t] != kod for t in kezdo) * 2 <= len(kezdo): return
        self.orsz[kod]["kapitulalt"] = True
        uj = self.tulaj[fovaros[0]]
        for t in kezdo:
            if self.tulaj[t] == kod: self.tulaj[t] = uj
        for ter in list(self.egys):
            self.egys[ter].pop(kod, None)
        self.haboruk = [h for h in self.haboruk if kod not in h]
        self.log(f"⚑ {A.NEV.get(kod, kod)} KAPITULÁLT. Területei {A.NEV.get(uj, uj)} kezébe kerülnek.")
        self.tisztit()
