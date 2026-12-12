# A „Dawn of Spirits” társasjáték HTML-jét állítja elő; ebből készül a PDF.
import json
import re
from terkep import T, S, xy, edges
from orszagok import NAGY, KICSI, GYOZELEM, NEHEZSEG, HONAP, UTOLSO_KOR, datum

K = "kepek/"
IK = K + "ikonok/"
FOTO = json.load(open(K + "fotok/forrasok.json"))
KICSI_NEV = {k[0]: k[1] for k in KICSI}
SZIN = {k: v["szin"] for k, v in NAGY.items()}
NAGY_SEMLEGES = {"ES", "SE", "TR", "PT", "CH"}


def ik(nev, cls="ik"):
    return f'<img class="{cls}" src="{IK}{nev}.svg" alt="">'


def foto(kulcs, cls="foto"):
    return f'<img class="{cls}" src="{K}fotok/{FOTO[kulcs]["file"]}" alt="">'


# ---------- saját, könnyen rajzolható ikonok (24×24-es négyzetben, 3 lépésben) ----------
RAJZ = {
    "gyar": ("Gyár", "+3 💰 félévente, és itt építhetsz egységeket.", False, [
        '<rect x="3" y="12" width="18" height="9"/>',
        '<polyline points="3,12 3,8 8,11 8,8 13,11 13,8 17,11"/>',
        '<rect x="17" y="4" width="3" height="8"/><rect x="6" y="16" width="3" height="5"/>']),
    "olaj": ("Olajmező", "+1 🛢️ félévente. Harckocsihoz, repülőhöz, csatahajóhoz kell.", False, [
        '<circle cx="12" cy="15" r="6"/>',
        '<polyline points="6.8,12 12,3 17.2,12"/>',
        '<path d="M9,15 A3,3 0 0 0 12,18"/>']),
    "csillag": ("Győzelmi város", "Ezekért a városokért folyik a harc. Összesen 9 van.", False, [
        '<polyline points="12,2 18,21"/>',
        '<polyline points="18,21 3,9 21,9"/>',
        '<polyline points="21,9 6,21 12,2"/>']),
    "korona": ("Főváros", "Ha elesik, abban a körben nem kapsz bevételt. A térképen vastag szélű kör.", False, [
        '<rect x="4" y="16" width="16" height="4"/>',
        '<polyline points="4,16 4,7 8,12 12,5 16,12 20,7 20,16"/>',
        '<circle cx="4" cy="6" r="1.4"/><circle cx="12" cy="4" r="1.4"/><circle cx="20" cy="6" r="1.4"/>']),
    "erod": ("Erőd", "Védekezés 3. Bábuként teszed le, de a térképre is rajzolhatod, ha állandó.", False, [
        '<rect x="5" y="10" width="14" height="11"/>',
        '<polyline points="5,10 5,6 8,6 8,8 11,8 11,6 13,6 13,8 16,8 16,6 19,6 19,10"/>',
        '<path d="M10,21 V17 A2,2 0 0 1 14,17 V21"/>']),
    "farm": ("Farm", "+1 💰 félévente. Gabona és élelem a katonáknak.", True, [
        '<rect x="5" y="11" width="14" height="10"/>',
        '<polyline points="3,12 12,4 21,12"/>',
        '<rect x="10" y="15" width="4" height="6"/><line x1="10" y1="15" x2="14" y2="21"/><line x1="14" y1="15" x2="10" y2="21"/>']),
    "banya": ("Bánya", "+2 💰 félévente. Szén és vasérc a gyáraknak.", True, [
        '<line x1="5" y1="20" x2="16" y2="9"/>',
        '<path d="M9,6 Q17,3 20,12"/>',
        '<polygon points="15,21 18,16 21,21"/>']),
    "kikoto": ("Kikötő", "Itt gyár nélkül is építhetsz hajót (csak hajót) a mellette lévő tengerre.", True, [
        '<circle cx="12" cy="4.5" r="2"/><line x1="12" y1="6.5" x2="12" y2="20"/>',
        '<line x1="8" y1="10" x2="16" y2="10"/>',
        '<path d="M5,14 Q12,25 19,14"/>']),
}
MEZO_JEL = (("gyar", "g"), ("olaj", "o"), ("banya", "b"), ("farm", "f"), ("kikoto", "k"), ("csillag", "s"))


