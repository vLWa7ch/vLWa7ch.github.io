#!/usr/bin/env python3
# Recolor pyclishot SVG backdrops (purple -> dark red) and re-render the PNGs at scale 2.
import sys, pathlib
sys.path.insert(0, "/home/kali/.local/share/pipx/venvs/pyclishot/lib/python3.13/site-packages")
from pyclishot.render import svg_to_png, png_size

SITE = pathlib.Path("/home/kali/lwa7ch.github.io/assets/shots")
count = 0
for svg_path in list(SITE.rglob("*.svg")):
    svg = svg_path.read_text(encoding="utf-8")
    orig = svg
    svg = svg.replace('<stop offset="1" stop-color="#120b24"/>', '<stop offset="1" stop-color="#190b11"/>')
    svg = svg.replace('stroke="#8957e5"', 'stroke="#e5484d"')
    if svg == orig:
        print("SKIP (no purple found):", svg_path.name); continue
    png_path = svg_path.with_suffix(".png")
    png = svg_to_png(svg, scale=2)
    png_path.write_bytes(png)
    print(f"OK  {svg_path.parent.name}/{svg_path.name}  {png_size(png)}")
    count += 1
print(f"{count} captures recolored")
