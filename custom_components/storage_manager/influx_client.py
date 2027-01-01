"""Talk to InfluxDB 1, 2 and 3 over HTTP.

All three take the same line protocol and answer the same InfluxQL on
``/query`` (tried with 1.13, 2.10 and 3 Core 3.12), so there is one way to read
and only the address and the sign-in of a write differ. The address and the
credentials are those of Home Assistant's own InfluxDB integration: Storage
Manager keeps none, and none reaches a log or an error text.
"""

from __future__ import annotations

import base64
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from email.utils import parsedate_to_datetime
import hashlib
import logging
import math
import re
import ssl
import time
from typing import Any

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt as dt_util
from homeassistant.util.json import json_loads
from yarl import URL

_LOGGER = logging.getLogger(__name__)

INFLUX_DOMAIN = "influxdb"
MEASUREMENT = "ha_statistics"
TAG = "statistic_id"
# the values of an hour that are compared; the rest only goes along
VALUES = ("mean", "min", "max", "state", "sum")
EXTRA = ("mean_weight", "last_reset")
WRITE_LINES = 5000
# an answer from here on is read beside the event loop
LARGE = 100_000
# a question from here on is too long for an address
LONG = 8000
# a query of InfluxDB 3 Core reads at most 432 files, one per 10 minutes with data
SMALLEST_RANGE = 86400
_FILE_LIMIT = "file limit"
_SHARD_SIZE = re.compile(r"^storage_shard_disk_size\{(.*)\} (\S+)$", re.MULTILINE)
_ORG_ID = re.compile("[0-9a-f]{16}")
_SHARD_ID = re.compile(r'\bid="([^"]*)"')
# a shard is packed in full some hours after its last value
SETTLED = 12 * 3600
_DURATION = re.compile(r"(\d+)(ns|us|µs|ms|[smhdw])")
_SECONDS = {"ns": 1e-9, "us": 1e-6, "µs": 1e-6, "ms": 1e-3, "s": 1, "m": 60, "h": 3600}
_SECONDS |= {"d": 86400, "w": 604800}


class InfluxError(HomeAssistantError):
    """InfluxDB did not do what was asked; the message is the panel's key."""

    def __init__(self, key: str, detail: str = "") -> None:
        """Keep the server's own words for the log, away from the key."""
        super().__init__(f"influx_{key}")
        self.key = key
        self.detail = detail[:300]


@dataclass(frozen=True)
class Connection:
    """Where the data goes. ``api``: how Home Assistant signs in ("1" or "2")."""

    api: str
    url: str
    database: str
    username: str | None = field(default=None, repr=False)
    password: str | None = field(default=None, repr=False)
    token: str | None = field(default=None, repr=False)
    org: str = ""
    verify_ssl: bool = True
    ca_cert: str | None = None

    @property
    def target(self) -> str:
        """Tells one database from another without naming it."""
        return hashlib.sha256(f"{self.url}|{self.database}".encode()).hexdigest()[:16]

    @property
    def shown(self) -> str:
        """The address for the panel, without a user or password someone wrote into it."""
        try:
            return str(URL(self.url).with_user(None).with_query(None))
        except ValueError:
            return ""


def from_settings(data: Mapping[str, Any]) -> Connection | None:
    """The connection out of the settings of Home Assistant's InfluxDB integration.

    None: they name no address. Home Assistant sends to a server on the internet
    then (version 2 without a host); a sign-in goes only where the user said.
    """
    api = str(data.get("api_version") or "1")
    verify = bool(data.get("verify_ssl", True))
    if api == "2":
        url = data.get("url")
        if not url:  # from configuration.yaml: in parts, https unless said otherwise
            if not data.get("host"):
                return None
            port = f":{data['port']}" if data.get("port") else ""
            scheme = "https" if data.get("ssl", True) else "http"
            url = f"{scheme}://{data['host']}{port}{data.get('path') or ''}"
        return Connection(
            api=api,
            url=str(url).rstrip("/"),
            database=str(data.get("bucket") or "Home Assistant"),
            token=data.get("token"),
            org=str(data.get("organization") or ""),
            verify_ssl=verify,
            ca_cert=data.get("ssl_ca_cert"),
        )
    path = str(data.get("path") or "").strip("/")
    host = str(data.get("host") or "localhost").strip("[]")
    scheme = "https" if data.get("ssl") else "http"
    number = data.get("port") or 8086
    way = f"/{path}" if path else ""
    try:
        url = str(URL.build(scheme=scheme, host=host, port=int(number), path=way)).rstrip("/")
    except (TypeError, ValueError):
        # no address, for Home Assistant either: it is not reached
        url = f"{scheme}://{host}:{number}{way}"
    return Connection(
        api=api,
        url=url,
        database=str(data.get("database") or "home_assistant"),
        username=data.get("username"),
        password=data.get("password"),
        verify_ssl=verify,
        ca_cert=data.get("ssl_ca_cert"),
    )


