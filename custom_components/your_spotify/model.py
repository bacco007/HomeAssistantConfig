"""API response normalization and report identities."""

import math
import re
from datetime import UTC, datetime, timedelta

from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .periods import PERIOD_LABELS

PERIODS = tuple(PERIOD_LABELS)
GROUPS = {
    "overview": ("overview",),
    "recent_history": ("history",),
    "top_tracks": ("top_tracks",),
    "top_artists": ("top_artists",),
    "top_albums": ("top_albums",),
    "historical_statistics": ("time_per", "songs_per", "hours"),
    "diagnostics": (),
    "genres": ("genres",),
    "calendar": ("calendar",),
    "musical_taste": ("taste",),
    "on_this_day": ("on_this_day",),
}
PATHS = {
    "overview": "overview",
    "history": "gethistory",
    "top_tracks": "top/songs",
    "top_artists": "top/artists",
    "top_albums": "top/albums",
    "time_per": "time_per",
    "songs_per": "songs_per",
    "hours": "time_per_hour_of_day",
    "genres": "genres",
    "calendar": "calendar",
    "taste": "taste",
    "on_this_day": "on-this-day",
}
OVERVIEW = {
    "plays": "plays",
    "durationMs": "duration_ms",
    "tracks": "tracks",
    "artists": "artists",
    "albums": "albums",
    "newArtists": "new_artists",
    "newTracks": "new_tracks",
    "activeDays": "active_days",
    "clump": "clump",
}


class InvalidPayload(ValueError):
    """The server returned an unexpected response."""


def mapping(value):
    if not isinstance(value, dict):
        raise InvalidPayload("expected an object")
    return value


def rows(value):
    if not isinstance(value, list):
        raise InvalidPayload("expected an array")
    return [mapping(item) for item in value]


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise InvalidPayload("expected a number")
    return value


def profile(payload):
    payload = mapping(payload)
    if payload.get("status") is not True:
        raise InvalidPayload("account unavailable")
    user = mapping(payload.get("user"))
    identity = user.get("id") or user.get("_id")
    if not isinstance(identity, str) or not identity:
        raise InvalidPayload("missing account ID")
    settings = user.get("settings") or {}
    if not isinstance(settings, dict):
        settings = {}
    return {
        "id": identity,
        "name": user["username"]
        if isinstance(user.get("username"), str)
        else "Your Spotify",
        "timezone": settings.get("timezone")
        if isinstance(settings.get("timezone"), str)
        else None,
        "metric": "duration" if settings.get("metricUsed") == "duration" else "number",
        "week_start": settings.get("weekStartsOn")
        if type(settings.get("weekStartsOn")) is int
        else 1,
        "rank_limit": settings.get("nbElements")
        if type(settings.get("nbElements")) is int
        else 10,
        "preferred_period": settings.get("preferredStatsPeriod")
        if isinstance(settings.get("preferredStatsPeriod"), str)
        else None,
        "first_listened_at": user.get("firstListenedAt")
        if isinstance(user.get("firstListenedAt"), str)
        else None,
        "last_timestamp": marker(user.get("lastTimestamp")),
        "last_import": marker(user.get("lastImport")),
        "spotify_auth_date": user.get("spotifyAuthDate")
        if isinstance(user.get("spotifyAuthDate"), str)
        else None,
        "spotify_reauth_required": user.get("spotifyReauthRequired")
        if type(user.get("spotifyReauthRequired")) is bool
        else None,
        "spotify_blocked": True if payload.get("spotifyBlock") else None,
    }


def string(value):
    if not isinstance(value, str) or not value:
        raise InvalidPayload("expected a non-empty string")
    return value


def marker(value):
    return value if type(value) in (str, int) else None


def timezone(name, fallback):
    for candidate in (name, fallback, "UTC"):
        if candidate:
            try:
                return ZoneInfo(candidate)
            except (ValueError, ZoneInfoNotFoundError):
                pass


