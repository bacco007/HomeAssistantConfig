"""Set up InfluxDB for Home Assistant: find the server, create, connect.

The person names the address and signs in once as an administrator. Storage
Manager creates the database and an access of its own for Home Assistant, and
fills in the dialog of Home Assistant's InfluxDB integration with it. The
administrator's sign-in is used for this and forgotten.

What is there already stays: an existing database is used as it is, an
existing user is never changed, and an access created here is taken back when
Home Assistant does not accept it.
"""

from __future__ import annotations

from dataclasses import replace
import logging
import secrets
from typing import Any, NotRequired, TypedDict

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.loader import async_get_integration
from homeassistant.util.json import json_loads
import yaml
from yarl import URL

from .addons import Installed
from .influx_app import AppClient, is_app
from .influx_client import (
    INFLUX_DOMAIN,
    Connection,
    InfluxClient,
    InfluxError,
    quoted,
    quoted_text,
)

_LOGGER = logging.getLogger(__name__)

DATABASE = "home_assistant"
USER = "homeassistant"
READER = "grafana"
ORG = "home"
# InfluxDB 3 has no organisations, but Home Assistant's dialog asks for one
NO_ORG = "-"
PROBE_TIMEOUT = 10


def address(url: str) -> str:
    """The address as entered, checked; InfluxError when it is none."""
    url = url.strip()
    if "://" not in url:
        url = f"http://{url}"
    try:
        parsed = URL(url)
        good = parsed.scheme in ("http", "https") and parsed.host and parsed.user is None
    except ValueError:
        good = None
    if not good or parsed.query_string or parsed.fragment:
        raise InfluxError("address")
    return url.rstrip("/")


class Suggestion(TypedDict):
    """An InfluxDB app that is installed."""

    slug: str
    name: str
    version: str | None
    started: bool
    # set up without a sign-in (influx_app.py)
    alone: bool
    url: str
    # whether InfluxDB asks for a sign-in there (influx.py)
    auth: NotRequired[bool]


class Probe(TypedDict):
    """The InfluxDB at an address."""

    url: str
    version: str
    major: int
    # to go on: "nothing", "password" (an administrator of version 1), "new"
    # (version 2 without a first user yet) or "token"
    needs: str


class Connected(TypedDict):
    """What connecting Home Assistant gave."""

    version: str
    database: str
    # the lines to write by hand, before Home Assistant 2026.3, whose InfluxDB
    # integration has no dialog
    yaml: str | None
    # makes the access for Grafana; None where InfluxDB has none that only
    # reads, or this sign-in may create none
    readers: Readers | None


def suggestions(installed: list[Installed] | None) -> list[Suggestion]:
    """The InfluxDB apps that are installed, with the address they have."""
    found: list[Suggestion] = []
    for app in installed or []:
        name = f"{app['slug']} {app['name']}".lower()
        if "influxdb" not in name:
            continue
        port = 8181 if "influxdb3" in name.replace(" ", "").replace("v", "") else 8086
        found.append(
            {
                "slug": app["slug"],
                "name": app["name"],
                "version": app.get("version"),
                "started": app["state"] == "started",
                "alone": is_app(app["slug"]),
                "url": f"http://{app['slug'].replace('_', '-')}:{port}",
            }
        )
    return found


async def async_probe(
    hass: HomeAssistant, url: str, verify_ssl: bool, timeout: float = PROBE_TIMEOUT
) -> Probe:
    """Which InfluxDB answers there, and what it needs to go on."""
    url = address(url)
    client = InfluxClient(hass, Connection("1", url, DATABASE, verify_ssl=verify_ssl), timeout)
    status, headers, body = await client.async_request("GET", "/ping", good=(200, 204, 401))
    version = str(headers.get("x-influxdb-version") or "").lstrip("v")
    if status == 401 and "cluster-uuid" in headers:
        version = "3"  # it tells its version only to who signed in
    major = version.partition(".")[0]
    if major == "1":
        try:
            await client.async_query("SHOW DATABASES")
            needs = "nothing"
        except InfluxError as err:
            if err.key == "no_admin":
                raise
            needs = "password"
    elif major == "2":
        _status, _headers, body = await client.async_request("GET", "/api/v2/setup")
        needs = "new" if '"allowed":true' in "".join(body.split()) else "token"
    elif major == "3":
        needs = "token" if status == 401 else "nothing"
    else:
        raise InfluxError("not_influx")
    return {"url": url, "version": version, "major": int(major), "needs": needs}


