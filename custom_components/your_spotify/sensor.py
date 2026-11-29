"""Statistics, chart datasets, and poll status."""

from datetime import UTC, date, datetime

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import PERCENTAGE, EntityCategory, UnitOfTime

from .entity import AccountEntity
from .model import parse_iso
from .periods import PERIOD_LABELS, parts

DISPLAY_ROWS = 366
LABELS = {
    "overview": "Listening summary",
    "history": "Last played track",
    "top_tracks": "Top song",
    "top_artists": "Top artist",
    "top_albums": "Top album",
    "time_per": "Listening duration trend",
    "songs_per": "Play count trend",
    "hours": "Listening by hour",
    "genres": "Top genre",
    "calendar": "Listening calendar",
    "taste": "Musical taste",
    "on_this_day": "On this day",
}


# The dataset state's unit describes the summary number, independently of the
# units in its rows (such as duration_ms in a listening trend).
DATASET_METADATA = {
    "overview": ("mdi:headphones", "plays"),
    "history": ("mdi:history", None),
    "top_tracks": ("mdi:music-note", None),
    "top_artists": ("mdi:account-music", None),
    "top_albums": ("mdi:album", None),
    "time_per": ("mdi:chart-timeline-variant", "buckets"),
    "songs_per": ("mdi:chart-bar", "buckets"),
    "hours": ("mdi:clock-outline", "hours"),
    "genres": ("mdi:playlist-music", None),
    "calendar": ("mdi:calendar-month", "days"),
    "taste": ("mdi:music-box-multiple-outline", "years"),
    "on_this_day": ("mdi:calendar-clock", "years"),
}

DETAIL_METADATA = {
    "plays": ("mdi:play-circle-outline", "plays"),
    "duration_ms": ("mdi:timer-outline", UnitOfTime.MINUTES),
    "tracks": ("mdi:music-note", "tracks"),
    "artists": ("mdi:account-music", "artists"),
    "albums": ("mdi:album", "albums"),
    "new_artists": ("mdi:account-plus-outline", "artists"),
    "new_tracks": ("mdi:music-note-plus", "tracks"),
    "active_days": ("mdi:calendar-check", "days"),
    "clump": ("mdi:chart-bell-curve", None),
    "busiest_date": ("mdi:calendar-star", None),
    "busiest_plays": ("mdi:play-circle-outline", "plays"),
    "busiest_minutes": ("mdi:timer-outline", UnitOfTime.MINUTES),
    "current_streak": ("mdi:fire", "days"),
    "longest_streak": ("mdi:trophy-outline", "days"),
    "avg_daily_minutes": ("mdi:timer-outline", UnitOfTime.MINUTES),
    "avg_daily_plays": ("mdi:chart-line", "plays/day"),
    "avg_play_seconds": ("mdi:timer-outline", UnitOfTime.SECONDS),
    "repeat_percent": ("mdi:repeat", PERCENTAGE),
    "heatmap": ("mdi:grid", "cells"),
    "artist": ("mdi:account-music", None),
    "album": ("mdi:album", None),
    "played_at": ("mdi:clock-outline", None),
    "elapsed_minutes": ("mdi:timer-sand", UnitOfTime.MINUTES),
    "minutes": ("mdi:timer-outline", UnitOfTime.MINUTES),
    "distinct_tracks": ("mdi:music-note", "tracks"),
}


OVERVIEW_LABELS = {
    "plays": "Plays",
    "duration_ms": "Listening time",
    "tracks": "Unique tracks",
    "artists": "Unique artists",
    "albums": "Unique albums",
    "new_artists": "New artists",
    "new_tracks": "New tracks",
    "active_days": "Active days",
    "clump": "Listening clump",
    "busiest_date": "Busiest day",
    "busiest_plays": "Busiest day plays",
    "busiest_minutes": "Busiest day listening time",
    "current_streak": "Current streak",
    "longest_streak": "Longest streak",
    "avg_daily_minutes": "Average daily listening time",
    "avg_daily_plays": "Average daily plays",
    "avg_play_seconds": "Average track listening time",
    "repeat_percent": "Repeat play percentage",
}
HISTORY_FIELDS = {
    "artist": "Last played artist",
    "album": "Last played album",
    "played_at": "Last played timestamp",
    "elapsed_minutes": "Time since last played",
}
RANK_FIELDS = {
    "top_tracks": {
        "artist": "Top song artist",
        "album": "Top song album",
        "plays": "Top song play count",
        "minutes": "Top song listening time",
    },
    "top_artists": {
        "plays": "Top artist play count",
        "minutes": "Top artist listening time",
        "distinct_tracks": "Top artist unique tracks",
    },
    "top_albums": {
        "artist": "Top album artist",
        "plays": "Top album play count",
        "minutes": "Top album listening time",
        "distinct_tracks": "Top album unique tracks",
    },
}


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    entities = []
    for dataset in coordinator.poller.scopes():
        entities.append(DatasetSensor(coordinator, dataset))
        kind, _, _ = parts(dataset)
        if kind == "overview":
            entities.extend(
                DetailSensor(coordinator, dataset, key, title)
                for key, title in OVERVIEW_LABELS.items()
            )
            entities.append(
                DetailSensor(coordinator, dataset, "heatmap", "Listening heatmap")
            )
        if kind == "history":
            entities.extend(
                DetailSensor(coordinator, dataset, key, title)
                for key, title in HISTORY_FIELDS.items()
            )
        if kind in RANK_FIELDS:
            entities.extend(
                DetailSensor(coordinator, dataset, key, title)
                for key, title in RANK_FIELDS[kind].items()
            )
    if "diagnostics" in coordinator.poller.settings.groups:
        entities.extend(
            [StatusSensor(coordinator, False), StatusSensor(coordinator, True)]
        )
        entities.extend(
            PollMetric(coordinator, key, label) for key, label in METRICS.items()
        )
    async_add_entities(entities)


