"""Read-only Your Spotify API transport."""

from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit, urlunsplit

import aiohttp

from .model import InvalidPayload, profile


class ApiError(Exception):
    """An API request failed without exposing request credentials."""

    def __init__(self, code, retry_after=0):
        super().__init__(code)
        self.code = code
        self.retry_after = retry_after


class AuthError(ApiError):
    """Your Spotify rejected the public token."""


def clean_url(value):
    parts = urlsplit(value.strip())
    if (
        parts.scheme not in ("http", "https")
        or not parts.hostname
        or parts.username is not None
        or parts.password is not None
        or parts.query
        or parts.fragment
        or any(char.isspace() for char in value.strip())
    ):
        raise ValueError("invalid API URL")
    host = parts.hostname.lower()
    host = f"[{host}]" if ":" in host else host
    port = parts.port
    if port and port != (443 if parts.scheme == "https" else 80):
        host = f"{host}:{port}"
    return urlunsplit((parts.scheme, host, parts.path.rstrip("/"), "", ""))


def retry_delay(value):
    if value:
        try:
            return max(1, int(value))
        except ValueError:
            try:
                return max(
                    1,
                    (parsedate_to_datetime(value) - datetime.now(UTC)).total_seconds(),
                )
            except (ValueError, TypeError, OverflowError):
                pass
    return 60


class Client:
    def __init__(self, session, url, token, timeout=30, verify_ssl=True):
        self.session = session
        self.url = url
        self.token = token
        self.timeout = timeout
        self.verify_ssl = verify_ssl

    async def get(self, path, params=None):
        try:
            async with self.session.get(
                self.url + path,
                params={**(params or {}), "token": self.token},
                timeout=aiohttp.ClientTimeout(total=self.timeout),
                allow_redirects=False,
                ssl=self.verify_ssl,
            ) as response:
                if response.status in (401, 403):
                    raise AuthError("invalid_auth")
                if response.status == 429:
                    raise ApiError(
                        "rate_limited", retry_delay(response.headers.get("Retry-After"))
                    )
                if response.status != 200:
                    raise ApiError(f"http_{response.status}")
                return await response.json()
        except aiohttp.ContentTypeError:
            raise ApiError("invalid_response") from None
        except (aiohttp.ClientError, TimeoutError):
            raise ApiError("cannot_connect") from None
        except (ValueError, UnicodeError):
            raise ApiError("invalid_response") from None

    async def account(self):
        payload = await self.get("/me")
        if isinstance(payload, dict) and payload.get("status") is False:
            raise AuthError("invalid_auth")
        try:
            return profile(payload)
        except InvalidPayload:
            raise ApiError("invalid_response") from None
