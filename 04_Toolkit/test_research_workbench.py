"""End-to-end checks through the same command used from chat."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from research_workbench import ROOT, file_digest, inkscape_path
from research_layout import SVG


TOOLKIT = ROOT / "04_Toolkit"
EXAMPLES = TOOLKIT / "workbench_examples"


class WorkbenchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inkscape = inkscape_path(None)
        if cls.inkscape is None:
            raise unittest.SkipTest("Inkscape CLI is required for end-to-end export.")
        try:
            import pptx  # noqa: F401
        except ImportError as exc:
            raise unittest.SkipTest("python-pptx is required for end-to-end export.") from exc

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)

    def run_task(self, task, name, *options, code=0):
        output = self.base / name
        command = [sys.executable, "-X", "utf8", str(TOOLKIT / "research_workbench.py"),
                   str(task), "--out", str(output), "--inkscape", str(self.inkscape), *options]
        run = subprocess.run(command, capture_output=True, encoding="utf-8", check=False)
        report = output / "report.json"
        self.assertEqual(run.returncode, code, report.read_text(encoding="utf-8") if report.exists() else run.stderr)
        return output, json.loads(report.read_text(encoding="utf-8"))

    def test_two_workflows_and_data_replacement(self):
        from pptx import Presentation

        plasma, plasma_report = self.run_task(EXAMPLES / "plasma.json", "plasma")
        materials, materials_report = self.run_task(EXAMPLES / "materials.json", "materials")
        self.assertEqual(plasma_report["status"], "generated")
        self.assertEqual(materials_report["status"], "generated")
        for delivery, dimensions in ((plasma, (841, 1189)), (materials, (420, 297))):
            svg = ET.parse(delivery / "outputs/poster/poster.svg").getroot()
            self.assertEqual([svg.get("width"), svg.get("height")], [f"{value}mm" for value in dimensions])
            self.assertGreater(len(list(svg.iter(f"{{{SVG}}}text"))), 4)
            self.assertTrue((delivery / "outputs/poster/poster.pdf").is_file())
            deck = Presentation(delivery / "outputs/meeting/presentation.pptx")
            self.assertGreaterEqual(len(deck.slides), 4)
            self.assertTrue(any(shape.has_text_frame and shape.text for slide in deck.slides for shape in slide.shapes))
            self.assertTrue(any(slide.has_notes_slide and slide.notes_slide.notes_text_frame.text for slide in deck.slides))
            if delivery == materials:
                self.assertTrue(any(shape.has_table for slide in deck.slides for shape in slide.shapes))
        old_plot = plasma / "outputs/profiles/figure.png"
        old_plot_hash = file_digest(old_plot)
        old_input = plasma / "inputs/profiles.csv"
        old_input_hash = file_digest(old_input)
        replacement = self.base / "new-profiles.csv"
        with old_input.open(encoding="utf-8", newline="") as original, replacement.open("w", encoding="utf-8", newline="") as file:
            rows, writer = csv.reader(original), csv.writer(file)
            writer.writerow(next(rows))
            for row in rows:
                writer.writerow([row[0], float(row[1]) * 0.37, *row[2:]])
        new, new_report = self.run_task(plasma / "task.json", "updated", "--replace-input", f"profiles={replacement}")
        self.assertEqual(new_report["status"], "generated")
        self.assertEqual(file_digest(old_input), old_input_hash)
        self.assertEqual(file_digest(old_plot), old_plot_hash)
        self.assertEqual(new_report["inputs"]["profiles"]["sha256"], file_digest(replacement))
        new_hash = file_digest(new / "outputs/profiles/figure.png")
        self.assertNotEqual(new_hash, old_plot_hash)
        self.assertNotEqual(file_digest(new / "outputs/poster/poster.png"), file_digest(plasma / "outputs/poster/poster.png"))
        new_deck = Presentation(new / "outputs/meeting/presentation.pptx")
        image_hashes = {hashlib.sha256(shape.image.blob).hexdigest() for slide in new_deck.slides
                        for shape in slide.shapes if hasattr(shape, "image")}
        self.assertIn(new_hash, image_hashes)

    def test_missing_fields_keep_independent_outputs(self):
        task = json.loads((EXAMPLES / "materials.json").read_text(encoding="utf-8"))
        for entry in task["inputs"]:
            entry["path"] = str((EXAMPLES / entry["path"]).resolve())
            if entry["id"] == "cells":
                entry.pop("source_reference")
        for item in task["outputs"]:
            if item["id"] == "points":
                item.pop("uncertainty_meaning")
            if item["id"] == "cells":
                item.pop("color_unit")
        path = self.base / "missing.json"
        path.write_text(json.dumps(task, ensure_ascii=False), encoding="utf-8")
        output, report = self.run_task(path, "missing", code=1)
        results = {entry["id"]: entry for entry in report["outputs"]}
        self.assertEqual(results["points"]["status"], "failed")
        self.assertIn("uncertainty", " ".join(results["points"]["issues"]))
        self.assertEqual(results["cells"]["status"], "draft")
        self.assertIn("来源待确认", results["cells"]["issues"])
        self.assertTrue(any("单位待确认" in issue for issue in results["cells"]["issues"]))
        self.assertEqual(results["device"]["status"], "generated")
        self.assertTrue((output / "outputs/meeting/presentation.pptx").is_file())
        self.assertTrue((output / "outputs/poster/poster.pdf").is_file())


if __name__ == "__main__":
    unittest.main()
