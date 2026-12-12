# Tintatakarékos, rövid nyomtatási változat (kb. 35 oldal). Az eredeti PDF-et és a general.py-t NEM módosítja.
# Használat:  python3 nyomtatas.py   →  dawn-of-spirits-nyomtatas.pdf
import os, re, subprocess, sys

ALAP = 11.4     # a szabályoldalak betűmérete (px)
FA = 9.0       # a fókuszfák betűmérete (px)
if len(sys.argv) > 2:
    ALAP, FA = float(sys.argv[1]), float(sys.argv[2])

# a general.py függvényeinek betöltése a PDF-nyomtatás nélkül
src = open("general.py", encoding="utf-8").read()
src = src[:src.index("# két kör")]
g = {"__name__": "nyomtatas"}
exec(compile(src, "general.py", "exec"), g)



def agak_tomor(agak):
    """Tömör, szöveges fókuszfa a nyomtatáshoz: ☐ Név · ár · kör – hatás (kipipálható)."""
    def f_sor(f):
        nev, ar, hat, kor = f
        kor_s = f" · {kor}. kör" if kor else ""
        return f'<div class="fs"><b>☐ {"⭐" if kor else ""}{nev}</b> <span class="fa">{ar}{kor_s}</span> – {hat}</div>'
    out = []
    for a in agak:
        sorok = []
        for tip, lista in a["lepesek"]:
            if tip == "n":
                sorok.append(f_sor(lista[0]))
            else:
                cim = "VAGY (csak egyet):" if tip == "vagy" else "ÉS (mindegyik felvehető):"
                sorok.append(f'<div class="fcs"><i>{cim}</i>' + "".join(f_sor(f) for f in lista) + "</div>")
        out.append(f'<div class="agc"><div class="agcf"><b>{a["nev"]}</b> <i>{a["felt"]}</i></div>{"".join(sorok)}</div>')
    return "".join(out)


g["agak_html"] = agak_tomor


def egyseg_tomor(e):
    k, nev, ikon, ta, v, m, ar, leiras = e
    return f'<div class="ekc"><b>{nev}</b> – támadás {ta or "–"}, védekezés {v}, mozgás {m or "–"}, ár {ar}. {leiras}</div>'


g["egyseg_kartya"] = egyseg_tomor


def naptar_tomor(evek):
    """Tömör naptár: évenként egy bekezdés, hónap + események."""
    esem = {}
    for kod, d in g["NAGY"].items():
        for r, tx in d["ut"]:
            esem.setdefault(r, []).append(f"<b>{g['ROVID'][kod]}:</b> {tx}")
    for kod, nev, _, _, _, ut in g["KICSI"]:
        for r, tx in ut:
            esem.setdefault(r, []).append(f"<b>{nev}:</b> {tx}")
    out = ""
    for ev in evek:
        reszek = []
        for ho in range(12):
            kor = (ev - 1936) * 12 + ho + 1
            if kor in esem:
                reszek.append(f"<u>{kor}. ({g['HONAP'][ho][:3]})</u> " + "; ".join(esem[kor]))
        out += f'<p class="nap"><b>{ev}</b> · ' + " · ".join(reszek) + "</p>"
    return out


g["naptar"] = naptar_tomor