def quoted(name: str) -> str:
    """A name in InfluxQL."""
    return '"' + name.replace("\\", "\\\\").replace('"', '\\"') + '"'


def tag(name: str) -> str:
    """A tag in InfluxQL, also where a field has the same name."""
    return f"{quoted(name)}::tag"


def quoted_text(value: str) -> str:
    """A text in InfluxQL."""
    return "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"


def line(statistic_id: str, unit: str | None, start: float, values: Mapping[str, Any]) -> str:
    """One hour in the line protocol; "" when it holds no number.

    ``repr`` of a float reads back as the very same float.
    """
    fields = [
        f"{key}={float(value)!r}"
        for key in (*VALUES, *EXTRA)
        if (value := values.get(key)) is not None and math.isfinite(value)
    ]
    if not fields:
        return ""
    if unit:
        escaped = unit.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")
        fields.append(f'unit="{escaped}"')
    tag = re.sub(r"([,= ])", r"\\\1", statistic_id)
    return f"{MEASUREMENT},{TAG}={tag} {','.join(fields)} {int(start)}"


_PER_SECOND = {"s": 1, "ms": 10**3, "us": 10**6, "ns": 10**9}


def escaped(value: Any) -> str:
    """A tag, or the name of a tag or field, in the line protocol."""
    found = re.sub(r"([,= ])", r"\\\1", str(value).replace("\n", " "))
    # one at the end would take the separator behind it along
    return f"{found} " if found.endswith("\\") else found


def point(made: Mapping[str, Any], precision: str, api: str = "1") -> str:
    """A point as Home Assistant's integration makes it, in the line protocol.

    ``made``: measurement, tags, time and fields, numbers as float. "" when it
    holds no value. Written as the client libraries do, so that it replaces the
    same point sent before; the one for ``api`` 2 rounds a time in its own way.
    """
    fields = []
    for key, value in made["fields"].items():
        if isinstance(value, float):
            if math.isfinite(value):
                fields.append(f"{escaped(key)}={value!r}")
        elif value is not None:
            said = str(value).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
            fields.append(f'{escaped(key)}="{said}"')
    if not fields:
        return ""
    when = made["time"]
    whole = int(when.replace(microsecond=0).timestamp()) * _PER_SECOND[precision]
    at = whole + when.microsecond * _PER_SECOND[precision] // 10**6
    if api == "2" and precision != "ns":
        exact = int(when.replace(microsecond=0).timestamp()) * 10**9 + when.microsecond * 1000
        at = int(exact / (10**9 / _PER_SECOND[precision]))
    return joined(str(made["measurement"]), made["tags"], fields, at)


def joined(measurement: str, tags: Mapping[str, Any], fields: list[str], at: int) -> str:
    """The parts of a point as one line."""
    name = re.sub(r"([, ])", r"\\\1", measurement.replace("\n", " "))
    said = "".join(
        f",{escaped(key)}={escaped(value)}"
        for key, value in sorted(tags.items())
        if value not in (None, "")
    )
    return f"{name}{said} {','.join(fields)} {at}"


def seconds(duration: str) -> int | None:
    """A duration such as ``168h0m0s`` in seconds; None: kept for good."""
    total = sum(int(n) * _SECONDS[unit] for n, unit in _DURATION.findall(duration or ""))
    return int(total) or None


