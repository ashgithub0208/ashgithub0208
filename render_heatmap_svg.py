#!/usr/bin/env python3
"""
render_heatmap_svg.py — render data/contributions.json as the classic
53-week x 7-day calendar of rounded boxes, revealed with a diagonal
slide-down on load (plays once, freezes - no looping glow).

Usage:
    python scripts/render_heatmap_svg.py
Reads:
    data/contributions.json
Writes:
    contrib-heatmap.svg
"""
import json
from datetime import datetime

PALETTE = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353", "#69f0a0"]
#          none      lvl1      lvl2      lvl3      lvl4      level5 (neon top end)

CELL = 11
GAP = 4
STEP = CELL + GAP
LEFT_PAD = 30
TOP_PAD = 20
STAGGER = 0.012   # per-week diagonal delay
ANIM_DUR = 0.35
MONTH_LABEL_Y = 12

MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def load_data(path="data/contributions.json") -> dict:
    with open(path) as f:
        return json.load(f)


def group_by_week(days: list[dict]) -> list[list[dict]]:
    """Group days into GitHub-style weeks (columns), each starting Sunday."""
    weeks = []
    current_week = []
    for d in days:
        date = datetime.strptime(d["date"], "%Y-%m-%d")
        dow = (date.weekday() + 1) % 7  # convert Mon=0..Sun=6 -> Sun=0..Sat=6
        if dow == 0 and current_week:
            weeks.append(current_week)
            current_week = []
        # pad the first week so day-of-week rows line up
        while len(current_week) < dow:
            current_week.append(None)
        current_week.append(d)
    if current_week:
        weeks.append(current_week)
    return weeks


def color_for_level(level: int) -> str:
    return PALETTE[max(0, min(level, len(PALETTE) - 1))]


def build_svg(data: dict) -> str:
    weeks = group_by_week(data["days"])
    n_weeks = len(weeks)
    width = LEFT_PAD + n_weeks * STEP + 10
    height = TOP_PAD + 7 * STEP + 50

    p = [
        f'<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg" '
        f'font-family="ui-monospace, SFMono-Regular, Consolas, monospace">',
        f'<rect width="{width}" height="{height}" fill="#0d1117"/>',
    ]

    # month labels: print a label the first time a new month appears in a week column
    last_month = None
    for w_idx, week in enumerate(weeks):
        for cell in week:
            if cell is None:
                continue
            month = cell["date"][5:7]
            if month != last_month:
                x = LEFT_PAD + w_idx * STEP
                m_idx = int(month) - 1
                p.append(
                    f'<text x="{x}" y="{MONTH_LABEL_Y}" font-size="10" '
                    f'fill="#7d8590">{MONTH_NAMES[m_idx]}</text>'
                )
                last_month = month
            break

    # day cells, diagonal reveal: delay = week_index * STAGGER + day_index * STAGGER
    for w_idx, week in enumerate(weeks):
        for d_idx in range(7):
            cell = week[d_idx] if d_idx < len(week) else None
            x = LEFT_PAD + w_idx * STEP
            y = TOP_PAD + d_idx * STEP
            if cell is None:
                continue
            level = cell["level"]
            color = color_for_level(level)
            delay = w_idx * STAGGER + d_idx * (STAGGER / 2)
            title = f'{cell["count"]} contributions on {cell["date"]}'
            p.append(
                f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" '
                f'fill="{color}" opacity="0" transform="translate(0,-6)">'
                f'<title>{title}</title>'
                f'<animate attributeName="opacity" from="0" to="1" '
                f'begin="{delay:.3f}s" dur="{ANIM_DUR}s" fill="freeze"/>'
                f'<animateTransform attributeName="transform" type="translate" '
                f'from="0 -6" to="0 0" begin="{delay:.3f}s" dur="{ANIM_DUR}s" '
                f'fill="freeze" calcMode="spline" keySplines="0.25 0.1 0.25 1"/>'
                f'</rect>'
            )

    # legend: Less -> More
    legend_y = TOP_PAD + 7 * STEP + 24
    legend_x = LEFT_PAD
    p.append(f'<text x="{legend_x}" y="{legend_y+9}" font-size="11" fill="#7d8590">Less</text>')
    lx = legend_x + 32
    for level, color in enumerate(PALETTE):
        p.append(f'<rect x="{lx}" y="{legend_y}" width="{CELL}" height="{CELL}" rx="2.5" fill="{color}"/>')
        lx += STEP
    p.append(f'<text x="{lx+4}" y="{legend_y+9}" font-size="11" fill="#7d8590">More</text>')

    # stats footer
    stats = data["stats"]
    footer = (
        f'{stats["total_last_year"]} contributions in the last year - '
        f'current streak {stats["current_streak"]}d - longest streak {stats["longest_streak"]}d'
    )
    p.append(
        f'<text x="{width - 20}" y="{legend_y+9}" font-size="11" fill="#7d8590" '
        f'text-anchor="end">{footer}</text>'
    )

    p.append('</svg>')
    return "\n".join(p)


if __name__ == "__main__":
    data = load_data()
    svg = build_svg(data)
    with open("contrib-heatmap.svg", "w") as f:
        f.write(svg)
    print(f"wrote contrib-heatmap.svg ({len(svg)} bytes)")
