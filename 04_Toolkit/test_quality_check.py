import importlib.util
from pathlib import Path
import unittest


spec = importlib.util.spec_from_file_location('quality_check', Path(__file__).with_name('quality_check.py'))
quality_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(quality_check)


class SummaryTests(unittest.TestCase):
    def test_summary_separates_reviews_and_mapped_evidence(self):
        root = Path('/example').resolve()
        results = [
            {'name': 'review_inventory', 'status': 'passed', 'report': {'reviews': [
                {'file': str(root / 'reviews/a.yaml'), 'overall': 'needs_revision'},
                {'file': str(root / 'reviews/b.yaml'), 'overall': 'pending'}]}},
            {'name': 'evidence_hashes', 'status': 'passed', 'report': {'checks': [
                {'review': 'reviews/a.yaml', 'status': 'match'}]}},
        ]
        summary = quality_check.summarize(root, results)
        self.assertEqual(summary['review_status_counts'], {'needs_revision': 1, 'pending': 1})
        self.assertEqual(summary['reviews_without_mapped_hash_checks'], ['reviews/b.yaml'])

    def test_unavailable_hash_check_does_not_claim_coverage(self):
        results = [{'name': 'review_inventory', 'status': 'passed', 'report': {'reviews': []}},
                   {'name': 'evidence_hashes', 'status': 'error'}]
        self.assertIsNone(quality_check.summarize(Path('/example').resolve(), results)['reviews_without_mapped_hash_checks'])


if __name__ == '__main__':
    unittest.main()
