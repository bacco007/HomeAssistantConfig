#!/usr/bin/env python3
"""Read-only, bounded Sonarr/Radarr/Tautulli payload for the display dashboard."""
import concurrent.futures
import datetime as dt
import hashlib
import json
import math
import os
import ssl
import sys
import tempfile
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener

from zoneinfo import ZoneInfo

LIMIT = 24
POLL_DAYS = 30
ROOT = Path("/config")
KEYS = [
    "sonarr_upcoming", "sonarr_wanted", "sonarr_queue",
    "radarr_upcoming", "radarr_wanted", "radarr_queue",
    "plex_movies", "plex_tv",
]
ART = ROOT / "www/tbsh-display/media-art"
MAX_BYTES = 8 * 1024 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def clean(value, limit=180):
    if isinstance(value, (str, int, float)) and not isinstance(value, bool):
        value = str(value).strip()
        if value.lower() not in {"", "unknown", "unavailable", "none", "null", "n/a"}:
            return value[:limit]
    return ""


def number(value):
    try:
        if isinstance(value, bool):
            return None
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError, OverflowError):
        return None


def time_value(value):
    """Return an ISO value, preserving date-only releases and rejecting bad dates."""
    if not value:
        return None
    try:
        if isinstance(value, (int, float)) or str(value).isdecimal():
            return dt.datetime.fromtimestamp(float(value), dt.timezone.utc).isoformat()
        s = str(value)
        if len(s) == 10:
            return dt.date.fromisoformat(s).isoformat()
        d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        return d.replace(tzinfo=dt.timezone.utc).isoformat() if d.tzinfo is None else d.isoformat()
    except (ValueError, TypeError, OverflowError, OSError):
        return None


def sort_time(x):
    d = x.get("date")
    return dt.datetime.fromisoformat(d).replace(tzinfo=dt.timezone.utc).timestamp() if d and len(d) == 10 else dt.datetime.fromisoformat(d).timestamp() if d else float("-inf")


def get_config(root=ROOT):
    # PyYAML is already supplied by HA Core, where command_line runs.
    import yaml
    with (root / "secrets.yaml").open(encoding="utf-8") as f:
        s = yaml.safe_load(f)
    return s if isinstance(s, dict) else {}


def connection(settings, app):
    """Reuse HA's existing host/port/key entries, allowing explicit URL overrides."""
    secret = "plex_tautulli" if app == "tautulli" else app
    prefix = "media_display_" + app + "_"
    key = settings.get(prefix + "key", settings.get(secret + "_apikey"))
    if not isinstance(key, str) or not key.strip():
        raise ValueError("Connection settings missing")

    override = settings.get(prefix + "url")
    if override is not None:
        if not isinstance(override, str) or not override.strip():
            raise ValueError("Invalid base URL")
        base = override.strip().rstrip("/")
    else:
        host = settings.get(secret + "_host")
        port = settings.get(secret + "_port")
        if not isinstance(host, str) or not host.strip() or isinstance(port, bool):
            raise ValueError("Connection settings missing")
        host = host.strip()
        port = int(port)
        if not 1 <= port <= 65535:
            raise ValueError("Invalid port")
        # The supplied existing host secrets are hostnames/IP addresses, not URLs.
        if any(c in host for c in "/?#@") or any(c.isspace() for c in host):
            raise ValueError("Invalid host")
        host = host.removeprefix("[").removesuffix("]")
        authority = f"[{host}]:{port}" if ":" in host else f"{host}:{port}"
        # Existing working endpoint URLs can tell us the scheme and proxy base
        # path. Use them only when their host and port agree with the configured
        # direct host and port; never reuse query strings or embedded credentials.
        default_scheme = "http"
        base_path = ""
        ref_keys = ["plex_tautulli_activity_url", "plex_tautulli_serverinfo_url"] if app == "tautulli" else [secret + "_currentversion_url", secret + "_latestupdate_url"]
        marker = "/api/v2" if app == "tautulli" else "/api/v3"
        for ref_key in ref_keys:
            ref = settings.get(ref_key)
            if not isinstance(ref, str):
                continue
            try:
                parsed_ref = urlsplit(ref)
                parsed_port = parsed_ref.port or (443 if parsed_ref.scheme == "https" else 80)
                if (parsed_ref.scheme not in {"http", "https"} or
                        parsed_ref.hostname != host.lower() or parsed_port != port or
                        parsed_ref.username or parsed_ref.password):
                    continue
                path_before, sep, path_after = parsed_ref.path.partition(marker)
                if sep and (not path_after or path_after.startswith("/")):
                    default_scheme = parsed_ref.scheme
                    base_path = path_before.rstrip("/")
                    break
            except ValueError:
                continue
        base = urlunsplit((default_scheme, authority, base_path, "", ""))
    parsed = urlsplit(base)
    if (parsed.scheme not in {"http", "https"} or not parsed.hostname or
            parsed.username or parsed.password or parsed.query or parsed.fragment):
        raise ValueError("Invalid base URL")
    # Validate both explicit and derived ports, and reject accidental API endpoints.
    if parsed.port is not None and not 1 <= parsed.port <= 65535:
        raise ValueError("Invalid port")
    if any(part in parsed.path for part in ("/api/v2", "/api/v3")):
        raise ValueError("Use base URL, not API endpoint")
    return base, key


