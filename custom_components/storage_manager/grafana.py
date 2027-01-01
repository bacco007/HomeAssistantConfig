"""Charts of the long-term data: find Grafana or install it, and set it up.

Home Assistant shows only what its own database holds. Grafana draws what
InfluxDB keeps. Here it is found (as an app or at an address), installed as an
app where there is none, and given two things: a data source for the InfluxDB
Home Assistant sends to, and one dashboard. A data source for that InfluxDB
that is there already is used instead, and other dashboards are never changed.

Signing in: the app takes its own standard sign-in from inside Home Assistant,
without an open port, once the person has pressed the button. Any other Grafana is signed in to once; Storage Manager
creates an access of its own with it, which may edit dashboards and no more,
and keeps only that.

What the other dashboards name is read, so that a deletion can say who reads it.
"""

from __future__ import annotations

import asyncio
import base64
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from functools import partial
import logging
import time
from typing import TYPE_CHECKING, Any, NotRequired, Required, TypedDict, Unpack

import aiohttp
from homeassistant.components import network
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.hassio import is_hassio
from homeassistant.util.json import json_loads
from yarl import URL

from . import addons, app_setup, influx_setup, network_search
from .app_setup import INSTALL, START, Work
from .grafana_dashboard import CLOSED, INFLUX, UID, UNREAD, Reads, by_name, dashboard, read_by
from .influx_app import AppClient, is_app
from .influx_client import Connection, InfluxError
from .network_search import Answer, Near, Search
from .store import GrafanaState, grafana_state

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

# the app of the Home Assistant Community Apps, whose repository every Supervisor has
APP = "a0d7b954_grafana"
PORT = 3000
# the app's documented sign-in; it cannot be changed there, only the user replaced
APP_USER, APP_PASSWORD = "admin", "hassio"  # noqa: S105 - documented by the app
NAME = "Storage Manager"
SOURCE_NAME = "Home Assistant (InfluxDB)"
# where a Grafana is looked for without being asked
NEAR = ("localhost", "grafana", "grafana.local")
LOCAL = frozenset({"localhost", "127.0.0.1", "::1"})
# looking around must not hold up the page
LOOK_TIMEOUT = 4
TIMEOUT = 30
# what a page shows of a Grafana that is not set up is looked up again after this,
# and so are the dashboards that could not be read
FOUND_AGE = 60
# the dashboards are read again after this
READ_AGE = 600
PAGE = 500
# of a data source that is tried beside ours
TRIAL = "-new"
MAX_DASHBOARDS = 10 * PAGE
AT_ONCE = 8
# InfluxDB 3 Core reads about three days at once, the others any time
SINCE, SINCE_3 = "now-1y", "now-3d"

# after a setup that stopped, the way to make an access that only reads is kept this long
HOLD = 3600
# in our data source: its access was made for Grafana and can only read
READS = "storageManagerReads"

SOURCE, DASHBOARD, CHECK, COPY = "source", "dashboard", "check", "copy"


class GrafanaError(HomeAssistantError):
    """Grafana did not do what was asked; the message is the panel's key."""

    def __init__(self, key: str, detail: str = "") -> None:
        """Keep the server's own words for the log, away from the key."""
        super().__init__(f"grafana_{key}")
        self.key = key
        self.detail = detail[:300]


@dataclass(frozen=True)
class Access:
    """Where a Grafana is and how to sign in; None: without signing in."""

    url: str
    username: str | None = field(default=None, repr=False)
    password: str | None = field(default=None, repr=False)
    token: str | None = field(default=None, repr=False)
    verify_ssl: bool = True

    @property
    def signs_in(self) -> bool:
        """Whether there is anything to sign in with."""
        return bool(self.token or self.username)


@dataclass(frozen=True)
class Plan:
    """A setup that was checked and can begin; ``steps``: before InfluxDB is known."""

    access: Access
    # of the app; None: a Grafana elsewhere
    slug: str | None
    install: bool
    start: bool
    words: Mapping[str, str]

    @property
    def steps(self) -> list[str]:
        """What will be done, in this order."""
        first = [step for step, on in ((INSTALL, self.install), (START, self.start)) if on]
        return [*first, SOURCE, DASHBOARD, CHECK]


class Asked(TypedDict, total=False):
    """A setup as asked for: the app without ``url``, else a Grafana elsewhere."""

    words: Required[Mapping[str, str]]
    install: bool
    url: str | None
    verify_ssl: bool
    username: str | None
    password: str | None
    token: str | None


@dataclass(frozen=True)
class Source:
    """A data source in Grafana, as far as it matters here."""

    uid: str
    name: str
    # ours, with an access made for it that can only read
    reads: bool = False


class App(TypedDict):
    """The Grafana app that is installed."""

    slug: str
    name: str
    version: str | None
    started: bool
    url: str


