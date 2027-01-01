"""Create efficient, theme-aware standings cards from existing catalogue entries."""
import re

SUPPORTED = {
    "afl_ladder", "football_ladder", "nrl_ladder", "rugby_union_ladder",
    "big_bash", "sheffield_shield", "basketball_ladder", "nba_conference",
    "baseball_division", "nfl_seeding", "nfl_division", "nhl_division",
}

FORM = {
    "sensor.scoreboard_epl": "epl", "sensor.scoreboard_alm": "alm",
    "sensor.scoreboard_afl": "afl", "sensor.scoreboard_nrl": "nrl",
}
GROUPS = {
    "nfl": ("NFL", {"nfl_division", "nfl_seeding"}, "nfl_division"),
    "nba": ("NBA", {"basketball_ladder", "nba_conference"}, "basketball_ladder"),
    "mlb": ("MLB", {"baseball_division"}, "baseball_division"),
    "nhl": ("NHL", {"nhl_division"}, "nhl_division"),
}


def source_list(source):
    return [source] if isinstance(source, str) else source


def validate(r):
    if "form_source" in r and r["form_source"] is not False:
        if not isinstance(r["form_source"], str) or not re.fullmatch(r"sensor\.[a-z0-9_]+", r["form_source"]):
            raise ValueError("form_source must be false or a sensor entity ID")
    zones = r.get("qualification_zones", [])
    if not isinstance(zones, list):
        raise ValueError("qualification_zones must be a list")
    for z in zones:
        if (not isinstance(z, dict) or type(z.get("from")) is not int or
            type(z.get("to")) is not int or not 1 <= z["from"] <= z["to"] or
            not isinstance(z.get("label"), str) or not z["label"].strip()):
            raise ValueError("Each qualification zone needs valid from, to and label")
        if "color" in z and not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(z["color"])):
            raise ValueError("Zone color must be #RRGGBB")


def form_source(r):
    if "form_source" in r:
        return r["form_source"] or None
    sources = source_list(r["source"])
    if all(s.startswith("sensor.scoreboard_nfl_") for s in sources):
        return "sensor.sports_standings_form_nfl"
    if len(sources) == 1 and sources[0] in FORM:
        return "sensor.sports_standings_form_" + FORM[sources[0]]
    return None


def single(r, aliases, accent):
    if r["profile"] not in SUPPORTED:
        return None
    obj = {"type": "custom:tbsh-sports-standings", "title": r["title"], "profile": r["profile"],
           "sources": source_list(r["source"]), "favourites": aliases, "accent": accent}
    if form_source(r):
        obj["form_source"] = form_source(r)
    if r.get("qualification_zones"):
        obj["qualification_zones"] = r["qualification_zones"]
    if r["profile"] in {"nfl_division", "nfl_seeding"}:
        obj["root_source"] = "sensor.scoreboard_nfl"
    return obj


def group_cards(results, alias_for, accent):
    """Combine only enabled catalogue entries; do not add unconfigured divisions."""
    cards, consumed = [], set()
    for league, (title, profiles, div_profile) in GROUPS.items():
        prefix = "sensor.scoreboard_" + league + "_"
        candidates = [r for r in results if r["profile"] in profiles
                      and all(s.startswith(prefix) for s in source_list(r["source"]))
                      and "form_source" not in r and "qualification_zones" not in r]
        divisions = [r for r in candidates if r["profile"] == div_profile and len(source_list(r["source"])) == 1]
        if len(divisions) < 2:
            continue
        divisions.sort(key=lambda r: (r["column"], r["order"]))
        by_source = {source_list(r["source"])[0]: r for r in divisions}
        if len(by_source) != len(divisions):
            continue
        sources = list(by_source)
        div_groups = [{"title": r["title"], "sources": source_list(r["source"]), "rank_mode": "division"}
                      for r in divisions]
        # Prefer the existing explicitly configured conference/seeding cards.
        conf_groups = []
        explicit = [r for r in candidates if r["profile"] != div_profile]
        included = []
        for r in explicit:
            src = source_list(r["source"])
            if all(s in by_source for s in src):
                conf_groups.append({"title": r["title"], "sources": src, "rank_mode": "conference"})
                included.append(r)
        if not explicit:
            labels = {"afc": "AFC", "nfc": "NFC", "eastern": "Eastern Conference",
                      "western": "Western Conference", "east": "Eastern Conference",
                      "west": "Western Conference", "american": "American League",
                      "national": "National League"}
            groups = {}
            for s in sources:
                key = s[len(prefix):].split("_")[0]
                groups.setdefault(key, []).append(s)
            conf_groups = [{"title": labels.get(k, k.title()), "sources": v, "rank_mode": "conference"}
                           for k, v in groups.items()]
        views = []
        if conf_groups:
            views.append({"label": "Conferences" if league != "mlb" else "Leagues", "groups": conf_groups})
        views.extend([
            {"label": "Divisions", "groups": div_groups},
            {"label": "League", "groups": [{"title": "Overall comparison", "sources": sources, "rank_mode": "league"}]},
        ])
        card = {"type": "custom:tbsh-sports-standings", "title": title + " standings",
                "profile": div_profile, "favourites": sorted({a for r in divisions + included for a in alias_for(r)}),
                "root_source": "sensor.scoreboard_" + league, "accent": accent, "views": views}
        if league == "nfl":
            card["form_source"] = "sensor.sports_standings_form_nfl"
        cards.append(card)
        consumed.update(id(r) for r in divisions + included)
    return cards, consumed