def rajz_svg(nev, lepes=3, cls="", szin="#1d1d1b"):
    darabok = RAJZ[nev][3]
    belso = "".join(f'<g stroke="{"#c0392b" if lepes < 3 and i == lepes else szin}">{d}</g>'
                    for i, d in enumerate(darabok[:lepes + 1]))
    return (f'<svg viewBox="0 0 24 24" class="{cls}" fill="none" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">{belso}</svg>')


def ikon_lap():
    out = []
    for nev, (cim, jelentes, uj, _) in RAJZ.items():
        lep = "".join(f"<div>{rajz_svg(nev, i)}{i+1}. lépés</div>" for i in range(3))
        out.append(f'''<div class="ikon{" uj" if uj else ""}">{rajz_svg(nev, 3, "nagy")}
<h3>{cim}{" <small>★ ÚJ</small>" if uj else ""}</h3><p>{jelentes}</p><div class="lepesk">{lep}</div></div>''')
    return "".join(out)


# ---------- térkép ----------
def terkep_svg(viewbox="0 0 1305 1230", cls="terkep", jel=""):
    p = []
    for a, b in edges():
        (x1, y1) = xy(*T[a][:2]) if a in T else xy(*S[a])
        (x2, y2) = xy(*T[b][:2]) if b in T else xy(*S[b])
        p.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" class="{"et" if a in S or b in S else "ef"}"/>')
    for n, (lat, lon) in S.items():
        x, y = xy(lat, lon)
        p.append(f'<g class="sea"><rect x="{x-62:.0f}" y="{y-17:.0f}" width="124" height="34" rx="17"/>'
                 f'<text x="{x:.0f}" y="{y+6:.0f}">{n}</text></g>')
    for n, (lat, lon, o, j) in T.items():
        x, y = xy(lat, lon)
        szin = SZIN.get(o, "#fff" if o in NAGY_SEMLEGES else "#e9e4d4")
        r = 21 if "c" in j else 17
        extra = ' stroke-dasharray="5 4"' if o in NAGY_SEMLEGES else ""
        p.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{szin}" class="t{" cap" if "c" in j else ""}"{extra}/>')
        if o in NAGY_SEMLEGES:
            p.append(f'<text x="{x:.0f}" y="{y+6:.0f}" class="tilos">✕</text>')
        ikonok = [nev for nev, c in MEZO_JEL if c in j]
        for i, nev in enumerate(ikonok):
            ix = x - (len(ikonok) - 1) * 10 + i * 20
            p.append(f'<circle cx="{ix:.0f}" cy="{y-r-9:.0f}" r="10" class="ikh"/>'
                     f'<g transform="translate({ix-7:.1f},{y-r-16:.1f}) scale(0.5833)" fill="none" stroke="#1d1d1b" '
                     f'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">{"".join(RAJZ[nev][3])}</g>')
        p.append(f'<text x="{x:.0f}" y="{y+r+15:.0f}" class="tn">{n}</text>')
        if o in KICSI_NEV and o not in NAGY_SEMLEGES and KICSI_NEV[o] != n:
            p.append(f'<text x="{x:.0f}" y="{y+r+28:.0f}" class="tk">{KICSI_NEV[o]}</text>')
    return (f'<svg viewBox="{viewbox}" class="{cls}"><image href="{K}terkep-hatter.jpg" width="1305" height="1230"/>'
            + "".join(p) + jel + "</svg>")


def poszter():
    # 2 oszlop × 3 sor, fekvő A4-es lapokon
    w, h = 652.5, 410
    lapok = []
    for sor, betu in enumerate("ABC"):
        for osz in (0, 1):
            x0, y0 = osz * w, sor * h
            kod = f"{betu}{osz+1}"
            jel = (f'<g class="pjel"><rect x="{x0+8}" y="{y0+8}" width="58" height="34" rx="6"/>'
                   f'<text x="{x0+37}" y="{y0+33}">{kod}</text></g>')
            mini = "".join(
                f'<div class="{"akt" if (b, o) == (betu, osz) else ""}">{b}{o+1}</div>' for b in "ABC" for o in (0, 1))
            lapok.append(f'''<section class="lap fekvo poszter">{terkep_svg(f"{x0} {y0} {w} {h}", "pterkep", jel)}
<div class="pinfo">{jelolo("poszter" + kod)}<b>{kod}</b><div class="mini">{mini}</div><span>Vágd le a fehér szélt a vonalnál, és ragaszd össze a többi lappal.</span></div></section>''')
    return "".join(lapok)


