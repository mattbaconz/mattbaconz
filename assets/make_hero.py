"""Animated profile hero: a mbcz.xyz-style terminal session as one SVG.

Run: python assets/make_hero.py   (writes assets/hero.svg)
Glyphs and colors follow D:/marketing/youtube/outputs/brand/ascii-logo/make_logo.py.
Pure CSS animation (GitHub strips scripts); snaps like a terminal, no easing.
"""
from pathlib import Path

INK, LINE = "#0b0a09", "#3a3129"
TEXT, MUTED = "#ece4d6", "#8d8274"
DEEP, AMBER, SHADE = "#ff5a1f", "#ffb000", "#5c2a0e"

GLYPHS = {
    "m": ["       ", "       ", "#######", "#  #  #", "#  #  #", "#  #  #", "#  #  #"],
    "b": ["#    ", "#    ", "#####", "#   #", "#   #", "#   #", "#####"],
    "c": ["     ", "     ", "#####", "#    ", "#    ", "#    ", "#####"],
    "z": ["     ", "     ", "#####", "  ## ", " ##  ", "##   ", "#####"],
}

W, PAD = 600, 32
PROMPT_FS, HEAD_FS, BAR_FS = 20, 32, 16
PX = 16                      # logo cell
TYPE_AT, TYPE_DT = 0.5, 0.08  # cursor stays solid while typing
ENTER_AT, LINE_DT = 1.25, 0.06


def logo_grid():
    rows = [" ".join(GLYPHS[ch][r] for ch in "mbcz") for r in range(7)]
    h, w = len(rows) + 1, len(rows[0]) + 1
    grid = [[" "] * w for _ in range(h)]
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == "#":
                grid[y][x] = "#"
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == "#" and grid[y + 1][x + 1] == " ":
                grid[y + 1][x + 1] = "."
    return grid


def runs(row, ch):
    """(start, length) of each run of `ch` in a grid row."""
    out, x = [], 0
    while x < len(row):
        if row[x] == ch:
            s = x
            while x < len(row) and row[x] == ch:
                x += 1
            out.append((s, x - s))
        else:
            x += 1
    return out


def xs(x0, n, cw):
    """Per-glyph x positions so every monospace fallback lands on the same grid."""
    return " ".join(f"{x0 + i * cw:g}" for i in range(n))


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def at(t):
    return f' style="animation-delay:{t:.2f}s"'


