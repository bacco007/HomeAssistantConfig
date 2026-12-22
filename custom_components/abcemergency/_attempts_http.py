"""Opt-in HTTP access to private warning attempts. No routes are registered on import."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from http import HTTPStatus
from typing import TypedDict

from aiohttp import hdrs, web
from aiohttp.web_protocol import RequestPayloadError
from homeassistant.auth.models import User
from homeassistant.components.http.const import KEY_HASS_REFRESH_TOKEN_ID, KEY_HASS_USER
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.http import KEY_AUTHENTICATED, HomeAssistantView, request_handler_factory
from yarl import URL

from ._attempts import Attempts

_MAX_BODY = 256
_HANDLE = re.compile(r"[a-zA-Z0-9_-]{43}")
_HEADERS = {hdrs.CACHE_CONTROL: "private, no-store", "Referrer-Policy": "no-referrer"}


class _OutstandingRow(TypedDict):
    warning_ref: str
    revision: int
    handle: str


def _error(status: HTTPStatus, code: str) -> web.Response:
    return web.json_response({"error": code}, status=status, headers=_HEADERS)


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError
    return result


async def _read_object(request: web.Request) -> dict[str, object] | None:
    if (
        request.content_type != "application/json"
        or hdrs.CONTENT_ENCODING in request.headers
        or (request.content_length or 0) > _MAX_BODY
    ):
        return None
    body = bytearray()
    try:
        async for chunk in request.content.iter_chunked(_MAX_BODY):
            if len(body) + len(chunk) > _MAX_BODY:
                return None
            body.extend(chunk)
        value: object = json.loads(body.decode("utf-8"), object_pairs_hook=_unique_object)
    except (ValueError, RequestPayloadError, OSError):
        return None
    return value if isinstance(value, dict) else None


def _same_origin(request: web.Request) -> bool:
    if (
        request.headers.get("Sec-Fetch-Site") not in (None, "same-origin")
        or request.headers.get("Sec-Fetch-Mode") == "navigate"
    ):
        return False
    origins = request.headers.getall(hdrs.ORIGIN, [])
    if not origins:
        return True  # Non-browser bearer clients need not send Origin.
    try:
        origin = str(URL.build(scheme=request.scheme, authority=request.host).origin())
    except ValueError:
        return False
    return origins == [origin]


class _AttemptsView(HomeAssistantView):
    def __init__(self, action: str, resolve: Callable[[str, str], Attempts | None]) -> None:
        self.url = f"/api/abcemergency/attempts/{action}"
        self.name = f"api:abcemergency:attempts:{action}"
        self._listing = action == "list"
        self._resolve = resolve

    def register(
        self, hass: HomeAssistant, app: web.Application, router: web.UrlDispatcher
    ) -> None:
        """Keep these views out of even site-configured CORS and preflight."""
        assert self.url is not None
        router.add_post(self.url, request_handler_factory(hass, self, self.post))

    async def post(self, request: web.Request) -> web.Response:
        """Accept strict JSON; only the HA middleware can supply the principal."""
        if request.rel_url.raw_query_string:
            return _error(HTTPStatus.BAD_REQUEST, "invalid_request")
        user: object = request.get(KEY_HASS_USER)
        session_id: object = request.get(KEY_HASS_REFRESH_TOKEN_ID)
        auth = request.headers.getall(hdrs.AUTHORIZATION, [])
        if (
            not request.get(KEY_AUTHENTICATED)
            or not isinstance(session_id, str)
            or not session_id
            or len(auth) != 1
            or not auth[0].startswith("Bearer ")
            or not isinstance(user, User)
            or not user.is_active
        ):
            return _error(HTTPStatus.UNAUTHORIZED, "unauthorized")
        if user.system_generated or not _same_origin(request):
            return _error(HTTPStatus.FORBIDDEN, "forbidden")

        body = await _read_object(request)
        handle = body.get("handle") if body else None
        if body is None or (
            bool(body)
            if self._listing
            else set(body) != {"handle"}
            or not isinstance(handle, str)
            or not _HANDLE.fullmatch(handle)
        ):
            return _error(HTTPStatus.BAD_REQUEST, "invalid_request")

        # The body read may have yielded; a user can be disabled while it runs.
        if not user.is_active:
            return _error(HTTPStatus.UNAUTHORIZED, "unauthorized")
        try:
            backend = self._resolve(user.id, session_id)
            if self._listing:
                rows: list[_OutstandingRow] = []
                if backend is not None:
                    rows = [
                        {
                            "warning_ref": row.incident_key,
                            "revision": row.revision,
                            "handle": row.handle,
                        }
                        for row in await backend.async_list(user.id)
                    ]
                    if not user.is_active:
                        return _error(HTTPStatus.UNAUTHORIZED, "unauthorized")
                    if self._resolve(user.id, session_id) is not backend:
                        rows = []
                return web.json_response({"outstanding": rows}, headers=_HEADERS)
            if (
                backend is not None
                and isinstance(handle, str)
                and await backend.async_seen(user.id, handle)
            ):
                # The write can commit while access is withdrawn. Preserve the
                # result, but do not confirm it to a retired login or binding.
                if not user.is_active:
                    return _error(HTTPStatus.UNAUTHORIZED, "unauthorized")
                if self._resolve(user.id, session_id) is not backend:
                    return _error(HTTPStatus.NOT_FOUND, "not_found")
                return web.json_response({"seen": True}, headers=_HEADERS)
        except Exception:
            # Neither a resolver/journal exception nor its traceback is a safe response or log.
            return _error(HTTPStatus.SERVICE_UNAVAILABLE, "unavailable")
        return _error(HTTPStatus.NOT_FOUND, "not_found")


@callback
def async_register_attempt_views(
    hass: HomeAssistant, resolve: Callable[[str, str], Attempts | None]
) -> None:
    """Register once, by explicit opt-in, after HA HTTP setup.

    The trusted resolver selects one enabled journal by HA user and session ID,
    never by request input, discovery, or implicit admin membership. The journal
    must recheck current channel bindings and generation on every operation.
    Binding revocation must update the journal callback synchronously, not just
    this resolver. HA bearer authentication is an ingress decision, not an
    atomic credential-revocation transaction with the journal's durable write.
    A caller can list its current attempts without learning whether other
    journals exist. ``warning_ref`` is the journal's opaque per-warning key;
    correlate it and ``revision`` only through an authorised consumer, not
    by publishing the reference to shared HA state. Only the expiring handle
    belongs in the Seen POST body. Never put either value in a URL: even a
    rejected URL may appear in upstream access or HA failed-login logs.
    View responses are private/no-store; pre-handler errors are HA responses
    with its own headers and login-abuse handling. They never see a list or
    consume a handle.

    Only a successful Seen POST returning ``{"seen": true}`` confirms that
    operation. Any other result, including ``not_found`` or a lost response,
    is unconfirmed. A write can fail before or after durable replacement.
    An empty list can also mean a hold or a changed binding. Never infer Seen
    from a missing row, retry a notification on that basis, or treat Seen as
    confirmation of delivery, safety or cancellation of a warning.
    """
    hass.http.register_view(_AttemptsView("list", resolve))
    hass.http.register_view(_AttemptsView("seen", resolve))
