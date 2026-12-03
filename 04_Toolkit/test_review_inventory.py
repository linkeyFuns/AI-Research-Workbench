import importlib.util
from pathlib import Path
import tempfile
import unittest

import yaml


spec = importlib.util.spec_from_file_location(
    'review_inventory', Path(__file__).with_name('review_inventory.py'))
review_inventory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review_inventory)


def complete_review():
    return {'review': {
        'asset_id': 'TEST-001',
        'asset_version': '1.0',
        'reviewer': 'test reviewer',
        'date': '2026-12-02',
        'purpose_and_scope': 'quality gate behavior',
        'target_standard_and_version': 'not applicable to this test fixture',
        'dimensions': {
            name: {'status': 'pass', 'evidence': 'checked fixture'}
            for name in review_inventory.DIMENSIONS
        },
        'overall': 'pass',
        'evidence_paths': [],
    }}


class ReviewInventoryGateTests(unittest.TestCase):
    def inspect(self, document):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / 'review.yaml'
            path.write_text(yaml.safe_dump(document), encoding='utf-8')
            return review_inventory.inspect_review(path, root)

    def test_rejects_not_applicable_for_scientific_integrity_vetoes(self):
        document = complete_review()
        document['review']['dimensions']['research_integrity'] = {
            'status': 'not_applicable', 'evidence': 'not examined'}

        result = self.inspect(document)

        self.assertTrue(any('不能标记为不适用' in issue for issue in result['issues']))

    def test_requires_reason_when_dimension_is_not_applicable(self):
        document = complete_review()
        document['review']['dimensions']['academic_compliance'] = {
            'status': 'not_applicable', 'evidence': 'no journal selected'}

        result = self.inspect(document)

        self.assertTrue(any('缺少不适用理由' in issue for issue in result['issues']))

    def test_accepts_not_applicable_dimension_with_explicit_reason(self):
        document = complete_review()
        document['review']['dimensions']['academic_compliance'] = {
            'status': 'not_applicable',
            'evidence': 'this asset is an internal lab note',
            'not_applicable_reason': 'no external publication target was specified',
        }

        result = self.inspect(document)

        self.assertEqual(result['issues'], [])


if __name__ == '__main__':
    unittest.main()
