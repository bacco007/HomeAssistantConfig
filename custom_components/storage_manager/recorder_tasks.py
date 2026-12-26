"""Jobs on the recorder thread, through its task queue (internal API, guarded).

Writing next to the recorder from another thread risks locks and lost
cache updates; a job queued as a recorder task runs between its commits.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.recorder import get_instance

__all__ = ["async_run_on_recorder", "tasks_available"]


def tasks_available() -> bool:
    """Whether jobs can run on the recorder thread (internal API, guarded)."""
    try:
        from homeassistant.components.recorder.tasks import (  # noqa: PLC0415
            RecorderTask,  # noqa: F401
        )
    except ImportError:  # pragma: no cover - recorder internals changed
        return False
    return True


def _make_task(
    job: Callable[[Any], None],
    done: Callable[[BaseException | None], None],
    *,
    commit_before: bool = True,
) -> Any:
    """Wrap ``job`` in a recorder task; None if the internals moved.

    ``commit_before``: the recorder commits what it holds before the job (a job
    that only reads the recorder's own state needs no commit).
    """
    try:
        from homeassistant.components.recorder.tasks import (  # noqa: PLC0415
            RecorderTask,
        )
    except ImportError:  # pragma: no cover - recorder internals changed
        return None

    commit = commit_before

    class _StorageManagerTask(RecorderTask):
        commit_before = commit

        def run(self, instance: Any) -> None:
            try:
                job(instance)
            except Exception as err:  # noqa: BLE001 - handed to the caller
                done(err)
                return
            done(None)

    return _StorageManagerTask()


class _Dropped(Exception):
    """The recorder skipped the job: the commit before it failed."""


RECORDER_ALIVE_CHECK = 30  # seconds between looks at the recorder thread


def _alive(instance: Any) -> bool:
    """Whether the recorder thread still runs (unknown counts as running)."""
    is_alive = getattr(instance, "is_alive", None)
    return bool(is_alive()) if callable(is_alive) else True


async def async_run_on_recorder(
    hass: HomeAssistant, job: Callable[[Any], None], *, commit_before: bool = True
) -> bool:
    """Run ``job`` on the recorder thread. False if that is not possible.

    When the commit before the job fails, the recorder drops the job without a
    word (it logs the error and starts a new session). A second task behind it,
    which needs no commit, notices that: the job did not run then, so it is
    queued once more, and after that the caller gets an error.
    """
    for _ in range(2):
        ran = await _async_queue(hass, job, commit_before=commit_before)
        if ran is not None:
            return ran
    # Home Assistant 2026.10 keeps some of what it failed to save (when an
    # entity last reported) and fails on it again at every commit until a
    # restart; 2026.12 drops it, there the second try goes through
    raise HomeAssistantError("recorder_stuck")


async def _async_queue(
    hass: HomeAssistant, job: Callable[[Any], None], *, commit_before: bool
) -> bool | None:
    """Queue the job once and wait for it. None if the recorder dropped it."""
    loop = hass.loop
    future: Any = loop.create_future()

    def _resolve(err: BaseException | None) -> None:
        if not future.done():
            future.set_result(err)

    def done(err: BaseException | None) -> None:
        loop.call_soon_threadsafe(_resolve, err)

    task = _make_task(job, done, commit_before=commit_before)
    if task is None:  # pragma: no cover - recorder internals changed
        return False
    instance = get_instance(hass)
    if not _alive(instance):
        raise HomeAssistantError("recorder_stopped")
    instance.queue_task(task)
    if commit_before:
        # answers only when the job in front of it did not
        instance.queue_task(
            _make_task(lambda _instance: None, lambda _err: done(_Dropped()), commit_before=False)
        )
    # a long job is fine; a recorder thread that ended never answers, and
    # the lock the caller holds would stay taken for good
    while True:
        try:
            error = await asyncio.wait_for(asyncio.shield(future), RECORDER_ALIVE_CHECK)
            break
        except TimeoutError:
            if not _alive(instance):
                raise HomeAssistantError("recorder_stopped") from None
    if isinstance(error, _Dropped):
        return None
    if error is not None:
        raise HomeAssistantError(f"Recorder task failed: {error}") from error
    return True
