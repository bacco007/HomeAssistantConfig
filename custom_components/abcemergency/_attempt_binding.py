"""Private, session-only consent for a fixed Zone. No route or sender is enabled.

A trusted enrolment owner must authenticate the user, authorise that exact Zone,
verify the opaque channel's ownership and collect explicit consent. It must call
revoke synchronously BEFORE any membership or destination change, then close the
journal. Never restore a grant or infer it from admin status or notify services.
"""

from __future__ import annotations

import hashlib
import re
import secrets
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from time import time
from weakref import ref

from homeassistant.auth.models import TOKEN_TYPE_NORMAL, User
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import MAJOR_VERSION, MINOR_VERSION, PATCH_VERSION
from homeassistant.core import HomeAssistant

from ._attempts import Attempts, Snapshot, Warning, _snapshot_generation, _typed_warnings
from .const import CONF_INSTANCE_TYPE, DEFAULT_SCAN_INTERVAL, DOMAIN, INSTANCE_TYPE_ZONE
from .models import CoordinatorData, EmergencyIncident
from .warning_levels import official_warning_url, warning_freshness

_TIERS = {
    "advice": "Advice",
    "watch_and_act": "Watch and Act",
    "emergency_warning": "Emergency Warning",
}


def _tier_matches(incident: EmergencyIncident, warning: Warning) -> bool:
    """Match the exact published tier, or its explicit absence with the headline."""
    if warning.tier == "untiered":
        return (
            incident._tier_absent
            and incident.official_warning_tier is None
            and warning.headline is not None
            and incident.headline == warning.headline
        )
    return (
        incident._tier_consistent
        and incident.official_warning_tier is not None
        and incident.official_warning_tier == _TIERS.get(warning.tier)
        and warning.headline is None
    )


def _corroborated(data: CoordinatorData, observation: Snapshot, now: datetime) -> bool:
    """Require proposed material in this Zone poll; agreement is not authority."""
    if not _typed_warnings(observation.warnings):
        return False
    # A containing polygon takes precedence even if its centre is also nearby.
    nearby = {incident.id: incident for incident in data.incidents}
    inside = {incident.id: incident for incident in data.containing_incidents}
    for warning in observation.warnings:
        contained = warning.source_id in inside
        incident = inside[warning.source_id] if contained else nearby.get(warning.source_id)
        if (
            incident is None
            or incident.updated is None
            or incident.warning_freshness != "current"
            or warning_freshness(incident.updated, now)[0] != "current"
            or warning.relation != ("inside" if contained else "nearby")
            or not _tier_matches(incident, warning)
            or not incident._geometry_corroborated
            or not incident._archive_explicitly_null
            or incident.instructions != warning.instructions
            or not incident._area_preserved
            or incident.area_description != warning.affected_area
            # Never manufacture a missing link or accept a canonical path for another ID.
            or incident.warning_url != warning.action_link
            or official_warning_url(f"/emergency/warning/{incident.id}") != warning.action_link
        ):
            return False
    return True


# Earlier Core (including 2024.12.0) can retain the same session through
# deactivate/reactivate without an intervening callback. Require the tested floor.
_SESSION_REVOCATION = PATCH_VERSION.isdecimal() and (
    MAJOR_VERSION,
    MINOR_VERSION,
    int(PATCH_VERSION),
) >= (2026, 2, 3)


