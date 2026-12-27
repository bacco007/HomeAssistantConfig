"""Collect only explicitly identified health measurements; no API polling."""
from datetime import datetime, timedelta, timezone, date
from homeassistant.components.sensor import SensorEntity, PLATFORM_SCHEMA
from homeassistant.helpers.event import async_track_state_change_event, async_call_later, async_track_time_change
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
from homeassistant.core import callback
from .model import number, stamp, summarize, collect_series

DOMAIN = "personal_health_history"
BASELINE = "input_datetime.health_progress_baseline"
W = "sensor.whoop_thomas_"
SLEEP = W+"sleep_overview"
RECOVERY = W+"recovery_overview"
CYCLE = W+"cycle_overview"
# key: (entity suffix, timestamp source)
APPLE = {
    "weight":"body_mass", "body_fat":"body_fat_percentage", "lean_mass":"lean_body_mass",
    "walking_speed":"walking_speed", "walking_hr":"walking_heart_rate_average",
    "step_length":"walking_step_length","steadiness":"walking_steadiness",
    "asymmetry":"walking_asymmetry_percentage","double_support":"walking_double_support_percentage",
    "stair_ascent":"stair_ascent_speed","stair_descent":"stair_descent_speed",
    "six_min_walk":"six_minute_walk_test_distance","vo2":"vo2_max",
}
REC = {"recovery":"recovery_score","rhr":"resting_heart_rate","hrv":"hrv","spo2":"spo2","skin":"skin_temperature"}
SLP = {"sleep_performance":"sleep_performance","sleep_efficiency":"sleep_efficiency",
       "sleep_consistency":"sleep_consistency","respiratory":"sleep_respiratory_rate",
       "in_bed":"sleep_time_in_bed","awake":"sleep_time_awake","disturbances":"sleep_disturbances",
       "sleep_debt":"sleep_debt_need","light":"sleep_light_sleep_time","rem":"sleep_rem_sleep_time","deep":"sleep_sws_time"}
BP = ["sensor.blood_pressure_systolic_thomas","sensor.blood_pressure_diastolic_thomas"]
DURATION = {"in_bed","awake","sleep_debt","light","rem","deep"}
DAILY = set(REC)|set(SLP)|{"asleep","restorative","bedtime","wake_time","strain"}
POINT_KEYS = {"weight","body_fat","lean_mass","fat_mass","systolic","diastolic","rhr","hrv","spo2","skin","respiratory","recovery","sleep_performance","asleep","in_bed","awake","sleep_efficiency","sleep_consistency","bedtime","wake_time","walking_speed","walking_hr","vo2","steadiness","six_min_walk","strain"}
WATCH = [f"sensor.{s}_thomas" for s in APPLE.values()] + BP + [W+s for s in list(REC.values())+list(SLP.values())+["day_strain"]] + [SLEEP,RECOVERY,CYCLE,BASELINE]

async def async_setup_platform(hass, config, async_add_entities, discovery_info=None):
    async_add_entities([HealthHistory(hass)])

