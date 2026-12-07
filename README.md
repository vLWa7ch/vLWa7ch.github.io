# lwa7ch.github.io

Personal writeups site for legal CTF lab hunts (Active Directory, Windows, web).
Published at **https://lwa7ch.github.io** as a GitHub Pages user site.

## Structure

- `index.html` (+ `index.fr.html`, `index.ar.html`) — home, one per language.
- `writeups/<slug>/index.html` — English writeup; `fr.html` and `ar.html` are the
  French and Arabic versions (Arabic is RTL). The language tabs in the top bar
  switch between them.
- `assets/shots/` — terminal captures generated with
  [pyclishot](https://github.com/mpgn/pyclishot) from the real command outputs
  saved during the hunts.
- `assets/cours_ad_lab.pdf` — 17-page instructor course (French) built from the
  SecDojo windows lab hunt.
- `assets/style.css` — the whole design. No framework, no build step.

## Adding a writeup

1. Create `writeups/<slug>/` with `index.html` (EN), `fr.html`, `ar.html`.
2. Add a row to the three home pages.
3. Drop terminal captures in `assets/shots/<slug>/` (pyclishot:
   `pyclishot -o shot.png "command" @saved-output.txt`).
4. Commit to `main`; GitHub Pages redeploys automatically.

## License

Writeups (c) LWa7ch. All targets were legal, ephemeral CTF lab platforms.
Flags and lab credentials are published intentionally, as is standard for
writeups; every lab instance rotates.
