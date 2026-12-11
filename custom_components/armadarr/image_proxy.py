"""Authenticated image proxy view for Armadarr artwork."""

from __future__ import annotations

import hashlib
import hmac
from http import HTTPStatus
from typing import TYPE_CHECKING, Any
from urllib.parse import quote

from aiohttp import web
from homeassistant.helpers.http import HomeAssistantView
from homeassistant.helpers.httpx_client import get_async_client

from .const import (
    CONF_API_KEY,
    CONF_APP_TYPE,
    CONF_AUTH_SCHEME,
    CONF_URL,
    CONF_VERIFY_SSL,
    DEFAULT_DISPATCHARR_AUTH_SCHEME,
    DOMAIN,
    LOGGER,
)

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

IMAGE_PROXY_URL = "/api/armadarr/image/{entry_id}"
IMAGE_PROXY_REGISTERED_KEY = "image_proxy_registered"
IMAGE_CACHE_SECONDS = 3600
MAX_IMAGE_BYTES = 10 * 1024 * 1024


def sign_image_path(entry_id: str, path: str, secret: str) -> str:
    """Return an HMAC-SHA256 signature for an entry_id and relative image path."""
    payload = f"{entry_id}:{path}".encode()
    return hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()[:32]


def is_safe_image_path(path: str) -> bool:
    """Return True if ``path`` is a safe relative path without traversal."""
    return (
        bool(path)
        and path.startswith("/")
        and not path.startswith("//")
        and ".." not in path
        and "://" not in path
        and "\\" not in path
    )


def build_proxy_image_url(entry_id: str, path: str, secret: str) -> str:
    """Build a signed Home Assistant proxy URL for a relative *arr image path."""
    encoded_path = quote(path, safe="/")
    token = sign_image_path(entry_id, path, secret)
    return f"/api/armadarr/image/{entry_id}?path={encoded_path}&token={token}"


def async_register_image_proxy(hass: HomeAssistant) -> None:
    """Register the Armadarr image proxy HTTP view once per Home Assistant instance."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    if domain_data.get(IMAGE_PROXY_REGISTERED_KEY):
        return
    if getattr(hass, "http", None) is None:
        return
    hass.http.register_view(ArmadarrImageProxyView())
    domain_data[IMAGE_PROXY_REGISTERED_KEY] = True


class ArmadarrImageProxyView(HomeAssistantView):
    """Proxy relative artwork requests to an *arr instance without exposing API keys."""

    url = IMAGE_PROXY_URL
    name = "api:armadarr:image"
    requires_auth = False

    async def get(self, request: web.Request, entry_id: str) -> web.Response:
        """Fetch and return a signed image from the configured *arr instance."""
        hass: HomeAssistant = request.app["hass"]
        entry = hass.config_entries.async_get_entry(entry_id)
        if entry is None or getattr(entry, "runtime_data", None) is None:
            return web.Response(status=HTTPStatus.NOT_FOUND)

        path = request.query.get("path", "")
        token = request.query.get("token", "")
        if not is_safe_image_path(path):
            return web.Response(status=HTTPStatus.BAD_REQUEST)

        secret: str = entry.runtime_data.image_secret
        expected_token = sign_image_path(entry_id, path, secret)
        if not token or not hmac.compare_digest(token, expected_token):
            return web.Response(status=HTTPStatus.FORBIDDEN)

        base_url = str(entry.data[CONF_URL]).rstrip("/")
        api_key = str(entry.data[CONF_API_KEY])
        app_type = str(entry.data[CONF_APP_TYPE])
        verify_ssl = bool(entry.data.get(CONF_VERIFY_SSL, True))

        headers: dict[str, str] = {}
        if app_type == "Dispatcharr" and (
            entry.data.get(CONF_AUTH_SCHEME, DEFAULT_DISPATCHARR_AUTH_SCHEME)
            == "bearer"
        ):
            headers["Authorization"] = f"Bearer {api_key}"
        else:
            headers["X-Api-Key"] = api_key

        client = get_async_client(hass, verify_ssl=verify_ssl)
        upstream_url = f"{base_url}{path}"

        try:
            response: Any = await client.get(
                upstream_url,
                headers=headers,
                follow_redirects=True,
                timeout=15.0,
            )
        except Exception as err:  # noqa: BLE001
            LOGGER.debug("Armadarr image proxy failed for %s: %s", entry_id, err)
            return web.Response(status=HTTPStatus.BAD_GATEWAY)

        return self._build_image_response(response)

    @staticmethod
    def _build_image_response(response: Any) -> web.Response:
        """Validate upstream status, content-type, and size before returning bytes."""
        if response.status_code != HTTPStatus.OK:
            return web.Response(status=HTTPStatus.NOT_FOUND)

        raw_content_type = response.headers.get("content-type", "")
        content_type = raw_content_type.split(";", maxsplit=1)[0].strip().lower()
        if not content_type.startswith("image/"):
            return web.Response(status=HTTPStatus.UNSUPPORTED_MEDIA_TYPE)

        content: bytes = response.content
        if len(content) > MAX_IMAGE_BYTES:
            return web.Response(status=HTTPStatus.REQUEST_ENTITY_TOO_LARGE)

        return web.Response(
            body=content,
            content_type=content_type,
            headers={"Cache-Control": f"private, max-age={IMAGE_CACHE_SECONDS}"},
        )


def rewrite_media_image_urls(
    item: dict[str, Any],
    entry_id: str,
    image_secret: str,
) -> dict[str, Any]:
    """Rewrite relative poster/fanart URLs on ``item`` to signed HA proxy URLs."""
    for field in ("poster", "fanart"):
        value = item.get(field)
        if isinstance(value, str) and is_safe_image_path(value):
            item[field] = build_proxy_image_url(entry_id, value, image_secret)
    return item