def iso(value):
    return (
        value.astimezone(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    )


def parse_iso(value):
    if isinstance(value, str):
        try:
            result = datetime.fromisoformat(value.replace("Z", "+00:00"))
            return result if result.tzinfo else result.replace(tzinfo=UTC)
        except ValueError:
            pass
    return None


def report(period, clock, account, zone):
    local = clock.astimezone(zone)
    today = local.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = account.get("week_start", 1)
    starts = {
        "today": today,
        "week": today - timedelta(days=(today.weekday() + 1 - week_start) % 7),
        "month": today.replace(day=1),
        "year": today.replace(month=1, day=1),
        "last_7_days": today - timedelta(days=6),
        "last_30_days": today - timedelta(days=29),
        "last_90_days": today - timedelta(days=89),
        "all": parse_iso(account.get("first_listened_at"))
        or datetime(1970, 1, 1, tzinfo=UTC),
    }
    starts.update(
        yesterday=today - timedelta(days=1),
        last_week=starts["week"] - timedelta(days=7),
        last_month=(starts["month"] - timedelta(days=1)).replace(day=1),
        last_year=starts["year"].replace(year=starts["year"].year - 1),
        last_365_days=today - timedelta(days=364),
    )
    ends = {
        "yesterday": today,
        "last_week": starts["week"],
        "last_month": starts["month"],
        "last_year": starts["year"],
    }
    start = min(starts[period], clock)
    split = "month" if period in ("year", "all") else "day"
    return iso(start), iso(ends.get(period, clock)), split, today.date().isoformat()


def request(
    dataset,
    period,
    clock,
    account,
    zone,
    limit,
    history_limit,
    split_override=None,
    ranking=None,
):
    start, end, split, today = report(period, clock, account, zone)
    identity = [period, start, zone.key]
    # API uses an exclusive lower bound. Include midnight and the first known play.
    params = {"start": iso(parse_iso(start) - timedelta(milliseconds=1)), "end": end}
    if dataset == "history":
        return f"history|{history_limit}", {"number": history_limit, "offset": 0}
    if dataset == "on_this_day":
        return f"on_this_day|{zone.key}|{today}", {}
    if dataset.startswith("top_") or dataset == "genres":
        params["nb"] = limit
        identity.append(str(limit))
    if dataset.startswith("top_"):
        params["offset"] = 0
        if ranking:
            params["sort"] = ranking
    if dataset.startswith("top_") or dataset == "hours":
        identity.append(
            ranking
            if dataset.startswith("top_") and ranking
            else account.get("metric", "number")
        )
    if dataset in ("songs_per", "time_per"):
        params["timeSplit"] = split_override or split
        if split_override:
            identity.append(split_override)
    return "|".join([dataset, *identity]), params


def safe_value(value):
    """Keep chart values and nested shapes while dropping private metadata."""
    if isinstance(value, list):
        return [safe_value(item) for item in value]
    if isinstance(value, dict):
        return {
            snake(key): safe_value(item)
            for key, item in value.items()
            if not key.startswith("_")
            and not any(
                word in key.lower()
                for word in ("token", "password", "secret", "cookie", "authorization")
            )
        }
    return value


def snake(key):
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", key).lower()


def media(item, kind):
    if not isinstance(item, dict):
        return None
    identity = item.get("id")
    images = item.get("images") or []
    art = next(
        (img.get("url") for img in images if isinstance(img, dict) and img.get("url")),
        None,
    )
    output = {
        "id": identity,
        "name": item.get("name"),
        "image_url": art,
        "spotify_url": f"https://open.spotify.com/{kind}/{identity}"
        if identity
        else None,
    }
    if kind != "artist":
        output["artists"] = [
            media(artist, "artist")
            for artist in (item.get("full_artists") or item.get("artists") or [])
            if isinstance(artist, dict)
        ]
    if kind == "track":
        output["album"] = media(item.get("full_album"), "album")
        if output["album"] is None and isinstance(item.get("album"), str):
            output["album"] = media({"id": item["album"]}, "album")
        if not output["image_url"] and output["album"]:
            output["image_url"] = output["album"]["image_url"]
    return output


def normalize(dataset, value, today=None, metric="number"):
    if dataset == "overview":
        obj = mapping(value)
        result = {out: number(obj.get(key)) for key, out in OVERVIEW.items()}
        streaks = mapping(obj.get("streaks"))
        longest = streaks.get("longest")
        result.update(
            streaks={
                "current": number(streaks.get("current")),
                "longest": safe_value(mapping(longest))
                if longest is not None
                else None,
            },
            busiest_day=safe_value(obj.get("busiestDay")),
            heatmap=safe_value(rows(obj.get("heatmap"))),
        )
        return result
    if dataset == "on_this_day":
        obj = mapping(value)
        if obj.get("today") != today:
            raise InvalidPayload("anniversary date mismatch")
        years = []
        for item in rows(obj.get("years")):
            years.append(
                {
                    "date": item.get("date"),
                    "plays": number(item.get("plays")),
                    "track_plays": item.get("trackPlays"),
                    "track": media(item.get("track"), "track"),
                }
            )
        return {"today": today, "years": years}
    if dataset == "taste":
        obj = mapping(value)
        years = []
        for item in rows(obj.get("years")):
            top = item.get("top") or {}
            years.append(
                {
                    "year": item.get("year"),
                    "plays": item.get("plays"),
                    "duration_ms": item.get("durationMs"),
                    "top": {
                        **safe_value(top),
                        "track": media(top.get("track"), "track"),
                    },
                }
            )
        ages = mapping(obj.get("ageWhenPlayed"))
        lengths = obj.get("lengths")
        if not isinstance(lengths, list) or len(lengths) != 5:
            raise InvalidPayload("expected five track length buckets")
        return {
            "years": years,
            "age_when_played": {
                key: number(ages.get(key, 0)) for key in ("fresh", "nostalgic")
            },
            "explicit": safe_value(mapping(obj.get("explicit"))),
            "album_types": dict.fromkeys(("album", "single", "compilation"), 0)
            | safe_value(mapping(obj.get("albumTypes"))),
            "lengths": [
                {
                    "min_minutes": low,
                    "max_minutes_exclusive": high,
                    "plays": number(count),
                }
                for low, high, count in zip(
                    (0, 2, 3, 4, 5), (2, 3, 4, 5, None), lengths
                )
            ],
        }
    if dataset.startswith("top_") or dataset == "history":
        kind = {"top_artists": "artist", "top_albums": "album"}.get(dataset, "track")
        output = []
        for item in rows(value):
            raw = mapping(item.get(kind) or item.get("song"))
            if kind != "artist":
                raw = dict(raw)
                raw.setdefault(
                    "full_artists", item.get(f"{kind}_artists") or [item.get("artist")]
                )
            if kind == "track":
                raw.setdefault("full_album", item.get("album"))
            meta = media(raw, kind)
            if not isinstance(meta.get("name"), str):
                raise InvalidPayload("missing media name")
            if dataset == "history":
                played = parse_iso(item.get("played_at"))
                if played is None:
                    raise InvalidPayload("missing play timestamp")
                output.append(
                    {
                        **meta,
                        "played_at": iso(played),
                        "duration_ms": item.get("durationMs", item.get("duration_ms")),
                    }
                )
            else:
                output.append(
                    {
                        **meta,
                        "rank": len(output) + 1,
                        "plays": number(item.get("count")),
                        "duration_ms": number(
                            item.get("duration_ms", item.get("durationMs"))
                        ),
                        "distinct_tracks": item.get("differents"),
                        "total_plays": item.get("total_count"),
                        "total_duration_ms": item.get("total_duration_ms"),
                    }
                )
        return output
    if dataset == "genres":
        obj = mapping(value)
        return {
            "total_plays": number(obj.get("totalPlays")),
            "covered_plays": number(obj.get("coveredPlays")),
            "genres": [
                {
                    "genre": string(item.get("genre")),
                    "plays": number(item.get("plays")),
                    "duration_ms": number(item.get("durationMs")),
                    "artists": [
                        media(artist, "artist")
                        for artist in rows(item.get("artists", []))
                    ],
                }
                for item in rows(obj.get("genres"))
            ],
        }
    if dataset == "calendar":
        return [
            {
                "date": item["date"],
                "plays": number(item.get("plays")),
                "duration_ms": number(item.get("durationMs")),
            }
            for item in rows(value)
        ]
    if dataset == "hours":
        field = "duration_ms" if metric == "duration" else "plays"
        return [
            {"hour": number(item.get("_id")), field: number(item.get("count"))}
            for item in rows(value)
        ]
    output = []
    for item in rows(value):
        parts = mapping(item.get("_id"))
        year = int(number(parts.get("year")))
        date = f"{year:04d}"
        if "week" in parts:
            date += f"-W{int(number(parts['week'])):02d}"
        if "month" in parts:
            date += f"-{int(number(parts['month'])):02d}"
        if "day" in parts:
            date += f"-{int(number(parts['day'])):02d}"
        if "hour" in parts:
            date += f"T{int(number(parts['hour'])):02d}:00"
        if dataset == "time_per":
            output.append({"date": date, "duration_ms": number(item.get("count"))})
        else:
            output.append(
                {
                    "date": date,
                    "plays": number(item.get("count")),
                    "distinct_tracks": item.get("differents"),
                    "distinct_artists": item.get("differentArtists"),
                }
            )
    return output
