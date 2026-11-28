"""Reporting periods and independent refresh intervals."""

PERIOD_LABELS = {
    "today": "Today",
    "yesterday": "Yesterday",
    "week": "This week",
    "last_week": "Last week",
    "month": "This month",
    "last_month": "Last month",
    "year": "This year",
    "last_year": "Last year",
    "last_7_days": "Last 7 days",
    "last_30_days": "Last 30 days",
    "last_90_days": "Last 90 days",
    "last_365_days": "Last 365 days",
    "all": "All time",
}
DEFAULT_PERIODS = (
    "today",
    "yesterday",
    "week",
    "month",
    "year",
    "last_7_days",
    "last_30_days",
    "all",
)
COMPLETED_PERIODS = {"yesterday", "last_week", "last_month", "last_year"}
REFRESH_MINUTES = {
    "today": 5,
    "yesterday": 60,
    "week": 15,
    "last_week": 360,
    "month": 30,
    "last_month": 360,
    "year": 60,
    "last_year": 360,
    "last_7_days": 15,
    "last_30_days": 30,
    "last_90_days": 60,
    "last_365_days": 360,
    "all": 360,
}
SERIES = {
    "time_per": (("today", "hour"), ("all", "day"), ("all", "month"), ("all", "year")),
    "songs_per": (("all", "day"), ("all", "week"), ("all", "month"), ("all", "year")),
}


def parts(dataset):
    kind, *scope = dataset.split("__")
    return kind, *(scope + [None] * (2 - len(scope)))
