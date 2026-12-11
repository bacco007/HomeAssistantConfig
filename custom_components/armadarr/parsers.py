"""Event parsing logic for Armadarr services."""

from __future__ import annotations

from typing import Any


def _extract_rating(ratings: Any) -> float | int:
    """Extract a numeric rating from flat or nested *arr rating dictionaries."""
    if not isinstance(ratings, dict):
        return 0
    direct = ratings.get("value")
    if isinstance(direct, int | float):
        return direct
    for provider in ("imdb", "tmdb", "rottenTomatoes", "metacritic", "trakt"):
        nested = ratings.get(provider)
        if isinstance(nested, dict):
            val = nested.get("value")
            if isinstance(val, int | float):
                return val
    for nested in ratings.values():
        if isinstance(nested, dict):
            val = nested.get("value")
            if isinstance(val, int | float):
                return val
    return 0


def _parse_images(item: dict[str, Any], images: list[Any]) -> None:
    """Extract poster and fanart from an *arr images list without overwriting."""
    for img in images:
        if not isinstance(img, dict):
            continue
        cover_type = img.get("coverType")
        url = img.get("remoteUrl") or img.get("url")
        if not url:
            continue
        if cover_type in {"poster", "cover"} and not item.get("poster"):
            item["poster"] = url
        elif cover_type in {"fanart", "banner"} and not item.get("fanart"):
            item["fanart"] = url


def _parse_resource_data(
    event: dict[str, Any], resource_key: str, item: dict[str, Any]
) -> None:
    """Parse resource data shared across series/artist/author events."""
    resource = event.get(resource_key, {})
    if not isinstance(resource, dict):
        resource = {}
    item.update(
        {
            "genres": ", ".join(resource.get("genres", [])),
            "summary": event.get("overview") or resource.get("overview", ""),
        }
    )
    # Prefer item-level images (e.g. album/book covers) before parent resource images.
    _parse_images(item, event.get("images", []))
    _parse_images(item, resource.get("images", []))


def _parse_radarr_event(event: dict[str, Any], item: dict[str, Any]) -> None:
    """Parse Radarr movie event."""
    item.update(
        {
            "studio": event.get("studio", ""),
            "rating": _extract_rating(event.get("ratings")),
            "runtime": event.get("runtime", 0),
            "genres": ", ".join(event.get("genres", [])),
            "summary": event.get("overview", ""),
            "trailer": event.get("youTubeTrailerId"),
        }
    )
    _parse_images(item, event.get("images", []))


def _parse_sonarr_event(event: dict[str, Any], item: dict[str, Any]) -> None:
    """Parse Sonarr and Whisparr V2 series/episode events."""
    series = event.get("series", {})
    if not isinstance(series, dict):
        series = {}
    season = event.get("seasonNumber", 0)
    episode = event.get("episodeNumber", 0)
    item.update(
        {
            "episode": event.get("title", ""),
            "title": series.get("title", "Unknown"),
            "number": f"S{season:02d}E{episode:02d}",
            "studio": series.get("network", ""),
            "rating": _extract_rating(series.get("ratings")),
            "runtime": series.get("runtime", 0),
            "trailer": series.get("youTubeTrailerId"),
        }
    )
    _parse_resource_data(event, "series", item)


def _parse_resource_event(
    event: dict[str, Any], resource_key: str, studio_key: str, item: dict[str, Any]
) -> None:
    """Parse resource event (Lidarr/Readarr)."""
    resource = event.get(resource_key, {})
    if not isinstance(resource, dict):
        resource = {}
    item.update(
        {
            "studio": resource.get(studio_key, ""),
            "rating": _extract_rating(resource.get("ratings")),
        }
    )
    _parse_resource_data(event, resource_key, item)


def parse_event(event: dict[str, Any], app_type: str) -> dict[str, Any] | None:
    """Parse a single calendar or wanted event based on app type."""
    item: dict[str, Any] = {}

    item["id"] = event.get("id")
    title = event.get("title")
    series_title = event.get("series", {}).get("title")
    movie_title = event.get("movie", {}).get("title")
    item["title"] = title or series_title or movie_title or "Unknown"

    airdate = (
        event.get("airDateUtc")
        or event.get("releaseDate")
        or event.get("digitalRelease")
        or event.get("physicalRelease")
        or event.get("inCinemas")
    )
    if not airdate:
        return None
    item["airdate"] = airdate

    if app_type in {"Sonarr", "Whisparr"}:
        _parse_sonarr_event(event, item)
    elif app_type == "Radarr":
        _parse_radarr_event(event, item)
    elif app_type == "Lidarr":
        _parse_resource_event(event, "artist", "label", item)
    elif app_type == "Readarr":
        _parse_resource_event(event, "author", "publisher", item)
    return item
