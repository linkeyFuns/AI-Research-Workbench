"""Data-protection rules: classification, secret detection, raw-data protection.

These checks run before anything is written, exported or sent outwards. They
report findings; they never delete, rewrite or clean up on their own.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .errors import SafetyError
from .models import DataClassification
from .paths import resolve_within

TEXT_SUFFIXES = {
    ".csv", ".json", ".md", ".py", ".svg", ".txt", ".toml", ".yaml", ".yml",
    ".ini", ".cfg", ".env", ".sh", ".ps1", ".ipynb",
}

SECRET_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("private-key", re.compile(r"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("api-token", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    (
        "assigned-credential",
        re.compile(
            r"(?i)\b(api[_-]?key|secret[_-]?key|access[_-]?token|passwd|password)\b"
            r"\s*[:=]\s*[\"']?[A-Za-z0-9/+_.-]{16,}[\"']?"
        ),
    ),
)

_MAX_SCAN_BYTES = 5 * 1024 * 1024


@dataclass(frozen=True)
class SecretFinding:
    path: str
    line: int
    rule: str
    preview: str

    def as_dict(self) -> dict[str, object]:
        return {"path": self.path, "line": self.line, "rule": self.rule, "preview": self.preview}


def _preview(match: re.Match[str]) -> str:
    """Report the hit length only; no part of the credential is reproduced."""
    return f"redacted ({len(match.group(0))} chars)"


def scan_text(text: str, label: str) -> list[SecretFinding]:
    findings: list[SecretFinding] = []
    for number, line in enumerate(text.splitlines(), start=1):
        for rule, pattern in SECRET_RULES:
            match = pattern.search(line)
            if match:
                findings.append(SecretFinding(label, number, rule, _preview(match)))
    return findings


def scan_paths(paths: list[Path], root: Path) -> list[SecretFinding]:
    """Scan text-like files under ``root``; binary and oversized files are skipped."""
    findings: list[SecretFinding] = []
    for path in paths:
        try:
            if path.suffix.lower() not in TEXT_SUFFIXES or not path.is_file():
                continue
            if path.stat().st_size > _MAX_SCAN_BYTES:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        try:
            label = path.resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            label = path.name
        findings.extend(scan_text(text, label))
    return findings


def redact(text: str) -> str:
    """Mask credentials and personal absolute paths before anything is logged."""
    for _, pattern in SECRET_RULES:
        text = pattern.sub("[redacted]", text)
    return re.sub(r"(?i)([A-Z]:\\|/home/|/Users/)[^\s\"']*", r"\1…", text)


def check_external_transfer(workspace, classification: DataClassification | None, label: str) -> None:
    """Refuse outward transfer unless the data is explicitly public.

    An unknown classification is treated as not transferable.
    """
    policy = workspace.config.external_transfer
    if policy == "deny":
        raise SafetyError(
            f"External transfer is disabled for this workspace; refused: {label}"
        )
    if classification is not DataClassification.public:
        raise SafetyError(
            f"Only public data may leave the workspace; {label} is "
            f"{classification.value if classification else 'unclassified'}"
        )


def assert_writable(workspace, relative: str) -> Path:
    """Resolve a path for writing, refusing the protected raw-data area."""
    path = resolve_within(workspace.root, relative)
    raw = workspace.directory("datasets_raw")
    if path == raw or raw in path.parents:
        raise SafetyError(
            f"Raw data is read-only: {relative!r} is inside {workspace.relative(raw)}"
        )
    return path


def assert_raw_unchanged(workspace, relative: str, expected_sha256: str) -> None:
    """Confirm a raw file still matches the digest recorded at registration."""
    from .hashing import sha256_file

    path = resolve_within(workspace.root, relative)
    actual = sha256_file(path)
    if actual != expected_sha256:
        raise SafetyError(
            f"Raw data changed since registration: {relative} "
            f"(recorded {expected_sha256[:12]}…, found {actual[:12]}…)"
        )
