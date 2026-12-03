"""Regression tests for the manifest-driven package builder."""

from __future__ import annotations

import hashlib
import os
import sys
import tempfile
import unittest
from pathlib import Path
import zipfile

TOOLKIT = Path(__file__).resolve().parents[1]
if str(TOOLKIT) not in sys.path:
    sys.path.insert(0, str(TOOLKIT))

from build_workbench_package import build, read_manifest  # noqa: E402


class PackageBuilderTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "workbench"
        self.root.mkdir()
        self.manifest = self.root / "MANIFEST.sha256"
        self.output = Path(self.temp.name) / "package.zip"

    def write_manifest(self, entries: dict[str, str]) -> None:
        rows = [f"{digest}  {name}" for name, digest in sorted(entries.items())]
        self.manifest.write_text("\n".join(rows) + "\n", encoding="utf-8")

    def test_manifest_rejects_parent_traversal(self) -> None:
        self.manifest.write_text(f"{'a' * 64}  ../outside.txt\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Unsafe manifest path"):
            read_manifest(self.manifest)

    def test_manifest_rejects_windows_drive_path(self) -> None:
        self.manifest.write_text(f"{'a' * 64}  C:/outside.txt\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Unsafe manifest path"):
            read_manifest(self.manifest)

    def test_manifest_rejects_duplicate_paths(self) -> None:
        digest = "a" * 64
        self.manifest.write_text(f"{digest}  figure.svg\n{digest}  figure.svg\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicated"):
            read_manifest(self.manifest)

    def test_build_refuses_changed_file_hash(self) -> None:
        source = self.root / "figure.svg"
        source.write_text("<svg/>", encoding="utf-8")
        self.write_manifest({"figure.svg": "0" * 64})
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            build(self.root, self.manifest, self.output, refresh=False, additions=[])
        self.assertFalse(self.output.exists())

    def test_build_refuses_implicit_addition(self) -> None:
        source = self.root / "figure.svg"
        source.write_text("<svg/>", encoding="utf-8")
        self.write_manifest({"figure.svg": hashlib.sha256(source.read_bytes()).hexdigest()})
        with self.assertRaisesRegex(ValueError, "requires --refresh-manifest"):
            build(self.root, self.manifest, self.output, refresh=False, additions=["new.md"])

    def test_build_refuses_output_inside_workbench(self) -> None:
        source = self.root / "figure.svg"
        source.write_text("<svg/>", encoding="utf-8")
        original = source.read_bytes()
        self.write_manifest({"figure.svg": hashlib.sha256(original).hexdigest()})
        with self.assertRaisesRegex(ValueError, "Output ZIP must be outside"):
            build(self.root, self.manifest, source, refresh=False, additions=[])
        self.assertEqual(source.read_bytes(), original)
        self.assertFalse(self.output.exists())

    def test_build_refuses_symlink_that_escapes_root(self) -> None:
        outside = Path(self.temp.name) / "outside.txt"
        outside.write_text("outside", encoding="utf-8")
        link = self.root / "linked.txt"
        try:
            os.symlink(outside, link)
        except (OSError, NotImplementedError):
            self.skipTest("Symlink creation is unavailable in this environment")
        self.write_manifest({"linked.txt": hashlib.sha256(outside.read_bytes()).hexdigest()})
        with self.assertRaisesRegex(ValueError, "outside the workbench root"):
            build(self.root, self.manifest, self.output, refresh=False, additions=[])

    def test_explicit_refresh_builds_deterministic_archive(self) -> None:
        first = self.root / "a.md"
        second = self.root / "b.svg"
        first.write_text("A\n", encoding="utf-8")
        second.write_text("<svg/>", encoding="utf-8")
        self.write_manifest({"a.md": "0" * 64})

        result1 = build(self.root, self.manifest, self.output, refresh=True, additions=["b.svg"])
        bytes1 = self.output.read_bytes()
        result2 = build(self.root, self.manifest, self.output, refresh=False, additions=[])
        bytes2 = self.output.read_bytes()

        self.assertEqual(bytes1, bytes2)
        self.assertEqual(result1["sha256"], result2["sha256"])
        self.assertEqual(result2["files"], 2)
        with zipfile.ZipFile(self.output) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(
                set(archive.namelist()),
                {
                    "AI-Research-Workbench/a.md",
                    "AI-Research-Workbench/b.svg",
                    "AI-Research-Workbench/MANIFEST.sha256",
                },
            )
            embedded = archive.read("AI-Research-Workbench/MANIFEST.sha256").decode("utf-8")
            self.assertIn("  b.svg\n", embedded)


if __name__ == "__main__":
    unittest.main()
