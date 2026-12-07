#!/usr/bin/env python3
# Clean terminal capture renderer: no window chrome, no glow — a pure code block
# with brand styling (red prompt, colored status lines). Renders PNG via pyclishot's
# bundled resvg + DejaVu Sans Mono.
import sys, pathlib, re
import xml.sax.saxutils as X

sys.path.insert(0, "/home/kali/.local/share/pipx/venvs/pyclishot/lib/python3.13/site-packages")
from pyclishot.render import svg_to_png

FS = 16          # font size
LH = 27          # line height
PAD_X = 28
DOTS_Y = 26      # traffic-light dots row
PAD_TOP = 58     # code starts below the dots
PAD_BOT = 26
COLS = 88        # wrap width in chars
W = 880          # logical width

RED = "#ff3b47"
GREEN = "#3ddc84"
AMBER = "#ffb454"
TEXT = "#e9e7e3"
OUT = "#c9d1d9"
MUT = "#8f8c97"


def esc(s):
    return X.escape(s)


def wrap(text, indent=""):
    out = []
    while len(text) > COLS:
        cut = text[:COLS]
        # try to cut at a space for readability
        sp = cut.rfind(" ")
        if sp > COLS * 0.6:
            cut, rest = cut[:sp], text[sp + 1:]
        else:
            rest = text[COLS:]
        out.append(cut)
        text = indent + rest
    out.append(text)
    return out


def out_color(line):
    s = line.lstrip()
    if s.startswith("[+]"):
        return GREEN
    if s.startswith("[-]") or "!! " in s[:6] or s.startswith("Traceback") or "FAIL" in s[:12]:
        return RED
    if s.startswith("[*]") or s.startswith("[!]"):
        return AMBER
    return OUT


def render(out_png, pairs):
    """pairs: list of (command, output_text)."""
    lines = []  # each: list of (text, color, bold)
    for idx, (cmd, outp) in enumerate(pairs):
        if idx > 0:
            lines.append([("", MUT, False)])
        for j, cl in enumerate(cmd.split("\n")):
            if j == 0:
                for k, wln in enumerate(wrap(cl, "  ")):
                    segs = [("\u276f ", RED, True), (wln, TEXT, True)] if k == 0 else [("  " + wln, TEXT, True)]
                    lines.append(segs)
            else:
                for wln in wrap(cl, "    "):
                    lines.append([("  " + wln, TEXT, True)])
        if outp is not None:
            for ol in outp.rstrip("\n").split("\n"):
                col = out_color(ol)
                for k, wln in enumerate(wrap(ol, "  ")):
                    lines.append([(wln, col, False)])
    H = PAD_TOP + PAD_BOT + LH * max(len(lines), 1)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="10" fill="#0d0d11" stroke="#26262c"/>',
        # terminal traffic lights: red, amber, green — nothing else, no frame, no title
        f'<circle cx="{PAD_X + 7}" cy="{DOTS_Y}" r="5.5" fill="{RED}"/>',
        f'<circle cx="{PAD_X + 29}" cy="{DOTS_Y}" r="5.5" fill="{AMBER}"/>',
        f'<circle cx="{PAD_X + 51}" cy="{DOTS_Y}" r="5.5" fill="{GREEN}"/>',
    ]
    y = PAD_TOP + FS
    for segs in lines:
        if segs and segs[0][0]:
            tx = [f'<text x="{PAD_X}" y="{y:.1f}" font-family="DejaVu Sans Mono" font-size="{FS}">']
            for txt, col, bold in segs:
                fw = ' font-weight="bold"' if bold else ""
                tx.append(f'<tspan fill="{col}"{fw}>{esc(txt)}</tspan>')
            tx.append("</text>")
            parts.append("".join(tx))
        y += LH
    parts.append("</svg>")
    svg = "\n".join(parts)
    png = svg_to_png(svg, scale=2)
    pathlib.Path(out_png).write_bytes(png)
    return True