class InfluxClient:
    """Reads and writes one InfluxDB database."""

    def __init__(self, hass: HomeAssistant, connection: Connection, timeout: float = 60) -> None:
        """Nothing is sent before the first call."""
        self._hass = hass
        self.connection = connection
        self._timeout = aiohttp.ClientTimeout(total=timeout)

    async def async_request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, str] | None = None,
        data: Any = None,
        json: Any = None,
        good: Iterable[int] = (200, 201, 204),
    ) -> tuple[int, Mapping[str, str], str]:
        """Status, headers and text of an answer; InfluxError when it is not a good one."""
        c = self.connection
        headers = {}
        if c.token:
            headers["Authorization"] = f"Token {c.token}"
        elif c.username:
            both = f"{c.username}:{c.password or ''}".encode()
            headers["Authorization"] = f"Basic {base64.b64encode(both).decode()}"
        kwargs: dict[str, Any] = {}
        if c.verify_ssl and c.ca_cert:
            try:
                kwargs["ssl"] = await self._hass.async_add_executor_job(
                    lambda: ssl.create_default_context(cafile=str(c.ca_cert))
                )
            except OSError as err:
                raise InfluxError("ssl", type(err).__name__) from None
        try:
            async with async_get_clientsession(self._hass, verify_ssl=c.verify_ssl).request(
                method,
                f"{c.url}{path}",
                params=params,
                data=data,
                json=json,
                headers=headers,
                timeout=self._timeout,
                # a redirect would carry the sign-in to another address
                allow_redirects=False,
                **kwargs,
            ) as response:
                status, body = response.status, await response.text(errors="replace")
                answered = dict(response.headers)
        except aiohttp.ClientSSLError as err:
            raise InfluxError("ssl", type(err).__name__) from None
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            # without the error's own text: it can hold the address with a password
            raise InfluxError("unreachable", type(err).__name__) from None
        if status in good:
            return status, {k.lower(): v for k, v in answered.items()}, body
        raise InfluxError(_reason(status, body), f"{status} {body}")

    async def async_query(self, query: str, epoch: str = "s") -> list[dict[str, Any]]:
        """The series of an InfluxQL statement, each with tags, columns and values."""
        params = {"db": self.connection.database, "epoch": epoch}
        if self.connection.api == "1" or len(query) > LONG:
            # in the body: an address ends up in logs, and one creates a user
            _status, _headers, body = await self.async_request(
                "POST", "/query", params=params, data={"q": query}
            )
        else:
            _status, _headers, body = await self.async_request(
                "GET", "/query", params={**params, "q": query}
            )
        found = (
            await self._hass.async_add_executor_job(_json, body)
            if len(body) > LARGE
            else _json(body)
        )
        try:
            results = found["results"]
            error = next((r["error"] for r in results if r.get("error")), None)
        except (KeyError, TypeError, AttributeError):
            raise InfluxError("answer", body) from None
        if error:
            raise InfluxError(_reason(400, str(error)), str(error))
        series = [series for result in results for series in result.get("series") or []]
        if any(part.get("partial") for part in [*results, *series]):
            # cut off by max-row-limit: what is missing would count as not there
            raise InfluxError("partial")
        return series

    async def async_delete(self, query: str) -> None:
        """A DELETE of InfluxQL, which versions 1 and 2 take; 3 cannot delete values.

        Version 2 answers a good one with nothing at all.
        """
        _status, _headers, body = await self.async_request(
            "POST", "/query", params={"db": self.connection.database}, data={"q": query}
        )
        found = _json(body)
        results = found.get("results") if isinstance(found, dict) else None
        if error := next((r["error"] for r in results or [] if r.get("error")), None):
            raise InfluxError(_reason(400, str(error)), str(error))

    async def async_version(self) -> str | None:
        """The version of the server ("1.13.2"); None when it does not say."""
        _status, headers, body = await self.async_request("GET", "/ping")
        found = headers.get("x-influxdb-version") or (_json(body) or {}).get("version")
        return str(found).lstrip("v") if found else None

    async def async_away(self) -> float:
        """Seconds between the clock of the server and ours; 0 when it does not say."""
        _status, headers, _body = await self.async_request("GET", "/ping")
        try:
            there = parsedate_to_datetime(headers["date"]).timestamp()
        except (KeyError, ValueError):
            return 0
        return abs(time.time() - there)

    async def async_same_place(self) -> None:
        """Version 2: whether a question reads the bucket Home Assistant writes to.

        InfluxQL looks a name up among mappings (DBRP). One can lead to another
        bucket, for example after an upgrade from version 1. InfluxError "bucket".
        """
        if self.connection.api != "2":
            return
        name = self.connection.database
        try:
            bucket = await self._async_bucket()
            _status, _headers, body = await self.async_request(
                "GET", "/api/v2/dbrps", params={"db": name, "orgID": str(bucket["orgID"])}
            )
            ways = [way for way in _json(body)["content"] if way.get("default")]
            same = len(ways) == 1 and ways[0]["bucketID"] == bucket["id"]
        except (KeyError, IndexError, TypeError, AttributeError):
            same = False
        if not same:
            raise InfluxError("bucket", name)

    async def async_policies(self) -> tuple[str, list[str]]:
        """The retention policy that is written to without naming one, and the others."""
        default, others = "autogen", []
        database = quoted(self.connection.database)
        for series in await self.async_query(f"SHOW RETENTION POLICIES ON {database}"):
            for values in series.get("values", ()):
                row = dict(zip(series["columns"], values, strict=False))
                if row.get("default"):
                    default = str(row["name"])
                else:
                    others.append(str(row["name"]))
        return default, others

    async def async_retention(self) -> int | None:
        """After how many seconds the database deletes data; None: never, or it does not say."""
        return (await self.async_duration())[1]

    async def async_keeps(self) -> int | None:
        """The same for a decision to delete: None only when the server says "never".

        Version 2 names nothing, without an error, for a database it does not know.
        """
        said, after = await self.async_duration()
        if not said:
            raise InfluxError("keeps_unknown", "no retention named")
        return after

    async def async_duration(self) -> tuple[bool, int | None]:
        """Whether the server names how long it keeps data, and the seconds.

        Version 2 answers the question of version 1 with "for ever", whatever
        the bucket is set to (tried on 2.10.3): there the bucket says it.
        """
        said = await self._async_policy()
        if (await self.async_version() or "").startswith(("1", "3")):
            return said  # any other, also one that names no version, can be a version 2
        if self.connection.api != "2":
            return False, None  # a sign-in in the way of version 1 may not ask for the bucket
        try:
            rules = (await self._async_bucket())["retentionRules"]
            after = [int(rule["everySeconds"]) for rule in rules if rule["type"] == "expire"]
        except (KeyError, IndexError, TypeError, ValueError):
            return False, None
        return True, min(filter(None, after), default=None)

    async def _async_bucket(self) -> dict[str, Any]:
        """Version 2: the bucket of the connection. KeyError and the like when it is not named."""
        params = {"name": self.connection.database}
        if org := self.connection.org:
            # another organization can have a bucket of the same name
            params["orgID" if _ORG_ID.fullmatch(org) else "org"] = org
        _status, _headers, body = await self.async_request(
            "GET", "/api/v2/buckets", params=params, good=(200, 404)
        )
        return dict(_json(body)["buckets"][0])

    async def _async_policy(self) -> tuple[bool, int | None]:
        """What the retention policy of the database says."""
        database = quoted(self.connection.database)
        for series in await self.async_query(f"SHOW RETENTION POLICIES ON {database}"):
            for values in series.get("values", ()):
                row = dict(zip(series["columns"], values, strict=False))
                if row.get("default") and row.get("duration"):
                    return True, seconds(str(row["duration"]))
        return False, None

    async def async_shards(self) -> dict[str, int] | None:
        """Shard -> bytes on disk of this database; None: the server does not say.

        Version 1 tells an administrator, and by default everyone under
        ``/debug/vars``. Version 2 tells it among its metrics. Version 3 has no
        such figure.
        """
        name = self.connection.database
        if self.connection.api == "2":
            try:
                bucket = str((await self._async_bucket())["id"])
            except (KeyError, IndexError, TypeError):
                return None
            _status, _headers, body = await self.async_request("GET", "/metrics")
            return {
                shard[1]: int(float(value))
                for labels, value in _SHARD_SIZE.findall(body)
                if f'bucket="{bucket}"' in labels and (shard := _SHARD_ID.search(labels))
            } or None
        found: dict[str, int] = {}
        try:
            for series in await self.async_query("SHOW STATS FOR 'shard'"):
                tags = series.get("tags") or {}
                if series.get("name") == "shard" and tags.get("database") == name:
                    row = dict(zip(series["columns"], series["values"][0], strict=False))
                    found[str(tags["id"])] = int(row["diskBytes"])
        except InfluxError as err:
            if err.key == "unreachable":
                raise
            _status, _headers, body = await self.async_request("GET", "/debug/vars")
            for item in (_json(body) or {}).values():
                if not isinstance(item, dict) or item.get("name") != "shard":
                    continue
                tags, values = item.get("tags") or {}, item.get("values") or {}
                if tags.get("database") == name and "diskBytes" in values:
                    found[str(tags.get("id"))] = int(values["diskBytes"])
        return found or None

    async def async_full_shard(self, sizes: Mapping[str, int], now: float) -> float | None:
        """Bytes a day in the last shard that is complete; version 1, for an administrator."""
        if self.connection.api != "1":
            return None
        spans = []
        for series in await self.async_query("SHOW SHARDS"):
            if series.get("name") != self.connection.database:
                continue
            for values in series["values"]:
                row = dict(zip(series["columns"], values, strict=False))
                start, end = (
                    dt_util.parse_datetime(str(row[k])) for k in ("start_time", "end_time")
                )
                if start and end and end.timestamp() + SETTLED < now and str(row["id"]) in sizes:
                    spans.append((end.timestamp(), start.timestamp(), sizes[str(row["id"])]))
        if not spans or now - max(spans)[0] > 14 * 86400:
            return None
        end_ts, start_ts, size = max(spans)
        return size / ((end_ts - start_ts) / 86400)

    async def async_write(self, lines: list[str], precision: str = "s") -> None:
        """Write points; what is there already for the same time is replaced."""
        c = self.connection
        path = "/write" if c.api == "1" else "/api/v2/write"
        if c.api == "1" and precision == "us":
            precision = "u"  # its name there
        params = {"precision": precision}
        params |= {"db": c.database} if c.api == "1" else {"bucket": c.database, "org": c.org}
        for at in range(0, len(lines), WRITE_LINES):
            body = "\n".join(lines[at : at + WRITE_LINES]).encode()
            await self.async_request("POST", path, params=params, data=body)

    async def _async_ranged(
        self, query: str, group: str, start: float, end: float
    ) -> list[dict[str, Any]]:
        """A query over a time, in halves where the server cannot read that many files."""
        try:
            return await self.async_query(
                f"{query} time >= {int(start)}s AND time < {int(end)}s {group}"
            )
        except InfluxError as err:
            if err.key != "too_long" or end - start <= SMALLEST_RANGE:
                raise
            middle = start + (end - start) // 7200 * 3600
            return [
                *await self._async_ranged(query, group, start, middle),
                *await self._async_ranged(query, group, middle, end),
            ]

    async def async_totals(self, start: float, end: float) -> dict[str, list[float]]:
        """Per statistic, for each of VALUES how many hours have it and their sum."""
        wanted = ", ".join(
            f"count({quoted(v)}) AS c_{v}, sum({quoted(v)}) AS s_{v}" for v in VALUES
        )
        found: dict[str, list[float]] = {}
        for series in await self._async_ranged(
            f"SELECT {wanted} FROM {quoted(MEASUREMENT)} WHERE",
            f"GROUP BY {quoted(TAG)}",
            start,
            end,
        ):
            totals = found.setdefault(series["tags"][TAG], [0.0] * 2 * len(VALUES))
            for values in series["values"]:
                row = dict(zip(series["columns"], values, strict=False))
                for i, value in enumerate(VALUES):
                    totals[2 * i] += row.get(f"c_{value}") or 0
                    totals[2 * i + 1] += row.get(f"s_{value}") or 0
        return found

    async def async_points(
        self, statistic_ids: Iterable[str], start: float, end: float
    ) -> dict[str, dict[int, dict[str, Any]]]:
        """Statistic -> hour -> what InfluxDB holds for it."""
        named = " OR ".join(f"{quoted(TAG)} = {quoted_text(s)}" for s in statistic_ids)
        wanted = ", ".join(quoted(v) for v in (*VALUES, *EXTRA, "unit"))
        found: dict[str, dict[int, dict[str, Any]]] = {}
        for series in await self._async_ranged(
            f"SELECT {wanted} FROM {quoted(MEASUREMENT)} WHERE ({named}) AND",
            f"GROUP BY {quoted(TAG)}",
            start,
            end,
        ):
            hours = found.setdefault(series["tags"][TAG], {})
            for values in series["values"]:
                row = dict(zip(series["columns"], values, strict=False))
                hours[int(row.pop("time"))] = row
        return found


def _json(body: str) -> Any:
    try:
        return json_loads(body) if body else {}
    except ValueError:
        return {}


def _reason(status: int, body: str) -> str:
    """The panel's key for an answer that is not a good one."""
    said = body.lower()
    if _FILE_LIMIT in said:
        return "too_long"
    if "create admin user first" in said:
        return "no_admin"
    if "not found" in said and any(w in said for w in ("database", "bucket", "namespace")):
        return "no_database"
    if (
        status in (401, 403)
        or "not authorized" in said
        or "requires admin" in said
        or "insufficient permission" in said
    ):
        return "denied"
    # a proxy in front answers while InfluxDB behind it is away
    if status >= 502 or (status >= 500 and not said.strip()):
        return "unreachable"
    return "answer"
