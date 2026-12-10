"""Typed errors so CLI and API callers can map failures to exit codes."""

from __future__ import annotations


class WorkbenchError(Exception):
    """Base class for every error raised on purpose by this package."""

    exit_code = 1


class ConfigError(WorkbenchError):
    """Workspace configuration is missing, unreadable or inconsistent."""

    exit_code = 2


class ValidationError(WorkbenchError):
    """A research object or task file violates its schema."""

    exit_code = 3


class StorageError(WorkbenchError):
    """The SQLite index or the file index is inconsistent."""

    exit_code = 4


class SafetyError(WorkbenchError):
    """An operation would cross a data-protection boundary."""

    exit_code = 5


class GateError(WorkbenchError):
    """A release-gate transition is not allowed in the current state."""

    exit_code = 6


class NotFound(WorkbenchError):
    """A referenced research object does not exist."""

    exit_code = 7