def request(settings, app, path, params=None, image=False):
    prefix = "media_display_" + app + "_"
    base, key = connection(settings, app)
    context = ssl.create_default_context()
    if settings.get(prefix + "verify_ssl", True) is False:
        context = ssl._create_unverified_context()
    opener = build_opener(NoRedirect(), HTTPSHandler(context=context))
    url = base + path + ("?" + urlencode(params) if params else "")
    req = Request(url, headers={
        "X-Api-Key": key,
        "Accept": "image/*" if image else "application/json",
        "User-Agent": "HA-Media-Display/1.0",
    })
    maximum = 768 * 1024 if image else MAX_BYTES
    with opener.open(req, timeout=4 if image else 7) as resp:
        raw = resp.read(maximum + 1)
        if len(raw) > maximum:
            raise ValueError("Response too large")
        if image:
            return raw, resp.headers.get_content_type()
    return json.loads(raw)


def episode_number(r):
    s, e = number(r.get("seasonNumber")), number(r.get("episodeNumber"))
    return f"S{int(s):02d}E{int(e):02d}" if s is not None and e is not None and 0 <= s <= 9999 and 0 <= e <= 99999 else ""


def tv(r, series=None):
    series = series if isinstance(series, dict) else r.get("series")
    series = series if isinstance(series, dict) else {}
    name = clean(series.get("title")) or clean(r.get("seriesTitle"))
    episode = clean(r.get("title"))
    return {
        "title": name or episode or "Series title unavailable",
        "detail": " · ".join(filter(None, [episode_number(r), episode if name else "Series title unavailable"])),
        "date": time_value(r.get("airDateUtc") or r.get("airDate")),
        "kind": "tv",
    }


def movie(r, upcoming=False, today=None):
    dates = [(label, time_value(r.get(field))) for label, field in [
        ("Digital", "digitalRelease"), ("Physical", "physicalRelease"), ("Cinema", "inCinemas")
    ]]
    if upcoming:
        dates = [x for x in dates if x[1] and x[1][:10] >= today]
        dates.sort(key=lambda x: (x[1], x[0] == "Cinema"))
    else:
        # Digital and physical releases are more relevant to wanted downloads.
        dates = [x for x in dates if x[1]]
    label, date = dates[0] if dates else ("", None)
    year = clean(r.get("year"), 4)
    return {"title": clean(r.get("title")) or "Movie title unavailable",
            "detail": " · ".join(filter(None, [year, label])), "date": date, "kind": "movie"}


def queue(r, app):
    if app == "sonarr":
        ep = r.get("episode")
        item = tv(ep, r.get("series")) if isinstance(ep, dict) else {"title": clean((r.get("series") or {}).get("title")) if isinstance(r.get("series"), dict) else "", "detail": "", "kind": "tv"}
    else:
        item = movie(r["movie"]) if isinstance(r.get("movie"), dict) else {"title": "", "detail": "", "kind": "movie"}
    item["title"] = clean(item.get("title")) or clean(r.get("title")) or "Title unavailable"
    if item["title"] in {"Series title unavailable", "Movie title unavailable"}:
        item["title"] = clean(r.get("title")) or item["title"]
    size, left = number(r.get("size")), number(r.get("sizeleft"))
    progress = round(max(0, min(100, (size - left) / size * 100)), 1) if size is not None and size > 0 and left is not None and left >= 0 else None
    item.update(date=None, progress=progress, status=clean(r.get("trackedDownloadStatus") if r.get("trackedDownloadStatus") in {"warning", "error"} else r.get("status"), 40) or "Status unavailable",
                eta=clean(r.get("timeleft"), 40), completion=time_value(r.get("estimatedCompletionTime")))
    return item


