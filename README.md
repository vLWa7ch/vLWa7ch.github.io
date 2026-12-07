# lwa7ch.github.io

Personal writeups of legal CTF lab hunts — Active Directory, Windows, web.
Live at **https://vlwa7ch.github.io**.

By **Hamza El Mourabit** — offensive security engineering student, hunting as *lwa7ch*.

## Structure

- `/` — English home. `/fr/` and `/ar/` are the French and Arabic homes
  (Arabic is RTL). The language tabs in the top bar switch between them.
- `/writeups/<slug>/` — English writeup; `/writeups/<slug>/fr/` and
  `/writeups/<slug>/ar/` are the translations. Clean URLs, no extensions.
- `assets/shots/` — 32 terminal captures generated with
  [pyclishot](https://github.com/mpgn/pyclishot) from the real command
  outputs saved during the hunts, recolored to the dark-red theme.
- `assets/style.css` — the whole design, motion included: typed terminal
  intro, scroll reveals, reading progress bar, TOC scrollspy, image
  fade-ins. No framework, no build step, a few lines of vanilla JS.

## Writeups

- **SecDojo Windows lab** (Medium, 2/2 flags) — a workgroup of two 2012 R2
  boxes where every classic Windows attack is dead by design: SCF bait →
  NetNTLMv2 → WinRM, then an IIS 8.3 oracle into a blind file read.
- **HTB Handler** (Insane) — a hardened domain with zero graph edges, where
  the intended chain runs through credential roaming: w.zhang's DPAPI-sealed
  client certificate, the certificate-gated webmail, and the
  HTBA-SmartcardLogon template. Flags shown REDACTED on purpose.

## Adding a writeup

1. Edit `tools/content_{en,fr,ar}.py`, then run `python3 tools/build.py`
   (outputs the static pages into this repo).
2. Drop terminal captures in `assets/shots/<slug>/`:
   `pyclishot -o shot.png "command" @saved-output.txt`, then run
   `tools/recolor.py` for the dark-red backdrop.
3. Commit to `main` — GitHub Pages redeploys automatically.

## Notes

All targets were legal, ephemeral CTF lab platforms. Flags and lab
credentials are published intentionally, as is standard for writeups,
except where deliberately redacted. Site built by hand.
