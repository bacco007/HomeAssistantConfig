"""Rainfall IFD constants."""

DOMAIN = "rainfall_ifd"
DEFAULT_SOURCE = "sensor.st_00056115_precipitation"
DURATIONS = (5, 10, 20, 30, 60, 120, 360, 720, 1440)
PERIODS = ("current", "event", "weekly", "yearly", "all_time")
SCALE = 1_000_000  # Integer millionths of a millimetre for exact rolling sums.

DEFAULT_IDS = {
    "current": "rainfall_intensity_{minutes}m",
    "event": "rainfall_event_max_{minutes}m",
    "weekly": "rainfall_weekly_max_{minutes}m",
    "yearly": "rainfall_yearly_max_{minutes}m",
    "all_time": "rainfall_all_time_max_{minutes}m",
}
