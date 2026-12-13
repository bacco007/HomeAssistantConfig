"""Live sleep estimate for Health Bridge (experimental test entity).

Pure Python (no Home Assistant imports) so the exact same code can be replayed
against recorder history offline. Home Assistant glue lives in __init__.py,
sensor.py and binary_sensor.py.

On every live sync, backfill commit, or Phone Assistant push, the integration
feeds the new datapoints in and calls ``evaluate(now)``. Nothing runs between
syncs. Inputs are never-sleep data only: heart rate, resting heart rate, the
cumulative movement counters, Phone Assistant usage counters, and sync timing.
The model is a logistic regression fitted on 30 nights against Apple Watch sleep
data; ``usual bedtime`` is learned from this estimator's own past switches.

Self-learning: every evaluation's inputs are kept in a per-night log. Once Apple's
sleep record for that night arrives (the ``sleep_details`` stage series, sent the
next morning), each logged moment is labelled asleep/awake from it and moved to a
learning pool. ``learn()`` then nudges the weights toward this person (pulled back
toward the shipped weights so a few nights can't swing it) and re-tunes the two
switch points. New settings are only kept if they score better on the recent
nights than the current ones. Learning only reads past data; it never changes
recorded history, it only changes how future estimates are made.
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta, tzinfo
from typing import Any

ON_THRESHOLD = 0.50     # switch to asleep at/above
OFF_THRESHOLD = 0.40    # switch back to awake at/below
CAP_MIN = 240.0         # "minutes since" features saturate at 4 h
BUFFER_S = 8 * 3600     # rolling data window kept in memory
NIGHT_START_H = 18      # nights are keyed 18:00 -> 18:00 local
DEFAULT_ON_M = 330.0    # 23:30 as minutes after 18:00
DEFAULT_OFF_M = 790.0   # 07:10
HISTORY_NIGHTS = 7
MIN_HISTORY = 2
ONSET_BACKDATE_CAP_M = 120.0
ONSET_LATENCY_M = 10.0

STEP_MIN = 5.0
KCAL_MIN = 1.5
MOVEMENT_METRICS = ("steps", "active_calories", "stand_time", "flights_climbed", "exercise_time")
PHONE_INC_MAX = 60.0

# Self-learning
SLEEP_CODES_ASLEEP = (0.0, 1.0, 2.0, -1.0)   # Deep, Core, REM, Unspecified; Awake = 3
LOG_MIN_GAP_S = 120         # keep at most one logged moment per 2 minutes
SLEEP_PTS_KEEP_S = 48 * 3600
MIN_EPISODE_S = 3 * 3600    # ignore naps and partial records
LABEL_AFTER_H = 12          # a night can be labelled from 06:00 the next morning...
LABEL_GIVE_UP_H = 42        # ...and its log is dropped at 12:00 the day after if no record arrived
LABEL_TAIL_S = 4 * 3600     # label moments up to 4 h after the recorded wake
LEARN_MIN_NIGHTS = 3        # nights needed before the weights move
LEARN_MAX_NIGHTS = 45       # pool size
LEARN_RECENT_NIGHTS = 7     # nights a change must not make worse
LEARN_PRIOR = 0.6           # pull toward the shipped weights (tuned by replay)
LEARN_ITERS = 150
LEARN_LR = 0.3
TUNE_MIN_NIGHTS = 5         # nights needed before the switch points move
TUNE_MIN_GAIN = 0.005       # required accuracy gain to change switch points
SCORE_MARGIN_S = 2 * 3600   # accuracy window: Apple's night plus 2 h either side
SCORE_KEEP_NIGHTS = 30
TRANSITIONS_KEEP_S = 4 * 24 * 3600

# Logistic regression fitted 2026-11-29 on 30 nights (2,925 sync samples) against
# Apple Watch sleep. "phone" uses Phone Assistant usage; "no_phone" does not.
# Each: per-feature mean/sd for standardising, then weights with the bias last.
WEIGHTS: dict[str, dict[str, list]] = {
    "phone": {
        "mean": [3.25401, 3.44775, 2.75425, 0.391795, 0.308034, 0.847829, 9.34371, 0.922735, 0.491675, 6.58359, 0.0941624, 0.0582741, 3.58303, 3.40049, 0.104163, 0.307692],
        "sd": [2.08485, 1.4737, 1.25438, 0.488152, 0.461682, 1.32438, 11.8798, 0.267012, 12.3463, 2.99988, 0.751981, 0.649819, 5.40197, 5.63478, 0.587348, 0.461539],
        "w": [0.259541, 0.256576, 0.212631, -0.333749, -0.187621, 0.327755, -0.288395, 0.058447, -0.0500288, -0.0926516, 0.344185, 0.333889, -0.0294802, 0.0683397, 0.571906, 0.677042, -2.33766],
    },
    "no_phone": {
        "mean": [3.44775, 2.75425, 0.308034, 1.18251, 9.34371, 0.922735, 0.491675, 6.58359, 0.0941624, 0.0582741, 3.61716, 3.40734, 0.103938, 0.313162],
        "sd": [1.4737, 1.25438, 0.461682, 1.37665, 11.8798, 0.267012, 12.3463, 2.99988, 0.751981, 0.649819, 5.39352, 5.63202, 0.587801, 0.463781],
        "w": [0.287692, 0.204588, -0.187502, 0.246499, -0.302115, 0.105242, -0.0430725, -0.25698, 0.327441, 0.428509, -0.00238168, 0.0208794, 0.627596, 0.778426, -2.35554],
    },
}


def _median(values: list[float]) -> float:
    s = sorted(values)
    n = len(s)
    if n == 0:
        return float("nan")
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def _sigmoid(z: float) -> float:
    if z < -40:
        return 0.0
    if z > 40:
        return 1.0
    return 1.0 / (1.0 + math.exp(-z))


def _dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def _standardise(x: list[float], w: dict[str, list]) -> list[float]:
    """Raw feature vector (bias last) -> standardised, bias kept as 1."""
    return [(xi - mu) / sd for xi, mu, sd in zip(x[:-1], w["mean"], w["sd"])] + [1.0]


class SleepEstimator:
    """Per-user live estimator. All times are POSIX seconds (UTC)."""

    def __init__(self, tz: tzinfo, weights: dict | None = None) -> None:
        self.tz = tz
        self.base_weights = weights if weights is not None else WEIGHTS
        self.learned: dict[str, list[float]] = {}               # model -> learned w
        self.on_threshold = ON_THRESHOLD
        self.off_threshold = OFF_THRESHOLD
        self.log: dict[str, list[list]] = {}                     # night -> [[T, model, bed_empty, x]]
        self.sleep_pts: dict[float, float] = {}                  # Apple stage points t -> code
        self.pool: dict[str, list[list]] = {}                    # night -> [[model, bed_empty, y, x]]
        self.learn_info: dict[str, Any] = {}
        self.needs_learning = False
        self.transitions: list[list] = []                       # [[t, 'asleep'|'awake']]
        self.tracking_since: float | None = None                 # transitions known from here
        self.scores: dict[str, dict[str, Any]] = {}              # night -> accuracy vs Apple
        self.hr: list[tuple[float, float, float]] = []          # (sample_t, bpm, arrival)
        self.counters: dict[str, dict[float, float]] = {m: {} for m in MOVEMENT_METRICS}
        self.phone: dict[str, list[tuple[float, float]]] = {}    # item -> [(t, minutes_today)]
        self.syncs: list[float] = []
        self.rhr: list[tuple[float, float]] = []                 # (arrival, bpm)
        self.state = "awake"
        self.since: float | None = None
        self.onset_estimate: float | None = None
        self.nights: dict[str, list[float | None]] = {}          # night key -> [onset_m, wake_m]
        self.last_eval: dict[str, Any] = {}

    # ------------------------------------------------------------------ input
    def add_hr(self, t: float, bpm: float, arrival: float) -> None:
        self.hr.append((t, float(bpm), arrival))

    def add_counter(self, metric: str, t: float, value: float) -> None:
        if metric in self.counters:
            self.counters[metric][t] = float(value)

    def add_resting_hr(self, bpm: float, arrival: float) -> None:
        self.rhr.append((arrival, float(bpm)))

    def add_phone(self, item: str, t: float, minutes_today: float) -> None:
        self.phone.setdefault(item, []).append((t, float(minutes_today)))

    def add_sleep_stage(self, t: float, code: float) -> None:
        """Apple's sleep stage series (sleep_details), used only as the answer key."""
        self.sleep_pts[float(t)] = float(code)

    def add_sync(self, t: float) -> None:
        if not self.syncs or t - self.syncs[-1] > 30:
            self.syncs.append(t)

    @property
    def weights(self) -> dict[str, dict[str, list]]:
        """Shipped weights with any learned weights swapped in."""
        out = {}
        for model, w in self.base_weights.items():
            out[model] = {**w, "w": self.learned.get(model, w["w"])}
        return out

    # -------------------------------------------------------------- helpers
    def _local(self, t: float) -> datetime:
        return datetime.fromtimestamp(t, self.tz)

    def _night_start(self, t: float) -> float:
        lt = self._local(t)
        start = lt.replace(hour=NIGHT_START_H, minute=0, second=0, microsecond=0)
        if lt < start:
            start -= timedelta(days=1)
        return start.timestamp()

    def _night_key(self, t: float) -> str:
        return self._local(self._night_start(t)).date().isoformat()

    def _increments(self, points: list[tuple[float, float]]):
        """Positive same-local-day increases of a cumulative daily counter."""
        out = []
        prev = prev_day = None
        for t, v in sorted(points):
            day = self._local(t).date()
            if prev is not None and day == prev_day and v > prev:
                out.append((t, v - prev))
            prev, prev_day = v, day
        return out

    def _prune(self, now: float) -> None:
        cut = now - BUFFER_S
        self.hr = [x for x in self.hr if x[0] >= cut]
        self.syncs = [s for s in self.syncs if s >= cut]
        self.rhr = self.rhr[-5:]
        for m, pts in self.counters.items():
            keep = sorted(pts.items())
            older = [p for p in keep if p[0] < cut]
            newer = [p for p in keep if p[0] >= cut]
            self.counters[m] = dict(older[-1:] + newer)   # keep one predecessor for increments
        for k, pts in list(self.phone.items()):
            older = [p for p in pts if p[0] < cut]
            self.phone[k] = older[-1:] + [p for p in pts if p[0] >= cut]
        keys = sorted(self.nights)[-(HISTORY_NIGHTS + 2):]
        self.nights = {k: self.nights[k] for k in keys}
        self.sleep_pts = {t: c for t, c in self.sleep_pts.items() if t >= now - SLEEP_PTS_KEEP_S}

    def has_phone(self, now: float) -> bool:
        return any(pts and now - pts[-1][0] < 36 * 3600 for pts in self.phone.values())

    def usual(self, now: float) -> tuple[float, float]:
        key = self._night_key(now)
        prev = [v for k, v in sorted(self.nights.items()) if k < key and v[0] is not None and v[1] is not None]
        prev = prev[-HISTORY_NIGHTS:]
        if len(prev) < MIN_HISTORY:
            return DEFAULT_ON_M, DEFAULT_OFF_M
        return _median([p[0] for p in prev]), _median([p[1] for p in prev])

    # ------------------------------------------------------------- features
    def features(self, T: float, with_phone: bool) -> tuple[list[float], dict[str, Any]]:
        t_lo = self._night_start(T) - 6 * 3600

        def since(ts: list[float]) -> float:
            ts = [t for t in ts if t_lo <= t <= T]
            return min(CAP_MIN, (T - max(ts)) / 60) if ts else CAP_MIN

        ph = [t for pts in self.phone.values() for t, inc in self._increments(pts) if inc <= PHONE_INC_MAX]
        big, small = [], []
        for m, pts in self.counters.items():
            for t, inc in self._increments(list(pts.items())):
                small.append(t)
                if (m == "steps" and inc >= STEP_MIN) or (m == "active_calories" and inc >= KCAL_MIN) or \
                        m in ("stand_time", "flights_climbed", "exercise_time"):
                    big.append(t)
        hr_now_pts = [v for t, v, a in sorted(x for x in self.hr if x[2] <= T and T - 3600 <= x[0] <= T)]
        hr_now = _median(hr_now_pts[-3:]) if hr_now_pts else float("nan")
        Tp = T - 3600
        hr_prev = [v for t, v, a in self.hr if a <= Tp and T - 3 * 3600 <= t <= Tp]
        hr_trend = (hr_now - _median(hr_prev)) if hr_now_pts and hr_prev else 0.0
        t0 = self._night_start(T)
        prior_rhr = [v for a, v in self.rhr if a < t0]
        rhr = prior_rhr[-1] if prior_rhr else (self.rhr[-1][1] if self.rhr else 60.0)
        syncs_1h = sum(1 for s in self.syncs if T - 3600 <= s <= T)
        lt = self._local(T)
        ang = 2 * math.pi * (lt.hour + lt.minute / 60) / 24
        has_hr = 0.0 if math.isnan(hr_now) else 1.0
        hrd = 0.0 if math.isnan(hr_now) else hr_now - rhr
        s_ph, s_mv, s_sm = since(ph), since(big), since(small)
        on_m, off_m = self.usual(T)
        m = (T - t0) / 60
        mid = (on_m + off_m) / 2
        clock = [max(-6.0, min(10.0, (m - on_m) / 60)), max(-6.0, min(10.0, (off_m - m) / 60)),
                 math.cos(2 * math.pi * (m - mid) / 1440), 1.0 if on_m <= m <= off_m else 0.0]
        if with_phone:
            x = [math.log1p(s_ph), math.log1p(s_mv), math.log1p(s_sm), float(s_ph <= 20), float(s_mv <= 15),
                 min(s_ph, s_mv) / 60]
        else:
            x = [math.log1p(s_mv), math.log1p(s_sm), float(s_mv <= 15), s_mv / 60]
        x += [hrd, has_hr, hr_trend, float(syncs_1h), math.cos(ang), math.sin(ang)] + clock + [1.0]
        info = {
            "minutes_since_phone_use": round(s_ph) if with_phone and s_ph < CAP_MIN else None,
            "minutes_since_movement": round(s_mv) if s_mv < CAP_MIN else None,
            "heart_rate": None if math.isnan(hr_now) else round(hr_now, 1),
            "resting_heart_rate": rhr,
            "syncs_last_hour": syncs_1h,
            "usual_bedtime": self._clock_str(t0 + on_m * 60),
            "usual_wake_time": self._clock_str(t0 + off_m * 60),
            "quiet_minutes": min(s_ph if with_phone else CAP_MIN, s_mv),
        }
        return x, info

    def _clock_str(self, t: float) -> str:
        return self._local(t).strftime("%H:%M")

    # -------------------------------------------------------------- predict
    def probability(self, x: list[float], model: str) -> float:
        base = self.base_weights[model]
        return _sigmoid(_dot(_standardise(x, base), self.learned.get(model, base["w"])))

    def evaluate(self, now: float, bed_empty: bool = False) -> dict[str, Any]:
        """Recompute when new data arrives. Returns the new confidence/state.

        ``bed_empty`` comes from an optional bed sensor: an empty bed forces the
        confidence to 0 (and so the state to awake). It is a rule on top of the
        model, not a model input, because there was no bed data to fit against.
        """
        self._prune(now)
        model = "phone" if self.has_phone(now) else "no_phone"
        x, info = self.features(now, model == "phone")
        p = 0.0 if bed_empty else self.probability(x, model)
        self._log_moment(now, model, bed_empty, x)
        prev = self.state
        if self.state == "awake" and p >= self.on_threshold:
            self.state = "asleep"
            self.since = now
            back = min(info["quiet_minutes"], ONSET_BACKDATE_CAP_M)
            self.onset_estimate = now - back * 60 + ONSET_LATENCY_M * 60
            rec = self.nights.setdefault(self._night_key(now), [None, None])
            if rec[0] is None:
                rec[0] = (now - self._night_start(now)) / 60 - back
        elif self.state == "asleep" and p <= self.off_threshold:
            self.state = "awake"
            self.since = now
            rec = self.nights.setdefault(self._night_key(now), [None, None])
            rec[1] = (now - self._night_start(now)) / 60
        if self.tracking_since is None:
            self.tracking_since = now
            self.transitions.append([now, prev])
        if self.state != prev:
            self.transitions.append([now, self.state])
        self._score_nights(now)
        self.last_eval = {
            "confidence": round(p * 100, 1),
            "state": self.state,
            "changed": self.state != prev,
            "model": model,
            **{k: v for k, v in info.items() if k != "quiet_minutes"},
        }
        return self.last_eval

    # ------------------------------------------------------------- learning
    def _log_moment(self, now: float, model: str, bed_empty: bool, x: list[float]) -> None:
        rows = self.log.setdefault(self._night_key(now), [])
        if rows and now - rows[-1][0] < LOG_MIN_GAP_S:
            rows[-1] = [now, model, int(bed_empty), [round(v, 4) for v in x]]
        else:
            rows.append([now, model, int(bed_empty), [round(v, 4) for v in x]])
        self.needs_learning = self._label_nights(now) or getattr(self, "needs_learning", False)

    def _episodes(self, points: dict[float, float] | None = None
                  ) -> list[tuple[float, float, list[tuple[float, float]]]]:
        """Apple sleep episodes as (start, end, points); points are stage starts."""
        pts = sorted((self.sleep_pts if points is None else points).items())
        episodes, cur = [], []
        for t, c in pts:
            if cur and t - cur[-1][0] > 3 * 3600:
                episodes.append(cur)
                cur = []
            cur.append((t, c))
        if cur:
            episodes.append(cur)
        out = []
        for ep in episodes:
            asleep = [t for t, c in ep if c in SLEEP_CODES_ASLEEP]
            if not asleep or ep[-1][1] in SLEEP_CODES_ASLEEP:
                continue                      # no sleep, or not closed with a wake marker yet
            start, end = asleep[0], ep[-1][0]
            if end - start >= MIN_EPISODE_S:
                out.append((start, end, ep))
        return out

    def _label_nights(self, now: float) -> bool:
        """Move finished nights from the log to the labelled pool. True if any were added."""
        current = self._night_key(now)
        episodes = None
        added = False
        for key in sorted(self.log):
            if key >= current:
                continue
            t0 = self.log[key][0][0] if self.log[key] else now
            ns = self._night_start(t0)
            if now < ns + LABEL_AFTER_H * 3600:
                continue
            if episodes is None:
                episodes = self._episodes()
            mine = [e for e in episodes if self._night_key(e[0]) == key]
            if not mine:
                if now >= ns + LABEL_GIVE_UP_H * 3600:
                    del self.log[key]         # no Apple record for this night: nothing to learn
                continue
            start, end, ep = max(mine, key=lambda e: e[1] - e[0])
            if now < end + 1800:
                continue                      # let late segments arrive
            labelled = []
            for T, model, bed_empty, x in self.log[key]:
                if T > end + LABEL_TAIL_S:
                    continue
                y = 0
                if start <= T < end:
                    code = 3.0
                    for t, c in ep:
                        if t <= T:
                            code = c
                        else:
                            break
                    y = 1 if code in SLEEP_CODES_ASLEEP else 0
                labelled.append([model, bed_empty, y, x])
            del self.log[key]
            if labelled:
                self.pool[key] = labelled
                added = True
        for key in sorted(self.pool)[:-LEARN_MAX_NIGHTS]:
            del self.pool[key]
        for key in sorted(self.log)[:-3]:
            del self.log[key]
        return added

    # ------------------------------------------------------------- accuracy
    @staticmethod
    def score_night(start: float, end: float, ep: list[tuple[float, float]],
                    transitions: list[list], margin: float = SCORE_MARGIN_S) -> dict[str, Any]:
        """Minute-by-minute agreement with Apple's record for one night.

        The window is Apple's night (first sleep to final wake) plus ``margin``
        either side, so early and late calls count against it. Read-only: it
        compares what the estimate said with what Apple recorded.
        """
        w0, w1 = int((start - margin) // 60), int((end + margin) // 60)
        pts = sorted(ep)
        trs = sorted(transitions, key=lambda tr: tr[0])
        pi = ti = 0
        code, est = 3.0, "awake"
        match = total = 0
        est_first = est_last = None
        for m in range(w0, w1):
            t = m * 60 + 30
            while pi < len(pts) and pts[pi][0] <= t:
                code = pts[pi][1]
                pi += 1
            while ti < len(trs) and trs[ti][0] <= t:
                est = trs[ti][1]
                ti += 1
            apple = start <= t < end and code in SLEEP_CODES_ASLEEP
            mine = est == "asleep"
            match += apple == mine
            total += 1
            if mine:
                est_first = m if est_first is None else est_first
                est_last = m + 1
        return {
            "accuracy": round(100 * match / total, 1) if total else None,
            "apple_asleep": start, "apple_woke": end,
            "estimate_asleep": None if est_first is None else est_first * 60,
            "estimate_woke": None if est_last is None else est_last * 60,
        }

    def _score_nights(self, now: float, points: dict[float, float] | None = None) -> bool:
        if self.tracking_since is None:
            return False
        added = False
        for start, end, ep in self._episodes(points):
            key = self._night_key(start)
            if key in self.scores or now < end + SCORE_MARGIN_S:
                continue
            if start - SCORE_MARGIN_S < self.tracking_since:
                continue                      # the estimate wasn't running for all of it
            self.scores[key] = self.score_night(start, end, ep, self.transitions)
            added = True
        for key in sorted(self.scores)[:-SCORE_KEEP_NIGHTS]:
            del self.scores[key]
        cutoff = now - TRANSITIONS_KEEP_S
        old = [tr for tr in self.transitions if tr[0] < cutoff]
        if old:
            self.transitions = [old[-1]] + [tr for tr in self.transitions if tr[0] >= cutoff]
        return added

    def seed_history(self, transitions: list[list], stages: list[tuple[float, float]],
                     since: float, now: float) -> None:
        """Fill in past nights from Home Assistant's recorded history (read only)."""
        known = {round(t) for t, _ in self.transitions}
        self.transitions = sorted(
            [list(tr) for tr in transitions if round(tr[0]) not in known] + self.transitions,
            key=lambda tr: tr[0],
        )
        self.tracking_since = min(since, self.tracking_since or since)
        points = {float(t): float(c) for t, c in stages}
        points.update(self.sleep_pts)
        self._score_nights(now, points)

    def accuracy_status(self) -> dict[str, Any]:
        if not self.scores:
            return {}
        keys = sorted(self.scores)
        last = self.scores[keys[-1]]
        recent = [self.scores[k]["accuracy"] for k in keys[-7:] if self.scores[k].get("accuracy") is not None]

        def lag(a, b):
            return None if a is None or b is None else round((a - b) / 60)

        return {
            "night": keys[-1],
            "accuracy": last.get("accuracy"),
            "apple_asleep": last.get("apple_asleep"),
            "apple_woke": last.get("apple_woke"),
            "estimate_asleep": last.get("estimate_asleep"),
            "estimate_woke": last.get("estimate_woke"),
            "asleep_call_minutes_late": lag(last.get("estimate_asleep"), last.get("apple_asleep")),
            "wake_call_minutes_late": lag(last.get("estimate_woke"), last.get("apple_woke")),
            "average_7_nights": round(sum(recent) / len(recent), 1) if recent else None,
            "nights_scored": len(keys),
            "recent_nights": {k: self.scores[k].get("accuracy") for k in keys[-7:]},
        }

    def learning_snapshot(self) -> dict[str, Any]:
        """Copy of what learn needs, safe to hand to a worker thread."""
        return {
            "pool": {k: [list(r) for r in v] for k, v in self.pool.items()},
            "base": self.base_weights,
            "learned": {m: list(w) for m, w in self.learned.items()},
            "on": self.on_threshold,
            "off": self.off_threshold,
        }

    @staticmethod
    def compute_learning(snap: dict[str, Any]) -> dict[str, Any]:
        """Fit new weights and switch points from the labelled pool (pure, CPU only)."""
        pool, base = snap["pool"], snap["base"]
        keys = sorted(pool)
        recent = set(keys[-LEARN_RECENT_NIGHTS:])
        learned = {m: list(w) for m, w in snap["learned"].items()}
        report: dict[str, Any] = {"nights": len(keys), "models": {}}

        for model, bw in base.items():
            rows = [(k, _standardise(r[3], bw), r[2]) for k in keys for r in pool[k]
                    if r[0] == model and not r[1] and len(r[3]) == len(bw["w"])]
            nights = {k for k, _, _ in rows}
            if len(nights) < LEARN_MIN_NIGHTS or len({y for _, _, y in rows}) < 2:
                continue
            w0 = bw["w"]
            cur = learned.get(model, list(w0))
            w = list(cur)
            n = len(rows)
            for _ in range(LEARN_ITERS):
                grad = [LEARN_PRIOR * 2 * (wi - bi) for wi, bi in zip(w, w0)]
                for _, x, y in rows:
                    err = _sigmoid(_dot(x, w)) - y
                    for i, xi in enumerate(x):
                        grad[i] += err * xi / n
                w = [wi - LEARN_LR * g for wi, g in zip(w, grad)]

            def loss(weights: list[float]) -> float:
                rr = [(x, y) for k, x, y in rows if k in recent]
                tot = 0.0
                for x, y in rr:
                    p = min(max(_sigmoid(_dot(x, weights)), 1e-6), 1 - 1e-6)
                    tot -= y * math.log(p) + (1 - y) * math.log(1 - p)
                return tot / max(len(rr), 1)

            before, after = loss(cur), loss(w)
            kept = after <= before
            if kept:
                learned[model] = w
            report["models"][model] = {"nights": len(nights), "loss_before": round(before, 4),
                                       "loss_after": round(after, 4), "kept": kept}

        # switch points: replay each pooled night with the (new) weights
        def probs(k: str) -> list[tuple[float, int]]:
            out = []
            for model, bed_empty, y, x in pool[k]:
                bw = base.get(model)
                if bw is None or len(x) != len(bw["w"]):
                    continue
                p = 0.0 if bed_empty else _sigmoid(_dot(_standardise(x, bw), learned.get(model, bw["w"])))
                out.append((p, y))
            return out

        nights_p = [probs(k) for k in keys]

        def accuracy(on: float, off: float) -> float:
            ok = tot = 0
            for seq in nights_p:
                state = 0
                for p, y in seq:
                    if state == 0 and p >= on:
                        state = 1
                    elif state == 1 and p <= off:
                        state = 0
                    ok += state == y
                    tot += 1
            return ok / tot if tot else 0.0

        on, off = snap["on"], snap["off"]
        if len(keys) >= TUNE_MIN_NIGHTS:
            best = (accuracy(on, off), on, off)
            current_acc = best[0]
            for on_c in [x / 100 for x in range(40, 71, 5)]:
                for off_c in [x / 100 for x in range(20, int(on_c * 100) - 4, 5)]:
                    a = accuracy(on_c, off_c)
                    if a > best[0]:
                        best = (a, on_c, off_c)
            if best[0] >= current_acc + TUNE_MIN_GAIN:
                on, off = best[1], best[2]
            report["accuracy"] = round(max(best[0], current_acc) * 100, 1)
        return {"learned": learned, "on": on, "off": off, "report": report}

    def apply_learning(self, result: dict[str, Any], now: float) -> None:
        self.learned = result["learned"]
        self.on_threshold = result["on"]
        self.off_threshold = result["off"]
        self.learn_info = {**result["report"], "updated_at": now}
        self.needs_learning = False

    def learn(self, now: float) -> None:
        """Synchronous convenience for offline replay."""
        self.apply_learning(self.compute_learning(self.learning_snapshot()), now)

    def reset_learning(self) -> None:
        self.learned = {}
        self.on_threshold = ON_THRESHOLD
        self.off_threshold = OFF_THRESHOLD
        self.pool = {}
        self.log = {}
        self.learn_info = {}
        self.needs_learning = False

    def learning_status(self) -> dict[str, Any]:
        return {
            "learned_nights": len(self.pool),
            "personalised": bool(self.learned) or (self.on_threshold, self.off_threshold) != (ON_THRESHOLD, OFF_THRESHOLD),
            "asleep_above": round(self.on_threshold * 100),
            "awake_below": round(self.off_threshold * 100),
        }

    # ---------------------------------------------------------- persistence
    def pool_to_dict(self) -> dict[str, Any]:
        return {"pool": self.pool}

    def load_pool(self, data: dict[str, Any] | None) -> None:
        self.pool = {k: [list(r) for r in v] for k, v in ((data or {}).get("pool") or {}).items()}

    def to_dict(self) -> dict[str, Any]:
        return {
            "hr": self.hr, "counters": {m: list(p.items()) for m, p in self.counters.items()},
            "phone": self.phone, "syncs": self.syncs, "rhr": self.rhr, "state": self.state,
            "since": self.since, "onset_estimate": self.onset_estimate, "nights": self.nights,
            "last_eval": self.last_eval,
            "learned": self.learned, "on_threshold": self.on_threshold,
            "off_threshold": self.off_threshold, "log": self.log,
            "sleep_pts": list(self.sleep_pts.items()), "learn_info": self.learn_info,
            "transitions": self.transitions, "tracking_since": self.tracking_since,
            "scores": self.scores,
        }

    @classmethod
    def from_dict(cls, tz: tzinfo, data: dict[str, Any], weights: dict | None = None) -> "SleepEstimator":
        est = cls(tz, weights)
        est.hr = [tuple(x) for x in data.get("hr", [])]
        for m, pts in (data.get("counters") or {}).items():
            if m in est.counters:
                est.counters[m] = {float(t): float(v) for t, v in pts}
        est.phone = {k: [tuple(p) for p in v] for k, v in (data.get("phone") or {}).items()}
        est.syncs = list(data.get("syncs", []))
        est.rhr = [tuple(x) for x in data.get("rhr", [])]
        est.state = data.get("state", "awake")
        est.since = data.get("since")
        est.onset_estimate = data.get("onset_estimate")
        est.nights = {k: list(v) for k, v in (data.get("nights") or {}).items()}
        est.last_eval = data.get("last_eval") or {}
        learned = data.get("learned") or {}
        est.learned = {
            m: [float(v) for v in w] for m, w in learned.items()
            if m in est.base_weights and len(w) == len(est.base_weights[m]["w"])
        }
        est.on_threshold = float(data.get("on_threshold", ON_THRESHOLD))
        est.off_threshold = float(data.get("off_threshold", OFF_THRESHOLD))
        est.log = {k: [list(r) for r in v] for k, v in (data.get("log") or {}).items()}
        est.sleep_pts = {float(t): float(c) for t, c in data.get("sleep_pts", [])}
        est.learn_info = data.get("learn_info") or {}
        est.transitions = [list(tr) for tr in data.get("transitions") or []]
        est.tracking_since = data.get("tracking_since")
        est.scores = dict(data.get("scores") or {})
        return est
