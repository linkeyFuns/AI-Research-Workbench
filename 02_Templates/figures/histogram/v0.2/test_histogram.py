import importlib.util
from pathlib import Path
import unittest


MODULE_PATH = Path(__file__).with_name("histogram.py")
SPEC = importlib.util.spec_from_file_location("histogram", MODULE_PATH) if MODULE_PATH.exists() else None
histogram = importlib.util.module_from_spec(SPEC) if SPEC else None
if SPEC:
    SPEC.loader.exec_module(histogram)


class HistogramValidationTests(unittest.TestCase):
    def require_module(self):
        self.assertIsNotNone(histogram, "histogram.py has not been implemented yet")
        return histogram

    def test_histogram_module_is_available(self):
        self.require_module()

    def test_csv_rows_keep_input_order_and_group_names(self):
        module = self.require_module()
        headers, rows, names = module.parse_csv(b"series,value\nB,2\nA,1\nB,3\n")
        self.assertEqual(headers, ["series", "value"])
        self.assertEqual([row["value"] for row in rows], [2.0, 1.0, 3.0])
        self.assertEqual(names, ["B", "A"])

    def test_nonfinite_values_are_rejected(self):
        module = self.require_module()
        with self.assertRaises(ValueError):
            module.parse_csv(b"series,value\nA,nan\n")

    def test_final_right_edge_is_included_in_last_bin(self):
        module = self.require_module()
        self.assertEqual(module.count_bins([0, 1, 2, 3, 4], [0, 2, 4]), [2, 3])

    def test_values_outside_explicit_edges_are_rejected(self):
        module = self.require_module()
        with self.assertRaises(ValueError):
            module.validate_range([0, 4.01], [0, 2, 4])

    def test_unequal_width_edges_are_rejected_for_count_histograms(self):
        module = self.require_module()
        with self.assertRaises(ValueError):
            module.validate_uniform_edges([0, 1, 3])

    def test_nonincreasing_edges_are_rejected(self):
        module = self.require_module()
        with self.assertRaises(ValueError):
            module.parse_bin_edges("0,2,2")


if __name__ == "__main__":
    unittest.main()