class Discovered(TypedDict):
    """What there is while no Grafana is set up."""

    app: App | None
    can_install: bool
    # room on the disk, in bytes, where the app can be installed
    free: int | None
    # one that answers: the app, or beside Home Assistant or InfluxDB
    other: Near | None


class Ready(TypedDict):
    """The Grafana that is set up."""

    # as stored
    url: str | None
    app: str | None
    source: str | None
    source_made: bool
    read_only: bool
    entity: str | None
    empty: bool
    # how it is signed in to: "own" (a token of ours), "app" (its standard sign-in), or not
    access: str | None
    link: str | None
    version: str | None
    # how many others there are
    dashboards: int | None
    # Grafana reads another InfluxDB than Home Assistant sends to by now
    moved: bool
    # "gone": our dashboard; "off": the app
    error: str | None


class Status(TypedDict):
    """Everything the panel shows about Grafana."""

    influx: bool
    supervised: bool
    job: app_setup.SetupState | None
    running: bool
    ready: Ready | None
    found: Discovered | None
    copy: bool
    read_only: bool
    # after it was removed: our dashboard is still there
    left: NotRequired[bool]


class Loses(TypedDict):
    """What a deletion in InfluxDB takes from other dashboards."""

    entities: int
    # the first names, and how many there are
    dashboards: list[str]
    count: int
    # there may be more, Grafana could not be read
    unknown: bool


def address(url: str) -> str:
    """The address as entered, checked; GrafanaError when it is none."""
    url = url.strip()
    if "://" not in url:
        url = f"http://{url}"
    try:
        parsed = URL(url)
        good = parsed.scheme in ("http", "https") and parsed.host and parsed.user is None
    except ValueError:
        good = None
    if not good or parsed.query_string or parsed.fragment:
        raise GrafanaError("address")
    return url.rstrip("/")


async def _async_ask(
    hass: HomeAssistant,
    access: Access,
    method: str,
    path: str,
    *,
    json: Any = None,
    params: Mapping[str, str] | None = None,
    timeout: float = TIMEOUT,
) -> tuple[int, Any]:
    """Status and content of an answer; GrafanaError when there is none or it is refused."""
    headers = {}
    if access.token:
        headers["Authorization"] = f"Bearer {access.token}"
    elif access.username:
        both = f"{access.username}:{access.password or ''}".encode()
        headers["Authorization"] = f"Basic {base64.b64encode(both).decode()}"
    try:
        async with async_get_clientsession(hass, verify_ssl=access.verify_ssl).request(
            method,
            f"{access.url}{path}",
            json=json,
            params=params,
            headers=headers,
            timeout=aiohttp.ClientTimeout(total=timeout),
            # a redirect would carry the sign-in to another address
            allow_redirects=False,
        ) as response:
            status, body = response.status, await response.text(errors="replace")
    except aiohttp.ClientSSLError as err:
        raise GrafanaError("ssl", type(err).__name__) from None
    except (aiohttp.ClientError, TimeoutError, ValueError) as err:
        # without the error's own text: it can hold the address with a password
        raise GrafanaError("unreachable", type(err).__name__) from None
    if status in (401, 403):
        raise GrafanaError("denied" if status == 401 else "not_allowed", body)
    try:
        return status, json_loads(body)
    except ValueError:
        return status, None


async def _async_good(hass: HomeAssistant, access: Access, *args: Any, **kwargs: Any) -> Any:
    """The content of an answer that must be a good one."""
    status, found = await _async_ask(hass, access, *args, **kwargs)
    if status not in (200, 201) or found is None:
        raise GrafanaError("answer", f"{status} {found}")
    return found


async def _async_version(hass: HomeAssistant, access: Access) -> str:
    """The version of the Grafana there; GrafanaError when it is something else."""
    status, found = await _async_ask(
        hass, replace(access, token=None, username=None), "GET", "/api/health", timeout=LOOK_TIMEOUT
    )
    if status != 200 or not isinstance(found, dict) or "database" not in found:
        raise GrafanaError("not_grafana")
    # it can be set to keep its version from strangers
    return str(found.get("version") or "")


def _place(url: str) -> tuple[str, int | None]:
    """Host and port of an address, to compare two of them."""
    try:
        parsed = URL(url)
    except ValueError:
        return url, None
    return (parsed.host or "").lower(), parsed.port


def _asks(source: Mapping[str, Any], influx: Connection, url: str) -> bool:
    """Whether a data source reads this InfluxDB at this address, with InfluxQL."""
    settings = source.get("jsonData") or {}
    return (
        source.get("type") == INFLUX
        and settings.get("version", "InfluxQL") == "InfluxQL"
        and influx.database in (settings.get("dbName"), source.get("database"))
        and _place(str(source.get("url"))) == _place(url)
    )


