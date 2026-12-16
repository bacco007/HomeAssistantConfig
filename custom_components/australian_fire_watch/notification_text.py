"""Short incident notifications that keep the official warning level intact."""

from __future__ import annotations

from .model import Incident, LifecycleEvent, WarningLevel

_LOW = {WarningLevel.ADVICE, WarningLevel.NOT_APPLICABLE, WarningLevel.UNKNOWN}
_ADVICE = (
    "A fire has started. There is no immediate danger. "
    "Stay up to date in case the situation changes."
)


def routine_follow_up(event: LifecycleEvent) -> bool:
    """Only filter low-level closures and isolated improvements in control."""
    previous = event.previous or {}
    if previous.get("warning_level") not in _LOW or previous.get("within_warning_area"):
        return False
    if event.lifecycle == "resolved":
        return True
    current = event.incident
    if not current or current.warning_level not in _LOW or current.within_warning_area:
        return False
    if event.lifecycle == "left_radius":
        return current.warning_rank <= int(previous.get("warning_rank", 0))
    if event.lifecycle != "updated" or current.control_rank != 1:
        return False
    old = tuple(previous.get("material_signature", ()))
    new = current.material_signature
    return (
        len(old) == len(new)
        and old[1] in {"being controlled", "not yet controlled", "out of control"}
        and old[:1] + old[2:] == new[:1] + new[2:]
    )


def _place(value: str) -> str:
    """Soften all-caps dispatch text while preserving mixed case and route IDs."""
    if not value.isupper():
        return value
    return " ".join(
        word
        if word in {"NSW", "ACT", "NT", "SA", "WA", "VIC", "QLD", "TAS"}
        or any(char.isdigit() for char in word)
        else word.title()
        for word in value.split()
    )


def _heading(label: str, name: str) -> tuple[str, str]:
    """Keep the locality in a short title and put the street on the next line."""
    street, _, locality = name.rpartition(",")
    place = _place(locality.strip())
    if place and len(label) + len(place) + 3 <= 35:
        return f"{label} · {place}", _place(street.strip())
    return label, _place(name)


def _proximity(incident: Incident, location: str) -> str:
    if incident.within_warning_area is True:
        return f"{location} is inside the warning area"
    if incident.distance_to_warning_area_km is not None:
        return f"Warning boundary {incident.distance_to_warning_area_km:.1f} km from {location}"
    if incident.distance_km is None:
        return "Distance unknown"
    bearing = f"{incident.direction} of" if incident.direction else "from"
    return f"{incident.distance_km:.1f} km {bearing} {location}"


def _instruction(incident: Incident, update: bool) -> str:
    text = " ".join((incident.instruction or "").split())
    # Shorten only this exact stock Advice text on a follow-up. Never trim
    # additional instructions, including a place, route or change of action.
    if incident.warning_level == WarningLevel.ADVICE:
        text = text.replace(
            "A fire has started There is", "A fire has started. There is", 1
        )
        if update and text.rstrip(".") == _ADVICE.rstrip("."):
            return "Stay up to date in case the situation changes."
    if not text:
        return "Check the official map."
    return text if text.endswith((".", "!", "?")) or "://" in text else text + "."


def incident_text(event: LifecycleEvent, location: str) -> tuple[str, str]:
    """Return the title and message shared by direct delivery and the blueprint."""
    incident = event.incident
    previous = event.previous or {}
    if event.lifecycle == "test":
        level = incident.warning_level if incident else "Fire Watch"
        return (
            f"TEST · {level}",
            f"Notification check for {location}. No real incident.",
        )
    if not incident:
        title, street = _heading(
            "No longer listed", str(previous.get("title") or "Fire incident")
        )
        last = previous.get("warning_level")
        detail = (
            f"Last warning was {last}."
            if last
            in {
                WarningLevel.ADVICE,
                WarningLevel.WATCH_AND_ACT,
                WarningLevel.EMERGENCY_WARNING,
            }
            else "Removed from the incident list."
        )
        first = " · ".join(filter(None, [street, detail]))
        return title, first + "\nThis is not an all-clear. Check the official map."
    if event.lifecycle == "left_radius":
        title, street = _heading("Outside radius", incident.title)
        return title, " ".join(
            filter(
                None,
                [
                    street + "." if street else "",
                    f"Still listed outside {location}’s monitoring radius. Check the official map.",
                ],
            )
        )

    level = incident.warning_level if incident.warning_rank else "Fire incident"
    title, street = _heading(level, incident.title)
    where = " · ".join(filter(None, (street, _proximity(incident, location))))
    control = incident.control_status
    details = []
    if (
        event.lifecycle in {"escalated", "deescalated"}
        and previous.get("warning_level")
        in {
            WarningLevel.ADVICE,
            WarningLevel.WATCH_AND_ACT,
            WarningLevel.EMERGENCY_WARNING,
        }
        and level != previous.get("warning_level")
    ):
        details.append(f"Previously {previous['warning_level']}.")
    if control.casefold() not in {"unknown", "not applicable"}:
        changed = (
            event.lifecycle == "updated"
            and str(previous.get("control_status", "")).casefold() != control.casefold()
        )
        details.append(
            f"Now {control.lower()}." if changed else control.rstrip(".") + "."
        )
    action = _instruction(incident, event.lifecycle == "updated")
    if incident.warning_rank >= 2:
        details.insert(0, action)
    else:
        details.append(action)
    return title, where + "\n" + " ".join(details)