# ---------- egységek ----------
EGYSEG = [
    ("gyalogsag", "Gyalogság", "users", 1, 2, 1, "2 💰", "Olcsó és jó védő. Ebből lesz a legtöbb. Tartsd vele a frontot!"),
    ("harckocsi", "Harckocsi", "tank", 3, 2, 2, "4 💰 + 1 🛢️", "Gyors és erős támadó. Két területet léphet, ha az elsőben nincs ellenség."),
    ("repulo", "Repülő", "plane", 3, 2, 3, "5 💰 + 1 🛢️", "Szárazföldön és tengeren is harcol. A köröd végén saját területen kell landolnia. Szárazföldi védekezésben az 1. csatakör után elmenekülhet egy szomszédos saját területre."),
    ("erod", "Erőd", "building-castle", 0, 3, 0, "3 💰", "Nem mozog és nem támad. Csak saját területre építhető, területenként legfeljebb 1."),
]
HAJO = [
    ("szallito", "Szállítóhajó", "ship", 0, 1, 2, "3 💰", "2 szárazföldi egységet visz át a tengeren. Ő maga nem lő."),
    ("rombolo", "Romboló", "anchor", 2, 2, 2, "4 💰", "Tengeralattjáró-vadász: ahol romboló van, ott a tengeralattjáró nem bújhat el."),
    ("tengeralattjaro", "Tengeralattjáró", "radar", 2, 1, 2, "4 💰", "Lopakodó: ha nincs ott ellenséges romboló, a csata után eltűnhet. Konvojokat süllyeszt."),
    ("csatahajo", "Csatahajó", "target", 4, 4, 2, "8 💰 + 1 🛢️", "A tenger királya. 2 találat kell az elsüllyesztéséhez. Partraszálláskor lőhet a partra."),
]


def egyseg_kartya(e):
    k, nev, ikon, t, v, m, ar, leiras = e
    return f'''<div class="ek">{foto(k, "ekfoto")}<div class="ekb">
<h3>{ik(ikon, "ik ikm")} {nev}</h3>
<div class="ert"><span><b>{t if t else "–"}</b>támadás</span><span><b>{v}</b>védekezés</span><span><b>{m if m else "–"}</b>mozgás</span><span class="ar"><b>{ar}</b>ár</span></div>
<p>{leiras}</p></div></div>'''


# ---------- oldalszámok ----------
# Minden oldal kap egy láthatatlan jelölőt (§kulcs§). Az első nyomtatás után a PDF szövegéből
# kiderül, melyik jelölő hányadik oldalra került, és a második körben a {{PG:kulcs}} helyére
# a valódi oldalszám kerül.
PG = {}


def jelolo(kulcs):
    return f'<i class="jel" id="p_{kulcs}">§{kulcs}§</i>'


def pg(kulcs):
    # kattintható oldalszám: a PDF-ben a megfelelő oldalra ugrik
    return f'<a class="pglink" href="#p_{kulcs}">{PG.get(kulcs, "?")}</a>'


# ---------- interaktív tartalomjegyzék és puska ----------
TART_SZABALY = [("modok", "Játékmódok, kik harcolnak?"), ("terkepkeszites", "A térkép elkészítése"),
    ("ikonok", "Rajzolható ikonok"), ("kor", "Egy kör menete"), ("egysegek", "Egységek"),
    ("hajok", "Hajók, különleges szabályok"), ("ujdonsag", "⭐ Újdonságok (tapasztalat, Spanyolország…)"),
    ("technologia", "🔬 Technológia (fegyverfejlesztés)"), ("techkoveto", "🏗️ Iparépítés, technológia-követő"),
    ("ideologia", "Ideológiák és polgárháború"), ("beke", "Béke-konferencia, SOLO mód"),
    ("idovonal", "Történelmi naptár"), ("nagy1", "Nagyhatalmak országlapjai"), ("kicsi1", "Kis országok"),
    ("terkep", "Térkép (kicsi)"), ("poszterA1", "Nagy poszter"), ("babu1", "Bábuk"), ("kincstar", "Kincstár")]


