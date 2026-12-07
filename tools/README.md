# Site tooling

- `build.py` + `content_{en,fr,ar}.py` — regenerate all 9 HTML pages:
  `python3 tools/build.py` (edit content_*.py, rebuild, commit; Pages redeploys).
  Paths assume the site root is the home dir `~/lwa7ch.github.io` — adjust SITE in build.py if run elsewhere.
- `build_shots.py` — regenerate the pyclishot terminal captures in `assets/shots/`
  from the saved hunt artifacts (real outputs live under ~/ctf).
- `recolor.py` — recolors the pyclishot SVG backdrop (purple -> dark red) and re-renders PNGs.
  Run with the pyclishot pipx venv on sys.path (already handled in the script).
