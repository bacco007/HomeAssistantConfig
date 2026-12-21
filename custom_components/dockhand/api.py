import logging
from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from typing import Any, NoReturn
from urllib.parse import quote

from aiohttp import ClientResponse, ClientSession, ClientTimeout

_LOGGER = logging.getLogger(__name__)


def _q(value: Any) -> str:
    """URL-encode a value before interpolating it into a path or query
    string. Every identifier this client builds URLs from (env_id,
    container_id, stack_name, ...) ultimately comes from Dockhand's own
    API responses, not directly from user input — but defense in depth
    matters here specifically: if a Dockhand release were ever compromised,
    a malicious response could return a crafted identifier (e.g. containing
    `&` or `?`) specifically to inject extra query parameters into the next
    request this integration makes back to it. quote() with safe="" encodes
    everything including "/", appropriate since every value passed through
    here is meant to be one path segment or one query value, never a
    sub-path. Applied even to values that are normally plain integers
    (env_id, job_id, ...) — cheap, and doesn't assume Dockhand's API can
    never change a field's type."""
    return quote(str(value), safe="")


def _raise_failure(message: object) -> NoReturn:
    """Raise Dockhand's own reason for a failed action, if it gave one."""
    if message:
        raise DockhandError(str(message))
    raise DockhandFailedError


# Set by Dockhand on a list it answered empty because Docker was unreachable.
ENV_ERROR_HEADER = "X-Dockhand-Env-Error"


class DockhandError(Exception):
    """Base class for Dockhand API errors."""


class DockhandNotFoundError(DockhandError):
    """404 — the route (or the thing it names) doesn't exist. Used to
    feature-detect endpoints an older Dockhand doesn't have yet."""


class DockhandPermissionError(DockhandError):
    """403 — the token's Dockhand user lacks a permission the route needs.
    Only Dockhand Enterprise roles can cause this; in the free edition every
    authenticated user may do everything."""


class DockhandUnexpectedResponseError(DockhandError):
    """Dockhand answered, but not in the shape this integration expects:
    usually a Dockhand version that changed the route."""


class DockhandEnvUnreachableError(DockhandError):
    """Dockhand answered for an environment whose Docker it couldn't reach.
    Its container, stack and image lists answer 200 with `[]` then, marked
    by an `X-Dockhand-Env-Error: unreachable` header (1.0.61+); the empty
    list says nothing about what the environment holds."""


class DockhandFailedError(DockhandError):
    """Dockhand reported that an action failed without saying why."""


class DockhandAuthError(DockhandError):
    """Authentication failed — 401 received.

    With token auth this means the token is invalid or revoked.
    With no-auth installs it means authentication was re-enabled in Dockhand.
    """


async def _not_json(
    resp: ClientResponse, method: str, path: str
) -> DockhandUnexpectedResponseError:
    """The error for a successful answer that isn't JSON: almost always an
    address that isn't Dockhand's API, such as Home Assistant's own page for
    an app (`/app/...`) or a reverse proxy's login page. The start of the
    body goes to the debug log, so a report can show what answered."""
    content_type = resp.headers.get("Content-Type", "") if resp.headers else ""
    try:
        body = await resp.text()
    except Exception:  # noqa: BLE001 - only for the log line
        body = ""
    _LOGGER.debug(
        "Dockhand: %s %s answered HTTP %s (%s), not JSON: %r",
        method,
        path,
        resp.status,
        content_type or "no content type",
        body[:300],
    )
    what = "a web page" if "html" in content_type.lower() else "something"
    return DockhandUnexpectedResponseError(
        f"{path} answered with {what} that isn't Dockhand's API "
        f"(HTTP {resp.status}, {content_type or 'no content type'}): "
        "check that the API URL is Dockhand's own address"
    )


def _describe(value: Any) -> str:
    """What came back instead of the expected list or object, for errors."""
    if isinstance(value, dict):
        error = value.get("error") or value.get("message")
        if isinstance(error, str) and error:
            return f"Dockhand said: {error[:200]}"
        keys = ", ".join(sorted(map(str, value))[:5])
        return f"an object with {keys or 'no keys'}"
    if value is None:
        return "nothing"
    return f"{type(value).__name__} {str(value)[:100]!r}"