def tartalom():
    sor = lambda k, n: f'<li><a href="#p_{k}">{n}</a><span class="pont"></span>{pg(k)}</li>'
    szab = "".join(sor(k, n) for k, n in TART_SZABALY)
    nagy = "".join(f'<li><a href="#p_fa_{k}">{NAGY[k]["nev"]}</a> · <a href="#p_teljes_{k}">teljes fa</a>'
                   f'<span class="pont"></span>{pg("fa_" + k)} / {pg("teljes_" + k)}</li>' for k in NAGY_FA)
    kis = "".join(sor("kisfa_" + kod, nev) for kod, nev, *_r in KICSI)
    return f'''<section class="lap" id="tartalom">
  <div class="fej"><span>Dawn of Spirits · Tartalom</span><span class="pszam"></span></div>
  <h2>📑 Tartalomjegyzék <small style="font-size:12px;color:#777">· kattints bármelyik sorra vagy oldalszámra!</small></h2>
  <div class="ket tartalom">
    <div><h3>📖 Szabályok</h3><ul class="tj">{szab}<li><a href="#puska">⚡ Puska (1 oldalon minden)</a><span class="pont"></span></li></ul>
      <h3>🌳 Nagyhatalmak fókuszfái</h3><ul class="tj">{nagy}</ul></div>
    <div><h3>🏳️ Kis országok fókuszfái</h3><ul class="tj">{kis}</ul></div>
  </div>
  <div class="tipp">Minden oldal tetején a <b>⬆ Tartalom</b> gombbal visszajössz ide. A szövegben az <b>aláhúzott oldalszámok</b> is kattinthatók.</div>
  <div class="nyujt" style="margin-top:8px">{{{{F:gyalogsag}}}}</div>
</section>'''


def puska():
    egy = "".join(f"<tr><td>{e[1]}</td><td>{e[3]}</td><td>{e[4]}</td><td>{e[5]}</td><td>{e[6]}</td></tr>" for e in EGYSEG + HAJO)
    return f'''<section class="lap" id="puska">
  <div class="fej"><span>Dawn of Spirits · Puska</span><span class="pszam"></span></div>
  <h2>⚡ Puska · minden fontos szabály egy oldalon</h2>
  <div class="ket">
    <div><h3>Egységek</h3><table class="haboru"><tr><th>Egység</th><th>Táma­dás</th><th>Véd.</th><th>Mozgás</th><th>Ár</th></tr>{egy}</table>
      <div class="doboz"><h3>🎲 Csata</h3>Találat, ha a dobás ≤ az egység száma. A védő a legolcsóbb egységét veszíti el először. A csatahajónak 2 élete van.</div>
      <div class="doboz"><h3>⭐ Tapasztalat</h3>Megnyert csata túlélése: +1 ☆. <b>Jó</b> (☆): 1. körben +1/+1 · <b>Elit</b> (☆☆): mindig +1 támadás.</div></div>
    <div><div class="doboz"><h3>🗓️ Kör</h3>1 kör = 1 hónap (1. kör = 1936. jan.). Bevétel <b>januárban és júliusban</b>. Körönként 1 fókusz, a fában sorrendben.</div>
      <div class="doboz"><h3>🔥 Ideológiák</h3>🗽 Demokrácia: +2 💰, csak ha megtámadták · ⚡ Fasizmus: bárkinek hadat üzen, fókusz −1 💰, harckocsi +1 az 1. körben, +1 🛢️ · ☭ Kommunizmus: gyalogság 1 💰 · 👑 Monarchia: főváros védői +1 · 🕊️ Semlegesség: +1 💰</div>
      <div class="doboz"><h3>🏳️ Kapituláció</h3>Nagyhatalom: főváros + a kezdő területek több mint fele. Kis ország: a főváros eleste. Békepont: +1 terület, +3 főváros, +1 részvétel.</div>
      <div class="doboz"><h3>🔬 Technológia és ipar</h3>Körönként 1 technológia (6 / 8 / 10 💰; II. 1939-től, III. 1942-től) és 1 építkezés: gyár 12 💰, finomító 8 💰, mezőgazdasági üzem 5 💰, kikötő 6 💰.</div>
      <div class="doboz"><h3>🤖 A gép</h3>DE ×1 · IT ×2 · UK ×1,5 (1942-től) · FR soha · SU ×1,5 (megtámadva). Max. 30 gépi gyalogság egy területen.</div></div>
  </div>
  <div class="nyujt" style="margin-top:8px">{{{{F:harckocsi}}}}</div>
</section>'''


