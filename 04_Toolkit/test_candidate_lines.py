import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('candidate_lines.py')


class CandidateLinesTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.peaks = self.root / 'peaks.csv'
        self.refs = self.root / 'references.csv'
        self.peaks.write_text('peak_id,wavelength_nm\np1,700.03\np2,710\n', encoding='utf-8')
        self.refs.write_text('species,observed_air_nm,ritz_air_nm\nA,700.0,700.01\nB,700.05,700.06\n', encoding='utf-8')

    def run_tool(self, *extra):
        return subprocess.run([sys.executable, str(SCRIPT), '--peaks', str(self.peaks), '--references', str(self.refs), '--output', str(self.root / 'result'), '--medium', 'air', '--reference-kind', 'observed', '--window-nm', '0.04', *extra], capture_output=True, text=True, encoding='utf-8')

    def test_all_candidates_and_unmatched_are_retained(self):
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        with (self.root / 'result' / 'candidates.csv').open(encoding='utf-8', newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([(r['peak_id'], r['species']) for r in rows], [('p1', 'B'), ('p1', 'A'), ('p2', '')])
        self.assertEqual(rows[-1]['status'], 'no_candidate')
        report = json.loads((self.root / 'result' / 'provenance.json').read_text(encoding='utf-8'))
        self.assertEqual(report['reference_kind'], 'observed')
        self.assertEqual(report['medium'], 'air')
        self.assertEqual(report['window_nm'], 0.04)
        self.assertIn('sha256', report['peaks'])
        for key in ('peaks', 'references', 'script'):
            saved = (self.root / 'result' / report[key]['file']).read_bytes()
            self.assertEqual(hashlib.sha256(saved).hexdigest(), report[key]['sha256'])

    def test_ritz_and_inclusive_decimal_boundary(self):
        self.peaks.write_text('peak_id,wavelength_nm\np1,700.05\n', encoding='utf-8')
        result = self.run_tool('--reference-kind', 'ritz')
        self.assertEqual(result.returncode, 0, result.stderr)
        with (self.root / 'result' / 'candidates.csv').open(encoding='utf-8', newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([row['species'] for row in rows], ['B', 'A'])

    def test_unknown_medium_rejected_without_output(self):
        result = self.run_tool('--medium', 'unknown')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / 'result').exists())

    def test_nonfinite_wavelength_rejected(self):
        self.peaks.write_text('peak_id,wavelength_nm\np1,nan\n', encoding='utf-8')
        result = self.run_tool()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / 'result').exists())

    def test_existing_output_never_overwritten(self):
        self.assertEqual(self.run_tool().returncode, 0)
        result = self.run_tool()
        self.assertNotEqual(result.returncode, 0)


if __name__ == '__main__':
    unittest.main()
