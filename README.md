# Dawn of Spirits – Gathering Storm

Saját fejlesztésű, második világháborús stratégiai játék Európáról (1936–1945).
Egyjátékos (SOLO) mód, történelmi fő móddal és egyedi, személyiséggel bíró
országokkal – **nem kártyajáték**, hanem térképes, köralapú stratégiai játék.

A repó két dolgot tartalmaz:

- **`app/`** – a lejátszható asztali program (Python + tkinter grafikus felület).
- **`rulebook/`** – a nyomtatható társasjáték-változat szabálykönyve (PDF/HTML
  generátor), ha valaki papíron, dobókockával szeretné kijátszani.
- **`tools/`** – kis parancssori segédeszközök (kockacsata-szimulátor, mentésszerkesztő).

## Futtatás forrásból

```bash
pip install -r requirements.txt
python3 app/jatek/dawn.py
```

Szükséges: Python 3.10+ és a `tkinter` (Debian/Ubuntu-n: `sudo apt install python3-tk`).

## Telepítés kész csomagból

A [Releases](https://github.com/HurricaneDevelopment/DawnOfSpirits/releases) oldalon
minden kiadáshoz található:

- **Linux:** `.deb` (Debian/Ubuntu/Mint) vagy `.rpm` (Fedora/openSUSE) csomag.
  Telepítés: `sudo apt install ./dawn-of-spirits_*.deb` vagy `sudo dnf install ./dawn-of-spirits-*.rpm`.
  Telepítés után a játék az alkalmazásmenüből (Játékok) vagy a `dawn-of-spirits`
  paranccsal indítható.
- **Windows:** `DawnOfSpirits-Setup-*.exe` telepítő – futtatás után Start menü
  parancsikonnal indítható.

A mentett játékállások a felhasználó saját konfigurációs mappájába kerülnek
(Linuxon `~/.config/dawn-of-spirits/mentesek/`).

## Fejlesztés

- A játék logikája a `app/jatek/` csomagban van (`motor.py` = játékállapot és
  szabályok, `gep.py` = gépi ellenfél, `ablak.py` = tkinter felület).
- Az országok adatai és a térkép a `app/orszagok.py` és `app/terkep.py` fájlokban.
- CI minden push/PR-nél lefut: lint + import-ellenőrzés + próba-build
  Linuxon és Windowson (`.github/workflows/ci.yml`).
- Kiadás: egy `vX.Y.Z` git tag felpusholása után a release pipeline automatikusan
  felépíti a Linux (.deb/.rpm) és Windows (NSIS .exe) csomagokat, és közzéteszi
  GitHub Release-ként, generált release notes-szal (`.github/workflows/release.yml`).

> Ez a README mindig a kód aktuális állapotát követi – kódmódosításkor a
> leírást is frissíteni kell (lásd `CLAUDE.md`).
