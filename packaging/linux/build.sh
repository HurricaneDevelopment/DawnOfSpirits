#!/usr/bin/env bash
# Linux .deb és .rpm csomag építése a PyInstaller bináris köré.
# Előfeltétel: pyinstaller és fpm (gem install --no-document fpm) telepítve.
# Használat: VERSION=1.2.0 packaging/linux/build.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VERSION="${VERSION:-0.0.0}"
PKGROOT="$ROOT/packaging/linux/pkgroot"
OUT="$ROOT/packaging/dist"

rm -rf "$PKGROOT"
mkdir -p "$PKGROOT/usr/bin" "$PKGROOT/usr/share/applications" "$PKGROOT/usr/share/icons/hicolor/256x256/apps" "$OUT"

pyinstaller "$ROOT/packaging/dawn_of_spirits.spec" \
  --distpath "$ROOT/packaging/dist" --workpath "$ROOT/packaging/build" --noconfirm

install -m 755 "$ROOT/packaging/dist/dawn-of-spirits" "$PKGROOT/usr/bin/dawn-of-spirits"
install -m 644 "$ROOT/packaging/linux/dawn-of-spirits.desktop" "$PKGROOT/usr/share/applications/dawn-of-spirits.desktop"

python3 - <<PYEOF
from PIL import Image
Image.open("$ROOT/app/kepek/fotok/borito.png").convert("RGBA").resize((256, 256)).save(
    "$PKGROOT/usr/share/icons/hicolor/256x256/apps/dawn-of-spirits.png")
PYEOF

COMMON_ARGS=(
  -s dir -C "$PKGROOT"
  -n dawn-of-spirits -v "$VERSION"
  --license "Proprietary"
  --description "Dawn of Spirits – Gathering Storm: stratégiai asztali játék, Európa 1936–1945"
  --url "https://github.com/HurricaneDevelopment/DawnOfSpirits"
  --maintainer "HurricaneDevelopment"
  usr
)

fpm -t deb -p "$OUT/dawn-of-spirits_${VERSION}_amd64.deb" "${COMMON_ARGS[@]}"
fpm -t rpm -p "$OUT/dawn-of-spirits-${VERSION}.x86_64.rpm" "${COMMON_ARGS[@]}"

echo "Kész: $OUT"
