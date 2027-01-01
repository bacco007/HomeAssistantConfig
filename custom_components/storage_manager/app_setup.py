"""Install and start an app through the Supervisor, and show a setup step by step.

Used for InfluxDB (influx.py) and Grafana (grafana.py). A setup goes on in the
background when the page is left; the step at work, or the one that failed with
its reason, stays readable, and the setup can be started again.
"""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable, Iterator, Sequence
from contextlib import contextmanager
import logging
import os
import time
from typing import Any, NotRequired, TypedDict, Unpack

import aiohttp
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from . import addons

_LOGGER = logging.getLogger(__name__)

INSTALL, START = "install", "start"
# an app is slow to start on a small computer, slower the first time
START_TIMEOUT = 300
START_LOOK = 3

type Work = Callable[[], Awaitable[None]]


class About(TypedDict):
    """The steps of another setup this one belongs to."""

    # done already, or to come
    before: NotRequired[list[str]]
    after: NotRequired[list[str]]


class SetupState(About):
    """A setup at work, or as it failed."""

    steps: list[str]
    # the one at work, or that failed
    step: str
    error: str | None


class AppError(HomeAssistantError):
    """The Supervisor did not do it; the message is the panel's key."""

    def __init__(self, key: str) -> None:
        """``key``: the step that failed."""
        super().__init__(f"app_{key}")
        self.key = key


def supervisor(hass: HomeAssistant) -> Any:
    """The Supervisor's client."""
    # Imported lazily: hassio is only an after_dependency.
    from homeassistant.components.hassio import get_supervisor_client  # noqa: PLC0415

    return get_supervisor_client(hass)


def connection(hass: HomeAssistant) -> tuple[aiohttp.ClientSession, str, dict[str, str]]:
    """How Home Assistant reaches the Supervisor: session, address and sign-in.

    Newer versions use a socket of their own, on which no token is wanted.
    """
    # Imported lazily: hassio is only an after_dependency.
    from homeassistant.components.hassio import handler  # noqa: PLC0415

    get = getattr(handler, "get_supervisor_connection", None)
    if get is None:
        token = os.environ.get("SUPERVISOR_TOKEN", "")
        return (
            async_get_clientsession(hass),
            f"http://{os.environ.get('SUPERVISOR', '')}",
            {"Authorization": f"Bearer {token}"},
        )
    way = get(hass)
    return way.session, str(way.base_url).rstrip("/"), dict(way.auth_headers)


def app_url(slug: str, port: int) -> str:
    """An app's address inside Home Assistant."""
    return f"http://{slug.replace('_', '-')}:{port}"


async def async_available(hass: HomeAssistant, slug: str) -> bool:
    """Whether the store has the app for this computer."""
    try:
        return bool((await supervisor(hass).store.addon_info(slug)).available)
    except Exception as err:  # noqa: BLE001 - Supervisor may be busy or older
        _LOGGER.debug("The app %s in the store: %s", slug, type(err).__name__)
        return False


async def async_install(hass: HomeAssistant, slug: str) -> None:
    """Install an app of the store."""
    try:
        await supervisor(hass).store.install_addon(slug)
    except Exception as err:
        _LOGGER.warning("The app %s was not installed: %s", slug, err)
        raise AppError(INSTALL) from err


async def async_start(hass: HomeAssistant, slug: str, answers: Work) -> None:
    """Start an app, unless it runs, and wait until ``answers`` raises nothing any more."""
    try:
        installed = await addons.async_installed(hass) or []
        if not any(a["slug"] == slug and a["state"] == "started" for a in installed):
            await supervisor(hass).addons.start_addon(slug)
    except Exception as err:
        _LOGGER.warning("The app %s did not start: %s", slug, err)
        raise AppError(START) from err
    until = time.monotonic() + START_TIMEOUT
    while True:
        try:
            await answers()
        except HomeAssistantError as err:
            _LOGGER.debug("Waiting for %s: %s (%s)", slug, err, getattr(err, "detail", ""))
            if time.monotonic() > until:
                _LOGGER.warning("The app %s does not answer: %s", slug, err)
                raise AppError(START) from err
            await asyncio.sleep(START_LOOK)
        else:
            return


class Setup:
    """A setup in the background, one step after the other."""

    def __init__(self, name: str) -> None:
        """``name``: of the task and in the log."""
        self._name = name
        self._task: asyncio.Task[None] | None = None
        self._claimed = False
        # None: nothing to say
        self.state: SetupState | None = None

    @property
    def running(self) -> bool:
        """Whether a setup is at work."""
        return self._task is not None and not self._task.done()

    @contextmanager
    def claimed(self, busy: HomeAssistantError) -> Iterator[None]:
        """While what was asked for is checked, a second one is refused with ``busy``."""
        if self._claimed or self.running:
            raise busy
        self._claimed = True
        try:
            yield
        finally:
            self._claimed = False

    def start(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry[Any],
        steps: Sequence[tuple[str, Work]],
        **about: Unpack[About],
    ) -> None:
        """Begin. What the last step leaves is the caller's to store, in that step.

        ``about``: said along with the steps.
        """
        self._task = entry.async_create_background_task(
            hass, self._async_run(steps, about), f"storage_manager_setup_{self._name}"
        )

    async def _async_run(self, steps: Sequence[tuple[str, Work]], about: About) -> None:
        names = [step for step, _work in steps]
        state: SetupState = {**about, "steps": names, "step": names[0], "error": None}
        self.state = state
        for step, work in steps:
            state["step"] = step
            try:
                await work()
            except HomeAssistantError as err:
                _LOGGER.warning("Setting up %s stopped at %s: %s", self._name, step, err)
                _LOGGER.debug("It was said: %s", getattr(err, "detail", ""))
                state["error"] = str(err)
                return
            except Exception:
                _LOGGER.exception("Setting up %s failed at %s", self._name, step)
                state["error"] = "setup_failed"
                return
        self.state = None

    async def async_wait(self) -> None:
        """Until it has ended (tests)."""
        if self._task is not None:
            await self._task

    def forget(self) -> None:
        """A failed setup is no longer shown."""
        self.state = None