# ---------- országlapok ----------
def nagy_lap(kod):
    d = NAGY[kod]
    ut = "".join(f'<li><b class="kor">{r}.</b> <span class="ev">{datum(r, True)}</span> {t}</li>' for r, t in d["ut"])
    utak = next(l[1] for l in fa_beolvas(HOSSZU[kod])[0]["lepesek"] if l[0] == "vagy")
    fok = (f'<li>Áttekintés: <b>{pg("fa_" + kod)}. oldal</b>, a teljes fa: <b>{pg("teljes_" + kod)}. oldal</b>.</li>'
           f'<li>⭐ Történelmi út: <b>{utak[0][0]}</b></li>'
           f'<li>Más utak: {", ".join(u[0] for u in utak[1:])}</li>')
    egy = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in d["egysegek"])
    gy = GYOZELEM[kod]
    return f'''<div class="orszag" style="--c:{d["szin"]}">
<div class="ofej">{ik(d["ikon"], "ik ofik")}<div><h3>{d["nev"]}</h3><span>{d["csapat"]} · nehézség solo módban: {NEHEZSEG[kod]}</span></div>
<div class="szemely">Személyiség<b>{d["szemely"]}</b></div></div>
<p class="leir">{d["leiras"]}</p>
<div class="okt">
<div><h4>{ik("cpu")} Ha a gép irányítja</h4><p>{d["gep"]}</p><p><b>Vásárlási sor:</b> {d["lista"]}</p>
<h4>{ik("checklist")} Kezdés · {d["kezdo"]}</h4><table>{egy}</table></div>
<div><h4>{ik("route")} Történelmi út</h4><ul class="ut">{ut}</ul></div>
</div>
<div class="okt">
<div><h4>{ik("bulb")} Fókuszfa</h4><ul class="fok">{fok}</ul></div>
<div><h4>{ik("trophy")} Solo győzelem (a játék végén)</h4><ul class="gy"><li><b>Győzelem:</b> {gy[0]}</li><li><b>Döntetlen:</b> {gy[1]}</li><li><b>Vereség:</b> {gy[2]}</li></ul></div>
</div></div>'''


def kicsi_lapok():
    out = []
    for kod, nev, szem, szab, egys, ut in KICSI:
        utl = "".join(f'<li><b class="kor">{r}.</b> <span class="ev">{datum(r, True)}</span> {t}</li>' for r, t in ut) \
            or "<li>Végig semleges marad.</li>"
        n = fa_db(fa_beolvas(f"kis_fak/{kod}.txt"))
        out.append(f'''<div class="kicsi{" tilosk" if kod in NAGY_SEMLEGES else ""}"><h3>{nev} <span class="szem">{szem}</span></h3>
<p>{szab}</p><p class="egy">{ik("users")} {egys}</p><ul class="ut">{utl}</ul>
<p class="kfa">{ik("bulb")} Fókuszfa: {n} fókusz · {pg("kisfa_" + kod)}. oldal</p></div>''')
    return out


# ---------- naptár (idővonal hónapokra) ----------
ROVID = {"DE": "Német", "IT": "Olasz", "UK": "Brit", "FR": "Francia", "SU": "Szovjet"}


def naptar(evek):
    esem = {}
    for kod, d in NAGY.items():
        for r, t in d["ut"]:
            esem.setdefault(r, []).append(f'<span class="ne" style="--c:{d["szin"]}"><b>{ROVID[kod]}:</b> {t}</span>')
    for kod, nev, _, _, _, ut in KICSI:
        for r, t in ut:
            esem.setdefault(r, []).append(f'<span class="ne kis"><b>{nev}:</b> {t}</span>')
    fej = "".join(f"<th>{h[:3]}</th>" for h in HONAP)
    sorok = ""
    for ev in evek:
        cellak = ""
        for ho in range(12):
            kor = (ev - 1936) * 12 + ho + 1
            if kor > UTOLSO_KOR:
                cellak += '<td class="ures">vége</td>'
                continue
            cls = ("tel " if ho in (10, 11, 0, 1) else "") + ("hab" if kor >= 45 else "beke")
            cellak += f'<td class="{cls}"><span class="ksz">{kor}.</span>{"".join(esem.get(kor, []))}</td>'
        sorok += f"<tr><th class='ev'>{ev}</th>{cellak}</tr>"
    return f"<table class='naptar'><tr><th></th>{fej}</tr>{sorok}</table>"


