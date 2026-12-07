# lwa7ch.github.io

Personal writeups of legal CTF lab hunts — Active Directory, Windows, web.
Live at **https://vlwa7ch.github.io**.

By **Hamza El Mourabit** — offensive security engineering student, hunting as *lwa7ch*.
GitHub: https://github.com/vLWa7ch
LinkedIn: https://www.linkedin.com/in/hamza-el-mourabit-47986934b/

## Writeups

- **SecDojo Windows lab** (Medium) — a workgroup of two 2012 R2 boxes where every
  classic Windows attack is dead by design: SCF bait → NetNTLMv2 → WinRM, then
  an IIS 8.3 oracle into a blind file read.
- **HTB Handler** (Insane) — a hardened domain with zero graph edges, where
  the intended chain runs through credential roaming: w.zhang's DPAPI-sealed
  client certificate, the certificate-gated webmail, and the
  HTBA-SmartcardLogon template. Flags shown REDACTED on purpose.
- **HTB Management** (Easy) — an AES-GCM-encrypted SPA hides the SSO vhost;
  pre-auth Java deserialization on OpenAM's unfiltered `jato.clientSession`
  (CVE-2026-33439), a GLPI XChaCha20-Poly1305 secret with the key beside the
  database, and a sudo wildcard on rdiff-backup that backs /root up to /tmp.

## Adding a writeup

1. Edit `tools/content_{en,fr,ar}.py`, then run `python3 tools/build.py`
   (outputs the static pages into this repo).
2. Drop terminal captures in `assets/shots/<slug>/`:
   `tools/render_shot.py` renders them as clean code blocks from
   (command, output) pairs.
3. Commit to `main` — GitHub Pages redeploys automatically.

## Notes

All targets were legal, ephemeral CTF lab platforms. Flags and lab
credentials are published intentionally, as is standard for writeups,
except where deliberately redacted. Site built by hand: HTML, CSS and a
few lines of vanilla JS — typed terminal intro, decode title, scroll
reveals, reading progress, TOC scrollspy. No framework, no build step.
