#!/usr/bin/env python3
"""
make_ascii_svg.py — downsample the prepped grayscale portrait to a
character grid and render it as a monochrome, self-typing SVG.

Usage:
    python scripts/make_ascii_svg.py
Reads:
    prepped-source.png   (from prep_photo.py)
Writes:
    ashmit-ascii.svg
"""
from PIL import Image

RAMP = " .`:-=+*cs#%@"  # bright (sparse) -> dark (dense); leading space = blank
COLS = 100
ROWS = 53
FONT_SIZE = 8
CHAR_W = FONT_SIZE * 0.6
CHAR_H = FONT_SIZE * 1.0
FILL = "#8b949e"  # monochrome light-gray, GitHub-dark-theme friendly
STAGGER = 0.035    # seconds between each row starting its wipe
ROW_DURATION = 0.5 # seconds for a single row's left-to-right wipe


def image_to_ascii(path: str, cols: int, rows: int) -> list[str]:
    img = Image.open(path).convert("L")
    img = img.resize((cols, rows), Image.LANCZOS)
    pixels = list(img.getdata())
    ramp_len = len(RAMP) - 1
    lines = []
    for r in range(rows):
        row_chars = []
        for c in range(cols):
            brightness = pixels[r * cols + c]  # 0=black, 255=white
            idx = int((255 - brightness) / 255 * ramp_len)
            row_chars.append(RAMP[idx])
        lines.append("".join(row_chars))
    return lines


def escape(ch: str) -> str:
    return {"&": "&amp;", "<": "&lt;", ">": "&gt;"}.get(ch, ch)


def build_svg(lines: list[str]) -> str:
    width = COLS * CHAR_W
    height = ROWS * CHAR_H + 20
    parts = [
        f'<svg viewBox="0 0 {width:.0f} {height:.0f}" xmlns="http://www.w3.org/2000/svg" '
        f'font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="{FONT_SIZE}">',
        '<style>',
        '  .row { fill: none; }',
        f'  .row text {{ fill: {FILL}; }}',
        '  .cursor { fill: #58a6ff; }',
        '</style>',
    ]

    for r, line in enumerate(lines):
        y = (r + 1) * CHAR_H
        start = r * STAGGER
        end = start + ROW_DURATION
        row_w = len(line.rstrip()) * CHAR_W or CHAR_W
        text_escaped = "".join(escape(ch) for ch in line)

        # clipPath that wipes left -> right over ROW_DURATION, starting at `start`
        clip_id = f"clip{r}"
        parts.append(f'<clipPath id="{clip_id}">')
        parts.append(
            f'  <rect x="0" y="{y - CHAR_H:.1f}" width="0" height="{CHAR_H:.1f}">'
            f'<animate attributeName="width" from="0" to="{row_w:.1f}" '
            f'begin="{start:.3f}s" dur="{ROW_DURATION}s" fill="freeze" '
            f'calcMode="spline" keySplines="0.25 0.1 0.25 1"/></rect>'
        )
        parts.append('</clipPath>')

        parts.append(f'<g class="row" clip-path="url(#{clip_id})">')
        parts.append(f'  <text x="0" y="{y:.1f}" xml:space="preserve">{text_escaped}</text>')
        parts.append('</g>')

        # small block cursor riding the wipe edge, fades out when the row finishes
        cursor_x_expr_start = 0
        parts.append(
            f'<rect class="cursor" y="{y - CHAR_H + 1:.1f}" width="{CHAR_W:.1f}" height="{CHAR_H - 2:.1f}" opacity="0">'
            f'<animate attributeName="x" from="0" to="{row_w:.1f}" '
            f'begin="{start:.3f}s" dur="{ROW_DURATION}s" fill="freeze" '
            f'calcMode="spline" keySplines="0.25 0.1 0.25 1"/>'
            f'<animate attributeName="opacity" values="1;1;0" keyTimes="0;0.85;1" '
            f'begin="{start:.3f}s" dur="{ROW_DURATION}s" fill="freeze"/>'
            f'</rect>'
        )

    parts.append('</svg>')
    return "\n".join(parts)


if __name__ == "__main__":
    ascii_lines = image_to_ascii("prepped-source.png", COLS, ROWS)
    svg = build_svg(ascii_lines)
    with open("ashmit-ascii.svg", "w") as f:
        f.write(svg)
    print(f"wrote ashmit-ascii.svg ({COLS}x{ROWS} chars, {len(svg)} bytes)")
