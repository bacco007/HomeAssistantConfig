"""Logging."""

# region #-- imports --#
import sys

# endregion


class Logger:
    """Provide functions for managing log messages."""

    def __init__(self, unique_id: str | None = None, prefix: str = ""):
        """Initialise."""
        self._unique_id: str | None = unique_id
        self._prefix: str = prefix

    def format(self, message: str, include_lineno: bool = False) -> str:
        """Format a log message in the correct format."""
        caller = sys._getframe(1)
        line_no = f" --> line: {caller.f_lineno}" if include_lineno else ""
        unique_id = f" ({self._unique_id})" if self._unique_id else ""
        return f"{self._prefix}{caller.f_code.co_name}{unique_id}{line_no} --> {message}"