class FixedBinding:
    """One recipient, session and stable private channel ID, not a notify target."""

    def __init__(
        self, hass: HomeAssistant, entry: ConfigEntry, user: User, session_id: str, channel: str
    ) -> None:
        self._hass = hass
        self._entry = entry
        self._data = entry.data
        self._options = entry.options
        self._coordinator = hass.data.get(DOMAIN, {}).get(entry.entry_id)
        self._user = user
        self._session_id = session_id
        self._channel = channel
        self._epoch = secrets.token_bytes(32)
        self._expired: object | None = None
        self._age_token: object | None = None
        self._latest_check = datetime.min.replace(tzinfo=UTC)
        self._journal: ref[Attempts] | None = None
        self._revoked = True

    @classmethod
    def create(
        cls,
        hass: HomeAssistant,
        entry: ConfigEntry,
        user: User,
        session_id: str,
        channel: str,
        *,
        consent: bool = False,
    ) -> FixedBinding | None:
        """Accept trusted HA middleware identities only, never fields from a request body."""
        if (
            not _SESSION_REVOCATION
            or consent is not True
            or not re.fullmatch(r"[0-9a-f]{32}", channel)
        ):
            return None
        binding = cls(hass, entry, user, session_id, channel)
        binding._revoked = False
        return binding if binding.channels(user.id) else None

    def revoke(self) -> None:
        """Withdraw consent without waiting for journal I/O."""
        self._revoked = True
        self._journal = None

    def resolve(self, principal: str, session_id: str) -> Attempts | None:
        """Resolve only the journal opened by this grant, for its exact HA session."""
        if session_id != self._session_id or not self.channels(principal) or self._journal is None:
            return None
        journal = self._journal()
        return journal if journal is not None and journal.available else None

    def channels(self, principal: str) -> tuple[str, ...]:
        """Recheck the session and exact loaded configuration on every access."""
        entry = self._entry
        token = self._hass.auth.async_get_refresh_token(self._session_id)
        if (
            self._revoked
            or self._hass.is_stopping
            or token is None
            or token.user is not self._user
            or token.token_type != TOKEN_TYPE_NORMAL
            or not self._user.is_active
            or self._user.system_generated
            or (token.expire_at is not None and not token.expire_at > time())
            or entry.domain != DOMAIN
            or entry.data.get(CONF_INSTANCE_TYPE) != INSTANCE_TYPE_ZONE
            or self._hass.config_entries.async_get_entry(entry.entry_id) is not entry
            or entry.state is not ConfigEntryState.LOADED
            or entry.disabled_by is not None
            or entry.data is not self._data
            or entry.options is not self._options
            or self._coordinator is None
            or self._hass.data.get(DOMAIN, {}).get(entry.entry_id) is not self._coordinator
            # Consent can arrive after settings changed but before Core reloads.
            or not self._coordinator.coverage_config_current
        ):
            self.revoke()
            return ()
        return (self._channel,) if principal == self._user.id else ()

    async def async_open(
        self, current: Callable[[], Snapshot | None], *, initialize: bool = False
    ) -> Attempts | None:
        """Scope visibility to this grant; keep durable duplicate fences across grants.

        Capture fixed_publication with the qualified inputs, not on each read.
        Never stamp an old observation with a later poll's token. Source identity,
        policy, freshness and complete material evidence remain provider duties.
        """

        def scoped() -> Snapshot | None:
            if not self.channels(self._user.id):
                return None
            observation = current()
            encoded = _snapshot_generation(observation)
            if (
                observation is None
                or encoded is None
                or observation.publication is None
                or observation.publication is not self._coordinator.fixed_publication
                or observation.publication is self._expired
            ):
                return None
            data: CoordinatorData = self._coordinator.data
            checked = data.last_successful_feed_check
            now = datetime.fromtimestamp(time(), UTC)
            elapsed: float = self._coordinator.fixed_publication_age()
            # A generous provider deadline cannot outlive a missed poll. Use
            # the later clock for source age even if wall time stalls.
            if (
                checked is None
                or not 0 <= elapsed < DEFAULT_SCAN_INTERVAL
                or not 0 <= (now - checked).total_seconds() < DEFAULT_SCAN_INTERVAL
            ):
                self._expired = observation.publication
                return None
            if self._age_token is not observation.publication:
                self._age_token = observation.publication
                self._latest_check = checked
            self._latest_check = max(self._latest_check, now, checked + timedelta(seconds=elapsed))
            if not _corroborated(data, observation, self._latest_check):
                return None
            generation = hashlib.sha256(self._epoch + encoded).hexdigest()
            return replace(observation, generation=generation)

        if not self.channels(self._user.id):
            return None
        journal = await Attempts.async_open(
            self._hass,
            self._entry.entry_id,
            enabled=True,
            initialize=initialize,
            current_snapshot=scoped,
            is_bound=self.channels,
        )
        if journal is not None and not self.channels(self._user.id):
            await journal.async_close()
            return None
        if journal is not None:
            self._journal = ref(journal)
        return journal
