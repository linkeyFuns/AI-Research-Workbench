"""Path confinement.

Every workspace file access goes through here so a symlink or a crafted
relative path cannot reach data outside the declared workspace root.
"""

from __future__ import annotations

from pathlib import Path, PurePosixPath, PureWindowsPath

from .errors import SafetyError


def _reject_unsafe_relative(relative: str) -> PurePosixPath:
    pure = PurePosixPath(relative)
    windows = PureWindowsPath(relative)
    if (
        not relative
        or pure.is_absolute()
        or windows.is_absolute()
        or windows.drive
        or ".." in pure.parts
        or "\\" in relative
        or ":" in relative
        or pure.as_posix() != relative
    ):
        raise SafetyError(f"Unsafe relative path: {relative!r}")
    return pure


def resolve_within(root: Path, candidate: str | Path) -> Path:
    """Resolve ``candidate`` and refuse anything that lands outside ``root``.

    ``root`` is resolved first, so a symlinked workspace root is allowed while
    a symlink *inside* the workspace that points outside is rejected.
    """
    root_resolved = root.resolve()
    if isinstance(candidate, Path) and candidate.is_absolute():
        target = candidate
    else:
        target = root_resolved.joinpath(*_reject_unsafe_relative(str(candidate)).parts)
    resolved = target.resolve()
    if not resolved.is_relative_to(root_resolved):
        raise SafetyError(f"Path escapes the workspace root: {candidate!r}")
    return resolved


def relative_posix(root: Path, path: Path) -> str:
    """Workspace-relative POSIX path, used as the stable file key in SQLite."""
    return path.resolve().relative_to(root.resolve()).as_posix()


def is_symlink_escape(root: Path, path: Path) -> bool:
    """True when ``path`` resolves outside ``root`` without raising."""
    try:
        resolve_within(root, path if path.is_absolute() else path.relative_to(root))
    except (SafetyError, ValueError, OSError):
        return True
    return False


def ensure_directory(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path
