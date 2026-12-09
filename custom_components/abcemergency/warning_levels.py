"""Keep source hazard severity distinct from official AWS warning tiers."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import UTC, datetime

from .const import AlertLevelInfo, FeatureAlertTypeLiteral


@dataclass(frozen=True)
class WarningLevels:
    """Independent source severity and recognized official-warning projection."""

    hazard_severity: str
    alert_level: str
    alert_text: str
    official_warning_tier: str | None


_OFFICIAL_TIER_TO_LEVEL: dict[str, tuple[str, str]] = {
    "emergency": ("extreme", "Emergency Warning"),
    "emergency warning": ("extreme", "Emergency Warning"),
    "watch and act": ("severe", "Watch and Act"),
    "advice": ("moderate", "Advice"),
}
_HAZARD_SEVERITY_PRIORITY: dict[str, int] = {
    "extreme": 4,
    "severe": 3,
    "moderate": 2,
    "minor": 1,
}


def highest_hazard_severity(severities: list[str]) -> str:
    """Return highest recognized raw severity without interpreting it as an AWS tier."""
    recognized = [level for level in severities if level in _HAZARD_SEVERITY_PRIORITY]
    if recognized:
        return max(recognized, key=lambda level: _HAZARD_SEVERITY_PRIORITY[level])
    return "unclassified" if severities else ""


def resolve_warning_levels(
    hazard_severity: str,
    prepared_text: str,
    feature_alert_level: str | None = None,
    alert_type: FeatureAlertTypeLiteral | None = None,
    feature_alert_info: AlertLevelInfo | None = None,
) -> WarningLevels:
    """Resolve source tier only from explicit AWS text, never hazard severity/style.

    ``alertLevelInfoPrepared.level`` and ``style`` are hazard/feed styling fields,
    and may diverge from an explicitly issued warning. The prepared human text is
    the ABC-provided AWS tier; the matched GeoJSON ``alertLevel`` is its fallback.
    Unknown text remains unclassified and is not guessed into an AWS level.
    """
    # Some current feed records keep the AWS tier on the matched feature, nested
    # under alertLevelInfoPrepared. Its text is explicit tier evidence; `level`
    # and `style` remain hazard severity/styling and are never used as a tier.
    nested_text = feature_alert_info["text"] if feature_alert_info else ""
    if prepared_text:
        raw_tier = prepared_text.strip().casefold()
    elif feature_alert_level:
        raw_tier = feature_alert_level.strip().casefold()
    elif nested_text:
        raw_tier = nested_text.strip().casefold()
    else:
        raw_tier = ""
    if alert_type and alert_type.casefold() not in {"warning", "watch", "advice"}:
        raw_tier = ""

    resolved = _OFFICIAL_TIER_TO_LEVEL.get(raw_tier)
    if resolved is None:
        return WarningLevels(
            hazard_severity=hazard_severity,
            # Keep the known non-warning information bucket for compatibility;
            # it does not assert an AWS tier or activate warning sensors.
            alert_level="minor" if hazard_severity == "minor" else "",
            alert_text="",
            official_warning_tier=None,
        )

    alert_level, official_tier = resolved
    return WarningLevels(
        hazard_severity=hazard_severity,
        alert_level=alert_level,
        alert_text=official_tier,
        official_warning_tier=official_tier,
    )


def warning_freshness(updated: datetime, now: datetime | None = None) -> tuple[str, int]:
    """Return current/stale label and age for a source-updated warning.

    Three hours follows the product's stale-warning review threshold and avoids
    presenting old source content as current when the source timestamp ages out.
    """
    current = now or datetime.now(UTC)
    age_seconds = max(0, int((current.astimezone(UTC) - updated.astimezone(UTC)).total_seconds()))
    return ("stale" if age_seconds > 3 * 60 * 60 else "current", age_seconds)


_OFFICIAL_HOST = "https://www.abc.net.au"


def format_warning_age(age_seconds: int) -> str:
    """Return a readable source-age phrase such as ``2 hours 15 minutes ago``."""
    minutes = max(0, age_seconds) // 60
    if age_seconds < 60:
        return "just now" if age_seconds <= 0 else "less than a minute ago"
    days, rem_minutes = divmod(minutes, 24 * 60)
    hours, minutes_part = divmod(rem_minutes, 60)
    parts: list[str] = []
    for value, unit in ((days, "day"), (hours, "hour"), (minutes_part, "minute")):
        if value:
            parts.append(f"{value} {unit}{'' if value == 1 else 's'}")
    return f"{' '.join(parts)} ago"


def warning_status_label(freshness: str) -> str:
    """Label a tier; old source content is last-known, never an all-clear."""
    if freshness == "stale":
        return "last known; current validity unknown"
    if freshness == "current":
        return "current"
    return "unknown"


_WARNING_PATH_PREFIX = "/emergency/warning/"
_WARNING_ID_RE = re.compile(r"^[A-Za-z0-9._~-]+$")
_UNSAFE_WARNING_CHARS_RE = re.compile(r"[\x00-\x20\x7f\\%?#]")


def official_warning_url(path: str | None) -> str | None:
    """Return an absolute ABC warning link only for one canonical warning path."""
    if not isinstance(path, str) or not path:
        return None
    if path.startswith(_OFFICIAL_HOST):
        path = path[len(_OFFICIAL_HOST) :]
    if _UNSAFE_WARNING_CHARS_RE.search(path) or not path.startswith(_WARNING_PATH_PREFIX):
        return None
    warning_id = path[len(_WARNING_PATH_PREFIX) :]
    if not warning_id or warning_id in {".", ".."} or warning_id.casefold() == "undefined":
        return None
    if _WARNING_ID_RE.fullmatch(warning_id) is None:
        return None
    return f"{_OFFICIAL_HOST}{_WARNING_PATH_PREFIX}{warning_id}"


# Letters/digits only: the feed's ``region`` slug (e.g. "sydney", "northandwest")
# matches this exactly. Rejecting anything else stops a malformed or hostile
# slug from ever reaching an outbound URL (issue #147).
_RADIO_REGION_RE = re.compile(r"^[a-z0-9]+$")


def abc_local_radio_url(region: str | None) -> str | None:
    """Return the public ABC local radio live-audio link for a region slug.

    ``region`` is the feed's ``affectedAbcRegion.region`` value (for example
    ``"sydney"``). This is a user-initiated link to the existing public ABC
    listen page at ``https://www.abc.net.au/{region}/live``; it is never
    fetched, polled, or streamed by the integration itself (issue #147).
    Returns None for an empty, missing, or unsafe-looking slug so a bad or
    unrecognized region never becomes a link users could open.
    """
    if not region:
        return None
    candidate = region.strip().lower()
    if not _RADIO_REGION_RE.fullmatch(candidate):
        return None
    return f"{_OFFICIAL_HOST}/{candidate}/live"