class DatasetSensor(AccountEntity, SensorEntity):
    _unrecorded_attributes = frozenset(
        {"items", "heatmap", "genres", "years", "lengths"}
    )

    def __init__(self, coordinator, dataset):
        kind, period, split = parts(dataset)
        label = LABELS[kind]
        if split:
            label = (
                f"{'Listening duration' if kind == 'time_per' else 'Songs'} by {split}"
            )
        elif period:
            label = f"{PERIOD_LABELS[period]} {label.lower()}"
        super().__init__(coordinator, dataset, label)
        self.dataset = dataset
        self.kind = kind
        self.period = period
        self.split = split
        if period:
            self.group_by_period(period, label)
        self._attr_icon, self._attr_native_unit_of_measurement = DATASET_METADATA[kind]

    @property
    def record(self):
        return self.coordinator.poller.rows.get(self.dataset)

    @property
    def available(self):
        return self.record is not None

    @property
    def native_value(self):
        if self.record is None:
            return None
        value = self.record["value"]
        if self.kind == "overview":
            return value["plays"]
        if self.kind == "genres":
            return value["genres"][0]["genre"][:255] if value["genres"] else None
        if self.kind in ("history", "top_tracks", "top_artists", "top_albums"):
            return value[0]["name"][:255] if value else None
        if self.kind == "taste":
            return len(value["years"])
        if self.kind == "on_this_day":
            return len(value["years"])
        return len(value)

    @property
    def entity_picture(self):
        if self.record and self.kind in (
            "history",
            "top_tracks",
            "top_artists",
            "top_albums",
        ):
            items = self.record["value"]
            if items:
                url = items[0]["image_url"]
                if isinstance(url, str) and url.startswith(("https://", "http://")):
                    return url
        return None

    @property
    def extra_state_attributes(self):
        poller = self.coordinator.poller
        record = self.record
        error = poller.errors.get(self.dataset) or poller.errors.get("account")
        attrs = {
            "error": error,
        }
        if self.kind not in ("history", "on_this_day"):
            attrs.update(
                period=self.period or poller.settings.period,
                aggregation=self.split,
                timezone=poller.settings.report_timezone or poller.zone.key,
            )
            key = poller.keys.get(self.dataset)
            if key:
                attrs["period_start"] = key.split("|")[2]
        if record:
            value = record["value"]
            attrs["stale"] = bool(error or not poller.last_refresh)
            if isinstance(value, list):
                # Put the newest points on dashboards that span many years.
                attrs["items"] = value[-DISPLAY_ROWS:]
                attrs["total_items"] = len(value)
            else:
                attrs.update(value)
        return attrs


