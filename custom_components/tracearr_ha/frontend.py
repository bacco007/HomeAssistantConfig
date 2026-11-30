"""Expose the bundled dashboard cards and a credential-protected image proxy."""
from __future__ import annotations

import asyncio
import logging
import re
from contextlib import asynccontextmanager
from hashlib import sha1, sha256
from pathlib import Path
from urllib.parse import SplitResult, unquote_plus, urlsplit

from aiohttp import ClientError, ClientTimeout, web
from homeassistant.components.http import HomeAssistantView, StaticPathConfig
from homeassistant.components.http import KEY_HASS
from yarl import URL

from .const import DOMAIN, FRONTEND_URL

_LOGGER = logging.getLogger(__name__)
MAX_ARTWORK_BYTES = 8_000_000


def _proxy_reference(uri: str, base_url: str) -> SplitResult | None:
    """Accept only Tracearr's own image-proxy endpoint."""
    try:
        parsed = urlsplit(uri)
    except ValueError:
        return None
    origin = urlsplit(base_url)
    if (parsed.scheme or parsed.netloc) and (
            parsed.scheme or origin.scheme, parsed.netloc) != (origin.scheme, origin.netloc):
        return None
    return parsed if parsed.path == "/api/v1/images/proxy" else None


def _square_query(uri: str, parsed: SplitResult) -> str | None:
    """Patch the one dimension in a versioned Tracearr poster URL, without re-encoding."""
    # Only use an already encoded query on the wire, as emitted by Tracearr.
    if (uri.partition("?")[2] != parsed.query
            or re.search(r"[^A-Za-z0-9_.~!$&'()*+,;=:@/?%-]|%(?![0-9a-fA-F]{2})", parsed.query)):
        return None
    parts = parsed.query.split("&")
    known = {}
    for index, part in enumerate(parts):
        name, _, value = part.partition("=")
        key = unquote_plus(name)
        if key not in ("server", "url", "width", "height", "v", "fallback", "lqip"):
            continue
        if key in known:
            return None
        known[key] = (index, value)

    width, height = known.get("width"), known.get("height")
    if not width or not height or parts[width[0]] != "width=360" or parts[height[0]] != "height=540":
        return None
    server, path, version = (known.get(key, (0, ""))[1] for key in ("server", "url", "v"))
    if not server or not path or not version:
        return None
    fingerprint = sha1(unquote_plus(path).encode(), usedforsecurity=False).hexdigest()[:8]
    if unquote_plus(version) != fingerprint:
        return None
    parts[height[0]] = "height=360"
    return "&".join(parts)


def _poster_revision(uri: str, square: bool) -> str:
    # Domain-separate from v0.1.20's cached portrait and from native square URLs.
    return sha256((b"\x00square-360\x00" if square else b"") + uri.encode()).hexdigest()


def poster_revision(stream: dict, base_url: str) -> str | None:
    """Bind a musical poster to both the exact source and the requested variant."""
    uri = stream.get("poster_url")
    if stream.get("media_type") == "track" and isinstance(uri, str) and uri:
        parsed = _proxy_reference(uri, base_url)
        return _poster_revision(uri, parsed is not None and _square_query(uri, parsed) is not None)
    return None


@asynccontextmanager
async def _artwork_response(client, url, square_url, is_current):
    # Tracearr's normal API client advertises JSON; the artwork proxy
    # needs image content negotiation instead.
    headers = {**client.headers,
               "Accept": "image/avif,image/webp,image/*,*/*;q=0.8",
               "Accept-Encoding": "identity"}
    options = dict(headers=headers, timeout=ClientTimeout(total=20),
                   allow_redirects=False, auto_decompress=False)
    # For a square request, both attempts, including the body, share one budget.
    async with asyncio.timeout(20 if square_url is not None else None):
        if square_url is not None:
            async with client.session.get(square_url, **options) as response:
                if response.status != 400:
                    yield response, False
                    return
            if not is_current():
                yield None, False
                return
        async with client.session.get(url, **options) as response:
            yield response, square_url is not None


async def async_register_frontend(hass):
    path = str(Path(__file__).parent / "frontend" / "tracearr-card.js")
    await hass.http.async_register_static_paths([StaticPathConfig(FRONTEND_URL, path, False)])
    hass.http.register_view(TracearrArtworkView())
    # Register as a Lovelace resource in storage mode, so loading is ordered
    # after the Home Assistant UI's custom-elements registry is initialized.
    # Unlike add_extra_js_url, this avoids a race observed in some 2026 HA builds.
    lovelace = hass.data.get("lovelace")
    # Home Assistant 2026 exposes resource_mode, not mode, on LovelaceData.
    # Keep the older attribute as a fallback for previous Core versions.
    resource_mode = (
        getattr(lovelace, "resource_mode", None)
        or getattr(lovelace, "mode", None)
    )
    if resource_mode == "storage":
        resources = lovelace.resources
        if not resources.loaded:
            await resources.async_load()
        base_path = FRONTEND_URL
        wanted = FRONTEND_URL + "?v=0.1.21"
        existing = [item for item in resources.async_items() if item["url"].split("?")[0] == base_path]
        if not existing:
            await resources.async_create_item({"res_type": "module", "url": wanted})
        elif existing[0]["url"] != wanted:
            await resources.async_update_item(existing[0]["id"], {"res_type": "module", "url": wanted})
    # YAML-managed Lovelace resources are read-only and must be added manually.