def _source(influx: Connection, url: str, reads: bool) -> dict[str, Any]:
    """A data source for Home Assistant's InfluxDB, signed in to with this access."""
    settings: dict[str, Any] = {"dbName": influx.database, "httpMode": "POST"}
    if reads:
        settings[READS] = True
    secret: dict[str, str] = {}
    found = {"name": SOURCE_NAME, "type": INFLUX, "access": "proxy", "url": url}
    if not influx.verify_ssl:
        settings["tlsSkipVerify"] = True
    if influx.token:
        settings["httpHeaderName1"] = "Authorization"
        secret["httpHeaderValue1"] = f"Token {influx.token}"
    elif influx.username:
        found["user"] = influx.username
        secret["password"] = influx.password or ""
    return {**found, "jsonData": settings, "secureJsonData": secret}


def _free(name: str, taken: set[str]) -> str:
    """The name, or one like it that nobody has."""
    used = {t.casefold() for t in taken}
    names = (name, f"{name} ({NAME})", *(f"{name} ({NAME} {n})" for n in range(2, 100)))
    return next((n for n in names if n.casefold() not in used), name)


def _app_url(slug: str) -> str:
    return app_setup.app_url(slug, PORT)


def _pem(path: str) -> str:
    """The certificate Home Assistant checks InfluxDB with (blocking)."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


@dataclass
class _Done:
    """What the steps of a setup leave for the next ones."""

    source: Source = field(default_factory=lambda: Source("", ""))
    entity: str = ""


class Grafana:
    """The Grafana that shows the long-term data."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Nothing is asked before the page or a deletion needs it."""
        self._c = coordinator
        self.setup = app_setup.Setup("Grafana")
        # when, for which InfluxDB
        self._found: tuple[float, str | None, Discovered] | None = None
        # as the administrator who set up InfluxDB: see HOLD
        self._readers: influx_setup.Readers | None = None
        self._drop: CALLBACK_TYPE | None = None
        # when the dashboards were read, for which entities, and what reads each
        self._read: tuple[float, set[str], Reads] | None = None

    @property
    def _hass(self) -> HomeAssistant:
        return self._c.hass

    @property
    def _data(self) -> GrafanaState:
        return self._c.store.data.grafana

    def _access(self) -> Access | None:
        """The Grafana that is set up."""
        data = self._data
        if not data["url"]:
            return None
        if data["app"] and data["standard"]:
            return self._app_access(data["app"])
        return Access(data["url"], token=data["token"], verify_ssl=data["verify_ssl"])

    # ---- finding -------------------------------------------------------

    async def _async_urls(self, influx: Connection, grafana: str) -> list[str]:
        """The addresses of InfluxDB as Grafana may know it, the best one first.

        "localhost" is another computer for a Grafana elsewhere, and the name of
        an app is known among apps only: both are at Home Assistant's own
        address too. Any other InfluxDB has the address it was connected with
        and no second one: what answers elsewhere would be another InfluxDB,
        and would get the sign-in of this one.
        """
        local = _place(influx.url)[0] in LOCAL
        if not local and not await self._async_is_app(influx.url):
            return [influx.url]
        own = await network.async_get_source_ip(self._hass)
        other = [str(URL(influx.url).with_host(own)).rstrip("/")] if own else []
        there = _place(grafana)[0] in LOCAL if local else await self._async_is_app(grafana)
        return [influx.url, *other] if there or not other else other

    async def _async_is_app(self, url: str) -> bool:
        """Whether this is the name of an app that is installed: "a0d7b954-grafana"."""
        host = _place(url)[0]
        installed = await addons.async_installed(self._hass) if "-" in host else None
        return any(app["slug"].replace("_", "-") == host for app in installed or [])

    async def _async_look(self, access: Access) -> Near:
        """Which Grafana answers there, without signing in."""
        return {"url": access.url, "version": await _async_version(self._hass, access)}

    async def _async_boards(self, access: Access) -> list[dict[str, Any]]:
        """The dashboards there are, without ours."""
        boards: list[dict[str, Any]] = []
        for page in range(1, MAX_DASHBOARDS // PAGE + 1):
            wanted = {"type": "dash-db", "limit": str(PAGE), "page": str(page)}
            found = await _async_good(self._hass, access, "GET", "/api/search", params=wanted)
            boards += found
            if len(found) < PAGE:
                break
        return [b for b in boards if b.get("uid") != UID]

    async def _async_count(self, access: Access) -> int:
        return len(await self._async_boards(access))

    async def _async_fitting(self, access: Access, influx: Connection | None) -> Source | None:
        """The data source that reads this InfluxDB already, one with its own address first.

        Asked for also before there is an InfluxDB: who may not see them could make none.
        """
        sources = await _async_good(self._hass, access, "GET", "/api/datasources")
        urls = await self._async_urls(influx, access.url) if influx else []
        for url in urls:
            for source in sources:
                if source.get("uid") == f"{UID}{TRIAL}":
                    continue  # left by an interrupted setup
                if influx and _asks(source, influx, url):
                    uid = str(source["uid"])
                    reads = uid == UID and (source.get("jsonData") or {}).get(READS) is True
                    return Source(uid, str(source["name"]), reads)
        return None

    async def _async_answers(self, url: str) -> Answer:
        return {"version": await _async_version(self._hass, Access(url))}

    async def async_search(self) -> Search:
        """The Grafana servers in the network around Home Assistant."""
        return await network_search.async_search(self._hass, (PORT,), self._async_answers)

    async def _async_discover(self, influx: Connection | None) -> Discovered:
        """The app, else a Grafana beside Home Assistant or InfluxDB."""
        hass = self._hass
        found: Discovered = {"app": None, "can_install": False, "free": None, "other": None}
        installed = await addons.async_installed(hass)
        app = next((a for a in installed or [] if a["slug"].endswith("_grafana")), None)
        if app is not None:
            started = app["state"] == "started"
            found["app"] = {
                "slug": app["slug"],
                "name": app["name"],
                "version": app["version"],
                "started": started,
                "url": _app_url(app["slug"]),
            }
            if started:
                try:
                    # not signed in to before somebody presses the button
                    access = Access(_app_url(app["slug"]))
                    found["other"] = await self._async_look(access)
                except GrafanaError as err:
                    _LOGGER.debug("The Grafana app: %s (%s)", err.key, err.detail)
            return found
        if installed is not None:
            found["can_install"] = await app_setup.async_available(hass, APP)
            found["free"] = ((self._c.data or {}).get("disk") or {}).get("free")
        places = [f"http://{host}:{PORT}" for host in NEAR]
        host = _place(influx.url)[0] if influx else "localhost"
        if host not in LOCAL and not await self._async_is_app(influx.url if influx else ""):
            places.append(str(URL.build(scheme="http", host=host, port=PORT)))
        near = await network_search.async_near(places, self._async_answers)
        if near is not None:
            found["other"] = near
        return found

    @staticmethod
    def _app_access(slug: str) -> Access:
        return Access(_app_url(slug), APP_USER, APP_PASSWORD)

    async def async_status(self) -> Status:
        """Everything the panel shows about Grafana."""
        influx = await self._c.influx.async_connection()
        status: Status = {
            "influx": influx is not None,
            "supervised": is_hassio(self._hass),
            "job": self.setup.state,
            "running": self.setup.running,
            "ready": None,
            "found": None,
            "copy": self._c.store.data.influx["copy"],
            "read_only": influx is not None and await self._async_readers_of(influx) is not None,
        }
        # what there is counts also before InfluxDB: both can be set up in one go
        if self.setup.running or self._c.influx.setup.running:
            return status
        if influx is not None and (access := self._access()) is not None:
            status["ready"] = ready = await self._async_ready(access, influx)
            if ready["error"] not in ("gone", "off"):
                return status
            if ready["error"] == "off":
                self._found = None
        target = influx.target if influx else None
        found = self._found
        if found is None or found[1] != target or time.monotonic() - found[0] > FOUND_AGE:
            self._found = found = time.monotonic(), target, await self._async_discover(influx)
        status["found"] = found[2]
        return status

    async def _async_ready(self, access: Access, influx: Connection) -> Ready:
        """The Grafana that is set up: does it answer, and is our dashboard still there."""
        data = self._data
        ready: Ready = {
            "url": data["url"],
            "app": data["app"],
            "source": data["source"],
            "source_made": data["source_made"],
            "read_only": data["read_only"],
            "entity": data["entity"],
            "empty": data["empty"],
            "access": "own" if data["token"] else "app" if access.signs_in else None,
            "link": None if data["app"] else await self._async_link(access.url),
            "version": None,
            "dashboards": None,
            "moved": data["target"] != influx.target,
            "error": None,
        }
        try:
            ready["version"] = await _async_version(self._hass, access)
            if not access.signs_in:
                return ready
            status, _found = await _async_ask(
                self._hass, access, "GET", f"/api/dashboards/uid/{UID}", timeout=LOOK_TIMEOUT
            )
            if status == 404:
                ready["error"] = "gone"
            ready["dashboards"] = await self._async_count(access)
        except GrafanaError as err:
            ready["error"] = err.key
            if err.key == "unreachable" and await self._async_app_off():
                ready["error"] = "off"
            _LOGGER.debug("Grafana: %s (%s)", err.key, err.detail)
        return ready

    async def _async_app_off(self) -> bool:
        """Whether the app that was set up is stopped or removed: started or installed again."""
        installed = await addons.async_installed(self._hass) if self._data["app"] else None
        return installed is not None and not any(
            a["slug"] == self._data["app"] and a["state"] == "started" for a in installed
        )

    async def _async_app_gone(self) -> bool:
        """Whether the app that was set up is not installed any more."""
        installed = await addons.async_installed(self._hass) if self._data["app"] else None
        return installed is not None and all(a["slug"] != self._data["app"] for a in installed)

    async def _async_link(self, url: str) -> str:
        """The address for a browser: "localhost" is Home Assistant's computer, not the browser's."""
        parsed = URL(url)
        if parsed.host in LOCAL and (own := await network.async_get_source_ip(self._hass)):
            return str(parsed.with_host(own)).rstrip("/")
        return url

    async def async_probe(self, url: str, verify_ssl: bool) -> Near:
        """Which Grafana answers at this address."""
        return await self._async_look(Access(address(url), verify_ssl=verify_ssl))

    async def _async_influx(self) -> Connection:
        influx = await self._c.influx.async_connection()
        if influx is None:
            raise GrafanaError("no_influx")
        return influx

    # ---- setting up ----------------------------------------------------

    async def async_setup(self, *, copy: bool = False, **asked: Unpack[Asked]) -> Status:
        """Start the setup; it goes on in the background, the status says how far it is."""
        with self.setup.claimed(GrafanaError("busy")):
            await self._async_influx()
            await self.async_begin(await self.async_plan(**asked), copy=copy)
        return await self.async_status()

    async def async_plan(
        self,
        *,
        words: Mapping[str, str],
        install: bool = False,
        url: str | None = None,
        verify_ssl: bool = True,
        username: str | None = None,
        password: str | None = None,
        token: str | None = None,
    ) -> Plan:
        """Check what was asked for: the app without ``url``, else a Grafana elsewhere."""
        if self.setup.running:
            raise GrafanaError("busy")
        installed = await addons.async_installed(self._hass) or []
        app = next((a for a in installed if a["slug"].endswith("_grafana")), None)
        slug: str | None = None
        started = True
        if url is None:
            if app is None and not install:
                raise GrafanaError("no_app")
            slug = app["slug"] if app is not None else APP
            started = app is not None and app["state"] == "started"
            access = Access(_app_url(slug), username, password, token)
            if not access.signs_in:
                access = self._app_access(slug)
        else:
            access = Access(address(url), username, password, token, verify_ssl)
            if not access.signs_in:
                raise GrafanaError("denied")
        if started:
            # a wrong password is said at once, not by a step that fails
            await self._async_look(access)
            await self._async_fitting(access, None)
        return Plan(access, slug, app is None and slug is not None, not started, words)

    async def async_begin(
        self,
        plan: Plan,
        readers: influx_setup.Readers | None = None,
        before: Iterable[str] = (),
        *,
        copy: bool = False,
    ) -> None:
        """Set up as planned, now that InfluxDB is connected.

        ``readers``: from the setup of InfluxDB this one goes on from, and
        ``before``: the steps of that one.
        """
        if self.setup.running:
            raise GrafanaError("busy")
        influx = await self._async_influx()
        if readers is not None:
            self._hold(readers)
        self._found = None
        app = str(plan.slug)
        work: dict[str, Work] = {
            INSTALL: partial(app_setup.async_install, self._hass, app),
            START: partial(self._async_start, plan.access, app),
            **self._work(plan.access, plan.slug, influx, plan.words),
        }
        steps = [(step, work[step]) for step in plan.steps]
        if copy:
            steps.append((COPY, self._async_copy))
        self.setup.start(self._hass, self._c.config_entry, steps, before=list(before))

    def _hold(self, readers: influx_setup.Readers | None) -> None:
        """Keep the way to make an access that only reads, in memory and for a while."""
        if self._drop is not None:
            self._drop()
            self._drop = None
        self._readers = readers
        if readers is None:
            return

        @callback
        def drop(_now: Any) -> None:
            self._drop = self._readers = None

        self._drop = async_call_later(self._hass, HOLD, drop)

    @callback
    def stop(self) -> None:
        """Storage Manager is unloaded."""
        self._hold(None)

    async def _async_start(self, access: Access, slug: str) -> None:
        async def answers() -> None:
            await _async_version(self._hass, access)

        await app_setup.async_start(self._hass, slug, answers)

    async def _async_copy(self) -> None:
        if not self._c.store.data.influx["copy"]:
            self._c.influx.set_copy(True)

    def _work(
        self, access: Access, slug: str | None, influx: Connection, words: Mapping[str, str]
    ) -> dict[str, Work]:
        """What Grafana gets; stored with the last of them."""
        done = _Done()

        async def source() -> None:
            done.source = await self._async_source(access, influx)

        async def board() -> None:
            done.entity = self._first_entity()
            await self._async_dashboard(access, influx, done.source.uid, words, done.entity)

        async def check() -> None:
            empty = not await self._async_values(access, done.source)
            standard = slug is not None and access == self._app_access(slug)
            token = None if standard else await self._async_own_access(access)
            data = self._data
            data["url"], data["app"], data["token"] = access.url, slug, token
            data["standard"], data["verify_ssl"] = standard, access.verify_ssl
            data["source"], data["source_made"] = done.source.name, done.source.uid == UID
            data["read_only"] = done.source.reads
            data["entity"], data["empty"] = done.entity, empty
            data["target"] = influx.target
            # of the Grafana before
            data["read"], data["readers"], data["influx_readers"] = False, {}, {}
            self._read = None
            self._hold(None)
            self._c.store.log("grafana_set_up", 0, {})
            self._c.store.schedule_save()

        return {SOURCE: source, DASHBOARD: board, CHECK: check}

    async def _async_source(self, access: Access, influx: Connection) -> Source:
        """The data source to use.

        One that works already comes first, also ours when it can only read.
        """
        fitting = await self._async_fitting(access, influx)
        if (
            fitting is not None
            and (fitting.reads or fitting.uid != UID)
            and await self._async_works(access, fitting.uid)
        ):
            return fitting
        readers = await self._async_readers_of(influx)
        if readers is None:
            return await self._async_new_source(access, influx, None)
        try:
            reader = await readers.async_make()
        except InfluxError as err:
            raise GrafanaError("reader", f"{err.key} {err.detail}") from err
        try:
            return await self._async_new_source(access, reader, readers)
        except BaseException:  # also when Storage Manager is unloaded meanwhile
            # nothing, once our data source may be using it
            await readers.async_forget()
            raise

    async def _async_readers_of(self, influx: Connection) -> influx_setup.Readers | None:
        """The way to an access that only reads: the InfluxDB app, or whoever just set it up."""
        if self._readers is not None and self._readers.target.target == influx.target:
            return self._readers
        if influx.api != "1" or not influx.username:
            return None
        host = _place(influx.url)[0]
        app = next(
            (
                a["slug"]
                for a in await addons.async_installed(self._hass) or []
                if is_app(a["slug"]) and a["slug"].replace("_", "-") == host
            ),
            None,
        )
        return influx_setup.Readers(AppClient(self._hass, influx, app), influx) if app else None

    async def _async_new_source(
        self, access: Access, influx: Connection, readers: influx_setup.Readers | None
    ) -> Source:
        """Our data source, made or changed, with the address Grafana reaches InfluxDB at.

        One that is there already stays as it is until the new one works beside it.
        ``readers``: made the access of ``influx``, which can only read.
        """
        reads = readers is not None
        found: list[Any] = await _async_good(self._hass, access, "GET", "/api/datasources")
        before = any(s.get("uid") == UID for s in found)
        uid, there = f"{UID}{TRIAL}" if before else UID, False
        if any(s.get("uid") == f"{UID}{TRIAL}" for s in found):  # left by an interrupted setup
            await self._async_forget_source(access, f"{UID}{TRIAL}")
        # the name may be taken by one of the person's own
        ours = (UID, f"{UID}{TRIAL}")
        name = _free(SOURCE_NAME, {str(s.get("name")) for s in found if s.get("uid") not in ours})
        try:
            for url in await self._async_urls(influx, access.url):
                wanted = await self._async_wanted(influx, url, reads, name)
                tried = {"uid": uid, **wanted, "name": f"{name}{TRIAL}" if before else name}
                way = (
                    ("PUT", f"/api/datasources/uid/{uid}")
                    if there
                    else ("POST", "/api/datasources")
                )
                # also when its answer is lost: it can be there from now on
                there = True
                await _async_good(self._hass, access, *way, json=tried)
                if not await self._async_works(access, uid):
                    continue
                if before:
                    way = ("PUT", f"/api/datasources/uid/{UID}")
                    if readers is not None:
                        # from here on ours may use it, also when the answer is lost or
                        # Home Assistant stops: without it the charts would stay empty
                        readers.keep()
                    await _async_good(self._hass, access, *way, json={"uid": UID, **wanted})
                    await self._async_forget_source(access, uid)
                return Source(UID, name, reads)
            raise GrafanaError("source")
        except BaseException:
            if there:
                # it holds a sign-in and nothing uses it
                await self._async_forget_source(access, uid)
            raise

    async def _async_wanted(
        self, influx: Connection, url: str, reads: bool, name: str
    ) -> dict[str, Any]:
        """Our data source, with the certificate Home Assistant checks InfluxDB with."""
        wanted = {**_source(influx, url, reads), "name": name}
        if influx.ca_cert and influx.verify_ssl:
            try:
                pem = await self._hass.async_add_executor_job(_pem, influx.ca_cert)
            except OSError as err:
                raise GrafanaError("source", type(err).__name__) from err
            wanted["jsonData"]["tlsAuthWithCACert"] = True
            wanted["secureJsonData"]["tlsCACert"] = pem
        return wanted

    async def _async_forget_source(self, access: Access, uid: str) -> None:
        try:
            await _async_ask(self._hass, access, "DELETE", f"/api/datasources/uid/{uid}")
        except GrafanaError as err:
            _LOGGER.warning("The data source made for nothing stays in Grafana: %s", err.key)

    async def _async_works(self, access: Access, uid: str) -> bool:
        """Whether Grafana reaches InfluxDB through this data source."""
        status, said = await _async_ask(
            self._hass, access, "GET", f"/api/datasources/uid/{uid}/health"
        )
        if status == 200 and isinstance(said, dict) and said.get("status") == "OK":
            return True
        _LOGGER.debug("Grafana's data source: %s %s", status, str(said)[:300])
        return False

    async def _async_dashboard(
        self,
        access: Access,
        influx: Connection,
        source: str,
        words: Mapping[str, str],
        entity: str,
    ) -> None:
        version = await self._c.influx.async_version(influx)
        since = SINCE_3 if version.startswith("3") else SINCE
        # Grafana up to 11 writes over a dashboard with the same title in the same
        # folder, whatever its uid: the person's own one is never named like ours
        there = await self._async_boards(access)
        title = _free(words["title"], {str(b.get("title")) for b in there})
        board = dashboard(source, {**words, "title": title}, entity, since)
        status, _found = await _async_ask(
            self._hass, access, "GET", f"/api/dashboards/uid/{UID}", timeout=LOOK_TIMEOUT
        )
        await _async_good(
            self._hass,
            access,
            "POST",
            "/api/dashboards/db",
            json={"dashboard": board, "overwrite": status == 200, "message": NAME},
        )

    def _first_entity(self) -> str:
        """The entity shown first: a temperature or a power that goes to InfluxDB."""
        sent = self._c.influx.sends()

        def rank(state: Any) -> tuple[bool, bool, bool, str]:
            about = state.attributes
            return (
                about.get("device_class") not in ("temperature", "power"),
                about.get("state_class") != "measurement",
                state.state in ("unknown", "unavailable"),
                state.entity_id,
            )

        shown = [
            state
            for state in self._hass.states.async_all("sensor")
            if state.attributes.get("unit_of_measurement") and (not sent or sent(state.entity_id))
        ]
        return min(shown, key=rank).entity_id.partition(".")[2] if shown else ""

    async def _async_values(self, access: Access, source: Source) -> bool:
        """Whether Grafana gets anything from InfluxDB: it can be new and still empty."""
        asked = {
            "refId": "A",
            "datasource": {"type": INFLUX, "uid": source.uid},
            "rawQuery": True,
            "query": "SHOW MEASUREMENTS LIMIT 1",
            "resultFormat": "table",
        }
        found = await _async_good(
            self._hass,
            access,
            "POST",
            "/api/ds/query",
            json={"queries": [asked], "from": "now-1d", "to": "now"},
        )
        frames = ((found.get("results") or {}).get("A") or {}).get("frames") or []
        return any(any((f.get("data") or {}).get("values") or []) for f in frames)

    async def _async_own_access(self, access: Access) -> str | None:
        """A token of our own, which may only edit; the sign-in or token entered is not kept.

        None where Grafana lets this user create none: then only the dashboard
        itself is there. It cannot take back itself, that needs an
        administrator: the one before is taken back here.
        """
        ask = self._hass, access
        try:
            found = await _async_good(
                *ask, "GET", "/api/serviceaccounts/search", params={"query": NAME}
            )
            account = next(
                (a for a in found.get("serviceAccounts") or [] if a.get("name") == NAME), None
            ) or await _async_good(
                *ask, "POST", "/api/serviceaccounts", json={"name": NAME, "role": "Editor"}
            )
            made = await _async_good(
                *ask,
                "POST",
                f"/api/serviceaccounts/{account['id']}/tokens",
                # each name is taken once only
                json={"name": f"{NAME} {time.time_ns() // 1_000_000}"},
            )
        except GrafanaError as err:
            _LOGGER.debug("No access of our own in Grafana: %s (%s)", err.key, err.detail)
            return None
        url, _, old = (self._data["token_at"] or "").rpartition(" ")
        if old and url == access.url:
            try:
                await _async_ask(*ask, "DELETE", f"/api/serviceaccounts/{old}")
            except GrafanaError as err:
                _LOGGER.debug("Our former token stays in Grafana: %s (%s)", err.key, err.detail)
        self._data["token_at"] = f"{access.url} {account['id']}/tokens/{made['id']}"
        return str(made["key"])

    async def async_remove(self) -> Status:
        """Take our dashboard out again; the app, the data source and the access stay."""
        if self.setup.running:
            raise GrafanaError("busy")
        access = self._access()
        left = access is None or not access.signs_in
        if access is not None and access.signs_in:
            try:
                status, said = await _async_ask(
                    self._hass, access, "DELETE", f"/api/dashboards/uid/{UID}"
                )
                left = status not in (200, 404)
                if left:
                    _LOGGER.debug("Grafana kept the dashboard: %s %s", status, str(said)[:300])
            except GrafanaError as err:
                # a Grafana that is gone must not stay connected for good
                _LOGGER.debug("Grafana kept the dashboard: %s (%s)", err.key, err.detail)
                left = True
        # the token stays good in Grafana: the next setup takes it back
        self._c.store.data.grafana = grafana_state({"token_at": self._data["token_at"]})
        self._found = self._read = None
        self.setup.forget()
        self._c.store.log("grafana_removed", 0, {"left": left})
        self._c.store.schedule_save()
        return {**await self.async_status(), "left": left}

    # ---- who reads what ------------------------------------------------

    async def async_readers(self, wanted: Iterable[str]) -> Reads:
        """The dashboards that read these entities; as last known while Grafana is away.

        Ours names none: it shows whatever is there.
        """
        access = self._access()
        if access is None:
            return Reads()
        if not access.signs_in:
            return Reads(unknown=CLOSED)
        asked = set(wanted)
        # never read yet: tried again soon, because until then nothing counts as unused
        age = FOUND_AGE if self._read and self._read[2].unknown == UNREAD else READ_AGE
        if (
            self._read is None
            or time.monotonic() - self._read[0] > age
            or not asked <= self._read[1]
        ):
            every = asked | set(self._hass.states.async_entity_ids())
            try:
                readers = await self._async_read(access, every)
            except GrafanaError as err:
                _LOGGER.debug("Grafana's dashboards: %s (%s)", err.key, err.detail)
                # the next look is not held up again
                data = self._data
                unknown = (CLOSED if data["closed"] else None) if data["read"] else UNREAD
                if unknown and await self._async_app_gone():
                    unknown = CLOSED  # there is nothing to wait for
                readers = Reads(data["influx_readers"], data["readers"], unknown)
            else:
                data = self._data
                data["influx_readers"], data["readers"] = readers.influx, readers.database
                data["read"], data["closed"] = True, readers.unknown is not None
                self._c.store.schedule_save()
            self._read = (time.monotonic(), every, readers)
        return self._read[2]

    async def _async_read(self, access: Access, wanted: set[str]) -> Reads:
        # one that hangs is noticed soon: the entity list waits for this
        await _async_version(self._hass, access)
        settings = await _async_good(self._hass, access, "GET", "/api/frontend/settings")
        types: dict[str, str] = {}
        for name, source in (settings.get("datasources") or {}).items():
            kind = str(source.get("type") or "")
            types[name] = types[str(source.get("uid"))] = kind
        types[""] = types.get(str(settings.get("defaultDatasource")), "")
        few = asyncio.Semaphore(AT_ONCE)

        async def read(board: Mapping[str, Any]) -> tuple[str, dict[str, Any] | None]:
            title = str(board.get("title") or "")
            async with few:
                status, found = await _async_ask(
                    self._hass, access, "GET", f"/api/dashboards/uid/{board['uid']}"
                )
            if status != 200 or not isinstance(found, dict):
                return title, None
            return title, found.get("dashboard") or {}

        there = await self._async_boards(access)
        boards = await asyncio.gather(*map(read, there))
        # one that cannot be read does not hold up the others: what it read last time still counts
        failed = {title for title, board in boards if board is None}
        last = dict(self._data["influx_readers"]), dict(self._data["readers"])

        def search() -> Reads:
            closed = failed or len(there) >= MAX_DASHBOARDS - 1
            found = Reads(unknown=CLOSED if closed else None)
            names = by_name(wanted)
            for readers, before in zip((found.influx, found.database), last, strict=True):
                for entity_id, titles in before.items():
                    if still := [t for t in titles if t in failed]:
                        readers[entity_id] = still
            for title, board in boards:
                if board is None:
                    continue
                both = read_by(board, wanted, types, names)
                for readers, entities in zip((found.influx, found.database), both, strict=True):
                    for entity_id in entities:
                        readers.setdefault(entity_id, []).append(title)
            return found

        return await self._hass.async_add_executor_job(search)

    async def async_reads(self, entity_ids: Iterable[str]) -> Loses | None:
        """What a deletion in InfluxDB takes from other dashboards; None: nothing."""
        asked = set(entity_ids)
        reads = await self.async_readers(asked)
        touched = {e: reads.influx[e] for e in asked & reads.influx.keys()}
        if not touched and not reads.unknown:
            return None
        titles = sorted({title for names in touched.values() for title in names})
        return {
            "entities": len(touched),
            "dashboards": titles[:10],
            "count": len(titles),
            "unknown": reads.unknown is not None,
        }
