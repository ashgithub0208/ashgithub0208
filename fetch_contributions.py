#!/usr/bin/env python3
"""
fetch_contributions.py — scrape the public GitHub contribution
calendar (no token / no GraphQL) and write data/contributions.json
with raw days plus derived stats.

Usage:
    python scripts/fetch_contributions.py [username]
Writes:
    data/contributions.json
"""
import json
import os
import sys
from datetime import datetime, timedelta

import requests
from bs4 import BeautifulSoup

DEFAULT_USERNAME = "ashgithub0208"
URL_TMPL = "https://github.com/users/{username}/contributions"


def fetch_html(username: str) -> str:
    resp = requests.get(
        URL_TMPL.format(username=username),
        headers={"User-Agent": "Mozilla/5.0 (profile-readme contribution fetcher)"},
        timeout=20,
    )
    resp.raise_for_status()
    return resp.text


def parse_days(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    days = []
    for cell in soup.select("td.ContributionCalendar-day"):
        date = cell.get("data-date")
        level = cell.get("data-level")
        if date is None or level is None:
            continue
        tooltip = soup.find(attrs={"for": cell.get("id")})
        count = 0
        if tooltip:
            text = tooltip.get_text(strip=True)
            if text.lower().startswith("no contributions"):
                count = 0
            else:
                # e.g. "12 contributions on August 3rd."
                digits = "".join(c for c in text.split(" ")[0] if c.isdigit())
                count = int(digits) if digits else 0
        days.append({"date": date, "level": int(level), "count": count})
    days.sort(key=lambda d: d["date"])
    return days


def compute_stats(days: list[dict]) -> dict:
    total = sum(d["count"] for d in days)

    # current streak: consecutive days with count > 0, ending at the most
    # recent day that has data (today or yesterday)
    current_streak = 0
    for d in reversed(days):
        if d["count"] > 0:
            current_streak += 1
        else:
            break

    longest_streak = 0
    running = 0
    for d in days:
        if d["count"] > 0:
            running += 1
            longest_streak = max(longest_streak, running)
        else:
            running = 0

    best_day = max(days, key=lambda d: d["count"], default=None)

    monthly = {}
    for d in days:
        month = d["date"][:7]  # YYYY-MM
        monthly[month] = monthly.get(month, 0) + d["count"]

    return {
        "total_last_year": total,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "best_day": best_day,
        "monthly_totals": monthly,
        "generated_at": datetime.now(__import__("datetime").timezone.utc).isoformat(),
    }


def main():
    username = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_USERNAME
    html = fetch_html(username)
    days = parse_days(html)
    if not days:
        print("warning: no contribution cells parsed - GitHub markup may have changed", file=sys.stderr)
    stats = compute_stats(days)

    out = {"username": username, "days": days, "stats": stats}
    os.makedirs("data", exist_ok=True)
    with open("data/contributions.json", "w") as f:
        json.dump(out, f, indent=2)
    print(f"wrote data/contributions.json - {len(days)} days, {stats['total_last_year']} contributions")


if __name__ == "__main__":
    main()
