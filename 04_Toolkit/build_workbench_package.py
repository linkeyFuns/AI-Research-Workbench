#!/usr/bin/env python3
"""Build the curated workbench ZIP from MANIFEST.sha256 without escaping its root."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import tempfile
from typing import Optional
import zipfile

CHUNK_SIZE = 1024 * 1024
ARCHIVE_ROOT = "AI-Research-Workbench"
FIXED_ZIP_TIME = (2026, 12, 3, 0, 0, 0)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_relative_path(relative: str, line_number: Optional[int] = None) -> PurePosixPath:
    pure = PurePosixPath(relative)
    windows = PureWindowsPath(relative)
    label = f" on line {line_number}" if line_number is not None else ""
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
        raise ValueError(f"Unsafe manifest path{label}: {relative!r}")
    return pure


def source_file(root: Path, relative: str) -> Path:
    source = root.joinpath(*safe_relative_path(relative).parts)
    resolved = source.resolve(strict=True)
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError(f"Manifest file resolves outside the workbench root: {relative!r}")
    if not resolved.is_file():
        raise FileNotFoundError(f"Manifest file is missing or not a file: {relative}")
    return resolved


def ensure_output_outside_root(root: Path, output: Path, manifest: Path) -> None:
    root_absolute = Path(os.path.abspath(root))
    output_absolute = Path(os.path.abspath(output))
    root_resolved = root.resolve()
    output_resolved = output.resolve()
    manifest_resolved = manifest.resolve()
    if (
        output_absolute == root_absolute
        or root_absolute in output_absolute.parents
        or output_resolved == root_resolved
        or root_resolved in output_resolved.parents
        or output_resolved == manifest_resolved
    ):
        raise ValueError("Output ZIP must be outside the workbench root and must not replace the manifest")


def read_manifest(path: Path) -> dict[str, str]:
    entries: dict[str, str] = {}
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            digest, relative = line.split("  ", 1)
        except ValueError as exc:
            raise ValueError(f"Manifest line {line_number} must use two spaces: {line!r}") from exc
        safe_relative_path(relative, line_number)
        if relative == "MANIFEST.sha256" or relative in entries:
            raise ValueError(f"Manifest path is excluded or duplicated on line {line_number}: {relative!r}")
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError(f"Invalid SHA-256 on manifest line {line_number}")
        entries[relative] = digest
    if not entries:
        raise ValueError("Manifest has no package files")
    return entries


def write_manifest(path: Path, entries: dict[str, str]) -> None:
    rows = [f"{entries[name]}  {name}" for name in sorted(entries)]
    path.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")


def archive_info(name: str) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(name, date_time=FIXED_ZIP_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o100644 << 16
    info.create_system = 3
    info._compresslevel = 6
    return info


def write_file_to_zip(archive: zipfile.ZipFile, source: Path, name: str) -> None:
    info = archive_info(name)
    with source.open("rb") as src, archive.open(info, "w", force_zip64=True) as dst:
        for chunk in iter(lambda: src.read(CHUNK_SIZE), b""):
            dst.write(chunk)


def build(root: Path, manifest: Path, output: Path, refresh: bool, additions: list[str]) -> dict[str, object]:
    root = root.resolve()
    manifest = manifest.resolve()
    output = output.absolute()
    ensure_output_outside_root(root, output, manifest)
    entries = read_manifest(manifest)
    if additions and not refresh:
        raise ValueError("--add requires --refresh-manifest so the new file is explicitly hashed")

    for relative in additions:
        if relative == "MANIFEST.sha256":
            raise ValueError(f"Unsafe path supplied to --add: {relative!r}")
        pure = safe_relative_path(relative)
        if relative in entries:
            raise ValueError(f"Path is already in the manifest: {relative!r}")
        entries[relative] = ""

    mismatches: list[str] = []
    for relative, expected in list(entries.items()):
        source = source_file(root, relative)
        actual = sha256_file(source)
        if refresh:
            entries[relative] = actual
        elif actual != expected:
            mismatches.append(relative)
    if mismatches:
        raise ValueError("Manifest SHA-256 mismatch: " + ", ".join(mismatches[:10]))

    if refresh:
        write_manifest(manifest, entries)
    manifest_bytes = manifest.read_bytes()
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(prefix=output.stem + ".", suffix=".tmp", dir=output.parent)
    os.close(fd)
    temporary = Path(temporary_name)
    try:
        with zipfile.ZipFile(temporary, "w", allowZip64=True) as archive:
            for relative in sorted(entries):
                source = source_file(root, relative)
                write_file_to_zip(archive, source, f"{ARCHIVE_ROOT}/{relative}")
            info = archive_info(f"{ARCHIVE_ROOT}/MANIFEST.sha256")
            archive.writestr(info, manifest_bytes)
        with zipfile.ZipFile(temporary, "r") as archive:
            bad_entry = archive.testzip()
            if bad_entry is not None:
                raise zipfile.BadZipFile(f"CRC verification failed for {bad_entry}")
            expected_names = {f"{ARCHIVE_ROOT}/{name}" for name in entries}
            expected_names.add(f"{ARCHIVE_ROOT}/MANIFEST.sha256")
            actual_names = set(archive.namelist())
            if actual_names != expected_names:
                missing = sorted(expected_names - actual_names)
                unexpected = sorted(actual_names - expected_names)
                raise ValueError(f"Archive membership mismatch; missing={missing[:5]}, unexpected={unexpected[:5]}")
        os.replace(temporary, output)
    finally:
        if temporary.exists():
            temporary.unlink()

    return {
        "output": str(output),
        "files": len(entries),
        "archive_entries": len(entries) + 1,
        "bytes": output.stat().st_size,
        "sha256": sha256_file(output),
        "crc_check": "passed",
        "manifest_refresh": refresh,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="workbench root containing MANIFEST.sha256")
    parser.add_argument("--manifest", type=Path, default=Path("MANIFEST.sha256"), help="manifest path, relative to --root unless absolute")
    parser.add_argument("--output", type=Path, required=True, help="output ZIP, relative to --root unless absolute")
    parser.add_argument("--refresh-manifest", action="store_true", help="recalculate hashes for listed files before packaging")
    parser.add_argument("--add", action="append", default=[], help="explicitly add one path to the manifest; requires --refresh-manifest")
    args = parser.parse_args()

    root = args.root.resolve()
    manifest = args.manifest if args.manifest.is_absolute() else root / args.manifest
    output = args.output if args.output.is_absolute() else root / args.output
    try:
        result = build(root, manifest, output, args.refresh_manifest, args.add)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
