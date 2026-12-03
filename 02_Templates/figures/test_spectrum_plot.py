"""Behavior checks for the spectrum CLI; no external style kernel required."""

import subprocess
import sys
import tempfile
import unittest
import hashlib
import json
from pathlib import Path

SCRIPT = Path(__file__).with_name("spectrum_plot.py")


class SpectrumCliTest(unittest.TestCase):
    def test_portable_default_creates_traced_outputs_without_external_kernel(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "input.csv"
            source.write_text("wavelength,intensity\n500,1\n501,0.5\n", encoding="utf-8")
            output = base / "result"
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(source), "--out", str(output),
                 "--wavelength-unit", "nm", "--medium", "unspecified",
                 "--intensity-label", "Intensity (a.u.)", "--source-kind", "simulation"],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            for name in ("input.csv", "provenance.txt", "spectrum.svg", "spectrum.pdf", "spectrum.png"):
                self.assertTrue((output / name).is_file(), name)
            self.assertIn("Style kernel: built-in", (output / "provenance.txt").read_text(encoding="utf-8"))
            self.assertEqual((output / "input.csv").read_bytes(), source.read_bytes())
            for name, original, label in (
                ("spectrum_plot.py", SCRIPT, "Script SHA-256"),
                ("data_plot_palette.json", SCRIPT.parents[2] / "01_Design_System/data_plot_palette.json", "Data palette SHA-256"),
            ):
                copied = (output / name).read_bytes()
                self.assertEqual(copied, original.read_bytes())
                self.assertIn(f"{label}: {hashlib.sha256(copied).hexdigest()}",
                              (output / "provenance.txt").read_text(encoding="utf-8"))

    def test_explicit_kernel_and_profile_are_archived(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "input.csv"
            source.write_text("wavelength,intensity\n500,1\n501,0.5\n", encoding="utf-8")
            kernel = base / "custom.py"
            kernel.write_text("def apply_figure_style(**kwargs):\n    pass\n", encoding="utf-8")
            profile = base / "custom.json"
            profile.write_text(json.dumps({"roles": {"body": {"font-size": 8, "fill": "#000000"},
                                                        "canvas": {"fill": "#ffffff"}},
                                           "typography": {"font_names": ["DejaVu Sans"]}}), encoding="utf-8")
            output = base / "result"
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(source), "--out", str(output),
                 "--style-kernel", str(kernel), "--profile", str(profile),
                 "--wavelength-unit", "nm", "--medium", "unspecified",
                 "--intensity-label", "Intensity (a.u.)", "--source-kind", "simulation"],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            provenance = (output / "provenance.txt").read_text(encoding="utf-8")
            for archived, original, label in (("style_kernel.py", kernel, "Style kernel SHA-256"),
                                                ("profile.json", profile, "Profile SHA-256")):
                content = (output / archived).read_bytes()
                self.assertEqual(content, original.read_bytes())
                self.assertIn(f"{label}: {hashlib.sha256(content).hexdigest()}", provenance)


if __name__ == "__main__":
    unittest.main()