async def async_check(
    hass: HomeAssistant,
    url: str,
    verify_ssl: bool,
    username: str | None = None,
    password: str | None = None,
    token: str | None = None,
) -> None:
    """Whether this sign-in is good, before anything is begun; InfluxError when it is not."""
    found = await async_probe(hass, url, verify_ssl)
    c = Connection("1", found["url"], DATABASE, verify_ssl=verify_ssl)
    if found["needs"] == "password":
        client = InfluxClient(hass, replace(c, username=username or "", password=password))
        await client.async_query("SHOW DATABASES")
    elif found["needs"] == "new":
        _first_user(username, password)
    elif found["needs"] == "token":
        client = InfluxClient(hass, replace(c, token=token or ""))
        way = "/api/v2/buckets" if found["major"] == 2 else "/api/v3/configure/database"
        ask = {"name": DATABASE} if found["major"] == 2 else {"format": "json"}
        await client.async_request("GET", way, params=ask)


async def _async_create_v1(client: InfluxClient, database: str) -> tuple[Connection, str | None]:
    """Database and user of version 1; the second is the user created."""
    c = replace(client.connection, database=database)
    names = await _async_names(client, "SHOW DATABASES")
    try:
        users = await _async_names(client, "SHOW USERS")
    except InfluxError as err:
        if err.key == "denied" and database in names:
            return c, None  # no administrator, but a user of this very database
        raise
    if database not in names:
        await client.async_query(f"CREATE DATABASE {quoted(database)}")
    if not c.username:
        return c, None  # the server asks nobody to sign in
    made = await _async_user_v1(client, c, users, USER, "ALL")
    return made, made.username


async def _async_user_v1(
    client: InfluxClient, c: Connection, users: set[str], name: str, right: str
) -> Connection:
    """``c`` with a new user, who has this right on this database and no other."""
    user, number = name, 2
    while user in users:
        user, number = f"{name}_{number}", number + 1
    password = secrets.token_urlsafe(24)
    await client.async_query(f"CREATE USER {quoted(user)} WITH PASSWORD {quoted_text(password)}")
    try:
        await client.async_query(f"GRANT {right} ON {quoted(c.database)} TO {quoted(user)}")
    except InfluxError:
        await _async_forget_v1(client, user)
        raise
    return replace(c, username=user, password=password)


class Readers:
    """Makes an access that can only read Home Assistant's database, for Grafana."""

    def __init__(self, client: InfluxClient, target: Connection) -> None:
        """``client``: signed in as an administrator; ``target``: as Home Assistant uses it."""
        self._client = client
        self.target = target
        self._made: str | None = None

    async def async_make(self) -> Connection:
        """The new access."""
        client, target = self._client, self.target
        if target.api == "1":
            users = await _async_names(client, "SHOW USERS")
            made = await _async_user_v1(client, target, users, READER, "READ")
            self._made = made.username
            return made
        about = {"name": target.database}
        found = await _async_json(client, "GET", "/api/v2/buckets", params=about)
        bucket = next(b for b in found["buckets"] if b["name"] == target.database)
        access = await _async_token(client, bucket, "Grafana (Storage Manager)", "read")
        self._made = str(access["id"])
        return replace(target, token=str(access["token"]))

    def keep(self) -> None:
        """The access made last is in use: it stays, whatever happens next."""
        self._made = None

    async def async_forget(self) -> None:
        """Take back the access made last: nothing uses it."""
        if self._made is None:
            return
        forget = _async_forget_v1 if self.target.api == "1" else _async_forget_v2
        await forget(self._client, self._made)
        self._made = None


async def _async_names(client: InfluxClient, query: str) -> set[str]:
    return {str(v[0]) for s in await client.async_query(query) for v in s.get("values") or []}


