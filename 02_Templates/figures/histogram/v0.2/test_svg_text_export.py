from pathlib import Path
import unittest
import xml.etree.ElementTree as ET


class EditableSvgTextTests(unittest.TestCase):
    def test_example_svg_retains_title_and_axis_labels_as_text(self):
        svg_path = Path(__file__).parent / "example_output" / "figure.svg"
        self.assertTrue(svg_path.is_file(), "the v0.2 example SVG has not been generated yet")
        root = ET.parse(svg_path).getroot()
        namespace = {"svg": "http://www.w3.org/2000/svg"}
        labels = " ".join(node.text or "" for node in root.findall(".//svg:text", namespace))
        self.assertIn("Synthetic grouped observations", labels)
        self.assertIn("Count per bin", labels)
        self.assertIn("Synthetic response", labels)


if __name__ == "__main__":
    unittest.main()