# ---------- fókuszfák ----------
NAGY_FA = ("DE", "IT", "UK", "FR", "SU")
HOSSZU = {"DE": "fa_de.txt", "IT": "fa_it.txt", "UK": "fa_uk.txt", "FR": "fa_fr.txt", "SU": "fa_su.txt"}
# a fókusznapló sormagassága (mm), hogy a fa utolsó oldalát kitöltse
NAPLO_SOR = {"DE": 14, "IT": 14, "UK": 14, "FR": 14, "SU": 14}


def fokusz_doboz(f, cls=""):
    nev, ar, hatas, kor = f
    korj = f'<span class="fkor">{kor}. kör · {datum(kor, True)}</span>' if kor else ""
    return (f'<div class="fd {cls}"><div class="fdf"><span class="pipa"></span><b>{nev}</b></div>'
            f'<div class="fdc"><span class="far">{ar}</span>{korj}</div><p>{hatas}</p></div>')


def fa_beolvas(fajl):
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
            agak[-1]["lepesek"].append(csop)
            csop = None
        else:
            r = [x.strip() for x in sor.split("|")]
            f = (r[0], r[1], r[2], int(r[3]) if len(r) > 3 and r[3] else None)
            if csop:
                csop[1].append(f)
            else:
                agak[-1]["lepesek"].append(("n", [f]))
    return agak


def fa_db(agak):
    return sum(len(l[1]) for a in agak for l in a["lepesek"])


def agak_html(agak):
    out = []
    for a in agak:
        lep = []
        for tip, lista in a["lepesek"]:
            if tip == "n":
                lep.append(fokusz_doboz(lista[0], "tortf" if lista[0][3] else ""))
            else:
                cim = "VAGY · csak egyet választhatsz 🔒" if tip == "vagy" else "ÉS · mindegyik felvehető"
                elv = '<div class="vagyj">vagy</div>' if tip == "vagy" else ""
                lep.append(f'<div class="csop {tip}"><div class="csopc">{cim}</div>'
                           + elv.join(fokusz_doboz(f, "tortf" if f[3] else "") for f in lista) + "</div>")
        out.append(f'''<div class="ag"><div class="agf">{ik(a["ikon"])}<div><b>{a["nev"]}</b><small>{a["felt"]}</small></div></div>
{'<div class="nyil">▼</div>'.join(lep)}</div>''')
    return "".join(out)


def naplo(sor_mm):
    fej = "".join(f"<th>{h[:3]}</th>" for h in HONAP)
    sorok = "".join(f"<tr><td>{ev}</td>{'<td></td>' * 12}</tr>" for ev in range(1936, 1946))
    return (f'<div class="terv" style="--sor:{sor_mm}mm"><h3>{ik("calendar-event")} Fókusznaplóm · '
            f'írd be, melyik hónapban melyik fókuszt pipáltad ki (körönként 1)</h3>'
            f'<table><tr><th></th>{fej}</tr>{sorok}</table></div>')


def hosszu_fa(kod):
    d = NAGY[kod]
    agak = fa_beolvas(HOSSZU[kod])
    return f'''<section class="hosszu" style="--c:{d["szin"]}">{jelolo("teljes_" + kod)}
<h2>{ik(d["ikon"])} {d["nev"]} · teljes fókuszfa <small class="db">{fa_db(agak)} fókusz</small></h2>
<div class="hf">{agak_html(agak)}</div>{naplo(NAPLO_SOR[kod])}</section>'''


def kis_fak():
    out = []
    for i, (kod, nev, szem, *_r) in enumerate(KICSI):
        agak = fa_beolvas(f"kis_fak/{kod}.txt")
        out.append(f'''<div class="kisfa">{jelolo("kisfa_" + kod)}
<h2 class="kish2">{ik("flag")} {nev} · fókuszfa <small class="db">{szem} · {fa_db(agak)} fókusz</small></h2>
<div class="hf">{agak_html(agak)}</div></div>''')
    return f'''<section class="hosszu kisek" style="--c:#8a7a55">{jelolo("kisfa")}
<div class="nagyfa"><b>A kis országok fókuszfái.</b> Ha egy kis országgal játszol: a bevételed ugyanúgy jár, mint a nagyhatalmaknak,
a fővárosod kis gyárként működik (körönként legfeljebb 2 egységet tehetsz le), és körönként 1 fókuszt pipálhatsz ki.
Ha a gép irányítja a kis országot, csak a ⭐ történelmi fókuszokat veszi fel, a megadott hónapban, ingyen.</div>
{"".join(out)}{naplo(6.5)}</section>'''


