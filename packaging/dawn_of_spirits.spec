# PyInstaller spec – Dawn of Spirits (tkinter asztali játék)
# Build: pyinstaller packaging/dawn_of_spirits.spec --distpath packaging/dist --workpath packaging/build
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(SPEC)), ".."))
APP = os.path.join(ROOT, "app")

datas = [
    (os.path.join(APP, "kepek"), "kepek"),
    (os.path.join(APP, "kis_fak"), "kis_fak"),
]
for nev in os.listdir(APP):
    if nev.startswith("fa_") and nev.endswith(".txt"):
        datas.append((os.path.join(APP, nev), "."))

a = Analysis(
    [os.path.join(APP, "jatek", "dawn.py")],
    pathex=[os.path.join(APP, "jatek"), APP],
    datas=datas,
    hiddenimports=["PIL._tkinter_finder"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="dawn-of-spirits",
    console=False,
)
