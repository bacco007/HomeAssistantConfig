"""Asynchronous HTTP and bounded enrichment cache."""
from __future__ import annotations

import asyncio
import json
import time
from urllib.parse import quote, urlsplit, urlunsplit

import aiohttp

from .const import API_BASE, CACHE_LIMIT, NEGATIVE_TTL


def normalize_url(value):
    parts = urlsplit(value.strip())
    if parts.scheme not in ("http", "https") or not parts.hostname or parts.username or parts.password or parts.fragment:
        raise ValueError("Use an HTTP(S) URL without credentials or fragment")
    _ = parts.port  # validates range
    return urlunsplit((parts.scheme, parts.netloc.lower(), parts.path or "/", parts.query, ""))


class ApiError(Exception):
    """Receiver failure with a UI translation key and safe log detail."""

    def __init__(self, message, code="cannot_connect"):
        super().__init__(message)
        self.code = code


async def read_receiver(session, url, timeout=10):
    """Fetch one snapshot, without logging payloads or receiver URL."""
    try:
        async with session.get(
            url,
            timeout=aiohttp.ClientTimeout(total=timeout),
            headers={"Accept": "application/json", "Accept-Encoding": "identity",
                     "Cache-Control": "no-cache"},
        ) as resp:
            if not 200 <= resp.status < 300:
                code = {401: "http_unauthorized", 403: "http_forbidden",
                        404: "http_not_found"}.get(resp.status, "http_error")
                raise ApiError(f"Receiver returned HTTP {resp.status}", code)
            body = await resp.read()
            if not body.strip():
                raise ApiError("Receiver returned an empty body", "empty_response")
            try:
                # Explicit decoding accepts UTF-8 BOM and does not assume
                # that the server advertises a useful content type.
                payload = json.loads(body)
            except (ValueError, UnicodeError) as err:
                detail = (f"line {err.lineno}, column {err.colno}"
                          if isinstance(err, json.JSONDecodeError) else type(err).__name__)
                raise ApiError(f"Invalid JSON ({detail}, {len(body)} bytes)",
                               "invalid_json") from err
        if not isinstance(payload, dict):
            raise ApiError(f"JSON root is {type(payload).__name__}, expected object",
                           "invalid_aircraft")
        if not isinstance(payload.get("aircraft"), list):
            raise ApiError("JSON aircraft property missing or not an array", "invalid_aircraft")
        return payload
    except asyncio.TimeoutError as err:
        raise ApiError(f"Receiver request timed out after {timeout} seconds", "timeout") from err
    except aiohttp.ClientConnectorError as err:
        detail = getattr(err.os_error, "errno", None)
        raise ApiError(f"Receiver connection failed ({type(err).__name__}, errno={detail})",
                       "connection_error") from err
    except aiohttp.ClientPayloadError as err:
        raise ApiError(f"Receiver response incomplete or invalid ({type(err).__name__})",
                       "invalid_payload") from err
    except aiohttp.ClientResponseError as err:
        raise ApiError(f"Receiver HTTP request failed (status={err.status}, {type(err).__name__})",
                       "http_error") from err
    except aiohttp.ClientError as err:
        raise ApiError(f"Receiver HTTP request failed ({type(err).__name__})",
                       "cannot_connect") from err
    except ValueError as err:
        raise ApiError(f"Receiver request invalid ({type(err).__name__})",
                       "cannot_connect") from err


async def validate_receiver(session, url):
    """Retry once if snapshot appears truncated or temporarily malformed."""
    try:
        return await read_receiver(session, url)
    except ApiError as err:
        if err.code not in ("invalid_json", "invalid_payload", "empty_response"):
            raise
        await asyncio.sleep(0.3)
        return await read_receiver(session, url)


class Cache:
    """Expiry uses wall clock so aircraft cache can survive restarts."""
    def __init__(self, saved=None, clock=time.time):
        self.clock = clock
        self.items = {}
        if isinstance(saved, dict):
            for k, item in saved.items():
                if isinstance(item, dict) and isinstance(item.get("stored"), (int, float)) and (
                        item.get("value") is None or isinstance(item.get("value"), dict)):
                    self.items[k] = item

    def get(self, key, ttl):
        item = self.items.get(key)
        if item is None:
            return False, None
        age = self.clock() - item["stored"]
        if not 0 <= age < (ttl if item["value"] is not None else NEGATIVE_TTL):
            self.items.pop(key, None)
            return False, None
        return True, item["value"]

    def put(self, key, value):
        self.items[key] = {"stored": self.clock(), "value": value}
        if len(self.items) > CACHE_LIMIT:
            oldest = min(self.items, key=lambda k: self.items[k]["stored"])
            self.items.pop(oldest)

    def export(self, ttl=168*3600):
        for key in list(self.items):
            self.get(key, ttl)
        return dict(self.items)


class Enrichment:
    """Separate metadata and callsign caches; transient errors never become misses."""
    def __init__(self, session, aircraft_cache, route_cache, aircraft_ttl, route_ttl):
        self.session = session
        self.aircraft = aircraft_cache
        self.route = route_cache
        self.aircraft_ttl = aircraft_ttl
        self.route_ttl = route_ttl
        self.retry_after = 0.0
        self.status = "idle"
        self.requests = 0

    async def lookup(self, kind, key):
        cache, ttl, response_key, path = (
            (self.aircraft, self.aircraft_ttl, "aircraft", "aircraft") if kind == "aircraft"
            else (self.route, self.route_ttl, "flightroute", "callsign"))
        hit, _ = cache.get(key, ttl)
        if hit or time.monotonic() < self.retry_after:
            return False
        try:
            self.requests += 1
            async with self.session.get(f"{API_BASE}/{path}/{quote(key, safe='')}",
                                        timeout=aiohttp.ClientTimeout(total=7)) as resp:
                if resp.status == 404:
                    cache.put(key, None)
                    self.status = "ok"
                    return True
                if resp.status == 429:
                    try:
                        delay = float(resp.headers.get("Retry-After", "300"))
                    except ValueError:
                        delay = 300
                    self.retry_after = time.monotonic() + min(3600, max(60, delay))
                    self.status = "rate_limited"
                    return False
                resp.raise_for_status()
                body = await resp.json(content_type=None)
                response = body.get("response") if isinstance(body, dict) else None
                value = response.get(response_key) if isinstance(response, dict) else None
                if not isinstance(value, dict):
                    raise ValueError("Unexpected ADSBdb response")
                # Keep only fields needed for display; do not persist route data.
                if kind == "aircraft":
                    fields = ("type", "icao_type", "registration", "registered_owner_country_name",
                              "registered_owner", "url_photo")
                    value = {k: value.get(k) for k in fields if isinstance(value.get(k), str)}
                else:
                    value = {k: value.get(k) for k in ("callsign", "origin", "destination", "airline")}
                cache.put(key, value)
                self.status = "ok"
                return True
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
            self.retry_after = time.monotonic() + 60
            self.status = "error"
            return False
