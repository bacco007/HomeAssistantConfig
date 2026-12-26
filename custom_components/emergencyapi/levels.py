"""The highest warning level among nearby incidents, from what DataQuoll publishes.

An incident carries `warningLevel` only as the agency states it, and `warningLevelStated` says why it has the level it
has (DataQuoll API, IncidentFeature.warningLevelStated):
  - `stated`: the agency gives this level.
  - `not_stated`: the agency gives no warning level for this record, so `warningLevel` is `none` or absent. From
    DataQuoll's Stage C (planned for 11 January 2027) it is absent: a level the agency does not state is left out,
    never `none`. Some records (an ACT ESA incident, a Bureau warning on VicEmergency) already carry no level.
  - `not_confirmed`: DataQuoll cannot confirm the level the agency gives, so `warningLevel` is absent.

The fold follows DataQuoll's own /events maximum (warningOverIncidents in packages/api/src/lib/stated-alert-fields.ts):
  - Per incident (records joined by SAME_INCIDENT_GROUPS below, a copy of the API's table in lib/map-rules.ts): the
    highest level any of its records states. A `not_stated` record states nothing and hides nothing, so it neither
    settles nor withholds its incident's level. The incident is unknown only when no record states a level and one is
    `not_confirmed`.
  - Over the incidents: the highest stated level, known only when no incident is unknown or a stated level is already
    an Emergency Warning. Where no incident states a level and none is unknown, the maximum is `none` while DataQuoll
    still publishes `none` on a not-stated record (before Stage C), and absent (None) after it, with status
    `not_stated`.

Known differences from the API's rule, each of which can only make this maximum unknown where /events gives a level,
never give a lower level:
  - The API joins three kinds of record by a key it never publishes (`warning_page_id` on a TasALERT CAP alert,
    `ses_job_id` on a VicEmergency SES item, `dfes_incident_event` on a WA DFES CAP alert). Here such a record counts
    as an incident of its own, so its `not_confirmed` level is not settled by a twin that states it.
  - The API folds every record of an event. Here only the records /incidents/nearby returned are folded: incidents
    within the radius (warning areas are not in nearby by default), at most the limit the coordinator sends. When the
    answer is incomplete (`meta.has_more`, or as many records as the limit), a record left out could hold a higher
    level, so the maximum is unknown (`not_confirmed`) unless a stated Emergency Warning is present.
  - A `stated` record with no level this version can read is treated as `not_confirmed`.

A record with no `warningLevelStated` (an older API, or an API rollback), or with a value this version does not know,
is read exactly as v1.0.4 read every record: a level it carries counts as stated, and no level is unknown, never none.

Pure Python, no Home Assistant import, so tests/test_levels.py runs on its own.
"""
from __future__ import annotations

import re

WARNING_PRIORITY = {"none": 0, "advice": 1, "watch_and_act": 2, "emergency_warning": 3}
TOP = "emergency_warning"
STATED_VALUES = ("stated", "not_stated", "not_confirmed")

_UUID = r"[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}"

# DataQuoll's SAME_INCIDENT_GROUPS (packages/api/src/lib/map-rules.ts): the records of one incident from several
# feeds. `prefixes` join by id (the rest of the id is the shared key). `by_key` joins a record by the incident it
# states in `details` (prefix, details key, full-match pattern), read before `prefixes`, so 'nsw-rfs-warn-' is never
# read as 'nsw-rfs-' and 'wa-dfes-warn-area-' is read before 'wa-dfes-warn-'. A record whose key value is missing or
# does not match keeps its own id. The API hashes some keys (`opaque`); here a key is only compared, never shown, so
# the value is used as it is.
SAME_INCIDENT_GROUPS = (
    {"group": "act", "prefixes": ("act-current-", "act-all-")},
    {"group": "nsw-rfs", "prefixes": ("nsw-rfs-cap-", "nsw-rfs-"), "by_key": (("nsw-rfs-warn-", "incident_number", r"\d+"),)},
    {"group": "qld", "prefixes": ("qld-warn-", "qld-qfd-")},
    # warning_page_id is never published, so a TasALERT CAP alert keeps its own id here (see Known differences).
    {"group": "tas-tasalert", "prefixes": ("tas-warn-", "tas-rss-"), "by_key": (("tas-alert-", "warning_page_id", _UUID),)},
    # ses_job_id is never published, so a VicEmergency SES item keeps its own id here.
    {"group": "vic-ses", "prefixes": ("vic-ses-",), "by_key": (("vic-emv-", "ses_job_id", r"\d{6,}"),)},
    # dfes_incident_event is never published, so a WA DFES CAP alert keeps its own id here. dfes_event is published.
    {
        "group": "wa",
        "prefixes": ("wa-dfes-incident-area-", "wa-dfes-"),
        "by_key": (("wa-dfes-warn-area-", "dfes_event", r"[0-9a-f]{24}"), ("wa-dfes-warn-", "dfes_incident_event", r"[0-9a-f]{24}")),
    },
)