def build():
    out = []
    cw = PROMPT_FS * 0.6
    y_prompt = 52

    # prompt + typed command
    x, parts = PAD, []
    for text, colour in (("matt@mbcz", DEEP), (":", MUTED), ("~", AMBER), ("$ ", MUTED)):
        parts.append(f'<tspan x="{xs(x, len(text), cw)}" fill="{colour}">{esc(text)}</tspan>')
        x += len(text) * cw
    cmd_x = x
    for i, ch in enumerate("whoami"):
        parts.append(f'<tspan class="o" x="{x:g}" fill="{TEXT}"{at(TYPE_AT + i * TYPE_DT)}>{ch}</tspan>')
        x += cw
    out.append(f'<text y="{y_prompt}" font-size="{PROMPT_FS}">{"".join(parts)}</text>')

    # typing cursor: blinks, follows the keys, gone on enter
    cur_w, cur_h = PROMPT_FS * 0.55, PROMPT_FS * 0.82
    n = len("whoami")
    out.append(
        f'<g class="c1"><rect x="{cmd_x + 1:g}" y="{y_prompt - cur_h + 2:g}" '
        f'width="{cur_w:g}" height="{cur_h:g}" fill="{AMBER}"/></g>'
    )

    # logo prints line by line
    grid = logo_grid()
    ox, oy = PAD, 76
    logo_w = len(grid[0]) * PX
    t = ENTER_AT
    for r, row in enumerate(grid):
        cells = [f'<rect x="{ox + s * PX}" y="{oy + r * PX}" width="{n_ * PX}" height="{PX}" fill="url(#ramp)"/>'
                 for s, n_ in runs(row, "#")]
        cells += [f'<rect x="{ox + s * PX}" y="{oy + r * PX}" width="{n_ * PX}" height="{PX}" fill="url(#dot)"/>'
                  for s, n_ in runs(row, ".")]
        out.append(f'<g class="o"{at(t)}>{"".join(cells)}</g>')
        t += LINE_DT
    logo_bottom = oy + len(grid) * PX

    # headline, then the cursor parks after it (as on mbcz.xyz)
    hw = HEAD_FS * 0.58
    lines = ["Software, games and", "Minecraft tools."]
    y = y_last = logo_bottom + 48
    for line in lines:
        t += LINE_DT
        out.append(f'<text class="o" y="{y}" font-size="{HEAD_FS}" font-weight="700" fill="{TEXT}"{at(t)}>'
                   f'<tspan x="{xs(PAD, len(line), hw)}">{esc(line)}</tspan></text>')
        y_last = y
        y += 40
    t += LINE_DT
    c2w, c2h = HEAD_FS * 0.55, HEAD_FS * 0.82
    out.append(
        f'<g class="o"{at(t)}><rect class="b" x="{PAD + len(lines[-1]) * hw + 4:g}" y="{y_last - c2h + 3:g}" '
        f'width="{c2w:g}" height="{c2h:g}" fill="{AMBER}"{at(t)}/></g>'
    )

    # statusline
    H = y_last + 36 + 34
    bar_y = H - 34
    bw = BAR_FS * 0.6
    right = "dev tools · games · minecraft plugins"
    out.append(f'<rect x="0" y="{bar_y}" width="{W}" height="34" fill="{AMBER}"/>')
    out.append(f'<text y="{bar_y + 22}" font-size="{BAR_FS}" fill="{INK}">'
               f'<tspan x="{xs(16, 6, bw)}" font-weight="700">[mbcz]</tspan>'
               f'<tspan x="{xs(16 + 7 * bw, 8, bw)}">mbcz.xyz</tspan>'
               f'<tspan x="{xs(W - 16 - len(right) * bw, len(right), bw)}">{right}</tspan></text>')

    css = f"""
text{{font-family:ui-monospace,"Cascadia Mono",Consolas,Menlo,"DejaVu Sans Mono","Liberation Mono",monospace;white-space:pre}}
.o{{animation:on .01s steps(1,end) both}}
.b{{animation:bl 1.1s steps(1) infinite}}
.c1{{opacity:0;animation:vis {ENTER_AT}s steps(1,end),mv {n * TYPE_DT:.2f}s steps({n},start) {TYPE_AT}s both}}
@keyframes on{{from{{opacity:0}}}}
@keyframes bl{{50%{{opacity:0}}}}
@keyframes vis{{from,to{{opacity:1}}}}
@keyframes mv{{to{{transform:translateX({n * cw:g}px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""
    label = "Terminal: matt@mbcz:~$ whoami, then the mbcz logo and the line: Software, games and Minecraft tools."
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">
<title>{label}</title>
<defs>
<linearGradient id="ramp" gradientUnits="userSpaceOnUse" x1="{ox}" x2="{ox + logo_w}" y1="0" y2="0"><stop offset="0" stop-color="{DEEP}"/><stop offset="1" stop-color="{AMBER}"/></linearGradient>
<pattern id="dot" patternUnits="userSpaceOnUse" x="{ox}" y="{oy}" width="{PX // 2}" height="{PX // 2}"><rect width="{PX // 4}" height="{PX // 4}" fill="{SHADE}"/><rect x="{PX // 4}" y="{PX // 4}" width="{PX // 4}" height="{PX // 4}" fill="{SHADE}"/></pattern>
<clipPath id="win"><rect width="{W}" height="{H}" rx="10"/></clipPath>
</defs>
<style>{css}</style>
<g clip-path="url(#win)">
<rect width="{W}" height="{H}" fill="{INK}"/>
{chr(10).join(out)}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="9.5" fill="none" stroke="{LINE}"/>
</svg>
"""


if __name__ == "__main__":
    svg = build()
    assert svg.count("<g") == svg.count("</g>"), "unbalanced groups"
    path = Path(__file__).with_name("hero.svg")
    path.write_text(svg, encoding="utf-8")
    print(path, len(svg), "bytes")
