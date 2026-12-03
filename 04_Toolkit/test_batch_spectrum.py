import json
import subprocess
import sys
import tempfile
import unittest
import hashlib
import importlib.util
from unittest.mock import patch
from pathlib import Path

SCRIPT = Path(__file__).with_name("batch_spectrum.py")


class BatchSpectrumTest(unittest.TestCase):
    def test_journal_widths_are_applied_and_standards_snapshotted(self):
        import pymupdf
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'ok.csv').write_text('wavelength,intensity\n500,1\n501,0.5\n', encoding='utf-8')
            common = {'input': 'ok.csv', 'wavelength_unit': 'nm', 'medium': 'unspecified',
                      'intensity_label': 'Intensity', 'source_kind': 'simulation', 'text_size_pt': 8}
            jobs = [dict(common, id='one', journal='PST', column='single'),
                    dict(common, id='two', journal='PSST', column='double')]
            manifest = root / 'batch.json'
            manifest.write_text(json.dumps({'jobs': jobs}), encoding='utf-8')
            output = root / 'out'
            result = subprocess.run([sys.executable, str(SCRIPT), '--manifest', str(manifest), '--out', str(output)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads((output / 'batch_report.json').read_text(encoding='utf-8'))
            for i, (name, width, journal) in enumerate([('one', 85, 'PST'), ('two', 150, 'PSST')]):
                with pymupdf.open(output / name / 'spectrum.pdf') as doc:
                    self.assertAlmostEqual(doc[0].rect.width * 25.4 / 72, width, places=2)
                archive = (output / 'journal_sources' / f'{journal}.yaml').read_bytes()
                original = (SCRIPT.parents[1] / '00_Standards/journals' / f'{journal}.yaml').read_bytes()
                self.assertEqual(archive, original)
                self.assertEqual(report['journal_profiles'][journal]['sha256'], hashlib.sha256(archive).hexdigest())
                self.assertEqual(report['jobs'][i]['selected_width_mm'], width)

    def test_conflicting_journal_width_is_rejected_before_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            job = {'id': 'bad', 'input': 'x.csv', 'wavelength_unit': 'nm', 'medium': 'air',
                   'intensity_label': 'Intensity', 'source_kind': 'simulation',
                   'journal': 'PST', 'column': 'single', 'width_mm': 150}
            manifest = root / 'batch.json'
            manifest.write_text(json.dumps({'jobs': [job]}), encoding='utf-8')
            output = root / 'out'
            result = subprocess.run([sys.executable, str(SCRIPT), '--manifest', str(manifest), '--out', str(output)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(output.exists())

    def test_each_job_can_select_dimensions_and_record_them(self):
        import pymupdf
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'ok.csv').write_text('wavelength,intensity\n500,1\n501,0.5\n', encoding='utf-8')
            common = {'input': 'ok.csv', 'wavelength_unit': 'nm', 'medium': 'unspecified',
                      'intensity_label': 'Intensity', 'source_kind': 'simulation'}
            manifest = root / 'batch.json'
            manifest.write_text(json.dumps({'jobs': [dict(common, id='narrow', width_mm=85, height_mm=60, text_size_pt=8),
                                                    dict(common, id='default')]}), encoding='utf-8')
            output = root / 'out'
            result = subprocess.run([sys.executable, str(SCRIPT), '--manifest', str(manifest), '--out', str(output)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            for name, width, height in [('narrow', 85, 60), ('default', 150, 85)]:
                with pymupdf.open(output / name / 'spectrum.pdf') as document:
                    actual = [v * 25.4 / 72 for v in tuple(document[0].rect)[2:]]
                    self.assertAlmostEqual(actual[0], width, places=2)
                    self.assertAlmostEqual(actual[1], height, places=2)
                self.assertIn(f'Figure size (mm): {width} x {height}', (output / name / 'provenance.txt').read_text(encoding='utf-8'))
            self.assertIn('Text size (pt): 8', (output / 'narrow' / 'provenance.txt').read_text(encoding='utf-8'))

    def test_invalid_dimensions_rejected_before_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            job = {'id': 'bad', 'input': 'x.csv', 'wavelength_unit': 'nm', 'medium': 'air',
                   'intensity_label': 'Intensity', 'source_kind': 'simulation', 'width_mm': -1}
            manifest = root / 'batch.json'
            manifest.write_text(json.dumps({'jobs': [job]}), encoding='utf-8')
            output = root / 'out'
            result = subprocess.run([sys.executable, str(SCRIPT), '--manifest', str(manifest), '--out', str(output)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Invalid width_mm', result.stderr)
            self.assertFalse(output.exists())

    def test_success_and_failure_are_recorded_independently(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "ok.csv").write_text("wavelength,intensity\n500,1\n501,0.5\n", encoding="utf-8")
            (root / "bad.csv").write_text("wavelength,intensity\n500,1\n500,2\n", encoding="utf-8")
            common = {"wavelength_unit": "nm", "medium": "unspecified", "intensity_label": "Intensity (a.u.)", "source_kind": "simulation"}
            manifest = root / "batch.json"
            manifest.write_text(json.dumps({"jobs": [dict(common, id="good", input="ok.csv"), dict(common, id="bad", input="bad.csv")]}), encoding="utf-8")
            output = root / "batch"
            cmd = [sys.executable, str(SCRIPT), "--manifest", str(manifest), "--out", str(output)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1, result.stderr)
            report = json.loads((output / "batch_report.json").read_text(encoding="utf-8"))
            self.assertEqual([x["status"] for x in report["jobs"]], ["success", "failed"])
            self.assertTrue((output / "good" / "provenance.txt").is_file())
            self.assertIn("strictly increasing", report["jobs"][1]["error"])
            self.assertFalse((output / "bad").exists())
            before = (output / "batch_report.json").read_bytes()
            again = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(again.returncode, 0)
            self.assertEqual(before, (output / "batch_report.json").read_bytes())

    def test_unsafe_and_duplicate_ids_are_rejected_before_creation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest = root / "batch.json"
            manifest.write_text(json.dumps({"jobs": [{"id": "../escape"}]}), encoding="utf-8")
            output = root / "batch"
            result = subprocess.run([sys.executable, str(SCRIPT), "--manifest", str(manifest), "--out", str(output)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Invalid job id", result.stderr)
            self.assertFalse(output.exists())
            job = {"id": "one", "input": "x.csv", "wavelength_unit": "nm", "medium": "air", "intensity_label": "Intensity", "source_kind": "public"}
            manifest.write_text(json.dumps({"jobs": [job, dict(job, id="ONE")]}), encoding="utf-8")
            duplicate = subprocess.run([sys.executable, str(SCRIPT), "--manifest", str(manifest), "--out", str(output)], capture_output=True, text=True)
            self.assertNotEqual(duplicate.returncode, 0)
            self.assertIn("Duplicate job id", duplicate.stderr)
            self.assertFalse(output.exists())

    def test_all_success_returns_zero(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "ok.csv").write_text("wavelength,intensity\n500,1\n501,0.5\n", encoding="utf-8")
            job = {"id": "one", "input": "ok.csv", "wavelength_unit": "nm", "medium": "air", "intensity_label": "Intensity", "source_kind": "simulation"}
            manifest = root / "batch.json"
            manifest.write_text(json.dumps({"jobs": [job]}), encoding="utf-8")
            output = root / "batch"
            result = subprocess.run([sys.executable, str(SCRIPT), "--manifest", str(manifest), "--out", str(output)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads((output / "batch_report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["jobs"][0]["status"], "success")

    def test_interruption_keeps_completed_results_and_runner_snapshot(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "ok.csv").write_text("wavelength,intensity\n500,1\n501,0.5\n", encoding="utf-8")
            job = {"id": "first", "input": "ok.csv", "wavelength_unit": "nm", "medium": "air", "intensity_label": "Intensity", "source_kind": "simulation"}
            manifest = root / "batch.json"
            manifest.write_text(json.dumps({"jobs": [job, dict(job, id="second")]}), encoding="utf-8")
            spec = importlib.util.spec_from_file_location("batch_under_test", SCRIPT)
            batch = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(batch)
            real_run = subprocess.run
            calls = []

            def interrupt_second(*args, **kwargs):
                calls.append(1)
                if len(calls) == 2:
                    raise KeyboardInterrupt()
                return real_run(*args, **kwargs)

            output = root / "batch"
            with patch.object(batch.subprocess, "run", side_effect=interrupt_second):
                with self.assertRaises(KeyboardInterrupt):
                    batch.run_batch(manifest, output)
            report = json.loads((output / "batch_report.json").read_text(encoding="utf-8"))
            self.assertEqual([x["status"] for x in report["jobs"]], ["success", "running"])
            self.assertEqual(report["state"], "running")
            snapshot = (output / "batch_spectrum.py").read_bytes()
            self.assertEqual(snapshot, SCRIPT.read_bytes())
            self.assertEqual(report["runner_sha256"], hashlib.sha256(snapshot).hexdigest())


if __name__ == "__main__":
    unittest.main()
