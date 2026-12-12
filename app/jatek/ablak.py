"""Dawn of Spirits – a játék ablaka (tkinter)."""
import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from PIL import Image, ImageTk
import adat as A
import motor
import gep
import hatasok as H

ARANY = 0.72                                  # a térkép nagyítása a képernyőn
ROV = {"gyalogság": "gy", "harckocsi": "hk", "repülő": "rep", "erőd": "erőd", "szállító": "száll",
       "romboló": "romb", "tengeralattjáró": "tgal", "csatahajó": "csh"}


class Ablak:
    def __init__(self, gyoker, jatek):
        self.r = gyoker; self.j = jatek; self.valasztott = None
        gyoker.title(f"Dawn of Spirits – {A.NEV.get(jatek.jatekos)}")
        try:
            gyoker.attributes("-zoomed", True)        # teljes képernyő (Linux)
        except tk.TclError:
            gyoker.geometry(f"{gyoker.winfo_screenwidth()}x{gyoker.winfo_screenheight() - 60}")
        # bal: térkép
        bal = tk.Frame(gyoker); bal.pack(side="left", fill="both", expand=True)
        self.c = tk.Canvas(bal, bg="#cfe1ef", highlightthickness=0)
        sx = tk.Scrollbar(bal, orient="horizontal", command=self.c.xview); sy = tk.Scrollbar(bal, command=self.c.yview)
        self.c.configure(xscrollcommand=sx.set, yscrollcommand=sy.set)
        sy.pack(side="right", fill="y"); sx.pack(side="bottom", fill="x"); self.c.pack(fill="both", expand=True)
        kep = Image.open(os.path.join(A.ALAP, "kepek", "terkep-hatter.jpg"))
        self.kep = ImageTk.PhotoImage(kep.resize((int(kep.width * ARANY), int(kep.height * ARANY))))
        self.c.config(scrollregion=(0, 0, self.kep.width(), self.kep.height()))
        self.c.bind("<Button-1>", self.kattint)
        # jobb: oldalsáv
        jobb = tk.Frame(gyoker, width=430, padx=8, pady=6); jobb.pack(side="right", fill="y"); jobb.pack_propagate(False)
        self.fej = tk.Label(jobb, font=("Sans", 14, "bold"), anchor="w", justify="left"); self.fej.pack(fill="x")
        self.kincs = tk.Label(jobb, font=("Sans", 10), anchor="w", justify="left", wraplength=410); self.kincs.pack(fill="x", pady=(2, 6))
        gombok = tk.Frame(jobb); gombok.pack(fill="x")
        for i, (felirat, parancs) in enumerate([("🌳 Fókusz", self.fokusz_ablak), ("🏭 Vásárlás", self.vasarlas_ablak),
                                                ("🔬 Technológia", self.tech_ablak), ("🏗️ Építés", self.epites_ablak),
                                                ("🤝 Diplomácia", self.diplomacia_ablak), ("💾 Mentés", self.mentes),
                                                ("📜 Különleges hatások", self.kulon_ablak), ("⚔️ Csaták most", self.csatak_most),
                                                ("⏭️ KÖR VÉGE", self.kor_vege)]):
            tk.Button(gombok, text=felirat, command=parancs, width=18,
                      bg="#e8d9a8" if "KÖR" in felirat else None).grid(row=i // 2, column=i % 2, padx=2, pady=2, sticky="ew")
        # országlap
        lap = tk.Frame(jobb, relief="groove", bd=2, padx=6, pady=4); lap.pack(fill="x", pady=(8, 0))
        felso = tk.Frame(lap); felso.pack(fill="x")
        self.zaszlo = tk.Canvas(felso, width=72, height=48, highlightthickness=1, highlightbackground="#555")
        self.zaszlo.pack(side="left", padx=(0, 8))
        self.orszag_nev = tk.Label(felso, font=("Sans", 12, "bold"), anchor="w", justify="left", wraplength=300)
        self.orszag_nev.pack(side="left", fill="x")
        self.orszag_adat = tk.Label(lap, anchor="nw", justify="left", font=("Sans", 9), wraplength=400)
        self.orszag_adat.pack(fill="x", pady=(4, 0))
        self.diplo_gomb = tk.Button(lap, text="🤝 Diplomácia", command=self.diplomacia_ablak, bg="#d9e8d0")
        self.diplo_gomb.pack(fill="x", pady=(4, 0))
        self.info = tk.Label(jobb, anchor="nw", justify="left", font=("Sans", 9), relief="flat")
        self.info.pack(fill="x")
        tk.Label(jobb, text="Mozgás/támadás: kattints a saját egységeidre, majd a célra.", fg="#555", font=("Sans", 9)).pack(fill="x")
        tk.Label(jobb, text="Napló", font=("Sans", 11, "bold"), anchor="w").pack(fill="x", pady=(8, 0))
        self.naplo = tk.Text(jobb, height=10, wrap="word", font=("Sans", 9)); self.naplo.pack(fill="both", expand=True)
        self.frissit()

    # ---------- rajz ----------
    def pont(self, nev):
        lat, lon = (A.T[nev][:2] if nev in A.T else A.S[nev])
        x, y = A.XY(lat, lon); return x * ARANY, y * ARANY

    def frissit(self):
        j = self.j; c = self.c
        c.delete("all"); c.create_image(0, 0, image=self.kep, anchor="nw")
        for a in A.SZOMSZED:
            for b in A.SZOMSZED[a]:
                if a < b:
                    (x1, y1), (x2, y2) = self.pont(a), self.pont(b)
                    tenger = a in A.TENGER or b in A.TENGER
                    c.create_line(x1, y1, x2, y2, fill="#3b6fb0" if tenger else "#5a4a36", dash=(4, 3) if tenger else None, width=1.5)
        for n in A.S:
            x, y = self.pont(n)
            c.create_oval(x - 46, y - 12, x + 46, y + 12, fill="#e6f0fa", outline="#3b6fb0")
            c.create_text(x, y, text=n, font=("Sans", 7, "italic"), fill="#1d4b9a")
            self.egyseg_felirat(n, x, y + 22)
        for n, v in A.T.items():
            x, y = self.pont(n); o = j.tulaj[n]
            szin = A.SZIN.get(o, "#ffffff" if o in A.NAGY_SEMLEGES else "#e9e4d4")
            r = 14 if "c" in v[3] else 11
            vast = 4 if n == self.valasztott else (2.5 if "c" in v[3] else 1.5)
            c.create_oval(x - r, y - r, x + r, y + r, fill=szin, outline="#c0392b" if n == self.valasztott else "#222", width=vast)
            jel = "".join(s for s, k in (("🏭", "g"), ("🛢", "o"), ("⭐", "s")) if k in v[3])
            c.create_text(x, y - r - 7, text=jel, font=("Sans", 8))
            c.create_text(x, y + r + 8, text=n, font=("Sans", 8, "bold"))
            self.egyseg_felirat(n, x, y + r + 20)
        o = j.orsz[j.jatekos]
        self.fej.config(text=f"{A.NEV[j.jatekos]} · {j.kor}. kör\n{A.datum(j.kor)}")
        hab = ", ".join(A.NEV.get(b if a == j.jatekos else a) for a, b in j.haboruk if j.jatekos in (a, b)) or "senkivel"
        self.kincs.config(text=f"💰 {o['penz']}   🛢️ {o['olaj']}   · {A.IDEO_JEL.get(o['ideologia'], '')} {o['ideologia']}: {A.IDEO_BONUSZ.get(o['ideologia'], '')}\n"
                               f"Bevétel félévente: kb. {j.bevetel(j.jatekos)[0]} 💰, {j.bevetel(j.jatekos)[1]} 🛢️\n"
                               f"Háborúban: {hab}\nFókuszok: {len(o['fokuszok'])} · Tech: {', '.join(o['tech']) or '–'}")
        self.naplo.delete("1.0", "end"); self.naplo.insert("end", "\n".join(j.naplo[-60:])); self.naplo.see("end")
        self.terulet_info()

    def egyseg_felirat(self, hely, x, y):
        for i, (kod, d) in enumerate(self.j.egys.get(hely, {}).items()):
            szoveg = " ".join(f"{n}{ROV[t]}" for t, n in d.items())
            szin = A.SZIN.get(kod, "#7a6a45")
            self.c.create_text(x, y + i * 11, text=szoveg, font=("Sans", 7, "bold"), fill=szin)

    def terulet_info(self):
        n = self.valasztott
        self.orszag_lap(self.j.tulaj[n] if n in A.T else None)
        if not n: self.info.config(text=""); return
        sorok = [n + (f" · {A.NEV.get(self.j.tulaj[n])}" if n in A.T else " (tenger)")]
        if n in A.T:
            jel = A.T[n][3]
            sorok.append("Jelek: " + (", ".join(nev for nev, k in (("gyár", "g"), ("olaj", "o"), ("bánya", "b"), ("farm", "f"),
                                                                    ("kikötő", "k"), ("győzelmi város", "s"), ("főváros", "c")) if k in jel) or "–"))
            if self.j.epuletek.get(n): sorok.append("Épületek: " + ", ".join(self.j.epuletek[n]))
        for kod, d in self.j.egys.get(n, {}).items():
            sorok.append(f"{A.NEV.get(kod, kod)}: " + ", ".join(f"{v} {t}" for t, v in d.items()))
        self.info.config(text="\n".join(sorok))

    # ---------- kattintás, mozgás ----------
    def kattint(self, e):
        x, y = self.c.canvasx(e.x), self.c.canvasy(e.y)
        legk = min(list(A.T) + list(A.S), key=lambda n: (self.pont(n)[0] - x) ** 2 + (self.pont(n)[1] - y) ** 2)
        if (self.pont(legk)[0] - x) ** 2 + (self.pont(legk)[1] - y) ** 2 > 40 ** 2: return
        j = self.j
        if self.valasztott and self.valasztott != legk and j.egys.get(self.valasztott, {}).get(j.jatekos) and self.mehet(self.valasztott, legk):
            self.mozgas(self.valasztott, legk)
            self.valasztott = None
        else:
            self.valasztott = legk
        self.frissit()

    def mehet(self, honnan, hova):
        j = self.j; en = j.jatekos
        if any(t != "erőd" and hova in j.elerheto(en, honnan, t) for t in j.egys[honnan][en]): return True
        return bool(honnan in A.T and hova in A.T and j.partraszallas_lehetosegek(en, honnan, hova))

    def mozgas(self, honnan, hova):
        j = self.j; sajat = j.egys[honnan][j.jatekos]
        lehet = {t: n - j.mozgott.get(f"{honnan}|{j.jatekos}|{t}", 0) for t, n in sajat.items()
                 if t != "erőd" and hova in j.elerheto(j.jatekos, honnan, t)}
        lehet = {t: n for t, n in lehet.items() if n > 0}
        tengeri = j.partraszallas_lehetosegek(j.jatekos, honnan, hova) if honnan in A.T and hova in A.T else []
        if tengeri and (not lehet or messagebox.askyesno("Partraszállás?", f"Hajóval (szállítókkal) mész ide: {hova}?\n(Nem = szárazföldön)")):
            self.partraszallas_ablak(honnan, hova, tengeri); return
        if hova in A.T and lehet and j.semleges_hely(j.jatekos, hova):
            if not self.hadat_uzen_kerdes(j.tulaj[hova]): return
        if not lehet:
            messagebox.showinfo("Mozgás", f"Innen ({honnan}) egyik egységed sem jut el ide: {hova}.\n"
                                "Tipp: partraszálláshoz szállítóhajó kell a parti terület melletti tengeren."); return
        ab = tk.Toplevel(self.r); ab.title(f"{honnan} → {hova}"); ab.grab_set()
        tk.Label(ab, text=f"Mennyit küldesz innen: {honnan} → ide: {hova}?", font=("Sans", 11, "bold")).pack(padx=10, pady=6)
        valt = {}
        for t, n in lehet.items():
            f = tk.Frame(ab); f.pack(fill="x", padx=10)
            tk.Label(f, text=f"{t} (max. {n})", width=22, anchor="w").pack(side="left")
            v = tk.IntVar(value=n); tk.Spinbox(f, from_=0, to=n, textvariable=v, width=5).pack(side="left"); valt[t] = v
        def ok():
            for t, v in valt.items():
                if v.get() > 0:
                    hiba = j.mozgat(j.jatekos, honnan, hova, t, v.get())
                    if hiba: messagebox.showwarning("Mozgás", hiba); ab.destroy(); return
            ab.destroy()
            if j.ellenseges_hely(j.jatekos, hova):
                if messagebox.askyesno("⚔️ Támadás", f"Az egységeid ott vannak: {hova}.\n\nTámadsz MOST?\n\n"
                                       "(Nem = előbb más területekről is hozol oda egységeket; "
                                       "a csata a „⚔️ Csaták most” gombra vagy a kör végén indul.)"):
                    self.csata_itt(hova)
            self.frissit()
        tk.Button(ab, text="Indulás!", command=ok, bg="#e8d9a8").pack(pady=8)

    def partraszallas_ablak(self, honnan, hova, tengeri):
        j = self.j; kod = j.jatekos
        ab = tk.Toplevel(self.r); ab.title(f"🚢 Partraszállás: {honnan} → {hova}"); ab.grab_set()
        tk.Label(ab, text=f"Partraszállás: {honnan} → {hova}", font=("Sans", 12, "bold")).pack(padx=10, pady=6)
        utak = [f"{z0} → {z1}  ({n} szabad szállító = {2 * n} egység)" for z0, z1, n in tengeri]
        ut = tk.StringVar(value=utak[0])
        tk.Label(ab, text="Útvonal (indulás → érkezés tengere):").pack(anchor="w", padx=10)
        ttk.Combobox(ab, values=utak, textvariable=ut, state="readonly", width=60).pack(padx=10, pady=3)
        sajat = j.egys.get(honnan, {}).get(kod, {})
        valt = {}
        for tip, n in sajat.items():
            if A.EGYSEG[tip][6] != "f" or tip == "erőd": continue
            n -= j.mozgott.get(f"{honnan}|{kod}|{tip}", 0)
            if n <= 0: continue
            f = tk.Frame(ab); f.pack(fill="x", padx=10)
            tk.Label(f, text=f"{tip} (max. {n})", width=22, anchor="w").pack(side="left")
            v = tk.IntVar(value=0); tk.Spinbox(f, from_=0, to=n, textvariable=v, width=5).pack(side="left"); valt[tip] = v
        tk.Label(ab, text="Egy szállító 2 egységet visz. A csatahajóid az érkezési tengeren egyszer rálőnek a partra.",
                 fg="#555", font=("Sans", 9)).pack(padx=10, pady=4)
        def ok():
            z0, z1, n = tengeri[utak.index(ut.get())]
            egys = {t: v.get() for t, v in valt.items() if v.get() > 0}
            if not egys: ab.destroy(); return
            hiba, sor = j.partraszallas(kod, honnan, z0, z1, hova, egys)
            ab.destroy()
            if hiba: messagebox.showwarning("Partraszállás", hiba)
            elif sor: messagebox.showinfo("⚔️ Partraszállás – " + hova, "\n".join(sor))
            self.frissit()
        tk.Button(ab, text="Partraszállás!", command=ok, bg="#e8d9a8").pack(pady=8)

    # ---------- ablakok ----------
    def fokusz_ablak(self):
        j = self.j; kod = j.jatekos
        if j.orsz[kod].get("fokusz_kor") == j.kor:
            messagebox.showinfo("Fókusz", "Ebben a körben már felvettél egy fókuszt (körönként 1)."); return
        el = H.elerheto_fokuszok(j, kod)
        ab = tk.Toplevel(self.r); ab.title("Fókuszfa – most felvehető fókuszok"); ab.geometry("900x600")
        lb = tk.Listbox(ab, font=("Sans", 10)); lb.pack(fill="both", expand=True, padx=6, pady=6)
        for ag, f in el:
            lb.insert("end", f"[{ag}]  {'⭐ ' if f[3] else ''}{f[0]} · {H.fokusz_ar(j, kod, f)} 💰 – {f[2]}")
        def felvesz():
            s = lb.curselection()
            if not s: return
            hiba = H.felvesz(j, kod, *el[s[0]])
            if hiba: messagebox.showwarning("Fókusz", hiba); return
            j.orsz[kod]["fokusz_kor"] = j.kor; ab.destroy(); self.frissit()
        tk.Button(ab, text="Felveszem", command=felvesz, bg="#e8d9a8").pack(pady=4)
        tk.Label(ab, text=f"Kész fókuszok: {len(j.orsz[kod]['fokuszok'])} · Körönként 1 fókusz vehető fel.", fg="#555").pack()

    def vasarlas_ablak(self):
        j = self.j; kod = j.jatekos
        ab = tk.Toplevel(self.r); ab.title("Vásárlás (a következő körben érkezik)")
        gyarak = j.gyarak(kod)
        if not gyarak: tk.Label(ab, text="Nincs gyárad!").pack(); return
        gy = tk.StringVar(value=gyarak[0]); tip = tk.StringVar(value="gyalogság"); db = tk.IntVar(value=1)
        tk.Label(ab, text="Gyár:").grid(row=0, column=0, sticky="w", padx=6)
        ttk.Combobox(ab, values=gyarak, textvariable=gy, state="readonly").grid(row=0, column=1, padx=6, pady=3)
        tk.Label(ab, text="Egység:").grid(row=1, column=0, sticky="w", padx=6)
        ttk.Combobox(ab, values=[f"{t}" for t in A.EGYSEG], textvariable=tip, state="readonly").grid(row=1, column=1, padx=6, pady=3)
        tk.Label(ab, text="Darab:").grid(row=2, column=0, sticky="w", padx=6)
        tk.Spinbox(ab, from_=1, to=10, textvariable=db, width=5).grid(row=2, column=1, sticky="w", padx=6)
        arak = "\n".join(f"{t}: {j.ar(kod, t)[0]} 💰" + (f" + {j.ar(kod, t)[1]} 🛢️" if j.ar(kod, t)[1] else "") +
                         f"  (tám. {A.EGYSEG[t][0]}, véd. {A.EGYSEG[t][1]}, mozg. {A.EGYSEG[t][2]})" for t in A.EGYSEG)
        tk.Label(ab, text=arak, justify="left", font=("Sans", 9)).grid(row=3, column=0, columnspan=2, padx=6, pady=4)
        def vesz():
            hiba = j.vesz(kod, gy.get(), tip.get(), db.get())
            if hiba: messagebox.showwarning("Vásárlás", hiba)
            else: j.log(f"Megrendelve: {db.get()} {tip.get()} ide: {gy.get()} (a következő körben érkezik)."); self.frissit()
        tk.Button(ab, text="Megveszem", command=vesz, bg="#e8d9a8").grid(row=4, column=0, columnspan=2, pady=6)

    def tech_ablak(self):
        j = self.j; kod = j.jatekos
        ab = tk.Toplevel(self.r); ab.title("Technológia (körönként 1: 6 / 8 / 10 💰)")
        for i, (sav, nevek) in enumerate(motor.Jatek.TECH.items()):
            sz = j.tech_kovetkezo(kod, sav)
            szoveg = f"{sav}: " + " → ".join(("✔ " if k < sz else "") + n for k, n in enumerate(nevek))
            tk.Label(ab, text=szoveg, anchor="w").grid(row=i, column=0, sticky="w", padx=6, pady=3)
            def vesz(s=sav):
                hiba = j.tech_vesz(kod, s)
                if hiba: messagebox.showwarning("Technológia", hiba)
                ab.destroy(); self.frissit()
            tk.Button(ab, text="Fejlesztés" if sz < 3 else "kész", state="normal" if sz < 3 else "disabled",
                      command=vesz).grid(row=i, column=1, padx=6)

    def epites_ablak(self):
        j = self.j; kod = j.jatekos
        ter = self.valasztott
        if not ter or ter not in A.T or j.tulaj[ter] != kod:
            messagebox.showinfo("Építés", "Előbb kattints egy saját területedre a térképen!"); return
        valasz = simpledialog.askstring("Építés", f"Mit építesz itt: {ter}?\n gyár (12 💰), olajfinomító (8), mezőgazdasági üzem (5),\n kikötő (6), erőd (3)\nÍrd be a nevét:")
        if valasz:
            hiba = j.epit(kod, ter, valasz.strip())
            if hiba: messagebox.showwarning("Építés", hiba)
            self.frissit()

    def csata_itt(self, hova):
        j = self.j
        nyert, sor = j.csata(j.jatekos, hova)
        messagebox.showinfo("⚔️ Csata – " + hova, "\n".join(sor))
        j.log(f"Csata itt: {hova} – " + ("győzelem!" if nyert else "vereség."))

    def nyitott_csatak(self):
        j = self.j
        return [h for h, d in j.egys.items() if j.jatekos in d and j.ellenseges_hely(j.jatekos, h)
                and (h in A.T and j.tulaj[h] != j.jatekos or any(j.ellenseg(j.jatekos, k) for k in d))]

    def csatak_most(self):
        helyek = self.nyitott_csatak()
        if not helyek: messagebox.showinfo("Csaták", "Most nincs megkezdett támadásod."); return
        for h in helyek: self.csata_itt(h)
        self.frissit()

    # ---------- országlap és diplomácia ----------
    def zaszlo_rajz(self, cv, kod, w=72, h=48):
        cv.delete("all")
        tip, sz, jel = A.ZASZLO.get(kod, ("s", [A.SZIN.get(kod, "#bbb")], ""))
        if tip == "h":
            for i, c in enumerate(sz): cv.create_rectangle(0, i * h / len(sz), w, (i + 1) * h / len(sz), fill=c, width=0)
        elif tip == "v":
            for i, c in enumerate(sz): cv.create_rectangle(i * w / len(sz), 0, (i + 1) * w / len(sz), h, fill=c, width=0)
        elif tip == "k":
            cv.create_rectangle(0, 0, w, h, fill=sz[0], width=0)
            cv.create_rectangle(w * .3, 0, w * .44, h, fill=sz[1], width=0); cv.create_rectangle(0, h * .42, w, h * .58, fill=sz[1], width=0)
        elif tip == "u":
            cv.create_rectangle(0, 0, w, h, fill=sz[0], width=0)
            for a, b in (((0, 0), (w, h)), ((0, h), (w, 0))):
                cv.create_line(*a, *b, fill=sz[1], width=8); cv.create_line(*a, *b, fill=sz[2], width=3)
            cv.create_rectangle(w * .4, 0, w * .6, h, fill=sz[1], width=0); cv.create_rectangle(0, h * .35, w, h * .65, fill=sz[1], width=0)
            cv.create_rectangle(w * .45, 0, w * .55, h, fill=sz[2], width=0); cv.create_rectangle(0, h * .41, w, h * .59, fill=sz[2], width=0)
        else:
            cv.create_rectangle(0, 0, w, h, fill=sz[0], width=0)
        if jel == "◀":
            cv.create_polygon(0, 0, w * .45, h / 2, 0, h, fill="#11457e")
        elif jel:
            cv.create_text(w / 2 if kod != "SU" else w * .25, h / 2 if kod != "SU" else h * .3, text=jel,
                           font=("Sans", 20 if kod != "SU" else 12, "bold"), fill="#ffd700" if kod == "SU" else ("#111" if kod == "AL" else "#fff"))

    def orszag_lap(self, kod):
        self.lap_kod = kod
        j = self.j
        if not kod or kod not in j.orsz:
            self.zaszlo.delete("all"); self.orszag_nev.config(text="Kattints egy országra a térképen!")
            self.orszag_adat.config(text=""); self.diplo_gomb.config(state="disabled"); return
        self.zaszlo_rajz(self.zaszlo, kod)
        o = j.orsz[kod]; rang, ossz = j.rang(kod)
        tipus = "Nagyhatalom" if kod in A.NAGY else "Kis ország"
        self.orszag_nev.config(text=f"{A.NEV.get(kod, kod)}\n{tipus} · {rang}. a {ossz} országból")
        p, ol = j.bevetel(kod); gy = len(j.gyarak(kod))
        ter = sum(1 for v in j.tulaj.values() if v == kod)
        en = j.jatekos
        if kod == en:
            viszony = "Ez a te országod."
        else:
            viszony = ("⚔️ HÁBORÚBAN veled" if j.haboruban(en, kod) else "🤝 Szövetségesed" if j.baratok(en, kod)
                       else "🕊️ Megnemtámadási szerződés" if j.paktum(en, kod) else "Béke") + f" · kapcsolat: {j.kapcs(kod):+d}"
        sorok = [f"Ideológia: {A.IDEO_JEL.get(o['ideologia'], '')} {o['ideologia']} – {A.IDEO_BONUSZ.get(o['ideologia'], '')}",
                 f"Hadsereg: {j.becsult_ero(kod, pontos=(kod == en))}" + ("" if kod == en else " (becslés)"),
                 f"Gyárak: {gy} · Területek: {ter}",
                 f"Gazdaság: {p} 💰 + {ol} 🛢️ félévente" + (f" · kincstár: {o['penz']} 💰" if kod == en else ""),
                 f"Csapat: {o['csapat'] or 'nincs'}" + (" · ⚑ kapitulált" if o["kapitulalt"] else ""),
                 viszony]
        self.orszag_adat.config(text="\n".join(sorok))
        self.diplo_gomb.config(state="normal" if kod != en and not o["kapitulalt"] else "disabled")

    def hadat_uzen_kerdes(self, cel):
        """Megkérdezi, hogy hadat üzensz-e. Igaz, ha a háború kitört."""
        j = self.j; en = j.jatekos
        if cel in A.NAGY_SEMLEGES and cel not in ("ES",):
            messagebox.showwarning("Hadüzenet", f"{A.NEV.get(cel)} nagy semleges ország: a szabály szerint tilos megtámadni."); return False
        if j.orsz[en]["ideologia"] == "demokrácia" and not j.megtamadtak(en):
            messagebox.showwarning("Hadüzenet", "🗽 Demokrácia vagy: csak akkor üzenhetsz hadat, ha már megtámadtak.\n"
                                   "(Fókusszal válthatsz ideológiát.)"); return False
        szoveg = f"{A.NEV.get(cel)} nem áll veled háborúban.\n\nHADAT ÜZENSZ neki?"
        if j.paktum(en, cel): szoveg += "\n\n⚠️ Megnemtámadási szerződésetek van – felrúgod! (mindenkinél −1 kapcsolat)"
        if not messagebox.askyesno("⚔️ Hadüzenet", szoveg): return False
        if j.paktum(en, cel):
            for k in list(j.kapcsolat): j.kapcs_valt(k, -1)
        j.hadat_uzen(en, cel)
        j.kapcs_valt(cel, -5)
        cs = j.orsz[cel]["csapat"]
        if cs:
            for x in j.orsz:
                if x != cel and j.orsz[x]["csapat"] == cs and not j.orsz[x]["kapitulalt"]:
                    j.hadat_uzen(x, en, f"(kiáll a szövetségese, {A.NEV.get(cel)} mellett)")
        self.frissit()
        return True

    def diplomacia_ablak(self):
        j = self.j; en = j.jatekos; kod = getattr(self, "lap_kod", None)
        if not kod or kod == en or kod not in j.orsz:
            messagebox.showinfo("Diplomácia", "Előbb kattints egy MÁSIK ország területére a térképen!"); return
        if not hasattr(j, "diplo_kor"): j.diplo_kor = {}
        ab = tk.Toplevel(self.r); ab.title(f"🤝 Diplomácia – {A.NEV.get(kod)}"); ab.grab_set()
        fej = tk.Frame(ab); fej.pack(padx=10, pady=8, fill="x")
        cv = tk.Canvas(fej, width=72, height=48); cv.pack(side="left"); self.zaszlo_rajz(cv, kod)
        tk.Label(fej, text=f"  {A.NEV.get(kod)}\n  kapcsolat: {j.kapcs(kod):+d}", font=("Sans", 12, "bold"), justify="left").pack(side="left")
        volt = j.diplo_kor.get(kod) == j.kor
        if volt: tk.Label(ab, text="Ebben a körben már tárgyaltál velük (körönként 1 diplomáciai lépés országonként).", fg="#a00").pack()

        def kocka(mi, cim):
            kell = j.diplo_esely(kod, mi)
            if kell >= 7: messagebox.showinfo(cim, "Ez most nem lehetséges (háborúban álltok, vagy más csapat tagja)."); return None
            d = __import__("random").randint(1, 6)
            j.diplo_kor[kod] = j.kor
            return d >= kell, d, kell

        def paktum():
            if j.paktum(en, kod): messagebox.showinfo("Megnemtámadási szerződés", "Már van szerződésetek."); return
            e = kocka("paktum", "Megnemtámadási szerződés")
            if not e: return
            ok, d, kell = e
            if ok:
                j.paktumok.append(tuple(sorted((en, kod)))); j.kapcs_valt(kod, 1)
                j.log(f"🕊️ Megnemtámadási szerződés: {A.NEV[en]} – {A.NEV.get(kod)}.")
            messagebox.showinfo("Megnemtámadási szerződés", f"Dobás: {d} (kellett: {kell}+)\n\n" +
                                ("ELFOGADTÁK! 🕊️ A gép ritkábban támad meg (a történelmi hadüzenet 1–3 dobásnál elmarad)." if ok else "Elutasították."))
            ab.destroy(); self.frissit()

        def talalkozo():
            helyek = sorted(t for t, o in j.tulaj.items() if o in (en, kod, "CH", "SE"))
            fov = next((t for t, v in A.T.items() if v[2] == kod and "c" in v[3]), helyek[0])
            hv = tk.Toplevel(ab); hv.title("Találkozó helyszíne"); hv.grab_set()
            tk.Label(hv, text="Hol legyen a találkozó? (2 💰)\nNáluk: +1 a dobáshoz · nálad: −1 · semleges helyen: 0").pack(padx=10, pady=6)
            v = tk.StringVar(value=fov if fov in helyek else helyek[0])
            ttk.Combobox(hv, values=helyek, textvariable=v, state="readonly").pack(padx=10)
            def mehet():
                if j.orsz[en]["penz"] < 2: messagebox.showwarning("Találkozó", "Nincs 2 💰-od."); return
                j.orsz[en]["penz"] -= 2; j.diplo_kor[kod] = j.kor
                hely = v.get(); mod = 1 if j.tulaj[hely] == kod else (-1 if j.tulaj[hely] == en else 0)
                d = __import__("random").randint(1, 6); e = d + mod
                valt = -1 if e <= 2 else (1 if e <= 4 else 2)
                j.kapcs_valt(kod, valt)
                j.log(f"🤝 Találkozó itt: {hely} – {A.NEV.get(kod)}: kapcsolat {valt:+d}.")
                messagebox.showinfo("Találkozó", f"Helyszín: {hely}\nDobás: {d} {mod:+d} = {e}\n\n" +
                                    {-1: "Rossz hangulat… a kapcsolat romlik (−1).", 1: "Jó beszélgetés (+1).", 2: "Nagyszerű találkozó! (+2)"}[valt])
                hv.destroy(); ab.destroy(); self.frissit()
            tk.Button(hv, text="Találkozó!", command=mehet, bg="#e8d9a8").pack(pady=8)

        def szovetseg():
            if j.baratok(en, kod): messagebox.showinfo("Szövetség", "Már szövetségesek vagytok."); return
            e = kocka("szovetseg", "Szövetség")
            if not e: return
            ok, d, kell = e
            if ok:
                cs = j.orsz[en]["csapat"] or f"{A.NEV[en]} szövetsége"
                j.orsz[en]["csapat"] = cs; j.orsz[kod]["csapat"] = cs; j.kapcs_valt(kod, 1)
                for a, b in list(j.haboruk):
                    if en in (a, b): j.hadat_uzen(kod, b if a == en else a, "(belép a háborúba a szövetségese mellett)")
                j.log(f"🤝 SZÖVETSÉG: {A.NEV.get(kod)} csatlakozik ehhez: {cs}.")
            messagebox.showinfo("Szövetség", f"Dobás: {d} (kellett: {kell}+)\n\n" +
                                ("ELFOGADTÁK! 🤝 Mostantól szövetségesek vagytok, és belépnek a háborúidba." if ok else "Elutasították."))
            ab.destroy(); self.frissit()

        def haboru():
            if j.haboruban(en, kod): messagebox.showinfo("Háború", "Már háborúban álltok."); return
            if self.hadat_uzen_kerdes(kod): ab.destroy()

        allapot = "disabled" if volt else "normal"
        for felirat, fv, s, magy in (
                ("🕊️ Megnemtámadási szerződés", paktum, allapot, f"kell: {j.diplo_esely(kod, 'paktum')}+ a kockán"),
                ("🤝 Találkozó (választható helyszín)", talalkozo, allapot, "2 💰 · javítja a kapcsolatot"),
                ("🛡️ Szövetség", szovetseg, allapot, f"kell: {j.diplo_esely(kod, 'szovetseg')}+ a kockán" if j.diplo_esely(kod, 'szovetseg') < 7 else "most nem lehet"),
                ("⚔️ Háború", haboru, "normal", "hadüzenet")):
            f = tk.Frame(ab); f.pack(fill="x", padx=10, pady=3)
            tk.Button(f, text=felirat, command=fv, state=s, width=32, anchor="w").pack(side="left")
            tk.Label(f, text=magy, fg="#555").pack(side="left", padx=6)
        tk.Label(ab, text="Azonos ideológia és jó kapcsolat könnyít; nagyhatalmat nehezebb meggyőzni.", fg="#555",
                 font=("Sans", 9)).pack(pady=(4, 10))

    def haduzenet(self):
        j = self.j; kod = j.jatekos
        if j.kor < motor.HAB_KOR:
            messagebox.showinfo("Hadüzenet", "Békeidő van: 1939 szeptemberéig (45. kör) senki nem támadhat."); return
        nevek = sorted(f"{A.NEV[k]} ({k})" for k in j.orsz if k != kod and not j.orsz[k]["kapitulalt"] and not j.haboruban(kod, k))
        v = simpledialog.askstring("Hadüzenet", "Kinek üzensz hadat? Írd be a kódját:\n" + ", ".join(nevek))
        if not v: return
        cel = v.strip().upper()
        if cel not in j.orsz: messagebox.showwarning("Hadüzenet", "Nincs ilyen ország."); return
        if cel in A.NAGY_SEMLEGES: messagebox.showwarning("Hadüzenet", "Nagy semleges országba tilos belépni."); return
        if j.orsz[kod]["ideologia"] == "demokrácia" and not any(kod in h for h in j.haboruk):
            if not messagebox.askyesno("Hadüzenet", "Demokrácia vagy: csak akkor üzenhetsz hadat, ha megtámadtak. Biztosan (házi szabály)?"): return
        j.hadat_uzen(kod, cel); self.frissit()

    def kulon_ablak(self):
        ab = tk.Toplevel(self.r); ab.title("Különleges hatások (ezeket nem a gép számolja)")
        t = tk.Text(ab, width=110, height=30, wrap="word"); t.pack(fill="both", expand=True)
        t.insert("end", "Ezeket a fókuszhatásokat a játék nem tudja automatikusan. Ha kell, dobj kockát a szöveg szerint!\n\n"
                 + "\n\n".join(self.j.kulon[-80:]))

    def mentes(self):
        self.j.ment(); messagebox.showinfo("Mentés", "A játék elmentve (jatek/mentesek/mentes.json).")

    def kor_vege(self):
        j = self.j
        for h in self.nyitott_csatak(): self.csata_itt(h)       # a megkezdett támadások lefutnak
        gep.jatekos_kor_vege(j)
        self.valasztott = None
        j.ment()
        self.frissit()
        if j.orsz[j.jatekos]["kapitulalt"]:
            messagebox.showinfo("Vége", "Országod kapitulált. A játéknak vége."); return
        if j.kor > A.UTOLSO_KOR:
            sajat = sum(1 for t in j.tulaj if j.tulaj[t] == j.jatekos)
            messagebox.showinfo("Vége", f"1945 májusa: vége a játéknak!\nTerületeid száma: {sajat}.")