class DockhandClient:
    """Client for interacting with the Dockhand API.

    Authentication is handled via an optional Bearer token (dh_...).
    When no token is stored the client sends unauthenticated requests,
    which works when Dockhand authentication is disabled.
    """

    def __init__(self, session: ClientSession, config: Mapping[str, Any]) -> None:
        self._session = session
        self._api_url = config.get("api_url", "").rstrip("/")
        self._api_token: str | None = config.get("api_token")

    # ------------------------------------------------------------------ #
    # Internal helper
    # ------------------------------------------------------------------ #

    def _headers(self, accept: str) -> dict[str, str]:
        headers = {"Accept": accept}
        if self._api_token:
            headers["Authorization"] = f"Bearer {self._api_token}"
        return headers

    @staticmethod
    async def _raise_for_status(resp: ClientResponse, method: str, path: str) -> None:
        if resp.status == 401:
            body_text = ""
            try:
                body_text = await resp.text()
            except Exception:
                # Only for the log line; the 401 is raised either way.
                pass
            _LOGGER.warning(
                "Dockhand: 401 Unauthorized on %s %s%s",
                method,
                path,
                f" — response body: {body_text[:300]}" if body_text else "",
            )
            raise DockhandAuthError("Unauthorized — token invalid or revoked")
        if resp.status >= 400:
            text = await resp.text()
            if resp.status == 404:
                raise DockhandNotFoundError(f"HTTP 404: {text[:300]}")
            if resp.status == 403:
                raise DockhandPermissionError(f"HTTP 403: {text[:300]}")
            raise DockhandError(f"HTTP {resp.status}: {text}")

    async def _request(
        self, method: str, path: str, timeout_seconds: int = 30, **kwargs: Any
    ) -> Any:
        url = f"{self._api_url}{path}"
        headers = {**self._headers("application/json"), **kwargs.pop("headers", {})}
        timeout = ClientTimeout(total=timeout_seconds)
        async with self._session.request(
            method, url, headers=headers, timeout=timeout, **kwargs
        ) as resp:
            await self._raise_for_status(resp, method, path)
            if resp.headers.get(ENV_ERROR_HEADER) == "unreachable":
                raise DockhandEnvUnreachableError(
                    f"{path}: Docker in this environment is unreachable"
                )
            try:
                return await resp.json(content_type=None)
            except ValueError:
                raise await _not_json(resp, method, path) from None

    @asynccontextmanager
    async def async_open_activity_stream(self) -> AsyncIterator[ClientResponse]:
        """Dockhand's live activity feed (Server-Sent Events): container
        events and environment online/offline changes, with a heartbeat
        every 5 seconds. Needs the `activity: view` permission.

        No overall timeout, since the stream stays open; a 30-second read
        timeout notices a connection that died without closing, such as
        Dockhand's host losing power.
        """
        path = "/api/activity/events"
        timeout = ClientTimeout(total=None, sock_connect=10, sock_read=30)
        async with self._session.get(
            f"{self._api_url}{path}",
            headers=self._headers("text/event-stream"),
            timeout=timeout,
        ) as resp:
            await self._raise_for_status(resp, "GET", path)
            yield resp

    async def _get_list(self, path: str) -> list[dict[str, Any]]:
        """GET an endpoint whose response is a JSON array."""
        result = await self._request("GET", path)
        if not isinstance(result, list):
            raise DockhandUnexpectedResponseError(
                f"{path}: expected a list, got {_describe(result)}"
            )
        return result

    async def _get_dict(self, path: str) -> dict[str, Any]:
        """GET an endpoint whose response is a JSON object."""
        result = await self._request("GET", path)
        if not isinstance(result, dict):
            raise DockhandUnexpectedResponseError(
                f"{path}: expected an object, got {_describe(result)}"
            )
        return result

    # ------------------------------------------------------------------ #
    # Connectivity probe — used by config flow to detect auth state
    # ------------------------------------------------------------------ #

    async def async_probe(self) -> None:
        """Probe the server to verify connectivity and auth state.

        Raises DockhandAuthError on 401, DockhandError on other failures,
        or an aiohttp exception if the server is unreachable.

        Uses GET /api/host with no "env" query param: confirmed from
        source that this still runs through Dockhand's shared authorize()
        helper (so a bad token still 401s correctly, unlike GET /health,
        which has no auth check at all), and without "env" it returns a
        small, fixed-size payload describing Dockhand's own host process
        (hostname, platform, arch, cpu count, memory, uptime) —
        "environment": null, no per-environment or Docker data at all.
        Smaller and more constant than /api/schedules, which returns
        however many schedules the user happens to have configured.

        The answer must look like Dockhand's (a `hostname` and a `platform`),
        so an address that answers 200 with something else, such as Home
        Assistant's own page for a Dockhand app, isn't taken for Dockhand.
        """
        host = await self._get_dict("/api/host")
        if not isinstance(host.get("hostname"), str) or not isinstance(
            host.get("platform"), str
        ):
            raise DockhandUnexpectedResponseError(
                f"/api/host: not Dockhand's answer, got {_describe(host)}"
            )

    # ------------------------------------------------------------------ #
    # Read endpoints
    # ------------------------------------------------------------------ #

    async def async_get_dockhand_version(self) -> str | None:
        """The running Dockhand's version.

        Dockhand reports it nowhere else: its changelog is bundled with each
        build, newest release first, and needs no permission.
        """
        changelog = await self._get_list("/api/changelog")
        newest = changelog[0] if changelog else None
        version = newest.get("version") if isinstance(newest, dict) else None
        return version if isinstance(version, str) and version else None

    async def async_get_environments(self) -> list[dict[str, Any]]:
        return await self._get_list("/api/environments")

    async def async_get_dashboard_stats(self, env_id: int) -> dict[str, Any]:
        return await self._get_dict(f"/api/dashboard/stats?env={_q(env_id)}")

    async def async_get_all_dashboard_stats(self) -> list[dict[str, Any]]:
        """Fetch dashboard stats for all environments in a single call.

        GET /api/dashboard/stats (no env parameter)

        Returns a list of environment stat objects, each identical in shape
        to the single-env response, with an 'id' field for correlation.
        More efficient than N per-environment calls on each fast poll cycle.
        """
        result = await self._request("GET", "/api/dashboard/stats")
        return result if isinstance(result, list) else []

    async def async_get_vulnerabilities_count(self, env_id: int) -> dict[str, Any]:
        """Fetch the cached vulnerability-scan summary for an environment.

        GET /api/vulnerabilities/count?env=X

        Cheap and pre-aggregated server-side (Dockhand's own dashboard
        badge uses this same endpoint) — not a fresh scan trigger, just
        reads whatever Dockhand already has cached. Shape: {total,
        summary: {total, critical, high, medium, low, imagesScanned,
        totalImages}, options: {...}}. We only use `summary`.
        """
        return await self._get_dict(f"/api/vulnerabilities/count?env={_q(env_id)}")

    async def async_get_container_vulnerabilities(self, env_id: int) -> dict[str, Any]:
        """Fetch each scanned container's vulnerability counts.

        GET /api/vulnerabilities/count?env=X&groupBy=container

        Dockhand 1.0.59+ answers {groupBy, groups: [{id, name, image,
        critical, high, medium, low, total}]}, a container whose image was
        never scanned left out. An older Dockhand ignores groupBy and
        answers the summary, with no `groups`.
        """
        return await self._get_dict(
            f"/api/vulnerabilities/count?env={_q(env_id)}&groupBy=container"
        )

    async def async_get_recent_activity(
        self, env_id: int, limit: int = 10
    ) -> dict[str, Any]:
        """Fetch the most recent activity events for an environment.

        GET /api/activity?environmentId=X&limit=N

        Distinct from /api/activity/stats (today/total aggregate counts,
        already covered by async_get_all_dashboard_stats' events field) —
        this is the individual event list, param name confirmed from
        Dockhand's own +server.ts (environmentId, not env, unlike every
        other per-environment endpoint here).
        """
        return await self._get_dict(
            f"/api/activity?environmentId={_q(env_id)}&limit={_q(limit)}"
        )

    async def async_get_host_info(self, env_id: int) -> dict[str, Any]:
        """Fetch host/agent info for an environment.

        GET /api/host?env=X

        This is the only source for hawserVersion that's reliable for
        hawser-standard (port-bind) connections: it live-fetches the
        version from the agent on every call. For hawser-edge connections
        it falls back to the value Dockhand persisted at WebSocket
        connect time. /api/environments only ever has the persisted DB
        value, which hawser-standard connections never populate outside
        of a manual "Test Connection" click in the Dockhand UI.

        Returns keys including hostname, dockerVersion, uptime, and a
        nested "environment" object with hawserVersion.
        """
        result = await self._request("GET", f"/api/host?env={_q(env_id)}")
        return result if isinstance(result, dict) else {}

    async def async_get_container_stats(self, env_id: int) -> list[dict[str, Any]]:
        """Fetch resource stats for all running containers in an environment.

        GET /api/containers/stats?env=X

        Returns one entry per running container.  Stopped, exited, or created
        containers are absent from the response — callers should treat a missing
        entry as unavailable rather than zero.

        Response fields per container:
            id            str   — full container SHA256
            name          str   — container name (used as lookup key)
            cpuPercent    float — CPU usage as a percentage of host capacity
            memoryUsage   int   — effective memory in bytes (raw minus cache),
                                  matches Docker CLI 'docker stats' display
            memoryRaw     int   — total memory bytes before cache subtraction
            memoryCache   int   — page-cache bytes (memoryRaw - memoryUsage)
            memoryLimit   int   — configured limit, or host RAM when unconstrained
            memoryPercent float — memoryUsage / memoryLimit * 100
            networkRx     int   — cumulative bytes received (resets on restart)
            networkTx     int   — cumulative bytes transmitted (resets on restart)
            blockRead     int   — cumulative bytes read from block devices
            blockWrite    int   — cumulative bytes written to block devices
        """
        result = await self._request("GET", f"/api/containers/stats?env={_q(env_id)}")
        return result if isinstance(result, list) else []

    async def async_get_stack_stats(self, env_id: int) -> list[dict[str, Any]]:
        """Per-stack resource totals, computed by Dockhand itself.

        GET /api/stack-stats?env=X (Dockhand 1.0.52+; older versions answer
        404, raised as DockhandNotFoundError so callers can feature-detect).
        Needs stacks:view and containers:view.

        One entry per compose stack with at least one running, sampled
        container (stacks with none are omitted), sorted by name:
            name, cpuPercent, memoryUsage, networkRx, networkTx, blockRead,
            blockWrite — summed over the stack's running containers
            memoryLimit  — the LARGEST per-container limit, not a sum
            runningCount — how many containers were summed
        The same totals Dockhand's own Stacks page shows.
        """
        result = await self._request("GET", f"/api/stack-stats?env={_q(env_id)}")
        return result if isinstance(result, list) else []

    async def async_get_containers(self, env_id: int) -> list[dict[str, Any]]:
        return await self._get_list(f"/api/containers?env={_q(env_id)}")

    async def async_get_stacks(self, env_id: int) -> list[dict[str, Any]]:
        return await self._get_list(f"/api/stacks?env={_q(env_id)}")

    async def async_get_tags(self) -> Any:
        """Dockhand's tag catalogue (1.0.49+): {"tags": [{id, name, color}]}."""
        return await self._request("GET", "/api/tags")

    async def async_get_container_tags(self, env_id: int) -> Any:
        """Tags assigned to containers: {container name: [tag id]}."""
        return await self._request("GET", f"/api/container-tags?env={_q(env_id)}")

    async def async_get_stack_tags(self, env_id: int) -> Any:
        """Tags assigned to stacks: {stack name: [tag id]}."""
        return await self._request("GET", f"/api/stack-tags?env={_q(env_id)}")

    async def async_get_networks(self, env_id: int) -> list[dict[str, Any]]:
        return await self._get_list(f"/api/networks?env={_q(env_id)}")

    async def async_get_images(self, env_id: int) -> list[dict[str, Any]]:
        return await self._get_list(f"/api/images?env={_q(env_id)}")

    async def async_get_schedules(self) -> list[dict[str, Any]]:
        """Return all schedules (global, not per-environment). GET /api/schedules"""
        data = await self._request("GET", "/api/schedules")
        if isinstance(data, dict):
            schedules = data.get("schedules")
            return schedules if isinstance(schedules, list) else []
        return data if isinstance(data, list) else []

    async def async_get_volumes(self, env_id: int) -> list[dict[str, Any]]:
        """Return volumes for an environment. GET /api/volumes?env=X"""
        return await self._get_list(f"/api/volumes?env={_q(env_id)}")

    async def async_get_volume_sizes(self, env_id: int) -> dict[str, int]:
        """Each volume's size in bytes, by name, from Docker's `system df`.

        GET /api/system/disk?env=X returns {"diskUsage": <Docker's
        /system/df> | null}: null when Dockhand skips disk usage
        (SKIP_DF_COLLECTION) or the scan times out. Docker reports -1 for a
        size it didn't work out; those volumes are left out. Dockhand
        1.0.58 and later answer from the same 5-minute cache as the
        dashboard stats, so this starts no scan of its own.
        """
        data = await self._get_dict(f"/api/system/disk?env={_q(env_id)}")
        usage = data.get("diskUsage")
        volumes = usage.get("Volumes") if isinstance(usage, dict) else None
        sizes: dict[str, int] = {}
        for volume in volumes if isinstance(volumes, list) else []:
            if not isinstance(volume, dict):
                continue
            name = volume.get("Name")
            size = (volume.get("UsageData") or {}).get("Size")
            if isinstance(name, str) and isinstance(size, int) and size >= 0:
                sizes[name] = size
        return sizes

    # ------------------------------------------------------------------ #
    # Container actions
    # ------------------------------------------------------------------ #

    async def async_start_container(self, env_id: int, container_id: str) -> None:
        """Start a stopped container. POST /api/containers/[id]/start?env=X"""
        await self._request(
            "POST", f"/api/containers/{_q(container_id)}/start?env={_q(env_id)}"
        )

    async def async_stop_container(self, env_id: int, container_id: str) -> None:
        """Stop a running container. POST /api/containers/[id]/stop?env=X"""
        await self._request(
            "POST", f"/api/containers/{_q(container_id)}/stop?env={_q(env_id)}"
        )

    async def async_restart_container(self, env_id: int, container_id: str) -> None:
        """Restart a running container. POST /api/containers/[id]/restart?env=X"""
        await self._request(
            "POST", f"/api/containers/{_q(container_id)}/restart?env={_q(env_id)}"
        )

    async def async_pause_container(self, env_id: int, container_id: str) -> None:
        """POST /api/containers/{id}/pause — freeze its processes."""
        await self._request(
            "POST", f"/api/containers/{_q(container_id)}/pause?env={_q(env_id)}"
        )

    async def async_unpause_container(self, env_id: int, container_id: str) -> None:
        """POST /api/containers/{id}/unpause."""
        await self._request(
            "POST", f"/api/containers/{_q(container_id)}/unpause?env={_q(env_id)}"
        )

    async def async_recreate_container(
        self,
        env_id: int,
        container_id: str,
        *,
        name: str,
        image: str,
        pull: bool,
        start: bool,
    ) -> dict[str, Any]:
        """POST /api/containers/{id}/update with no changed options: Dockhand
        recreates the container from its current configuration, pulling the
        image first when `pull` is set (the image is only read for that)."""
        result = await self._request(
            "POST",
            f"/api/containers/{_q(container_id)}/update?env={_q(env_id)}",
            timeout_seconds=600,
            json={
                "name": name,
                "image": image,
                "repullImage": pull,
                "startAfterUpdate": start,
            },
        )
        return result if isinstance(result, dict) else {}

    async def async_prune(
        self,
        env_id: int,
        resource: str,
        *,
        all_images: bool = False,
        all_build_cache: bool = False,
    ) -> dict[str, Any]:
        """POST /api/prune/{resource} for one environment, where resource is
        containers (stopped ones), images, volumes, networks or build_cache
        (Dockhand 1.0.60+, at /api/prune/build-cache). Returns Docker's
        prune report. Images and build cache default to dangling ones only."""
        query = f"env={_q(env_id)}"
        if resource == "images":
            query += f"&dangling={'false' if all_images else 'true'}"
        if resource == "build_cache":
            query += f"&all={'true' if all_build_cache else 'false'}"
        path = resource.replace("_", "-")
        result = await self._request(
            "POST", f"/api/prune/{_q(path)}?{query}", timeout_seconds=600
        )
        if not isinstance(result, dict):
            raise DockhandUnexpectedResponseError(f"prune {resource}")
        if not result.get("success", False):
            _raise_failure(result.get("error"))
        report = result.get("result")
        return report if isinstance(report, dict) else {}

    async def async_run_schedule(self, sched_type: str, sched_id: int) -> None:
        """POST /api/schedules/{type}/{id}/run — one run now, outside its
        schedule."""
        result = await self._request(
            "POST",
            f"/api/schedules/{_q(sched_type)}/{_q(sched_id)}/run",
            timeout_seconds=300,
        )
        if isinstance(result, dict) and result.get("success") is False:
            _raise_failure(result.get("message"))

    async def async_toggle_schedule(
        self, sched_type: str, sched_id: int, *, system: bool = False
    ) -> bool:
        """Flip a schedule between enabled and paused; returns the new state.
        Dockhand only offers a toggle, not a set."""
        path = (
            f"/api/schedules/system/{_q(sched_id)}/toggle"
            if system
            else f"/api/schedules/{_q(sched_type)}/{_q(sched_id)}/toggle"
        )
        result = await self._request("POST", path)
        enabled = result.get("enabled") if isinstance(result, dict) else None
        if not isinstance(enabled, bool):
            raise DockhandUnexpectedResponseError("schedule toggle")
        return enabled

    async def async_update_container_runtime(
        self, env_id: int, container_id: str, updates: dict[str, Any]
    ) -> dict[str, Any]:
        """Apply in-place runtime property changes without recreating the container.

        POST /api/containers/{id}/update-runtime?env=X
        Body: only fields from Dockhand's IN_PLACE_UPDATE_FIELDS allow-list
        (e.g. "Memory", "NanoCpus", "PidsLimit", "RestartPolicy") — anything
        else is silently dropped server-side.

        Returns {"success": True, "warnings": [...]} on success (warnings
        are Docker Engine's own ContainerUpdate warnings, e.g. cgroup
        capability notices — not necessarily failures), or raises
        DockhandError on a non-2xx response via _request.

        Unlike a recreate-based update, Docker applies these changes to a
        live container's cgroup immediately. In particular, lowering
        Memory below the container's current usage is NOT validated or
        rejected by Docker — the new limit is enforced by the kernel right
        away, which can trigger an OOM-kill of the container's processes.
        Callers are responsible for any pre-check or rollback behavior;
        this method only performs the API call.
        """
        result = await self._request(
            "POST",
            f"/api/containers/{_q(container_id)}/update-runtime?env={_q(env_id)}",
            json=updates,
        )
        return result if isinstance(result, dict) else {}

    async def async_check_container_updates(self, env_id: int) -> list[dict[str, Any]]:
        """Check for available image updates for all containers in an environment.

        POST /api/containers/check-updates?env=X

        Sending Accept: application/json (set by _request default) causes
        Dockhand to run the registry check synchronously and return results
        directly rather than a job-ID reference for async polling.

        Response shape (confirmed fields):
          containerId     str        — Docker container ID
          containerName   str        — Container name
          imageName       str        — Full image reference
          hasUpdate       bool       — True when a newer digest is available
          currentDigest   str        — Current image digest.
                                       Format: "image@sha256:<hex>"
          newDigest       str        — New image digest.
                                       Format: "sha256:<hex>".
                                       Only present when hasUpdate=True.
          systemContainer str | None — Non-null for Dockhand infrastructure containers
                                       (e.g. "hawser"). These cannot be updated via
                                       batch-update even when hasUpdate=True.
          updateDisabled  bool       — True when dockhand.update=false label is set
          newerVersion    dict|None  — A newer version tag (advisory; see update.py)
          pinnedToDigest  bool       — Dockhand 1.0.54+: the image is pinned to a
                                       digest whose tag has moved on (advisory;
                                       returned here with hasUpdate False)
          releaseAgeRemainingHours int | None — Dockhand 1.0.52+: hours an
                                       update is held for the minimum image age
                                       (hasUpdate False meanwhile)
        """
        # Well above the default 30 s: a real registry check across every
        # container can take a minute or more, and this synchronous POST
        # has no job id to poll, so giving up early loses the result while
        # the check carries on in Dockhand.
        data = await self._request(
            "POST",
            f"/api/containers/check-updates?env={_q(env_id)}",
            timeout_seconds=180,
        )
        results = data.get("results") if isinstance(data, dict) else data
        if not isinstance(results, list):
            return []
        # Dockhand 1.0.54+ reports a moved digest behind a digest-pinned image
        # (repo:tag@sha256:...) as hasUpdate plus pinnedToDigest. Pulling that
        # reference returns the pinned image again, so it's nothing Install
        # can apply: changing the pin in the compose file is. Its cached row
        # for it records hasImageUpdate false, so hasUpdate is cleared here
        # to match; pinnedToDigest stays and is shown as advisory instead.
        checked_at = datetime.now(UTC).isoformat()
        return [
            {
                **item,
                # When releaseAgeRemainingHours was worked out (see
                # helpers._update_held_hours); the reply doesn't say.
                "checkedAt": checked_at,
                **({"hasUpdate": False} if item.get("pinnedToDigest") else {}),
            }
            if isinstance(item, dict)
            else item
            for item in results
        ]

    async def async_check_self_update(self) -> dict[str, Any]:
        """Ask Dockhand whether a newer release of Dockhand itself exists.

        GET /api/self-update/check (admin only)

        Fields used: updateAvailable, latestVersion (only for a version-tagged
        image, and only when newer), currentImage, newImage, containerName.
        Dockhand inspects its own container through its local Docker socket,
        DOCKER_HOST, or a socket/direct environment that hosts it; without
        one of those it answers updateAvailable false with an `error`.
        """
        result = await self._request("GET", "/api/self-update/check")
        return result if isinstance(result, dict) else {}

    async def async_get_pending_updates(self, env_id: int) -> list[dict[str, Any]]:
        """Read Dockhand's own cached update-check results — no registry query.

        GET /api/containers/pending-updates?env=X

        A pure DB read: Dockhand's own scheduled update-check job (if the
        user has one configured, on whatever cron they chose) writes a row
        here for each container it found an update for, and removes it once
        resolved. This does not trigger a registry query itself — that's
        the whole point, it's cheap enough to poll frequently.

        Response shape (confirmed fields, per item):
          containerId    str          — Docker container ID
          containerName  str          — Container name
          currentImage   str          — Image reference at the time
                                        Dockhand's check found the update
                                        (no digest — this endpoint doesn't
                                        carry one, only check-updates does)
          checkedAt      str          — ISO timestamp of Dockhand's own check
          hasImageUpdate bool         — True when a real, actionable digest
                                        update was found (same concept
                                        check-updates calls hasUpdate)
          newerVersion   dict | None  — Semver "newer version tag"
                                        suggestion, same shape as
                                        check-updates' own newerVersion
                                        field ({tag, bump, skipped, ...}),
                                        or None

        Returns an empty list if the user hasn't configured update-check
        in Dockhand for this environment — that's a normal, expected state,
        not an error.

        IMPORTANT: hasImageUpdate and newerVersion are per-row, independent
        signals — Dockhand's scheduled update-check job
        (env-update-check.ts, runEnvUpdateCheckJob) persists a row here for
        the UNION of (a) containers with an actionable digest update
        (hasImageUpdate=True) and (b) containers with ONLY a semver
        newerVersion suggestion and no actionable update
        (hasImageUpdate=False, newerVersion still populated). A row
        existing in this list does NOT by itself mean "actionable" — check
        hasImageUpdate. See coordinator.py's DockhandFastCoordinator
        docstring for how this integration derives its own
        pending_update_container_ids (actionable subset only) vs.
        pending_update_details (every row) from this response, and why.

        Pending-updates is the RICHER of the two related endpoints, not a
        thinner duplicate at risk of deprecation.
        GET /api/containers/check-updates (on the same route file as Tier
        2's own POST) is a separate, much thinner cached read —
        {containerId, containerName, currentImage, checkedAt} only, no
        hasImageUpdate/newerVersion at all — confirmed from
        src/routes/api/containers/check-updates/+server.ts. Do not confuse
        the two, and do not switch this method to that route.
        """
        data = await self._request(
            "GET", f"/api/containers/pending-updates?env={_q(env_id)}"
        )
        results = data.get("pendingUpdates") if isinstance(data, dict) else None
        return results if isinstance(results, list) else []

    async def async_get_container_inspect(
        self, env_id: int, container_id: str
    ) -> dict[str, Any]:
        """Fetch full Docker inspect data for a single container.

        GET /api/containers/{id}/inspect?env=X

        This is the only source for a container's current resource limits
        (HostConfig.Memory, .NanoCpus, .PidsLimit, .RestartPolicy.Name) —
        the containers list endpoint doesn't expose them. Used to populate
        the current value of runtime-control number/select entities.
        Unlike most of our polling, this is a per-container call with real
        cost at scale, which is why runtime controls are opt-in
        (CONF_ENABLE_RUNTIME_CONTROLS) and fetched on the slow (600s)
        coordinator rather than the fast one.
        """
        result = await self._request(
            "GET", f"/api/containers/{_q(container_id)}/inspect?env={_q(env_id)}"
        )
        return result if isinstance(result, dict) else {}

    async def async_get_update_check_settings(self, env_id: int) -> dict[str, Any]:
        """Fetch an environment's configured update-check settings.

        GET /api/environments/{id}/update-check

        Returns {"enabled", "cron", "autoUpdate", "vulnerabilityCriteria"}.
        vulnerabilityCriteria is one of "never", "any", "critical_high",
        "critical", "more_than_current" and controls whether
        batch-update-stream BLOCKS an update on scan findings (scanning
        itself is controlled separately, by whether a scanner is
        configured at all). Not exposed on /api/environments or
        /api/dashboard/stats, hence the dedicated call.
        """
        result = await self._request(
            "GET", f"/api/environments/{_q(env_id)}/update-check"
        )
        settings = result.get("settings") if isinstance(result, dict) else None
        return settings if isinstance(settings, dict) else {}

    async def async_set_update_check_settings(
        self, env_id: int, settings: dict[str, Any]
    ) -> None:
        """Save an environment's update-check settings.

        POST /api/environments/{id}/update-check replaces every field it
        knows (a missing one goes back to Dockhand's default), so callers
        send the current settings with their change.
        """
        body = {
            key: settings[key]
            for key in ("enabled", "cron", "autoUpdate", "vulnerabilityCriteria")
            if key in settings
        }
        await self._request(
            "POST", f"/api/environments/{_q(env_id)}/update-check", json=body
        )

    async def async_update_environment(self, env_id: int, **fields: Any) -> None:
        """Change some of an environment's own settings (collectActivity,
        collectMetrics): PUT /api/environments/{id} changes only the fields
        sent."""
        await self._request("PUT", f"/api/environments/{_q(env_id)}", json=fields)

    async def async_get_image_prune_settings(self, env_id: int) -> dict[str, Any]:
        """GET /api/environments/{id}/image-prune: {enabled, cronExpression,
        pruneMode ("dangling" | "all")}."""
        result = await self._request(
            "GET", f"/api/environments/{_q(env_id)}/image-prune"
        )
        settings = result.get("settings") if isinstance(result, dict) else None
        return settings if isinstance(settings, dict) else {}

    async def async_set_image_prune_settings(
        self, env_id: int, settings: dict[str, Any]
    ) -> None:
        """POST /api/environments/{id}/image-prune; like update-check, it
        replaces every field, so callers send the current ones too."""
        body = {
            key: settings[key]
            for key in ("enabled", "cronExpression", "pruneMode")
            if key in settings
        }
        await self._request(
            "POST", f"/api/environments/{_q(env_id)}/image-prune", json=body
        )

    async def async_get_build_cache_prune_settings(self, env_id: int) -> dict[str, Any]:
        """GET /api/environments/{id}/build-cache-prune (Dockhand 1.0.60+):
        {enabled, cronExpression, pruneMode ("dangling" | "all"), until,
        reservedSpace}. Older Dockhand answers 404, which leaves the build
        cache settings unread and their entities uncreated."""
        result = await self._request(
            "GET", f"/api/environments/{_q(env_id)}/build-cache-prune"
        )
        settings = result.get("settings") if isinstance(result, dict) else None
        return settings if isinstance(settings, dict) else {}

    async def async_set_build_cache_prune_settings(
        self, env_id: int, settings: dict[str, Any]
    ) -> None:
        """POST /api/environments/{id}/build-cache-prune; it replaces every
        field (an absent `until` or `reservedSpace` is cleared), so callers
        send the current ones too."""
        body = {
            key: settings[key]
            for key in (
                "enabled",
                "cronExpression",
                "pruneMode",
                "until",
                "reservedSpace",
            )
            if key in settings
        }
        await self._request(
            "POST", f"/api/environments/{_q(env_id)}/build-cache-prune", json=body
        )

    async def async_get_scanner_setting(self, env_id: int | None) -> str | None:
        """The vulnerability scanner ("none", "grype", "trivy", "both") for
        an environment, which falls back to Dockhand's default, or with no
        `env_id` that default itself. GET /api/settings/scanner without its
        Docker checks (settingsOnly)."""
        query = f"env={_q(env_id)}&" if env_id is not None else ""
        result = await self._request(
            "GET", f"/api/settings/scanner?{query}settingsOnly=true"
        )
        settings = result.get("settings") if isinstance(result, dict) else None
        scanner = settings.get("scanner") if isinstance(settings, dict) else None
        return scanner if isinstance(scanner, str) else None

    async def async_set_scanner(self, env_id: int | None, scanner: str) -> None:
        """POST /api/settings/scanner: an environment's scanner, or with no
        `env_id` Dockhand's default. Fields left out keep their values."""
        body: dict[str, Any] = {"scanner": scanner}
        if env_id is not None:
            body["envId"] = env_id
        await self._request("POST", "/api/settings/scanner", json=body)

    async def async_get_event_collection(self) -> dict[str, Any] | None:
        """How Dockhand collects Docker's events: {"mode": "stream" | "poll",
        "interval": seconds between polls}, from GET /api/settings/general.
        None without the permission to view settings, which leaves them out."""
        result = await self._request("GET", "/api/settings/general")
        mode = result.get("eventCollectionMode") if isinstance(result, dict) else None
        if mode not in ("stream", "poll"):
            return None
        interval = result.get("eventPollInterval")
        return {
            "mode": mode,
            "interval": interval // 1000 if isinstance(interval, int) else None,
        }

    async def async_set_event_collection_mode(self, mode: str) -> None:
        """POST /api/settings/general with only the event collection mode;
        the settings left out keep their values."""
        await self._request(
            "POST", "/api/settings/general", json={"eventCollectionMode": mode}
        )

    async def async_set_event_poll_interval(self, seconds: int) -> None:
        """POST /api/settings/general with only the event poll interval."""
        await self._request(
            "POST",
            "/api/settings/general",
            json={"eventPollInterval": seconds * 1000},
        )

    async def async_get_version_notes(
        self, env_id: int, container_id: str, versions: list[str]
    ) -> dict[str, Any]:
        """Fetch release notes for a semver-detected newer version tag, or
        (with an empty `versions` list) just a best-available changelog
        link with no specific target version.

        GET /api/containers/{id}/version-notes?env=X&versions=a,b,c

        Two call shapes, both confirmed against
        src/routes/api/containers/[id]/version-notes/+server.ts:

          versions=[skipped tag(s), ..., target tag] — the normal case,
          after a check-updates/pending-updates response carried a
          newerVersion field (itself only present on Dockhand 1.0.43+,
          with the global "newer version tag" setting enabled, for
          pinned-version images). Should be newerVersion["skipped"] as-is:
          Dockhand orders it oldest -> newest with the target tag last,
          and its route relies on that position (the last entry is what a
          dockhand.changelog.url {{version}} template resolves against) —
          sending anything else loses that.

          versions=[] (empty list) — no specific version target (e.g.
          there's a pending/actionable update but no semver newerVersion
          suggestion for it). Confirmed from source: the route's own
          `.split(',').filter(Boolean)` on an empty `versions` query
          param parses to an empty array either way, so passing versions=
          explicitly and omitting the param entirely behave identically —
          `",".join([])` below naturally produces the former. With no
          wanted versions, Dockhand's own resolveAndFetchReleaseNotes()
          short-circuits (zero extra network calls) but
          resolveChangelogUrl() still runs unconditionally, so a
          "CONFIDENT" source (an org.opencontainers.image.source label
          pointing at GitHub/Gitea/Forgejo, or a ghcr.io/<owner>/<repo>
          image name) still yields a real changelogUrl in the response —
          `notes` will just be empty. A "GUESSED"/unconfident source
          correctly yields no changelogUrl in this case, same as the
          normal call shape. This is the right way to get "best available
          changelog link Dockhand can confidently resolve" when there's no
          specific version to target — no client-side scraping fallback
          needed.

        Response shape (confirmed fields):
          changelogUrl str | None
          source       str | None  — resolved forge slug, e.g. "owner/repo"
          rateLimited  bool        — True if the forge (usually
                                      unauthenticated GitHub) refused
                                      further requests
          notes        list[dict]  — {version, name, githubTag, body,
                                      publishedAt, url} per matched version
        """
        result = await self._request(
            "GET",
            f"/api/containers/{_q(container_id)}/version-notes"
            f"?env={_q(env_id)}&versions={_q(','.join(versions))}",
        )
        return result if isinstance(result, dict) else {}

    async def async_start_batch_update_stream(
        self,
        env_id: int,
        container_ids: list[str],
        vulnerability_criteria: str | None = None,
    ) -> str:
        """Start a pull-and-recreate update with vulnerability scanning.

        POST /api/containers/batch-update-stream?env=X
        Body: {"containerIds": [...], "vulnerabilityCriteria": "..."}

        Unlike batch-update, this scans the pulled image (if a scanner is
        configured on the environment) and blocks the update if findings
        exceed vulnerability_criteria. Returns immediately with a job ID;
        progress and the final result are retrieved via repeated calls to
        async_get_job(), not a held-open connection — this is Dockhand's
        job pattern (POST starts work in the background, GET
        /api/jobs/{id} polls it), not raw SSE.

        vulnerability_criteria defaults to "never" (Dockhand's own
        default: scan if a scanner is configured, but never block) when
        not provided. Callers should fetch the environment's actual
        configured value via async_get_update_check_settings() first, or
        updates will silently ignore the user's configured blocking
        policy.
        """
        body: dict[str, Any] = {"containerIds": container_ids}
        if vulnerability_criteria:
            body["vulnerabilityCriteria"] = vulnerability_criteria
        result = await self._request(
            "POST",
            f"/api/containers/batch-update-stream?env={_q(env_id)}",
            json=body,
        )
        job_id = result.get("jobId") if isinstance(result, dict) else None
        if not job_id:
            raise DockhandUnexpectedResponseError("batch-update-stream: no job ID")
        return str(job_id)

    async def async_get_job(self, job_id: str) -> dict[str, Any]:
        """Poll a background job started by e.g. batch-update-stream.

        GET /api/jobs/{id}

        Returns {"id", "status": "running"|"done"|"error", "lines": [...],
        "result"}. Every call returns the full accumulated "lines" array
        (the caller tracks how much it has already processed) — this is
        Dockhand's own polling contract, not ours. Jobs are pruned from
        Dockhand's memory 10 minutes after they stop running, so callers
        should not expect to poll a completed job indefinitely.
        """
        result = await self._request("GET", f"/api/jobs/{_q(job_id)}")
        return result if isinstance(result, dict) else {}

    # ------------------------------------------------------------------ #
    # Stack actions
    #
    # Stack endpoints support long-running operations. Sending
    # Accept: application/json (set by _request's default) causes Dockhand
    # to run the operation synchronously and return a single JSON result
    # rather than a job-ID reference for async polling. This ensures our
    # switch/button entities surface real success or failure.
    # ------------------------------------------------------------------ #

    async def async_start_stack(self, env_id: int, stack_name: str) -> None:
        """Start a stopped stack. POST /api/stacks/[name]/start?env=X"""
        await self._request(
            "POST", f"/api/stacks/{_q(stack_name)}/start?env={_q(env_id)}"
        )

    async def async_stop_stack(self, env_id: int, stack_name: str) -> None:
        """Stop a running stack. POST /api/stacks/[name]/stop?env=X"""
        await self._request(
            "POST", f"/api/stacks/{_q(stack_name)}/stop?env={_q(env_id)}"
        )

    async def async_restart_stack(self, env_id: int, stack_name: str) -> None:
        """Restart a running stack. POST /api/stacks/[name]/restart?env=X"""
        await self._request(
            "POST", f"/api/stacks/{_q(stack_name)}/restart?env={_q(env_id)}"
        )

    # ------------------------------------------------------------------ #
    # Git stacks
    # ------------------------------------------------------------------ #

    async def async_get_git_stacks(self, env_id: int) -> list[dict[str, Any]]:
        """List git-tracked stacks for an environment. GET /api/git/stacks?env=X

        Includes lastSync, lastCommit, syncStatus ('pending'|'syncing'|
        'synced'|'error'), syncError, autoUpdate, webhookEnabled — none of
        which are present on the plain /api/stacks list.
        """
        result = await self._request("GET", f"/api/git/stacks?env={_q(env_id)}")
        return result if isinstance(result, list) else []

    async def async_deploy_git_stack(self, git_stack_id: int) -> dict[str, Any]:
        """Pull latest and redeploy the stack.

        POST /api/git/stacks/{id}/deploy — Dockhand normally streams this
        as a job, but sending Accept: application/json (our _request
        default) makes it return a single synchronous JSON result instead,
        the same backward-compat path our other stack actions rely on.
        """
        result = await self._request(
            "POST", f"/api/git/stacks/{_q(git_stack_id)}/deploy", timeout_seconds=300
        )
        return result if isinstance(result, dict) else {}

    async def async_deploy_stack(self, env_id: int, stack_name: str) -> dict[str, Any]:
        """Redeploy an internal (non-git) stack, matching Dockhand's own
        Redeploy popover's default checkbox state exactly — confirmed
        from its frontend source (RedeployPopover.svelte): pull=true,
        build=false, forceRecreate=false when a user opens the popover
        and clicks Deploy without touching any checkbox. Deliberately
        mirrors this rather than choosing our own defaults, so a press
        here behaves the same as the equivalent action in Dockhand's own
        UI — pulls the latest image for each service, but only recreates
        containers Compose's own diffing decides actually changed (e.g.
        a new image digest), not everything unconditionally.

        POST /api/stacks/{name}/deploy?env=X. Same synchronous-JSON-via-
        Accept-header pattern as async_deploy_git_stack. Requires
        Dockhand to have this stack's compose file location configured —
        for a stack it only ever discovered from running containers
        (sourceType absent/'external'), this returns HTTP 200 with
        {"success": false, "error": "..."} rather than an HTTP error, so
        callers must check the "success" key rather than relying on
        _request() raising.
        """
        result = await self._request(
            "POST",
            f"/api/stacks/{_q(stack_name)}/deploy?env={_q(env_id)}",
            json={"pull": True, "build": False, "forceRecreate": False},
            timeout_seconds=300,
        )
        return result if isinstance(result, dict) else {}

    async def async_update_git_stack(
        self, git_stack_id: int, updates: dict[str, Any]
    ) -> dict[str, Any]:
        """Partial update of a git stack's own settings (e.g. autoUpdate).

        PUT /api/git/stacks/{id} — only send the fields being changed;
        Dockhand's handler passes them straight to a partial DB update, so
        omitted fields are left alone rather than cleared.
        """
        result = await self._request(
            "PUT", f"/api/git/stacks/{_q(git_stack_id)}", json=updates
        )
        return result if isinstance(result, dict) else {}

    # ------------------------------------------------------------------ #
    # Container auto-update (Dockhand's own scheduled update feature —
    # distinct from our update entity, which is a manual/HA-triggered
    # pull-and-recreate. This toggles Dockhand's own cron-based check.)
    # ------------------------------------------------------------------ #

    async def async_get_auto_update_settings(self, env_id: int) -> dict[str, dict]:
        """Batch fetch: map of containerName -> auto-update settings.

        GET /api/auto-update?env=X

        Only contains entries for containers with auto-update currently
        enabled — a container absent from this map has it disabled.
        Persisted by Dockhand keyed on (environmentId, containerName), not
        container ID, so it survives container recreation (image updates,
        stack redeploys) the same way our own entity unique_ids do.
        """
        result = await self._request("GET", f"/api/auto-update?env={_q(env_id)}")
        return result if isinstance(result, dict) else {}

    async def async_set_container_auto_update(
        self, env_id: int, container_name: str, enabled: bool
    ) -> dict[str, Any]:
        """Enable/disable Dockhand's scheduled auto-update for one container.

        POST /api/auto-update/{containerName}?env=X
        Body: {"enabled": bool, ...defaults}. Sending enabled=false is a
        hard delete of the setting server-side, matching Dockhand's own
        semantics for "turned off".
        """
        body: dict[str, Any] = {"enabled": enabled}
        if enabled:
            # Server-side defaults if we're turning it on for the first
            # time — matches what Dockhand's own GET returns for a
            # container with no existing setting.
            body["cronExpression"] = "0 3 * * *"
            body["vulnerabilityCriteria"] = "never"
        result = await self._request(
            "POST",
            f"/api/auto-update/{_q(container_name)}?env={_q(env_id)}",
            json=body,
        )
        return result if isinstance(result, dict) else {}
