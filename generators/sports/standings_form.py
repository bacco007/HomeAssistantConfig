#!/usr/bin/env python3
"""Produce compact, season-specific regular-season results for the standings card."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import urllib.request
from collections import defaultdict
from zoneinfo import ZoneInfo

LEAGUES = {
    "epl": "soccer/eng.1",
    "alm": "soccer/aus.1",
    "afl": "australian-football/afl",
    "nrl": "rugby-league/3",
    "nfl": "football/nfl",
}
SEASON_TYPE = {"epl": 1, "alm": 1, "afl": 2, "nrl": 1, "nfl": 2}
URL = "https://site.api.espn.com/apis/site/v2/sports/{}/scoreboard?dates={}&limit=500"
MAX_BYTES = 30_000_000


def regular(league, season):
    slug = str(season.get("slug", "")).lower()
    kind = str(season.get("type", ""))
    if league == "epl":
        return bool(re.fullmatch(r"\d{4}-\d{2}-english-premier-league", slug))
    if league == "alm":
        return slug == "regular-season"
    if league == "nrl":
        return kind == "1" and slug == f"{season.get('year')}-reg-nrl"
    return kind == "2" and slug == "regular-season"


def score(value):
    if isinstance(value, dict):
        value = value.get("value")
    if isinstance(value, bool) or not re.fullmatch(r"\d+(?:\.0+)?", str(value)):
        raise ValueError("Non-numeric score")
    return int(float(value))


def match(league, event, now):
    season = event.get("season", {})
    if not regular(league, season):
        return None
    comps = event.get("competitions", [])
    if len(comps) != 1:
        return None
    comp = comps[0]
    status = comp.get("status", event.get("status", {})).get("type", {})
    if status.get("completed") is not True or status.get("name") not in (
        "STATUS_FINAL", "STATUS_FULL_TIME", "STATUS_FINAL_OVERTIME",
    ):
        return None
    competitors = comp.get("competitors", [])
    if len(competitors) != 2:
        return None
    sides = {p.get("homeAway"): p for p in competitors}
    if set(sides) != {"home", "away"}:
        return None
    try:
        date = dt.datetime.fromisoformat(str(comp.get("date") or event["date"]).replace("Z", "+00:00"))
        if date.tzinfo is None or date > now:
            return None
        home, away = sides["home"], sides["away"]
        h = str(home["team"]["id"])
        a = str(away["team"]["id"])
        ident = str(event["id"])
        if not h or not a or h == a or not ident:
            return None
        return (ident, int(season["year"]), date, h, a, score(home["score"]), score(away["score"]))
    except (KeyError, TypeError, ValueError):
        return None


def aggregate(league, payloads, now):
    matches = {}
    conflicting = set()
    for d in payloads:
        if not isinstance(d, dict) or not isinstance(d.get("events"), list):
            raise ValueError("Invalid ESPN scoreboard response")
        if len(d["events"]) >= 500:
            raise ValueError("Scoreboard reached the result limit; completeness cannot be verified")
        for event in d["events"]:
            m = match(league, event, now)
            if m is None:
                continue
            if m[0] in matches and matches[m[0]] != m:
                conflicting.add(m[0])
            else:
                matches[m[0]] = m
    for ident in conflicting:
        matches.pop(ident, None)
    # Compact records, no game data in HA. W/D/L/PF/PA arrays are integer counters.
    seasons = defaultdict(dict)
    for ident, year, date, home, away, hs, as_ in sorted(matches.values(), key=lambda x: (x[2], x[0])):
        teams = seasons[str(year)]
        for side, ident, pf, pa in (("home", home, hs, as_), ("away", away, as_, hs)):
            record = teams.setdefault(ident, {"home": [0]*5, "away": [0]*5, "last5": "", "last": ""})
            outcome = 0 if pf > pa else 1 if pf == pa else 2
            record[side][outcome] += 1
            record[side][3] += pf
            record[side][4] += pa
            record["last5"] = (record["last5"] + "WDL"[outcome])[-5:]
            record["last"] = date.isoformat()
    return {"state": len(matches), "league": league, "season_type": SEASON_TYPE[league],
            "seasons": dict(seasons), "updated": now.isoformat(), "error": ""}


def fetch(league, year):
    req = urllib.request.Request(URL.format(LEAGUES[league], year),
                                 headers={"User-Agent": "TBSH standings collector/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as response:
        raw = response.read(MAX_BYTES+1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Response exceeds size limit")
    return json.loads(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("league", choices=LEAGUES)
    parser.add_argument("--timezone", default="Australia/Sydney")
    args = parser.parse_args()
    now = dt.datetime.now(ZoneInfo(args.timezone))
    try:
        result = aggregate(args.league, [fetch(args.league, y) for y in (now.year-1, now.year)], now)
    except Exception as exc:
        print(f"Standings collector: {type(exc).__name__}: {exc}", file=sys.stderr)
        result = {"state": -1, "league": args.league, "season_type": SEASON_TYPE[args.league],
                  "seasons": {}, "updated": now.isoformat(), "error": str(exc)[:180]}
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