def recent(r, kind):
    title = clean(r.get("grandparent_title")) or clean(r.get("parent_title")) or clean(r.get("title")) if kind == "tv" else clean(r.get("title"))
    title = title or clean(r.get("full_title")) or "Title unavailable"
    media_type = clean(r.get("media_type"))
    detail = clean(r.get("title")) if kind == "tv" and clean(r.get("title")) != title else ""
    if kind == "tv":
        s, e = number(r.get("parent_media_index")), number(r.get("media_index"))
        if media_type == "episode" and s is not None and e is not None and 0 <= s <= 9999 and 0 <= e <= 99999:
            detail = f"S{int(s):02d}E{int(e):02d}" + (" · " + detail if detail else "")
    else:
        detail = clean(r.get("year"), 4)
    return {"title": title, "detail": detail, "date": time_value(r.get("added_at")), "kind": kind,
            "_rating": clean(r.get("rating_key"), 30), "_thumb": clean(r.get("grandparent_thumb") or r.get("thumb"), 250)}


def result(rows, total=None):
    return {"ok": True, "count": len(rows) if total is None else total, "items": rows[:LIMIT], "error": ""}


def failed(error):
    # No exception messages, URLs, tokens or API payloads in HA attributes.
    if isinstance(error, HTTPError):
        message = "HTTP " + str(error.code)
    elif isinstance(error, (TimeoutError, URLError, OSError)):
        message = "Connection failed"
    else:
        message = "Missing settings or invalid response"
    return {"ok": False, "count": None, "items": [], "error": message}


def fetch(settings, section, now):
    try:
        if section.startswith("plex_"):
            kind = "movie" if section.endswith("movies") else "tv"
            payload = request(settings, "tautulli", "/api/v2", {
                "cmd": "get_recently_added", "count": LIMIT,
                "media_type": "movie" if kind == "movie" else "show",
            })
            response = payload["response"]
            if response["result"] != "success":
                raise ValueError("API result")
            raw = response["data"]["recently_added"]
            if not isinstance(raw, list):
                raise ValueError("Unexpected list")
            rows = [recent(r, kind) for r in raw if isinstance(r, dict)]
            return result(sorted(rows, key=sort_time, reverse=True))
        app, mode = section.split("_")
        today = now.date().isoformat()
        end = (now + dt.timedelta(days=POLL_DAYS)).date().isoformat()
        if mode == "upcoming":
            params = {"start": today, "end": end, "unmonitored": "false"}
            if app == "sonarr":
                params["includeSeries"] = "true"
            raw = request(settings, app, "/api/v3/calendar", params)
            if not isinstance(raw, list):
                raise ValueError("Unexpected calendar")
            rows = [tv(r) if app == "sonarr" else movie(r, True, today) for r in raw if isinstance(r, dict) and r.get("monitored", True) is not False and r.get("hasFile", False) is not True]
            # Never claim past or undated releases as upcoming.
            rows = [r for r in rows if r["date"] and (sort_time(r) >= now.timestamp() if app == "sonarr" and len(r["date"]) > 10 else r["date"][:10] >= today)]
            return result(sorted(rows, key=sort_time))
        params = {"page": 1, "pageSize": LIMIT}
        if app == "sonarr":
            params["includeSeries"] = "true"
            if mode == "queue":
                params["includeEpisode"] = "true"
        elif mode == "queue":
            params["includeMovie"] = "true"
        if mode == "wanted":
            params.update(monitored="true", sortKey="airDateUtc" if app == "sonarr" else "title", sortDirection="descending" if app == "sonarr" else "ascending")
        raw = request(settings, app, "/api/v3/" + ("queue" if mode == "queue" else "wanted/missing"), params)
        if not isinstance(raw, dict) or not isinstance(raw.get("records"), list):
            raise ValueError("Unexpected records")
        rows = [queue(r, app) if mode == "queue" else tv(r) if app == "sonarr" else movie(r) for r in raw["records"] if isinstance(r, dict)]
        total = number(raw.get("totalRecords"))
        return result(rows, int(total) if total is not None and total >= len(rows) else len(rows))
    except Exception as e:
        return failed(e)


