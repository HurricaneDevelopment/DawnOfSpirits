#!/usr/bin/env python3
"""Szép, magyar nyelvű release notes generálása a legutóbbi tag óta történt commitokból.
Használat: python3 release_notes.py <új_tag> > notes.md
A csoportosítás a "feat:", "fix:", "docs:" stb. előtagok alapján történik;
ami nem ilyen, az az "Egyéb" alá kerül.
"""
import subprocess
import sys

CIMEK = {
    "feat": "Új funkciók",
    "fix": "Hibajavítások",
    "perf": "Teljesítmény",
    "docs": "Dokumentáció",
    "refactor": "Belső átalakítás",
    "chore": "Karbantartás",
}


def futtat(*args):
    return subprocess.run(args, capture_output=True, text=True, check=True).stdout.strip()


def elozo_tag():
    tagek = futtat("git", "tag", "--sort=-creatordate").splitlines()
    return tagek[1] if len(tagek) > 1 else None


def main():
    uj_tag = sys.argv[1] if len(sys.argv) > 1 else futtat("git", "describe", "--tags", "--abbrev=0")
    elozo = elozo_tag()
    tartomany = f"{elozo}..{uj_tag}" if elozo else uj_tag
    log = futtat("git", "log", tartomany, "--pretty=format:%s")
    sorok = [s for s in log.splitlines() if s.strip()]

    csoportok = {cim: [] for cim in CIMEK.values()}
    csoportok["Egyéb"] = []
    for sor in sorok:
        elotag = sor.split(":", 1)[0].split("(")[0].strip().lower()
        cim = CIMEK.get(elotag, "Egyéb")
        szoveg = sor.split(":", 1)[1].strip() if ":" in sor and elotag in CIMEK else sor
        csoportok[cim].append(szoveg)

    print(f"# Dawn of Spirits {uj_tag}\n")
    if elozo:
        print(f"Változások {elozo} óta.\n")
    valt = False
    for cim, elemek in csoportok.items():
        if not elemek:
            continue
        valt = True
        print(f"## {cim}")
        for e in elemek:
            print(f"- {e}")
        print()
    if not valt:
        print("Nincs érdemi kódváltozás ehhez a kiadáshoz.\n")

    print("## Letöltés")
    print("- Linux: `.deb` (Debian/Ubuntu) vagy `.rpm` (Fedora/openSUSE) csomag")
    print("- Windows: `DawnOfSpirits-Setup-*.exe` telepítő")


if __name__ == "__main__":
    main()
