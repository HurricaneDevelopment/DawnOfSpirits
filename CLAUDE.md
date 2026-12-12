# Dawn of Spirits – CLAUDE.md

## A projekt

Dawn of Spirits (Gathering Storm): saját WW2 stratégiai táblajáték, Historical
fő móddal és SOLO (egyjátékos) móddal, egyedi személyiséggel bíró országokkal.
**Nem kártyajáték** – térképes, köralapú stratégiai játék. A `rulebook/` a
nyomtatható társasjáték-változat; az `app/` a tkinter-alapú digitális verzió.

A felhasználó 13 éves – a kódon kívüli szövegeket (commit üzenetek, PR leírások,
release notes, README) egyszerű, érthető, korának megfelelő magyar nyelven kell
írni. A kódban a meglévő magyar változó- és függvényneveket meg kell tartani,
nem kell angolra fordítani.

## CI/CD és release – mindig ezt kell követni

- **Pipeline/CI**: minden push és pull request lefuttatja a
  `.github/workflows/ci.yml`-t (lint + import/szintaxis-ellenőrzés + próba-build
  Linuxon és Windowson). Ha egy kódváltozás új modult vagy új adatfájlt vezet
  be, ellenőrizni kell, hogy a CI és a PyInstaller spec (`packaging/dawn_of_spirits.spec`)
  is tudjon róla (pl. új `datas` bejegyzés, ha új erőforrás-mappa jön létre).
- **Release**: egy `vX.Y.Z` alakú git tag felpusholása indítja a
  `.github/workflows/release.yml`-t. Ez felépíti:
  - Linuxra: **.deb és .rpm** csomagot (`packaging/linux/build.sh`, `fpm`-mel),
  - Windowsra: **NSIS telepítőt** (`packaging/windows/installer.nsi`),
  majd GitHub Release-t hoz létre a csomagokkal.
- **Release notes**: minden kiadáshoz **szép és érthető** release notes készül
  automatikusan a `.github/scripts/release_notes.py` szkripttel, az előző tag
  óta történt commitokból, magyar nyelvű szekciókba csoportosítva (Új funkciók,
  Hibajavítások, stb.). Ha egy kiadás kézzel kerül közzétételre, a release notes
  szövegét mindig át kell nézni és szükség esetén emberi nyelven kiegészíteni,
  ne csak a generált commit-listát hagyjuk ott.
- Commit üzeneteket lehetőség szerint `feat:`, `fix:`, `docs:`, `refactor:`,
  `perf:`, `chore:` előtaggal kell írni, mert a release notes generátor ez
  alapján csoportosít.

## README.md szinkronban tartása

**A README.md mindig kövesse a kód módosítását.** Minden olyan változás után,
amely érinti a futtatást, a telepítést, a könyvtárszerkezetet vagy a fejlesztői
munkafolyamatot, a README.md releváns részét ugyanabban a commitban/PR-ban
frissíteni kell. Ha egy feladat végén a README már nem pontos, az a feladat
nincs készen.

## Könyvtárszerkezet

- `app/` – a lejátszható tkinter program (`jatek/` csomag + `terkep.py`,
  `orszagok.py`, `kis_fak/`, `fa_*.txt`, `kepek/`).
- `tools/` – CLI segédeszközök (`csata.py`, `jatek.py`).
- `rulebook/` – a nyomtatható szabálykönyv forrása és kész PDF-jei.
- `packaging/` – PyInstaller spec, Linux (deb/rpm) és Windows (NSIS) csomagoló
  szkriptek.
- `.github/workflows/` – CI és release pipeline.

## Amit NE tegyünk a repóba

- A `kepek/ne/` Natural Earth forrás-raszter (167 MB `.tif`) nem kerül be a
  repóba – nem is használja a kód, csak a térkép-háttér egyszeri generálásához
  kellett. Ha valaki újra kellene, az eredeti forrás itt van:
  `/home/milan/dev/alt_tort/Personal/Dawn of Spirits - Gathering Storm/kepek/ne/`.
- Személyes mentett játékállások (`jatek_allas*.json`) és a `__pycache__`
  mappák nincsenek verziókövetve (lásd `.gitignore`).