CSS = f"""
<style>
/* ---- TINTATAKARÉKOS NYOMTATÁS ---- */
@page {{ size: A4 portrait; margin: 9mm 9mm; }}
@page fekvo {{ size: A4 portrait; margin: 9mm 9mm; }}
@page hosszu {{ size: A4 portrait; margin: 9mm 9mm; }}
html, body {{ background: #fff !important; color: #000 !important; }}
body {{ font-size: {ALAP}px !important; line-height: 1.32 !important; }}
* {{ box-shadow: none !important; text-shadow: none !important; }}
img, .foto, .ekfoto, .nyujt, .felirat, .nincskep {{ display: none !important; }}
.lap, .lap.fekvo, .hosszu {{ width: auto !important; height: auto !important; min-height: 0 !important; padding: 0 !important;
   overflow: visible !important; break-after: auto !important; break-before: auto !important; page: auto !important; display: block !important; }}
.lap {{ margin-bottom: 4mm; }}
.lap.fekvo {{ display: block !important; }}
.fej {{ display: none !important; }}
h1 {{ font-size: 26px !important; color: #000 !important; }}
h2 {{ font-size: {ALAP + 3.5}px !important; margin: 5px 0 3px !important; color: #000 !important; border-bottom: 1px solid #999 !important; break-after: avoid; }}
h3 {{ font-size: {ALAP + 1.2}px !important; margin: 3px 0 2px !important; color: #000 !important; }}
.doboz, .tipp, .mod, .lepes, .ideo, .orszag, .kicsi, .utk, .agk, .nagyfa, .gyoker, .terv, .ks {{
   background: #fff !important; border: 0.6px solid #888 !important; border-left-width: 0.6px !important; padding: 3px 5px !important; margin: 3px 0 !important; }}
[style*="background"] {{ background: #fff !important; }}
.ket, .harom {{ gap: 6px !important; }}
table, th, td {{ background: #fff !important; color: #000 !important; border-color: #999 !important; }}
th {{ font-weight: 700; }}
.cimke, .db, .kor, .ev, .szemely b, .pont {{ background: #fff !important; color: #000 !important; border: 0.6px solid #888; }}

a, a.pglink {{ color: #000 !important; text-decoration: none !important; }}
.borito .kep {{ height: auto !important; background: #fff !important; }}
.borito .cim {{ position: static !important; color: #000 !important; background: #fff !important; padding: 0 !important; }}
.borito .also {{ background: #fff !important; color: #000 !important; }}
/* fókuszfák: 4 hasáb, apró betű */
.hf {{ column-count: 4 !important; column-gap: 5px !important; font-size: {FA}px !important; line-height: 1.22 !important; }}
.hf * {{ background: #fff !important; color: #000 !important; }}
.ag {{ margin-bottom: 4px !important; break-inside: auto; }}
.hosszu h2, .kish2 {{ font-size: {FA + 4}px !important; }}
.kisfa {{ break-before: auto !important; }}
.terv {{ display: none !important; }}
.agc {{ break-inside: auto; margin-bottom: 3px; }}
.agcf {{ border-bottom: 0.6px solid #000; margin: 2px 0 1px; }}
.fs {{ margin: 0 0 1px; break-inside: avoid; }}
.fs .fa {{ color: #444 !important; }}
.fcs {{ border-left: 1.2px solid #000; padding-left: 3px; margin: 1px 0; }}   /* üres fókusznapló-táblák: tinta */
/* térkép: háttérkép nélkül, kisebb */
svg.terkep {{ width: 100% !important; height: auto !important; max-height: 170mm; break-inside: avoid; }}
.lap.fekvo {{ break-before: page !important; break-inside: avoid !important; }}
.naptar td, .naptar th {{ font-size: {ALAP - 1.6}px !important; padding: 1px 2px !important; }}
.ne {{ background: #fff !important; color: #000 !important; border: 0.5px solid #aaa !important; }}
/* ---- MÉG TAKARÉKOSABB: kevés fekete, nincs ikon, egy szabályoldal = egy lap ---- */
body {{ color: #555 !important; }}
h1, h2, h3, b, strong, th {{ color: #3a3a3a !important; font-weight: 600 !important; }}
h2 {{ border-bottom: 0.5px solid #bbb !important; }}
.ik, svg.ik, .ofik, .bbik {{ display: none !important; }}
.doboz, .tipp, .mod, .lepes, .ideo, .orszag, .kicsi, .utk, .agk, .nagyfa, .gyoker, .ks, .fcs {{ border-color: #c8c8c8 !important; }}
table, th, td {{ border-color: #c8c8c8 !important; border-width: 0.5px !important; }}
.agcf {{ border-bottom: 0.5px solid #aaa !important; }}
.fcs {{ border-left: 0.8px solid #aaa !important; }}
.lap {{ break-inside: auto !important; }}
.doboz, .tipp, .mod, .lepes, .ideo, .ekc, tr, .kicsi, .orszag .okt > div, .fs {{ break-inside: avoid !important; }}
.egysegek {{ display: block !important; }} .ekc {{ margin: 2px 0; }}
.ket, .harom, .okt, .kicsik, .orszagok {{ display: block !important; }} .ket > *, .harom > * {{ margin-bottom: 3px; }}
svg.terkep circle {{ fill-opacity: 0.25 !important; stroke-width: 1px !important; stroke: #888 !important; }}
svg.terkep line {{ stroke: #aaa !important; stroke-width: 1.2px !important; }}
svg.terkep text {{ fill: #555 !important; }}
svg.terkep .sea rect {{ fill: #fff !important; stroke: #bbb !important; }}
.cimke, .db, .kor, .ev, .szemely b, .pont {{ border-color: #bbb !important; }}
.nap {{ margin: 2px 0 4px; break-inside: avoid; }}
/* SEMMI KITÖLTÖTT HÁTTÉR (nincs fekete paca) */
*:not(svg):not(svg *) {{ background: transparent !important; }}
*:not(svg *) {{ color: #4a4a4a !important; }}
h1, h2, h3, b, strong, th {{ color: #333 !important; }}
.sz, .kor, .ev, .szem, .cimke, .db, .ksz, .nj {{ border: 0.5px solid #bbb !important; border-radius: 3px; padding: 0 2px; }}
.lepes .sz {{ width: auto !important; height: auto !important; min-width: 0 !important; }}
</style>
"""