class DetailSensor(AccountEntity, SensorEntity):
    _unrecorded_attributes = frozenset({"items"})

    def __init__(self, coordinator, dataset, key, title):
        kind, period, _ = parts(dataset)
        if period:
            title = f"{PERIOD_LABELS[period]} {title.lower()}"
        super().__init__(coordinator, f"{dataset}_{key}", title)
        if period:
            self.group_by_period(period, title)
        self.key = key
        self.kind = kind
        self.dataset = dataset
        self._attr_icon, self._attr_native_unit_of_measurement = DETAIL_METADATA[key]
        if key in {
            "duration_ms",
            "busiest_minutes",
            "avg_daily_minutes",
            "minutes",
            "avg_play_seconds",
            "elapsed_minutes",
        }:
            self._attr_device_class = SensorDeviceClass.DURATION
        elif key == "played_at":
            self._attr_device_class = SensorDeviceClass.TIMESTAMP
        elif key == "busiest_date":
            self._attr_device_class = SensorDeviceClass.DATE

    @property
    def record(self):
        return self.coordinator.poller.rows.get(self.dataset)

    @property
    def available(self):
        return self.record is not None

    @property
    def native_value(self):
        if not self.available:
            return None
        row = self.record["value"]
        key = self.key
        if self.kind in RANK_FIELDS or self.kind == "history":
            if not row:
                return None
            top = row[0]
            if key == "played_at":
                return parse_iso(top["played_at"])
            if key == "elapsed_minutes":
                elapsed = (
                    datetime.now(UTC) - parse_iso(top["played_at"])
                ).total_seconds()
                return max(0, int(elapsed / 60))
            if key == "minutes":
                return round(top["duration_ms"] / 60000, 2)
            if key == "artist":
                return (
                    ", ".join(
                        artist["name"] for artist in top["artists"] if artist["name"]
                    )[:255]
                    or None
                )
            if key == "album":
                return (top["album"] or {}).get("name")
            return top[key]
        if key == "heatmap":
            return len(row["heatmap"])
        if key == "duration_ms":
            return round(row["duration_ms"] / 60000, 2)
        if key == "current_streak":
            return row["streaks"]["current"]
        if key == "longest_streak":
            return (row["streaks"]["longest"] or {}).get("days", 0)
        busiest = row.get("busiest_day") or {}
        if key == "busiest_date":
            return date.fromisoformat(busiest["date"]) if busiest.get("date") else None
        if key == "busiest_plays":
            return busiest.get("plays")
        if key == "busiest_minutes":
            return (
                round(busiest["duration_ms"] / 60000, 2)
                if "duration_ms" in busiest
                else None
            )
        days = row["active_days"]
        plays = row["plays"]
        if key == "avg_daily_minutes":
            return round(row["duration_ms"] / 60000 / days, 2) if days else 0
        if key == "avg_daily_plays":
            return round(plays / days, 2) if days else 0
        if key == "avg_play_seconds":
            return round(row["duration_ms"] / 1000 / plays, 2) if plays else 0
        if key == "repeat_percent":
            return round(100 * (plays - row["tracks"]) / plays, 2) if plays else 0
        return row[key]

    @property
    def extra_state_attributes(self):
        if self.key == "heatmap" and self.record:
            return {"items": self.record["value"]["heatmap"]}
        return None


METRICS = {
    "last_success": "Last successful update",
    "last_attempt": "Last attempted update",
    "cache_age": "Cache age",
    "failed_endpoints": "Failed endpoints",
    "cache_size": "Cache size",
}


POLL_METADATA = {
    "last_success": ("mdi:clock-check-outline", None),
    "last_attempt": ("mdi:clock-outline", None),
    "cache_age": ("mdi:timer-sand", UnitOfTime.SECONDS),
    "failed_endpoints": ("mdi:alert-circle-outline", "endpoints"),
    "cache_size": ("mdi:database-outline", "snapshots"),
}


class PollMetric(AccountEntity, SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, key, label):
        super().__init__(coordinator, key, label)
        self.key = key
        self._attr_icon, self._attr_native_unit_of_measurement = POLL_METADATA[key]
        if key in {"last_success", "last_attempt"}:
            self._attr_device_class = SensorDeviceClass.TIMESTAMP
        if key == "cache_age":
            self._attr_device_class = SensorDeviceClass.DURATION

    @property
    def native_value(self):
        poller = self.coordinator.poller
        if self.key == "last_attempt":
            return parse_iso(poller.last_refresh)
        if self.key == "failed_endpoints":
            return len({parts(key)[0] for key in poller.errors})
        if self.key == "cache_size":
            return len(poller.cache)
        if self.key == "last_success":
            return parse_iso(poller.last_success)
        oldest = min(
            (parse_iso(row["fetched_at"]) for row in poller.rows.values()), default=None
        )
        return (
            max(0, int((datetime.now(UTC) - oldest).total_seconds()))
            if oldest
            else None
        )


class StatusSensor(AccountEntity, SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, auth_date):
        super().__init__(
            coordinator,
            "spotify_auth_date" if auth_date else "status",
            "Spotify authentication date" if auth_date else "Update status",
        )
        self.auth_date = auth_date
        self._attr_icon = "mdi:calendar-clock" if auth_date else "mdi:heart-pulse"
        if auth_date:
            self._attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def available(self):
        return True

    @property
    def native_value(self):
        poller = self.coordinator.poller
        if self.auth_date:
            return parse_iso(poller.account.get("spotify_auth_date"))
        if poller.auth_failed:
            return "reauth_required"
        if poller.errors or self.coordinator.storage_failed:
            return "degraded"
        if len(poller.keys) != len(poller.rows):
            return "incomplete"
        return "ready"

    @property
    def extra_state_attributes(self):
        if self.auth_date:
            return None
        poller = self.coordinator.poller
        return {
            "last_attempt": poller.last_refresh,
            "errors": dict(poller.errors),
            "cache_write_failed": self.coordinator.storage_failed,
            "poll_interval_seconds": self.coordinator.update_interval.total_seconds(),
        }
