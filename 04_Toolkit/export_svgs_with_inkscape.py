#!/usr/bin/env python3
"""Export top-level SVG files to PDF and PNG with per-format provenance."""

from __future__ import annotations

import argparse
import hashlib
import json
import locale
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def positive_int(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a positive integer") from exc
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return parsed


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_version(inkscape: Path) -> dict[str, Any]:
    record: dict[str, Any] = {
        "command": [str(inkscape), "--version"],
        "exit_code": None,
        "stdout": "",
        "stderr": "",
        "launch_error": None,
    }
    try:
        result = subprocess.run(
            [str(inkscape), "--version"],
            capture_output=True,
            encoding=locale.getpreferredencoding(False),
            errors="replace",
            check=False,
        )
    except OSError as exc:
        record["launch_error"] = f"{type(exc).__name__}: {exc}"
    else:
        record.update(
            exit_code=result.returncode,
            stdout=result.stdout,
            stderr=result.stderr,
        )
    return record


def export_one(
    inkscape: Path,
    source: Path,
    output: Path,
    export_type: str,
    png_dpi: int,
) -> dict[str, Any]:
    command = [str(inkscape), str(source), f"--export-type={export_type}"]
    if export_type == "png":
        command.append(f"--export-dpi={png_dpi}")
    command.append(f"--export-filename={output}")
    record: dict[str, Any] = {
        "path": str(output),
        "command": command,
        "status": "failed",
        "exit_code": None,
        "sha256": None,
        "stdout": "",
        "stderr": "",
        "error": None,
    }
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            encoding=locale.getpreferredencoding(False),
            errors="replace",
            check=False,
        )
    except OSError as exc:
        record["error"] = f"{type(exc).__name__}: {exc}"
        return record

    record["exit_code"] = result.returncode
    record["stdout"] = result.stdout
    record["stderr"] = result.stderr
    if result.returncode != 0:
        record["error"] = f"Inkscape exited with {result.returncode}"
        return record
    if not output.is_file():
        record["error"] = "Inkscape returned 0 but the output file does not exist"
        return record

    try:
        record["sha256"] = sha256_file(output)
    except OSError as exc:
        record["error"] = f"Could not hash output: {type(exc).__name__}: {exc}"
        return record
    record["status"] = "passed"
    return record


def write_report(path: Path, report: dict[str, Any]) -> None:
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Export top-level SVG files to PDF and PNG. This performs format "
            "conversion only; it does not run style or GUI audits."
        )
    )
    parser.add_argument("--inkscape", required=True, type=Path, help="path to Inkscape CLI")
    parser.add_argument("--input-dir", required=True, type=Path, help="directory containing SVG files")
    parser.add_argument("--output-dir", required=True, type=Path, help="new directory for outputs and JSON report")
    parser.add_argument("--png-dpi", type=positive_int, default=300, help="PNG export DPI (default: 300)")
    args = parser.parse_args()

    args.inkscape = args.inkscape.expanduser().resolve()
    args.input_dir = args.input_dir.expanduser().resolve()
    args.output_dir = args.output_dir.expanduser().resolve()
    if not args.inkscape.is_file():
        parser.error(f"Inkscape CLI not found: {args.inkscape}")
    if not args.input_dir.is_dir():
        parser.error(f"SVG input directory not found: {args.input_dir}")
    if args.output_dir.exists():
        parser.error(f"Output directory already exists; choose a new path: {args.output_dir}")
    args.svg_files = sorted(
        (path for path in args.input_dir.iterdir() if path.is_file() and path.suffix.lower() == ".svg"),
        key=lambda path: path.name.casefold(),
    )
    if not args.svg_files:
        parser.error(f"No top-level SVG files found in: {args.input_dir}")
    output_names: dict[str, str] = {}
    for source in args.svg_files:
        for suffix in (".pdf", ".png"):
            name = f"{source.stem}{suffix}"
            key = name.casefold()
            previous = output_names.get(key)
            if previous is not None:
                parser.error(
                    "Input SVG filenames collide for case-insensitive output paths: "
                    f"{previous!r} and {source.name!r}"
                )
            output_names[key] = source.name
    return args


def main() -> int:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=False)

    report: dict[str, Any] = {
        "schema_version": "1.0",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "runtime": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "console_encoding": locale.getpreferredencoding(False),
        },
        "inkscape": run_version(args.inkscape),
        "input_dir": str(args.input_dir),
        "output_dir": str(args.output_dir),
        "png_dpi": args.png_dpi,
        "scope": "top-level SVG files only; no recursion, style audit, or GUI roundtrip",
        "results": [],
    }

    for source in args.svg_files:
        row: dict[str, Any] = {
            "source": str(source),
            "source_sha256": None,
            "status": "failed",
            "outputs": {},
        }
        pdf = args.output_dir / f"{source.stem}.pdf"
        png = args.output_dir / f"{source.stem}.png"
        try:
            row["source_sha256"] = sha256_file(source)
        except OSError as exc:
            error = f"Could not hash source: {type(exc).__name__}: {exc}"
            row["outputs"] = {
                "pdf": {
                    "path": str(pdf),
                    "status": "failed",
                    "exit_code": None,
                    "sha256": None,
                    "error": error,
                },
                "png": {
                    "path": str(png),
                    "status": "failed",
                    "exit_code": None,
                    "sha256": None,
                    "error": error,
                },
            }
            report["results"].append(row)
            continue

        row["outputs"] = {
            "pdf": export_one(args.inkscape, source, pdf, "pdf", args.png_dpi),
            "png": export_one(args.inkscape, source, png, "png", args.png_dpi),
        }
        successes = sum(output["status"] == "passed" for output in row["outputs"].values())
        row["status"] = "passed" if successes == 2 else "partial" if successes == 1 else "failed"
        report["results"].append(row)

    report_path = args.output_dir / "batch_export_report.json"
    write_report(report_path, report)
    overall = [row["status"] for row in report["results"]]
    print(json.dumps({"report": str(report_path), "files": len(overall), "status": overall}, ensure_ascii=False))
    return 0 if overall and all(status == "passed" for status in overall) else 1


if __name__ == "__main__":
    raise SystemExit(main())