def incident_key(feature_id: str, details: dict | None = None) -> str:
    """The key the records of one incident share: the API's incidentKey."""
    for g in SAME_INCIDENT_GROUPS:
        for prefix, key, pattern in g.get("by_key", ()):
            if feature_id.startswith(prefix):
                value = details.get(key) if isinstance(details, dict) else None
                if isinstance(value, str) and re.fullmatch(pattern, value, re.ASCII):
                    return f"{g['group']}:{value}"
                return feature_id
        for prefix in g["prefixes"]:
            if feature_id.startswith(prefix):
                return f"{g['group']}:{feature_id[len(prefix):]}"
    return feature_id


def answer_incomplete(data: dict | None, limit: int) -> bool:
    """True when /incidents/nearby may have left records out: `meta.has_more` is true (sent correctly from DataQuoll
    API 2.32.2), or the answer holds as many records as the limit sent (before 2.32.2 has_more was always false)."""
    if not isinstance(data, dict):
        return False
    meta = data.get("meta") or {}
    if isinstance(meta, dict) and meta.get("has_more") is True:
        return True
    features = data.get("features") or []
    return len(features) >= limit


def record_level(feature: dict) -> tuple[str | None, str, bool]:
    """(level, status, published_status) for one record.

    `level` is the published level when it is one this version knows, else None. `status` is the record's
    warningLevelStated, or, where it is missing or unknown, the v1.0.4 reading: `stated` when a known level is there,
    `not_confirmed` when it is not. `published_status` says whether the API sent a value this version knows.
    """
    props = feature.get("properties") or {}
    raw = props.get("warningLevel")
    level = raw if raw in WARNING_PRIORITY else None
    published = props.get("warningLevelStated")
    if published in STATED_VALUES:
        # A `stated` record with no level we can read cannot say what the level is: unknown, as v1.0.4 reads it.
        if published == "stated" and level is None:
            return None, "not_confirmed", True
        return level, published, True
    return level, ("stated" if level is not None else "not_confirmed"), False


def warning_over(features: list[dict], incomplete: bool = False) -> tuple[str | None, str | None]:
    """(max_warning_level, max_warning_level_stated) over the features.

    The level is the highest stated level, `none` where only not-stated records publish `none` (before Stage C), or
    None when there is no level to report or it cannot be known. The status is DataQuoll's maxWarningLevelStated value
    (`stated`, `not_stated` or `not_confirmed`), or None when no record carries warningLevelStated (an older API) or
    there are no features. `incomplete` (answer_incomplete): records were left out, so anything below a stated
    Emergency Warning is unknown, with status `not_confirmed`.
    """
    if not features:
        return None, None
    incidents: dict[str, dict] = {}
    any_status = False
    any_stated = False
    not_stated_none = False
    for i, f in enumerate(features):
        props = f.get("properties") or {}
        key = incident_key(str(f.get("id") or f"#{i}"), props.get("details"))
        level, status, published = record_level(f)
        any_status = any_status or published
        cur = incidents.setdefault(key, {"best": None, "withheld": False})
        if status == "stated":
            any_stated = True
            if cur["best"] is None or WARNING_PRIORITY[level] > WARNING_PRIORITY[cur["best"]]:
                cur["best"] = level
        elif status == "not_confirmed":
            cur["withheld"] = True
        elif level == "none":
            # not_stated: publishes nothing for its incident. Before Stage C DataQuoll still writes `none` on it, and
            # then an answer made only of such records has the maximum `none`, as DataQuoll's /events gives it.
            not_stated_none = True
    stated = [c["best"] for c in incidents.values() if c["best"] is not None]
    unknown = any(c["best"] is None and c["withheld"] for c in incidents.values())
    best = max(stated, key=lambda w: WARNING_PRIORITY[w]) if stated else None
    if incomplete and best != TOP:
        return None, "not_confirmed"
    if unknown and best != TOP:
        return None, ("not_confirmed" if any_status else None)
    if best is None and not_stated_none:
        best = "none"
    if not any_status:
        return best, None
    return best, ("stated" if any_stated else "not_stated")


def max_warning_level(features: list[dict], incomplete: bool = False) -> str | None:
    """The highest stated level, or None when there is none to report or it cannot be known."""
    return warning_over(features, incomplete)[0]