def attekinto_lap(kod):
    d = NAGY[kod]
    agak = fa_beolvas(HOSSZU[kod])
    pol = agak[0]
    utak = next(l[1] for l in pol["lepesek"] if l[0] == "vagy")
    kartyak = ""
    for a in agak[1:]:
        nevek = [f[0] for _, l in a["lepesek"] for f in l]
        kartyak += (f'<div class="agk"><h3>{ik(a["ikon"])} {a["nev"]} <span>{len(nevek)} fókusz</span></h3>'
                    f'<p class="felt">{a["felt"]}</p><p>{" → ".join(nevek)}</p></div>')
    utk = "".join(f'<div class="utk{" tort" if f[3] else ""}"><b>{"⭐ " if f[3] else ""}{f[0]}</b><span>{f[1]}</span></div>' for f in utak)
    return f'''<section class="lap fa" style="--c:{d["szin"]}">
<div class="fej"><span>Dawn of Spirits · Fókuszfa{jelolo("fa_" + kod)}</span><span class="pszam"></span></div>
<h2>{ik(d["ikon"])} {d["nev"]} · fókuszfa (áttekintés)</h2>
<div class="nagyfa"><b>{fa_db(agak)} fókusz, {len(agak)} ág.</b> A teljes fa a <b>{pg("teljes_" + kod)}. oldalon</b> kezdődik (a füzet végén). Itt csak az ágakat látod, hogy könnyebb legyen tervezni.</div>
<div class="gyoker"><b>{pol["lepesek"][0][1][0][0]} → melyik út?</b><span>🔒 Ezek közül csak egyet választhatsz. Mindegyik egy saját ágat nyit meg.</span></div>
<div class="utsor">{utk}</div>
<div class="agkk">{kartyak}</div>
</section>'''


# ---------- bábuk ----------
BABU_DB = {"users": 14, "tank": 7, "plane": 4, "building-castle": 2, "ship": 3, "anchor": 3, "radar": 3, "target": 2}
BABU_NEMZET = {"DE": 1, "IT": 0.8, "UK": 1, "FR": 0.5, "SU": 1}


def babuk():
    lapok = []
    for csoport in (("DE", "IT"), ("UK", "FR", "SU")):
        t = []
        for n in csoport:
            szin = SZIN[n]
            for ikon, db in BABU_DB.items():
                for _ in range(max(1, round(db * BABU_NEMZET[n]))):
                    t.append(f'<div class="bb" style="--c:{szin}">{ik(ikon, "ik bbik")}</div>')
            for _ in range(8 if n != "FR" else 3):
                t.append(f'<div class="bb zz" style="--c:{szin}">{ik("flag", "ik bbik")}</div>')
        lapok.append(t)
    sem = [f'<div class="bb sem">{ik(i, "ik bbik")}</div>' for i, db in (("users", 30), ("tank", 2), ("building-castle", 3)) for _ in range(db)]
    sem += [f'<div class="bb kisz">{ik("hourglass", "ik bbik")}</div>' for _ in range(10)]
    sem += [f'<div class="bb laz">{ik("flame", "ik bbik")}</div>' for _ in range(11)]
    sem += [f'<div class="bb bab">{ik("link", "ik bbik")}</div>' for _ in range(11)]
    lapok.append(sem)
    return lapok


def kincstar():
    # bevétel csak januárban és júliusban van: 1936. jan. – 1945. jan. = 19 bevétel
    bev = [k for k in range(1, UTOLSO_KOR + 1) if (k - 1) % 6 == 0]
    out = []
    for n in ("DE", "IT", "UK", "FR", "SU"):
        d = NAGY[n]
        sor = "".join(f"<tr><td>{datum(k, True)}</td><td></td><td></td><td></td><td></td></tr>" for k in bev)
        out.append(f'''<div class="ks" style="--c:{d["szin"]}"><h3><span class="pont"></span>{d["nev"]}</h3>
<table><tr><th>Bevétel</th><th>💰</th><th>🛢️</th><th>Megvettem</th><th>Maradt</th></tr>{sor}</table></div>''')
    return "".join(out)


