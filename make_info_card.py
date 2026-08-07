#!/usr/bin/env python3
"""
make_info_card.py — hand-authored neofetch-style SVG info panel.
Each row fades + slides in on a stagger. STATIC=1 emits a frozen
frame (all rows fully visible, no animation) for quick local previews.

Usage:
    python scripts/make_info_card.py
    STATIC=1 python scripts/make_info_card.py
Writes:
    info-card.svg
"""
import os

STATIC = os.environ.get("STATIC") == "1"

WIDTH = 490
LINE_H = 26
PAD_TOP = 56
FONT = "ui-monospace, SFMono-Regular, Consolas, monospace"

TITLE_BAR = "ashmit@github"
USER_LINE = "ashmit@github"

# key/value rows -- keep this the "story numbers can't tell";
# the heatmap already covers raw contribution stats.
ROWS = [
    ("Now", "Data Analyst | fresher, open to relocate (India)"),
    ("Prev", "B.Tech CSE - SOA University / ITER, 2026"),
    ("Stack", "SQL - Python - Power BI - Excel"),
    ("Also", "Pandas - NumPy - Matplotlib - Seaborn"),
    ("Certs", "Oracle GenAI Professional - HackerRank Java"),
    ("Focus", "clinical text classification (NLP) - BI dashboards"),
]

COLORS = {
    "bg": "#0d1117",
    "border": "#30363d",
    "key": "#58a6ff",
    "val": "#c9d1d9",
    "title": "#8b949e",
    "accent": "#39d353",
    "dot_red": "#ff5f56",
    "dot_yellow": "#ffbd2e",
    "dot_green": "#27c93f",
}

STAGGER = 0.18
FADE_DUR = 0.45


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_svg() -> str:
    height = PAD_TOP + LINE_H * (len(ROWS) + 1) + 20
    p = []
    p.append(
        f'<svg viewBox="0 0 {WIDTH} {height}" xmlns="http://www.w3.org/2000/svg" '
        f'font-family="{FONT}">'
    )
    p.append(
        f'<rect x="0.5" y="0.5" width="{WIDTH-1}" height="{height-1}" rx="8" '
        f'fill="{COLORS["bg"]}" stroke="{COLORS["border"]}"/>'
    )

    # title bar with traffic-light dots
    p.append(f'<rect x="0.5" y="0.5" width="{WIDTH-1}" height="34" rx="8" fill="#161b22"/>')
    p.append(f'<rect x="0.5" y="26.5" width="{WIDTH-1}" height="8" fill="#161b22"/>')
    for i, c in enumerate(("dot_red", "dot_yellow", "dot_green")):
        cx = 22 + i * 18
        p.append(f'<circle cx="{cx}" cy="17.5" r="5.5" fill="{COLORS[c]}"/>')
    p.append(
        f'<text x="{WIDTH/2}" y="22" text-anchor="middle" font-size="12" '
        f'fill="{COLORS["title"]}">{esc(TITLE_BAR)}</text>'
    )

    # neofetch header line
    header_y = PAD_TOP
    p.append(
        f'<text x="20" y="{header_y}" font-size="14" fill="{COLORS["accent"]}" '
        f'font-weight="bold">{esc(USER_LINE)}</text>'
    )
    p.append(
        f'<line x1="20" y1="{header_y+8}" x2="{WIDTH-20}" y2="{header_y+8}" '
        f'stroke="{COLORS["border"]}"/>'
    )

    key_col_w = 70
    for i, (key, val) in enumerate(ROWS):
        y = header_y + 8 + LINE_H * (i + 1)
        group_attrs = ""
        anim = ""
        if not STATIC:
            start = i * STAGGER
            group_attrs = ' opacity="0"'
            anim = (
                f'<animate attributeName="opacity" from="0" to="1" '
                f'begin="{start:.2f}s" dur="{FADE_DUR}s" fill="freeze"/>'
                f'<animateTransform attributeName="transform" type="translate" '
                f'from="-8 0" to="0 0" begin="{start:.2f}s" dur="{FADE_DUR}s" '
                f'fill="freeze" calcMode="spline" keySplines="0.25 0.1 0.25 1"/>'
            )
        p.append(f'<g{group_attrs}>{anim}')
        p.append(
            f'<text x="20" y="{y}" font-size="13" fill="{COLORS["key"]}">{esc(key)}</text>'
        )
        p.append(
            f'<text x="{20+key_col_w}" y="{y}" font-size="13" fill="{COLORS["val"]}">'
            f'{esc(val)}</text>'
        )
        p.append('</g>')

    p.append('</svg>')
    return "\n".join(p)


if __name__ == "__main__":
    svg = build_svg()
    with open("info-card.svg", "w") as f:
        f.write(svg)
    print(f"wrote info-card.svg ({'static' if STATIC else 'animated'}, {len(svg)} bytes)")
