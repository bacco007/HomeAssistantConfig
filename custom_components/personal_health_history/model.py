"""Pure aggregation functions. All stored times are UTC ISO-8601."""
from datetime import datetime, timedelta
from math import isfinite
from statistics import mean
from collections import defaultdict

def number(value):
    try:
        v = float(value)
        return v if isfinite(v) else None
    except (TypeError, ValueError):
        return None

def stamp(value):
    try:
        d = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return d if d.tzinfo is not None else None
    except (TypeError, ValueError):
        return None

def ordered(records):
    return sorted(records.values(), key=lambda r: r["t"])

def summarize(records, now, tz, baseline=None, daily=False):
    rows = ordered(records)
    if not rows:
        return {}
    today = now.astimezone(tz).date()
    grouped = defaultdict(list)
    for r in rows:
        grouped[stamp(r["t"]).astimezone(tz).date()].append(r["v"])
    days = sorted(grouped)
    latest = rows[-1]
    result = {"latest": latest["v"], "time": latest["t"], "count": len(rows),
              "days": len(days), "previous": rows[-2]["v"] if len(rows)>1 else None,
              "first_time": rows[0]["t"]}
    for n in (7,14,30,90,180,365):
        lo = today - timedelta(days=n-1)
        inside = [r for r in rows if lo <= stamp(r["t"]).astimezone(tz).date() <= today]
        day_values = [mean(grouped[d]) for d in days if lo <= d <= today]
        values = day_values if daily else [r["v"] for r in inside]
        result[str(n)] = {"avg": round(mean(values),3) if values else None,
                          "min": min(values) if values else None,
                          "max": max(values) if values else None,
                          "count": len(inside), "days": len(day_values),
                          "change": round(inside[-1]["v"]-inside[0]["v"],3) if len(inside)>1 else None}
    previous_days = [mean(grouped[d]) for d in days if today-timedelta(days=30) <= d < today]
    result["reference"] = {"avg": round(mean(previous_days),3) if len(previous_days)>=7 else None,
                           "min": min(previous_days) if len(previous_days)>=7 else None,
                           "max": max(previous_days) if len(previous_days)>=7 else None,
                           "days": len(previous_days)}
    baseline_rows = [r for r in rows if baseline is None or stamp(r["t"]).astimezone(tz).date() >= baseline]
    if baseline_rows:
        first = baseline_rows[0]
        result["baseline"] = {"value": first["v"], "time": first["t"],
                              "change": round(latest["v"]-first["v"],3) if len(baseline_rows)>1 else None}
    return result

def collect_series(records, now, tz, daily=False):
    """Raw measurements for intermittent metrics; daily means for cycle metrics."""
    rows = [r for r in ordered(records) if stamp(r["t"]) >= now-timedelta(days=366)]
    if not daily:
        return [[r["t"],r["v"]] for r in rows][-1500:]
    grouped = defaultdict(list)
    for r in rows:
        grouped[stamp(r["t"]).astimezone(tz).date().isoformat()].append(r["v"])
    return [[day,round(mean(values),3)] for day,values in sorted(grouped.items())]