async def _async_forget_v1(client: InfluxClient, user: str) -> None:
    try:
        await client.async_query(f"DROP USER {quoted(user)}")
    except InfluxError as err:
        _LOGGER.warning("The InfluxDB user %s created for nothing stays: %s", user, err.key)


async def _async_json(client: InfluxClient, method: str, path: str, **kwargs: Any) -> Any:
    _status, _headers, body = await client.async_request(method, path, **kwargs)
    try:
        return json_loads(body)
    except ValueError:
        raise InfluxError("answer") from None


async def _async_token(
    client: InfluxClient, bucket: dict[str, Any], name: str, *actions: str
) -> dict[str, Any]:
    """A token of version 2 for one bucket."""
    org = str(bucket["orgID"])
    resource = {"type": "buckets", "id": bucket["id"], "orgID": org}
    made: dict[str, Any] = await _async_json(
        client,
        "POST",
        "/api/v2/authorizations",
        json={
            "orgID": org,
            "description": name,
            "permissions": [{"action": action, "resource": resource} for action in actions],
        },
    )
    return made


async def _async_create_v2(client: InfluxClient, database: str) -> tuple[Connection, str | None]:
    """Bucket and token of version 2; the second is the id of the token created."""
    c = replace(client.connection, api="2", database=database)
    found = await _async_json(client, "GET", "/api/v2/buckets", params={"name": database})
    buckets = [b for b in found.get("buckets") or [] if b.get("name") == database]
    if buckets:
        bucket = buckets[0]
    else:
        orgs = (await _async_json(client, "GET", "/api/v2/orgs")).get("orgs") or []
        if not orgs:
            raise InfluxError("denied")  # a token for other buckets only
        bucket = await _async_json(
            client,
            "POST",
            "/api/v2/buckets",
            json={"orgID": orgs[0]["id"], "name": database, "retentionRules": []},
        )
    org = str(bucket["orgID"])  # InfluxDB takes the id wherever it takes the name
    try:
        access = await _async_token(
            client, bucket, "Home Assistant (Storage Manager)", "read", "write"
        )
    except InfluxError as err:
        if err.key != "denied":
            raise
        return replace(c, org=org), None  # it may create none: it is one for a bucket itself
    return replace(c, org=org, token=str(access["token"])), str(access["id"])


async def _async_create_v3(client: InfluxClient, database: str) -> tuple[Connection, str | None]:
    """The database of version 3. It knows no access for one database only."""
    c = client.connection
    await client.async_request(
        "POST", "/api/v3/configure/database", json={"db": database}, good=(200, 201, 409)
    )
    # Home Assistant's dialog wants a token also where the server asks for none
    return replace(c, api="2", database=database, org=NO_ORG, token=c.token or "none"), None


async def async_connect(
    hass: HomeAssistant,
    *,
    url: str,
    verify_ssl: bool,
    database: str,
    username: str | None = None,
    password: str | None = None,
    token: str | None = None,
    app: str | None = None,
) -> Connected:
    """Create what is missing and connect Home Assistant.

    ``app``: the slug of the InfluxDB app there: nobody has to sign in then.
    """
    if hass.config_entries.async_entries(INFLUX_DOMAIN):
        raise InfluxError("connected")
    found = await async_probe(hass, url, verify_ssl)
    database = database.strip() or DATABASE
    connection = Connection(
        "1",
        found["url"],
        database,
        username=username or None,
        password=password or None,
        verify_ssl=verify_ssl,
    )
    created: str | None
    client: InfluxClient
    if found["major"] == 1:
        if found["needs"] == "nothing":
            connection = replace(connection, username=None, password=None)
        if app and found["needs"] == "password":
            # a name says that InfluxDB asks for a sign-in; the user is created next
            client = AppClient(hass, replace(connection, username=USER), app)
        else:
            client = InfluxClient(hass, connection)
        connection, created = await _async_create_v1(client, database)
    else:
        if found["needs"] == "new":
            token = await _async_first_user(hass, connection, database)
        connection = replace(connection, username=None, password=None, token=token or None)
        client = InfluxClient(hass, connection)
        create = _async_create_v2 if found["major"] == 2 else _async_create_v3
        connection, created = await create(client, database)
    result: Connected = {
        "version": found["version"],
        "database": database,
        "yaml": None,
        "readers": Readers(client, connection) if created else None,
    }
    try:
        # signed in with what Home Assistant gets: an address alone proves nothing
        await InfluxClient(hass, connection).async_retention()
        if (await async_get_integration(hass, INFLUX_DOMAIN)).config_flow:
            await _async_fill_dialog(hass, connection)
        else:
            result["yaml"] = _lines(connection)
    except BaseException:
        if created and found["major"] == 1:
            await _async_forget_v1(client, created)
        elif created:
            await _async_forget_v2(client, created)
        raise
    return result


