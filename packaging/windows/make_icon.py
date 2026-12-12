"""Legenerálja a Windows installer ikonját (icon.ico) a borítóképből."""
import os
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
src = os.path.join(ROOT, "app", "kepek", "fotok", "borito.png")
dst = os.path.join(os.path.dirname(__file__), "icon.ico")

img = Image.open(src).convert("RGBA")
img.save(dst, sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print(f"Ikon elkészült: {dst}")
