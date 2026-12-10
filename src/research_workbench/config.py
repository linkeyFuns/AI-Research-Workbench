"""Workspace configuration.

The research workspace lives outside the public software repository. Its
location comes from a configuration file or an explicit argument, never from a
hard-coded personal path, and it must work on both Windows and Linux.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

import yaml
from pydantic import Field, field_validator

from .errors import ConfigError
from .models import DataClassification, StrictModel
from .paths import resolve_within

WORKSPACE_FILE = "workspace.yaml"
ENVIRONMENT_VARIABLE = "RWB_WORKSPACE"

DEFAULT_DIRECTORIES: dict[str, str] = {
    "projects": "projects",
    "experiments": "experiments",
    "datasets_raw": "datasets/raw",
    "datasets_processed": "datasets/processed",
    "simulations": "simulations",
    "references": "references",
    "knowledge": "knowledge",
    "workflows": "workflows",
    "runs": "runs",
    "artifacts": "artifacts",
    "reviews": "reviews",
    "backups": "backups",
}


class WorkspaceConfig(StrictModel):
    schema_version: Literal[1] = 1
    workspace_id: str = Field(min_length=1, pattern=r"^[A-Za-z][A-Za-z0-9_-]{0,59}$")
    root: str = Field(default=".", description="Workspace root, relative to workspace.yaml.")
    default_classification: DataClassification = DataClassification.internal
    external_transfer: Literal["deny", "public_only"] = "deny"
    directories: dict[str, str] = Field(default_factory=lambda: dict(DEFAULT_DIRECTORIES))
    public_data_allowlist: list[str] = Field(default_factory=list)

    @field_validator("directories")
    @classmethod
    def _known_directories(cls, value: dict[str, str]) -> dict[str, str]:
        unknown = sorted(set(value) - set(DEFAULT_DIRECTORIES))
        if unknown:
            raise ValueError(f"Unknown workspace directories: {', '.join(unknown)}")
        return {**DEFAULT_DIRECTORIES, **value}


class Workspace:
    """A resolved workspace: configuration plus the directories it declares."""

    def __init__(self, config: WorkspaceConfig, config_path: Path):
        self.config = config
        self.config_path = config_path
        self.root = (config_path.parent / config.root).resolve()

    @property
    def database_path(self) -> Path:
        return self.root / ".rwb" / "index.sqlite3"

    def directory(self, name: str) -> Path:
        try:
            relative = self.config.directories[name]
        except KeyError:
            raise ConfigError(f"Unknown workspace directory: {name!r}") from None
        return resolve_within(self.root, relative)

    def all_directories(self) -> dict[str, Path]:
        return {name: self.directory(name) for name in self.config.directories}

    def create_directories(self) -> None:
        for path in self.all_directories().values():
            path.mkdir(parents=True, exist_ok=True)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)

    def resolve(self, relative: str) -> Path:
        return resolve_within(self.root, relative)

    def relative(self, path: Path) -> str:
        return path.resolve().relative_to(self.root).as_posix()


def default_config(workspace_id: str) -> WorkspaceConfig:
    return WorkspaceConfig(workspace_id=workspace_id)


def write_config(path: Path, config: WorkspaceConfig) -> None:
    payload = config.model_dump(mode="json")
    path.write_text(
        yaml.safe_dump(payload, allow_unicode=True, sort_keys=True, default_flow_style=False),
        encoding="utf-8",
        newline="\n",
    )


def load_workspace(location: str | Path | None = None) -> Workspace:
    """Load a workspace from an explicit path, ``RWB_WORKSPACE`` or the cwd."""
    candidate = location or os.environ.get(ENVIRONMENT_VARIABLE) or Path.cwd()
    path = Path(candidate).expanduser()
    if path.is_dir():
        path = path / WORKSPACE_FILE
    if not path.is_file():
        raise ConfigError(
            f"No {WORKSPACE_FILE} at {path}. Run 'rwb init' or pass --workspace."
        )
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
        config = WorkspaceConfig.model_validate(raw)
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise ConfigError(f"Cannot read {path}: {exc}") from None
    except Exception as exc:  # pydantic validation
        raise ConfigError(f"Invalid {path}: {exc}") from None
    workspace = Workspace(config, path.resolve())
    if not workspace.root.is_dir():
        raise ConfigError(f"Workspace root does not exist: {workspace.root}")
    return workspace