def _first_user(username: str | None, password: str | None) -> None:
    if not username or len(password or "") < 8:
        raise InfluxError("password_short")


async def _async_first_user(hass: HomeAssistant, c: Connection, database: str) -> str:
    """The first user of a new version 2, with the name and password entered."""
    _first_user(c.username, c.password)
    first = await _async_json(
        InfluxClient(hass, replace(c, username=None, password=None)),
        "POST",
        "/api/v2/setup",
        json={
            "username": c.username,
            "password": c.password,
            "org": ORG,
            "bucket": database,
            "retentionPeriodSeconds": 0,
        },
    )
    return str(first["auth"]["token"])


async def _async_forget_v2(client: InfluxClient, access: str) -> None:
    try:
        await client.async_request("DELETE", f"/api/v2/authorizations/{access}")
    except InfluxError as err:
        _LOGGER.warning("An InfluxDB token created for nothing stays: %s", err.key)


def _dialog(c: Connection) -> tuple[str, dict[str, Any]]:
    """The step of Home Assistant's dialog and what to enter there."""
    if c.api == "1":
        entered = {"url": c.url, "verify_ssl": c.verify_ssl, "database": c.database}
        if c.username:
            entered |= {"username": c.username, "password": c.password or ""}
        return "configure_v1", entered
    return "configure_v2", {
        "url": c.url,
        "verify_ssl": c.verify_ssl,
        "organization": c.org,
        "bucket": c.database,
        "token": c.token,
    }


async def _async_fill_dialog(hass: HomeAssistant, connection: Connection) -> None:
    """Fill in the dialog of the InfluxDB integration. A changed one stops here, said."""
    step, entered = _dialog(connection)
    flows = hass.config_entries.flow
    result = await flows.async_init(INFLUX_DOMAIN, context={"source": SOURCE_USER})
    try:
        if result["type"] is FlowResultType.MENU:
            result = await flows.async_configure(result["flow_id"], {"next_step_id": step})
        if result["type"] is FlowResultType.FORM and result.get("step_id") == step:
            result = await flows.async_configure(result["flow_id"], entered)
    except Exception as err:
        # its text could repeat what was entered
        _LOGGER.warning("Home Assistant's InfluxDB dialog failed: %s", type(err).__name__)
        raise InfluxError("dialog") from None
    finally:
        for flow in flows.async_progress_by_handler(INFLUX_DOMAIN):
            if flow["flow_id"] == result.get("flow_id"):
                flows.async_abort(flow["flow_id"])
    if result["type"] is not FlowResultType.CREATE_ENTRY:
        reason = (result.get("errors") or {}).get("base") or result.get("reason")
        _LOGGER.warning("Home Assistant's InfluxDB dialog did not accept it: %s", reason)
        raise InfluxError("dialog", str(reason or ""))


def _lines(c: Connection) -> str:
    """What to write into configuration.yaml where there is no dialog."""
    url = URL(c.url)
    lines: dict[str, Any] = {
        "api_version": int(c.api),
        "host": url.host,
        "port": url.port,
        "ssl": url.scheme == "https",
        "verify_ssl": c.verify_ssl,
    }
    if url.path != "/":
        lines["path"] = url.path
    if c.api == "1":
        lines["database"] = c.database
        if c.username:
            lines |= {"username": c.username, "password": c.password}
    else:
        lines |= {"organization": c.org, "bucket": c.database, "token": c.token}
    return yaml.safe_dump({INFLUX_DOMAIN: lines}, sort_keys=False)