class HealthHistory(SensorEntity):
    _attr_name = "Personal Health History"
    _attr_unique_id = "personal_health_history_v1"
    _attr_should_poll = False
    _attr_icon = "mdi:heart-pulse"

    def __init__(self, hass):
        self._store = Store(hass, 1, DOMAIN)
        self._records = {}
        self._pending = None
        self._attrs = {}
        self._attr_native_value = 0

    @property
    def extra_state_attributes(self):
        return self._attrs

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        saved = await self._store.async_load()
        if isinstance(saved, dict):
            self._records = saved.get("records", {})
        self.async_on_remove(async_track_state_change_event(self.hass, WATCH, self._changed))
        self.async_on_remove(async_track_time_change(self.hass, self._schedule, hour=0, minute=5, second=0))
        self._schedule()

    async def async_will_remove_from_hass(self):
        if self._pending:
            self._pending()
            self._pending = None
        await self._store.async_save({"records":self._records})
        await super().async_will_remove_from_hass()

    @callback
    def _changed(self, _event):
        self._schedule()

    @callback
    def _schedule(self, *_):
        # Coalesce integration batch writes, without endlessly restarting a debounce.
        if self._pending is None:
            self._pending = async_call_later(self.hass, 12, self._collect)

    def _state(self, entity):
        return self.hass.states.get(entity)

    def _value(self, entity):
        s = self._state(entity)
        return number(s.state) if s else None

    def _time(self, entity, attr="recorded_at"):
        s = self._state(entity)
        return stamp(s.attributes.get(attr)) if s else None

    def _put(self, key, ident, t, v, now):
        if v is None or t is None or t > now+timedelta(minutes=5) or t < now-timedelta(days=731):
            return False
        entry = {"t": t.astimezone(timezone.utc).isoformat(), "v": round(v,5)}
        records = self._records.setdefault(key,{})
        if records.get(str(ident)) == entry:
            return False
        records[str(ident)] = entry
        return True

    @callback
    def _collect(self, _now):
        self._pending = None
        now = dt_util.utcnow()
        tz = dt_util.get_time_zone(self.hass.config.time_zone) or timezone.utc
        changed = False
        def put(key, ident, t, v):
            nonlocal changed
            changed |= self._put(key, ident, t, v, now)
        # Timestamped source samples. Repeated syncs never create new samples.
        for key, suffix in APPLE.items():
            e = f"sensor.{suffix}_thomas"
            t = self._time(e)
            if t:
                put(key, t.isoformat(), t, self._value(e))
        t1,t2 = [self._time(e) for e in BP]
        b1,b2 = [self._value(e) for e in BP]
        if t1 and t1 == t2 and b1 is not None and b2 is not None and b1>0 and b2>0:
            for key,v in [("systolic",b1),("diastolic",b2),("pulse_pressure",b1-b2),("map",(b1+2*b2)/3)]:
                put(key,t1.isoformat(),t1,v)
        # Only derive fat mass from an exactly matched timestamp and valid percentage.
        mass_time = self._time("sensor.body_mass_thomas")
        fat_time = self._time("sensor.body_fat_percentage_thomas")
        mass, pct = self._value("sensor.body_mass_thomas"), self._value("sensor.body_fat_percentage_thomas")
        if mass_time and mass_time == fat_time and mass is not None and mass>0 and pct is not None and 0<=pct<=100:
            put("fat_mass", mass_time.isoformat(), mass_time, mass*pct/100)
        sleep = self._state(SLEEP)
        rec = self._state(RECOVERY)
        if sleep and sleep.state == "SCORED" and sleep.attributes.get("nap") is False:
            a = sleep.attributes
            end,start = stamp(a.get("end")),stamp(a.get("start"))
            sid = a.get("id")
            if sid and end and start and start<end:
                vals = {}
                for key,suffix in SLP.items():
                    e = W+suffix
                    v = self._value(e)
                    s = self._state(e)
                    if key in DURATION and s:
                        unit = s.attributes.get("unit_of_measurement")
                        factor = {"h":1,"min":1/60,"s":1/3600}.get(unit)
                        v = v*factor if v is not None and factor is not None else None
                    vals[key]=v
                    put(key,sid,end,v)
                if all(vals[k] is not None and vals[k]>=0 for k in ("light","rem","deep")):
                    put("asleep",sid,end,sum(vals[k] for k in ("light","rem","deep")))
                    put("restorative",sid,end,vals["rem"]+vals["deep"])
                local_start, local_end = start.astimezone(tz), end.astimezone(tz)
                # bedtime axis 12:00–36:00 avoids discontinuity around midnight.
                b = local_start.hour+local_start.minute/60
                put("bedtime",sid,end,b+24 if b<12 else b)
                put("wake_time",sid,end,local_end.hour+local_end.minute/60+(24 if local_end.hour<12 else 0))
                if rec and rec.state == "SCORED" and rec.attributes.get("sleep_id")==sid and not rec.attributes.get("user_calibrating"):
                    rid = rec.attributes.get("cycle_id")
                    if rid is not None:
                        for key,suffix in REC.items():
                            put(key,rid,end,self._value(W+suffix))
        cycle = self._state(CYCLE)
        if cycle and cycle.state == "SCORED":
            t = stamp(cycle.attributes.get("end"))
            cid = cycle.attributes.get("id")
            if t and cid is not None:
                put("strain",cid,t,self._value(W+"day_strain"))
        # Bounded retention; no unbounded recorder scan and no generated historical data.
        cutoff = now-timedelta(days=730)
        for key,rows in self._records.items():
            expired = [k for k,r in rows.items() if stamp(r["t"])<cutoff]
            for k in expired:
                del rows[k]
                changed=True
            if len(rows)>5000:
                for k in sorted(rows,key=lambda k:rows[k]["t"])[:-5000]:
                    del rows[k]
                    changed=True
        b = self._state(BASELINE)
        try:
            baseline = date.fromisoformat(b.state) if b else None
        except ValueError:
            baseline = None
        metrics = {k:summarize(v,now,tz,baseline,k in DAILY) for k,v in self._records.items() if v}
        series = {k:collect_series(v,now,tz,k in DAILY) for k,v in self._records.items() if v and k in POINT_KEYS}
        # Recent exact paired BP readings, no duplicate count from periodic syncs.
        sys = self._records.get("systolic",{})
        dia = self._records.get("diastolic",{})
        pairs = sorted([[sys[k]["t"],sys[k]["v"],dia[k]["v"]] for k in sys.keys() & dia.keys()],reverse=True)
        bp_groups = {}
        for period in (7,30,90):
            from statistics import mean
            lo=now.astimezone(tz).date()-timedelta(days=period-1)
            for label in ("morning","evening"):
                rows = [p for p in pairs if stamp(p[0]).astimezone(tz).date()>=lo and
                        (5<=stamp(p[0]).astimezone(tz).hour<12 if label=="morning" else 17<=stamp(p[0]).astimezone(tz).hour<24)]
                bp_groups[f"{period}_{label}"]={"count":len(rows),"sys":round(mean(p[1] for p in rows),1) if rows else None,
                                               "dia":round(mean(p[2] for p in rows),1) if rows else None}
        self._attr_native_value = sum(len(v) for v in self._records.values())
        attrs = {"metrics":metrics,"series":series,"bp_recent":pairs[:10],
                       "bp_groups":bp_groups,"baseline_date":baseline.isoformat() if baseline else None,
                       "fat_mass_matched":bool(mass_time and mass_time==fat_time),
                       "retention_days":730}
        if changed:
            self._store.async_delay_save(lambda:{"records":self._records},30)
        if attrs != self._attrs:
            self._attrs = attrs
            self.async_write_ha_state()
