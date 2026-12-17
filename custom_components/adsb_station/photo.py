"""Photos of aircraft from Planespotters.net, looked up by ICAO address.

Its terms require the photographer's name and a link to the photo page next
to every photo, so these are attributes, never an entity picture, and the
image is loaded by the dashboard, not fetched here.
"""

from __future__ import annotations

import asyncio
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
import logging
import re
from typing import Any

import aiohttp
from homeassistant.util import dt as dt_util

from .const import (
    PHOTO_CACHE_MAX_ENTRIES,
    PHOTO_CACHE_TTL,
    PHOTO_MAX_LOOKUPS_PER_POLL,
    PHOTO_URL,
    PHOTO_USER_AGENT,
)

_LOGGER = logging.getLogger(__name__)

# A photo is a courtesy from someone else's server and never worth holding up
# a poll for, so it gets as little patience as a route does.
TIMEOUT = 8

# Excludes readsb's `~` addresses, which would show the wrong airframe.
_ICAO_ADDRESS = re.compile(r"[0-9a-f]{6}")

# What a registration can look like: letters, digits and a dash, sent along
# only when it could be one, never free text from a decoder.
_REGISTRATION = re.compile(r"[A-Z0-9][A-Z0-9-]{1,9}")


@dataclass(frozen=True, kw_only=True)
class AircraftPhoto:
    """A photo of one airframe, and who to thank for it."""

    # The address of the image, to be loaded by whatever shows it.
    src: str
    # The page of the photo on Planespotters.net, which is where it must lead.
    link: str
    photographer: str


@dataclass(frozen=True, kw_only=True)
class _CachedPhoto:
    """What we last learned about an address, and until when to believe it."""

    photo: AircraftPhoto | None
    expires: datetime
    # The registration asked with, so "no photo" without one is asked again
    # once it is known: Planespotters links some photos to it, not the address.
    registration: str | None = None


def _text(value: Any) -> str | None:
    """Return a non-empty string, or None."""
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _registration(value: Any) -> str | None:
    """Return a registration fit to send along, or None."""
    text = _text(value)
    if text is None:
        return None
    text = text.upper()
    return text if _REGISTRATION.fullmatch(text) else None


def photographable(hex_code: str) -> bool:
    """Return whether an address is one a photo can be looked up by."""
    return _ICAO_ADDRESS.fullmatch(hex_code.lower()) is not None


class PhotoLookup:
    """Resolves ICAO addresses to photos, remembering what it has been told."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        """Initialize the lookup."""
        self._session = session
        self._cache: dict[str, _CachedPhoto] = {}

    async def async_resolve(
        self,
        hex_codes: Iterable[str],
        registrations: Mapping[str, str | None] | None = None,
    ) -> dict[str, AircraftPhoto]:
        """Return the photo of every address we know, asking about a few more.

        The registration of an address goes along where known: Planespotters
        has photos it links to the registration but not to the address.

        Never raises.
        """
        wanted_registrations = {
            hex_code.lower(): registration
            for hex_code, value in (registrations or {}).items()
            if (registration := _registration(value)) is not None
        }
        now = dt_util.utcnow()
        self._drop_expired(now)

        known: dict[str, AircraftPhoto] = {}
        pending: list[str] = []
        for hex_code in dict.fromkeys(code.lower() for code in hex_codes):
            if not photographable(hex_code):
                continue
            registration = wanted_registrations.get(hex_code)
            if (cached := self._cache.get(hex_code)) is None or (
                cached.photo is None
                and registration is not None
                and registration != cached.registration
            ):
                pending.append(hex_code)
            elif cached.photo is not None:
                known[hex_code] = cached.photo

        # One request per aircraft, unlike a route, so the ceiling is lower:
        # the rest are still unknown on the next poll, a few seconds later.
        for hex_code in pending[:PHOTO_MAX_LOOKUPS_PER_POLL]:
            try:
                photo = await self._async_fetch(
                    hex_code, wanted_registrations.get(hex_code)
                )
            except (TimeoutError, aiohttp.ClientError, ValueError) as err:
                # Not cached, so a later poll retries; the rest wait as well.
                _LOGGER.debug("Could not reach Planespotters for a photo: %s", err)
                break
            self._remember(hex_code, photo, now, wanted_registrations.get(hex_code))
            if photo is not None:
                known[hex_code] = photo
        return known

    def _drop_expired(self, now: datetime) -> None:
        """Forget what we are no longer entitled to believe."""
        for hex_code in [
            hex_code
            for hex_code, cached in self._cache.items()
            if cached.expires <= now
        ]:
            del self._cache[hex_code]

    def _remember(
        self,
        hex_code: str,
        photo: AircraftPhoto | None,
        now: datetime,
        registration: str | None,
    ) -> None:
        """Hold on to an answer, including the answer that there is none."""
        # Asked again with a registration: the old answer goes, not the oldest.
        self._cache.pop(hex_code, None)
        while len(self._cache) >= PHOTO_CACHE_MAX_ENTRIES:
            # Insertion order, so this is the answer we have held longest.
            del self._cache[next(iter(self._cache))]
        self._cache[hex_code] = _CachedPhoto(
            photo=photo, expires=now + PHOTO_CACHE_TTL, registration=registration
        )

    async def _async_fetch(
        self, hex_code: str, registration: str | None
    ) -> AircraftPhoto | None:
        """Ask about one address, with its registration if known."""
        async with asyncio.timeout(TIMEOUT):
            response = await self._session.get(
                PHOTO_URL.format(hex=hex_code),
                params=None if registration is None else {"reg": registration},
                headers={"User-Agent": PHOTO_USER_AGENT},
            )
            response.raise_for_status()
            payload = await response.json(content_type=None)

        if not isinstance(payload, dict):
            _LOGGER.debug(
                "Planespotters answered with %s rather than an object", type(payload)
            )
            return None
        photos = payload.get("photos")
        if not isinstance(photos, list) or not photos:
            return None
        return _planespotters_photo(photos[0])


def _planespotters_photo(item: Any) -> AircraftPhoto | None:
    """Read the photo out of an answer, or None without the link or name."""
    if not isinstance(item, dict):
        return None
    src = None
    # The larger of the two is 280 pixels high, which is what a card wants; the
    # small one is for a list.
    for size in ("thumbnail_large", "thumbnail"):
        thumbnail = item.get(size)
        if isinstance(thumbnail, dict) and (src := _text(thumbnail.get("src"))):
            break
    link = _text(item.get("link"))
    photographer = _text(item.get("photographer"))
    if src is None or link is None or photographer is None:
        return None
    return AircraftPhoto(src=src, link=link, photographer=photographer)


def build_photo_lookup(
    session: aiohttp.ClientSession, enabled: bool
) -> PhotoLookup | None:
    """Return a lookup, or None when photos are switched off."""
    return PhotoLookup(session) if enabled else None


def photo_attributes(photo: AircraftPhoto | None) -> dict[str, Any]:
    """Describe a photo for the attributes of an aircraft: all three or none."""
    if photo is None:
        return {}
    return {
        "photo": photo.src,
        "photo_link": photo.link,
        "photographer": photo.photographer,
    }