def cached_art(settings, rows):
    """Optional bounded cache. Serve only image bytes, never a token-bearing URL."""
    candidates = []
    if settings.get("media_display_cache_posters", False) is True:
        try:
            ART.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass
        for r in rows:
            rating = r.get("_rating", "")
            thumb = r.get("_thumb", "")
            if not rating.isdecimal():
                continue
            # Only use rating key; arbitrary remote URLs are never fetched.
            digest = hashlib.sha256((rating + "|" + thumb).encode()).hexdigest()[:24]
            path = next((ART / (digest + ext) for ext in (".jpg", ".png", ".webp") if (ART / (digest + ext)).is_file()), ART / (digest + ".jpg"))
            if path.is_file():
                r["poster"] = "/local/tbsh-display/media-art/" + path.name
                try:
                    os.utime(path, None)
                except OSError:
                    pass
            else:
                candidates.append((r, rating, path))
        def download(item):
            r, rating, path = item
            try:
                data, mime = request(settings, "tautulli", "/api/v2", {
                    "cmd": "pms_image_proxy", "rating_key": rating, "width": 240, "height": 360, "fallback": "poster"
                }, image=True)
                if mime == "image/jpeg" and data.startswith(b"\xff\xd8\xff"):
                    path = path.with_suffix(".jpg")
                elif mime == "image/png" and data.startswith(b"\x89PNG\r\n\x1a\n"):
                    path = path.with_suffix(".png")
                elif mime == "image/webp" and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
                    path = path.with_suffix(".webp")
                else:
                    return
                with tempfile.NamedTemporaryFile(dir=ART, delete=False) as f:
                    temp = Path(f.name)
                    try:
                        f.write(data)
                        f.flush()
                        os.chmod(temp, 0o644)
                        os.replace(temp, path)
                    finally:
                        temp.unlink(missing_ok=True)
                r["poster"] = "/local/tbsh-display/media-art/" + path.name
            except Exception:
                pass
        # At most four new posters per poll. Prioritise the first page of each library.
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(download, candidates[:4]))
        try:
            files = sorted((f for f in ART.iterdir() if f.suffix in {".jpg", ".png", ".webp"} and len(f.stem) == 24 and all(c in "0123456789abcdef" for c in f.stem)), key=lambda p: p.stat().st_mtime, reverse=True)
            for f in files[96:]:
                if len(f.stem) == 24 and all(c in "0123456789abcdef" for c in f.stem):
                    f.unlink(missing_ok=True)
        except OSError:
            pass
    for row in rows:
        row.pop("_rating", None)
        row.pop("_thumb", None)


def collect(settings, now=None):
    now = now or dt.datetime.now(ZoneInfo("Australia/Sydney"))
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        outputs = dict(zip(KEYS, pool.map(lambda k: fetch(settings, k, now), KEYS)))
    films = outputs["plex_movies"]["items"]
    tvs = outputs["plex_tv"]["items"]
    # Interleave libraries so both can receive images on the first poll.
    recent_rows = [r for i in range(max(len(films), len(tvs))) for group in (films, tvs) if i < len(group) for r in [group[i]]]
    cached_art(settings, recent_rows)
    ok = sum(v["ok"] for v in outputs.values())
    return {"state": "ready" if ok == len(KEYS) else "partial" if ok else "unavailable",
            "updated_at": now.isoformat(), "sources_ok": ok, "sources_total": len(KEYS), **outputs}


if __name__ == "__main__":
    try:
        print(json.dumps(collect(get_config()), allow_nan=False, separators=(",", ":")))
    except Exception:
        print(json.dumps({"state": "unavailable", "updated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
            "sources_ok": 0, "sources_total": len(KEYS),
            **{key: failed(ValueError()) for key in KEYS}}, separators=(",", ":")))