def forrasok():
    return "".join(f'<li><b>{f["title"]}</b> – {f["author"]} · {f["license"]}</li>' for f in FOTO.values())


# ---------- összerakás ----------
def osszerak():
    babu = babuk()
    kicsik = kicsi_lapok()
    html = open("sablon.html").read()
    for kulcs, ertek in {
        "{{TERKEP}}": terkep_svg(),
        "{{POSZTER}}": poszter(),
        "{{EGYSEGEK}}": "".join(map(egyseg_kartya, EGYSEG)),
        "{{HAJOK}}": "".join(map(egyseg_kartya, HAJO)),
        "{{NAGY_DE_IT}}": nagy_lap("DE") + nagy_lap("IT"),
        "{{NAGY_UK_FR}}": nagy_lap("UK") + nagy_lap("FR"),
        "{{NAGY_SU}}": nagy_lap("SU"),
        "{{KICSI1}}": "".join(kicsik[:10]),
        "{{KICSI2}}": "".join(kicsik[10:]),
        "{{NAPTAR1}}": naptar(range(1936, 1941)),
        "{{NAPTAR2}}": naptar(range(1941, 1946)),
        "{{BABU1}}": "".join(babu[0]),
        "{{BABU2}}": "".join(babu[1]),
        "{{BABU3}}": "".join(babu[2]),
        "{{KINCSTAR}}": kincstar(),
        "{{FORRASOK}}": forrasok(),
        "{{IKONOK}}": ikon_lap(),
        "{{FOKUSZFAK}}": "".join(attekinto_lap(k) for k in NAGY_FA),
        "{{HOSSZU_FAK}}": "".join(hosszu_fa(k) for k in NAGY_FA),
        "{{KIS_FAK}}": kis_fak(),
        "{{TARTALOM}}": tartalom(),
        "{{PUSKA}}": puska(),
    }.items():
        html = html.replace(kulcs, ertek)
    html = re.sub(r"\{\{J:(\w+)\}\}", lambda m: jelolo(m.group(1)), html)
    html = html.replace('<span class="pszam"></span>', '<a class="fel" href="#tartalom">⬆ Tartalom</a><span class="pszam"></span>')
    html = re.sub(r"\{\{PG:(\w+)\}\}", lambda m: pg(m.group(1)), html)
    html = re.sub(r"\{\{R:(\w+)\}\}", lambda m: rajz_svg(m.group(1), 3, "ik"), html)
    html = re.sub(r"\{\{F:(\w+)(?::([\w ]+))?\}\}", lambda m: foto(m.group(1), m.group(2) or "foto"), html)
    html = re.sub(r"\{\{I:([\w-]+)(?::([\w ]+))?\}\}", lambda m: ik(m.group(1), "ik " + (m.group(2) or "")), html)
    return html


def nyomtat():
    import os
    import subprocess
    open("dawn-of-spirits.html", "w").write(osszerak())
    subprocess.run(["microsoft-edge", "--headless", "--disable-gpu", "--no-pdf-header-footer", "--generate-pdf-document-outline",
                    "--allow-file-access-from-files", f"--print-to-pdf={os.getcwd()}/dawn-of-spirits.pdf",
                    f"file://{os.getcwd()}/dawn-of-spirits.html"], capture_output=True)
    oldalak = subprocess.run(["pdftotext", "dawn-of-spirits.pdf", "-"], capture_output=True, text=True).stdout.split("\f")
    talalt = {}
    for i, szoveg in enumerate(oldalak, 1):
        for kulcs in re.findall(r"§(\w+)§", szoveg):
            talalt.setdefault(kulcs, i)
    return talalt, len(oldalak) - 1


# két kör: az első után már tudjuk az oldalszámokat
for _ in range(3):
    uj, db = nyomtat()
    if uj == PG:
        break
    PG = uj
print(f"kész: {db} oldal")

import os
# a végső PDF-et Ghostscripttel átírjuk, hogy minden PDF-olvasó meg tudja nyitni (és kisebb legyen)
import subprocess
subprocess.run(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.5",
                "-dPDFSETTINGS=/printer", "-sOutputFile=dawn-of-spirits-kesz.pdf", "dawn-of-spirits.pdf"], check=True)
os.replace("dawn-of-spirits-kesz.pdf", "dawn-of-spirits.pdf")