def kivag(html, nyito_minta, elejen):
    """Kivágja a nyito_minta-val kezdődő <section> elemeket (beágyazás nélküli section-ök)."""
    while True:
        i = html.find(nyito_minta)
        if i < 0:
            return html
        i = html.rfind("<section", 0, i + 1) if not html.startswith("<section", i) else i
        j = html.index("</section>", i) + len("</section>")
        html = html[:i] + html[j:]


def keszit():
    html = g["osszerak"]()
    # nagy poszter, bábuk, kincstár, fókuszfa-áttekintők ki
    html = re.sub(r'<section class="lap fekvo poszter">.*?</section>', "", html, flags=re.S)
    html = re.sub(r'<section class="lap fa"[^>]*>.*?</section>', "", html, flags=re.S)
    html = re.sub(r'<h2[^>]*>[^<]*Technológia-követő</h2>\s*<table class="haboru koveto">.*?</table>', "", html, flags=re.S)
    for kulcs in ("babu1", "babu2", "babu3", "kincstar", "ikonok", "terkepkeszites"):
        m = re.search(r'id="p_' + kulcs + '"', html)
        if m:
            i = html.rfind("<section", 0, m.start())
            j = html.index("</section>", m.start()) + len("</section>")
            html = html[:i] + html[j:]
    # tartalomjegyzék ki (nyomtatásban nincs értelme)
    html = re.sub(r'<section class="lap" id="tartalom">.*?</section>', "", html, flags=re.S)
    # emojik helyett szöveg: pénz = $, olaj = "olaj", történelmi fókusz = *
    html = html.replace("💰", "$").replace("🛢️", " olaj").replace("🛢", " olaj").replace("⭐", "*")
    html = re.sub("[\U0001F000-\U0001FAFF\u2600-\u2604\u2607-\u260F\u2611-\u26FF\u2700-\u2714\u2716-\u27BF\uFE0F\u200D\u2B05-\u2B55]", "", html)
    # térkép háttérképe ki
    html = re.sub(r'<image href="[^"]*terkep-hatter\.jpg"[^>]*/>', "", html)
    html = html.replace("</head>", CSS + "</head>")
    return html


def nyomtat(html):
    open("dawn-of-spirits-nyomtatas.html", "w", encoding="utf-8").write(html)
    cwd = os.getcwd()
    subprocess.run(["microsoft-edge", "--headless", "--disable-gpu", "--no-pdf-header-footer", "--generate-pdf-document-outline",
                    "--allow-file-access-from-files", f"--print-to-pdf={cwd}/dawn-of-spirits-nyomtatas.pdf",
                    f"file://{cwd}/dawn-of-spirits-nyomtatas.html"], capture_output=True)
    lapok = subprocess.run(["pdftotext", "dawn-of-spirits-nyomtatas.pdf", "-"], capture_output=True, text=True).stdout.split("\f")
    talalt = {}
    for i, sz in enumerate(lapok, 1):
        for k in re.findall(r"§(\w+)§", sz):
            talalt.setdefault(k, i)
    return talalt, len(lapok) - 1


for _ in range(1 if os.environ.get('GYORS') else 3):
    uj, db = nyomtat(keszit())
    if uj == g["PG"]:
        break
    g["PG"].clear(); g["PG"].update(uj)
print(f"nyomtatási változat kész: {db} oldal (betű: {ALAP}px, fák: {FA}px)")