class TracearrArtworkView(HomeAssistantView):
    """Serve only images referenced by an active stream, never arbitrary URLs."""
    url = "/api/tracearr_ha/image/{entry_id}/{session_id}/{kind}"
    name = "api:tracearr_ha:image"
    requires_auth = True

    async def get(self, request, entry_id, session_id, kind):
        if kind not in ("poster", "avatar"):
            return web.Response(status=404)
        hass = request.app[KEY_HASS]
        rev = request.query.get("rev")
        coord = hass.data.get(DOMAIN, {}).get(entry_id)
        item = coord.streams.get(session_id) if coord else None
        if not item:
            return web.Response(status=404, headers={"Cache-Control": "no-store"} if rev is not None else None)
        track_poster = kind == "poster" and item.get("media_type") == "track"
        if rev is not None and not track_poster:
            return web.Response(status=404, headers={"Cache-Control": "no-store"})
        uri = item.get("poster_url" if kind == "poster" else "user_avatar_url")
        if not isinstance(uri, str) or not uri:
            return web.Response(status=404, headers={"Cache-Control": "no-store"} if rev is not None else None)
        parsed = _proxy_reference(uri, coord.client.base_url)
        square_query = _square_query(uri, parsed) if track_poster and parsed is not None else None
        if rev is not None and rev != _poster_revision(uri, square_query is not None):
            return web.Response(status=404, headers={"Cache-Control": "no-store"})
        if parsed is None:
            return web.Response(status=404)
        url = f"{coord.client.base_url}{parsed.path}?{parsed.query}"
        square_url = None
        if square_query is not None:
            # yarl's default canonicalization would change escapes in other parameters.
            endpoint = URL(f"{coord.client.base_url}{parsed.path}")
            url = URL(f"{endpoint}?{parsed.query}", encoded=True)
            square_url = URL(f"{endpoint}?{square_query}", encoded=True)

        def is_current():
            active = hass.data.get(DOMAIN, {}).get(entry_id)
            current = coord.streams.get(session_id, {})
            return active is coord and current.get("media_type") == "track" and current.get("poster_url") == uri

        try:
            async with _artwork_response(coord.client, url, square_url, is_current) as (response, fell_back):
                if response is None:
                    return web.Response(status=404, headers={"Cache-Control": "no-store"})
                if response.status != 200:
                    _LOGGER.debug("Tracearr artwork returned HTTP %s", response.status)
                    return web.Response(status=502 if response.status >= 500 else 404)
                if response.content_length and response.content_length > MAX_ARTWORK_BYTES:
                    return web.Response(status=413)
                # Do not let transparent decompression allocate unbounded
                # output before the per-request byte count can see it.
                if response.headers.get("Content-Encoding", "identity").strip().lower() != "identity":
                    return web.Response(status=502)
                # A read(n) can return a short fragment long before EOF.
                # Buffer only within the limit, and never publish a prefix.
                body = bytearray()
                while chunk := await response.content.read(min(64 * 1024, MAX_ARTWORK_BYTES - len(body) + 1)):
                    if len(body) + len(chunk) > MAX_ARTWORK_BYTES:
                        return web.Response(status=413)
                    body.extend(chunk)
                if not body:
                    return web.Response(status=502)
                content_type = response.headers.get("Content-Type", "")
                safe_type = content_type.split(";", 1)[0].strip().lower()
                if safe_type in ("image/jpg", "image/pjpeg"):
                    safe_type = "image/jpeg"
                if safe_type == "application/octet-stream":
                    # Some image backends omit the MIME type; accept only
                    # recognized image signatures, never HTML/JSON/SVG.
                    if body.startswith(b"\xff\xd8\xff"):
                        safe_type = "image/jpeg"
                    elif body.startswith(b"\x89PNG\r\n\x1a\n"):
                        safe_type = "image/png"
                    elif body.startswith((b"GIF87a", b"GIF89a")):
                        safe_type = "image/gif"
                    elif body[:4] == b"RIFF" and body[8:12] == b"WEBP":
                        safe_type = "image/webp"
                    elif body[4:8] == b"ftyp" and b"avif" in body[8:32]:
                        safe_type = "image/avif"
                if safe_type not in ("image/jpeg", "image/png", "image/webp", "image/gif", "image/avif"):
                    return web.Response(status=415)
                # Never serve a musical body for a reference that changed in flight.
                if track_poster and not is_current():
                    return web.Response(status=404, headers={"Cache-Control": "no-store"})
                cache = "no-store" if fell_back or (track_poster and rev is None) else "private, max-age=60"
                return web.Response(body=body, content_type=safe_type,
                                    headers={"Cache-Control": cache, "X-Content-Type-Options": "nosniff"})
        except (ClientError, TimeoutError) as exc:
            _LOGGER.debug("Tracearr artwork request failed: %s", type(exc).__name__)
            return web.Response(status=502)
