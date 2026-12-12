# Tintatakarékos, de szép előlap külön PDF-ben (a nyomtatási változathoz). Az eredeti fájlokat nem módosítja.
import os, subprocess

src = open("general.py", encoding="utf-8").read()
src = src[:src.index("# két kör")]
g = {"__name__": "elolap"}
exec(compile(src, "general.py", "exec"), g)

terkep = g["terkep_svg"]()
import re
terkep = re.sub(r'<image href="[^"]*terkep-hatter\.jpg"[^>]*/>', "", terkep)

html = f"""<!doctype html><html lang="hu"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;700&family=Noto+Sans:wght@400;600&display=swap" rel="stylesheet">
<style>
@page {{ size: A4 portrait; margin: 0; }}
html, body {{ margin: 0; background: #fff; }}
.lap {{ width: 210mm; height: 297mm; box-sizing: border-box; padding: 14mm; position: relative; font-family: "Noto Sans", sans-serif; color: #555; }}
.keret {{ position: absolute; inset: 9mm; border: 0.8px solid #999; }}
.keret2 {{ position: absolute; inset: 11mm; border: 0.4px solid #bbb; }}
.sarok {{ position: absolute; width: 9mm; height: 9mm; border: 0.8px solid #999; }}
.s1 {{ top: 7mm; left: 7mm; border-right: none; border-bottom: none; }}
.s2 {{ top: 7mm; right: 7mm; border-left: none; border-bottom: none; }}
.s3 {{ bottom: 7mm; left: 7mm; border-right: none; border-top: none; }}
.s4 {{ bottom: 7mm; right: 7mm; border-left: none; border-top: none; }}
.fel {{ text-align: center; margin-top: 16mm; letter-spacing: 6px; font-size: 11px; color: #777; }}
h1 {{ font-family: "Cinzel", serif; font-weight: 700; font-size: 64px; letter-spacing: 6px; text-align: center; margin: 6mm 0 2mm;
     color: transparent; -webkit-text-stroke: 1.1px #555; }}
.al {{ font-family: "Cinzel", serif; text-align: center; font-size: 20px; letter-spacing: 8px; color: #666; margin: 0; }}
.vonal {{ width: 60%; margin: 6mm auto; border-top: 0.6px solid #aaa; position: relative; }}
.vonal span {{ position: absolute; left: 50%; top: -7px; transform: translateX(-50%); background: #fff; padding: 0 8px; font-size: 11px; color: #888; }}
.terkep {{ display: block; width: 100%; height: auto; margin: 4mm 0 0; }}
/* a térkép csak vékony vonalakkal, kitöltés nélkül */
.terkep circle {{ fill: none !important; stroke: #999 !important; stroke-width: 1.2px !important; }}
.terkep circle.ikh {{ display: none; }}
.terkep g[transform] {{ display: none; }}
.terkep line {{ stroke: #c4c4c4 !important; stroke-width: 1.1px !important; stroke-dasharray: none; }}
.terkep text {{ fill: #8a8a8a !important; font-size: 13px; }}
.terkep .sea rect {{ fill: none !important; stroke: #d0d0d0 !important; }}
.terkep .sea text {{ fill: #9aa !important; font-style: italic; }}
.terkep .tk, .terkep .tilos {{ display: none; }}
.also {{ position: absolute; left: 14mm; right: 14mm; bottom: 18mm; display: flex; justify-content: space-around; text-align: center; font-size: 10.5px; color: #777; }}
.also b {{ display: block; font-family: "Cinzel", serif; font-size: 17px; color: #555; font-weight: 500; }}
.lab {{ position: absolute; bottom: 12mm; left: 0; right: 0; text-align: center; font-size: 9px; letter-spacing: 3px; color: #aaa; }}
</style></head><body><div class="lap">
<div class="keret"></div><div class="keret2"></div>
<div class="sarok s1"></div><div class="sarok s2"></div><div class="sarok s3"></div><div class="sarok s4"></div>
<div class="fel">STRATÉGIAI TÁBLAJÁTÉK · EURÓPA 1936–1945</div>
<h1>DAWN OF SPIRITS</h1>
<p class="al">GATHERING STORM</p>
<div class="vonal"><span>✦</span></div>
{terkep}
<div class="also">
  <div><b>1–5</b>játékos (solo is)</div>
  <div><b>113 kör</b>1936. jan. – 1945. máj.</div>
  <div><b>23 ország</b>személyiséggel</div>
  <div><b>2387</b>fókusz</div>
</div>
<div class="lab">SZABÁLYKÖNYV · NYOMTATOTT KIADÁS</div>
</div></body></html>"""

open("elolap.html", "w", encoding="utf-8").write(html)
asztal = subprocess.run(["xdg-user-dir", "DESKTOP"], capture_output=True, text=True).stdout.strip() or os.path.expanduser("~/Desktop")
ki = os.path.join(asztal, "Dawn of Spirits - előlap.pdf")
subprocess.run(["microsoft-edge", "--headless", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                f"--print-to-pdf={ki}", f"file://{os.getcwd()}/elolap.html"], capture_output=True)
print("kész:", ki)
