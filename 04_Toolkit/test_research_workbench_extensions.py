"""Regression coverage for reusable visual themes and richer layout families."""
from __future__ import annotations

import unittest

from research_layout import (SVG, THEMES, poster, presentation, resolve_poster_layout,
                             resolve_slide_layout, resolve_theme)
from research_workbench import SCRIPTS
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from types import SimpleNamespace


class ThemeSelectionTest(unittest.TestCase):
    def test_purpose_selects_a_matching_theme_and_explicit_choice_wins(self):
        self.assertEqual(resolve_theme("auto", "期刊投稿").name, "submission")
        self.assertEqual(resolve_theme("auto", "组会汇报").name, "modern")
        self.assertEqual(resolve_theme("auto", "普通科研交流").name, "classic")
        self.assertEqual(resolve_theme("classic", "组会汇报").name, "classic")

    def test_unknown_theme_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unknown theme"):
            resolve_theme("unknown", "组会")

    def test_all_three_poster_themes_render_each_layout(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            sections = [("问题", ["研究问题说明。"]), ("方法", ["方法说明。"]), ("结果", ["结果说明。"])]
            for theme_name in THEMES:
                for layout in ("three_column", "graphical_abstract", "story"):
                    output = root / f"{theme_name}-{layout}.svg"
                    theme = resolve_theme(theme_name)
                    poster(output, "研究结果", "研究组", sections, [], "DejaVu Sans", 420, 297,
                           layout=layout, theme=theme)
                    svg = ET.parse(output).getroot()
                    self.assertEqual(svg.get("data-theme"), theme_name)
                    self.assertEqual(svg.get("data-layout"), layout)

    def test_all_three_themes_render_native_powerpoint_sections(self):
        from pptx import Presentation

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for theme_name, theme in THEMES.items():
                output = root / f"{theme_name}.pptx"
                presentation(output, "Research update", "Team", [
                    {"title": "Section", "layout": "section", "subtitle": "A clear divider"},
                    {"title": "Summary", "layout": "summary", "bullets": ["A native editable summary"]},
                ], template=None, family="DejaVu Sans", zh=False, theme=theme)
                deck = Presentation(output)
                self.assertEqual(str(deck.slides[0].shapes[0].fill.fore_color.rgb), theme.primary.removeprefix("#").upper())
                heading = next(shape for shape in deck.slides[1].shapes
                               if shape.has_text_frame and shape.text == "Section")
                self.assertEqual(str(heading.text_frame.paragraphs[0].font.color.rgb), "FFFFFF")

    def test_auto_layouts_match_content_and_poster_titles(self):
        self.assertEqual(resolve_slide_layout("auto", {"steps": ["A", "B"]}), "process")
        self.assertEqual(resolve_slide_layout("auto", {"left": {}, "right": {}}), "comparison")
        self.assertEqual(resolve_slide_layout("auto", {"figures": ["plot"], "bullets": ["Finding"]}), "figure_text")
        self.assertEqual(resolve_slide_layout("auto", {"key_result": "2.4"}), "result")
        self.assertEqual(resolve_slide_layout("auto", {"title": "研究结论"}), "summary")
        self.assertEqual(resolve_poster_layout("auto", "研究图文摘要"), "graphical_abstract")
        self.assertEqual(resolve_poster_layout("auto", "材料科学海报"), "three_column")

    def test_figure_text_layout_keeps_figure_and_takeaways_editable(self):
        from pptx.enum.shapes import MSO_SHAPE_TYPE
        from pptx import Presentation as OpenPresentation
        from PIL import Image

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image_path = root / "figure.png"
            Image.new("RGB", (900, 600), "#dceef2").save(image_path)
            asset = SimpleNamespace(credit="Source: simulated", png=image_path)
            output = root / "figure_text.pptx"
            presentation(output, "Figure with interpretation", "Research group", [
                {"title": "Shared-axis comparison", "layout": "figure_text",
                 "key_result": "Three profiles share one coordinate range.",
                 "bullets": ["Compare peak width", "Compare wing shape"],
                 "art": [asset]},
            ], template=None, family="DejaVu Sans", zh=False)

            deck = OpenPresentation(output)
            slide = deck.slides[1]
            texts = " ".join(shape.text.replace("\n", " ") for shape in slide.shapes if shape.has_text_frame)
            self.assertIn("Three profiles share one coordinate range.", texts)
            self.assertIn("Compare peak width", texts)
            self.assertTrue(any(shape.shape_type == MSO_SHAPE_TYPE.PICTURE for shape in slide.shapes))
            for shape in slide.shapes:
                self.assertGreaterEqual(shape.left, 0)
                self.assertGreaterEqual(shape.top, 0)
                self.assertLessEqual(shape.left + shape.width, deck.slide_width + 1)
                self.assertLessEqual(shape.top + shape.height, deck.slide_height + 1)
            with self.assertRaisesRegex(ValueError, "at most four figures"):
                presentation(root / "too_many.pptx", "Too many figures", "Team", [
                    {"title": "Crowded", "layout": "figure_text", "art": [asset] * 5},
                ], template=None, family="DejaVu Sans", zh=False)

    def test_portrait_story_poster_stacks_figures_in_a_single_column(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            assets = []
            for index in range(2):
                path = root / f"figure-{index}.svg"
                path.write_text(
                    '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="60" '
                    'viewBox="0 0 100 60" id="figure"><rect width="100" height="60" fill="#ddeeff"/></svg>',
                    encoding="utf-8",
                )
                assets.append(SimpleNamespace(svg=path, png=None, credit=f"Figure {index + 1}"))
            output = root / "story.svg"
            poster(output, "Research story", "Team", [("Question", ["A question."])], assets,
                   "DejaVu Sans", 841, 1189, layout="story")

            svg = ET.parse(output).getroot()
            figures = {node.get("id").split("-")[0]: node for node in svg.iter()
                       if node.tag == f"{{{SVG}}}svg" and node.get("id", "").startswith("poster")}
            self.assertEqual(set(figures), {"poster0", "poster1"})
            self.assertEqual(figures["poster0"].get("x"), figures["poster1"].get("x"))
            self.assertGreater(float(figures["poster1"].get("y")), float(figures["poster0"].get("y")))

            landscape = root / "graphical-abstract.svg"
            poster(landscape, "Research graphical abstract", "Team", [("Question", ["A question."])],
                   assets, "DejaVu Sans", 420, 297, layout="graphical_abstract")
            figures = {node.get("id").split("-")[0]: node for node in ET.parse(landscape).getroot().iter()
                       if node.tag == f"{{{SVG}}}svg" and node.get("id", "").startswith("poster")}
            self.assertNotEqual(figures["poster0"].get("x"), figures["poster1"].get("x"))
            self.assertEqual(figures["poster0"].get("y"), figures["poster1"].get("y"))


class ChartFamilyTest(unittest.TestCase):
    def test_bar_boxplot_and_violin_are_available(self):
        for chart in ("bar", "boxplot", "violin"):
            self.assertIn(chart, SCRIPTS)

    def test_new_chart_families_render_editable_vector_outputs(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            cases = {
                "bar": ("category,A,B\nlow,2,3\nmid,4,5\nhigh,3,6\n", "--category-label=Condition"),
                "boxplot": ("series,value\nA,2\nA,3\nA,5\nB,3\nB,4\nB,7\n", "--value-label=Response"),
                "violin": ("series,value\nA,2\nA,3\nA,5\nB,3\nB,4\nB,7\n", "--value-label=Response"),
            }
            script = Path(__file__).resolve().parents[1] / "02_Templates/figures/comparison_plot.py"
            for chart, (content, axis) in cases.items():
                source = root / f"{chart}.csv"
                source.write_text(content, encoding="utf-8")
                output = root / chart
                run = subprocess.run(
                    [sys.executable, str(script), str(source), "--out", str(output),
                     f"--chart-type={chart}", "--value-label=Response", axis,
                     "--source-kind=simulation", "--source-reference=test"],
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertTrue((output / "figure.svg").is_file())
                self.assertTrue((output / "figure.pdf").is_file())
                self.assertTrue((output / "figure.png").is_file())


if __name__ == "__main__":
    unittest.main()
