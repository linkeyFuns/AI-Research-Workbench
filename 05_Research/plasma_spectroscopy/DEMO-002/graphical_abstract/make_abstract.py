"""Compose a bilingual teaching graphical abstract from verified line profiles."""
from copy import deepcopy
import json
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
CASE = HERE.parent / 'line_shape_comparison'
profile = json.loads((CASE / 'data_style.json').read_text(encoding='utf-8-sig'))
NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
strings = {
    'zh': ('理论谱线比较', '相同峰值与半高全宽，线形尾部不同', '数学模拟 · 半高全宽 1 nm'),
    'en': ('Theoretical line profiles', 'Equal peak and width, distinct tails', 'Mathematical simulation · FWHM 1 nm'),
}
for language, (title, conclusion, note) in strings.items():
    root = ET.Element(f'{{{NS}}}svg', {'width': '150mm', 'height': '85mm', 'viewBox': '0 0 800 453',
        'font-family': profile['fonts'][language]})
    ET.SubElement(root, f'{{{NS}}}title').text = title
    ET.SubElement(root, f'{{{NS}}}rect', {'width': '800', 'height': '453', 'fill': '#ffffff'})
    def label(y, value, size, weight='normal'):
        ET.SubElement(root, f'{{{NS}}}text', {'x': '400', 'y': str(y), 'text-anchor': 'middle',
            'font-size': str(size), 'font-weight': weight, 'fill': '#202020'}).text = value
    label(34, conclusion, 18, 'bold')
    chart = deepcopy(ET.parse(CASE / 'output_v2' / f'line_profiles_{language}.svg').getroot())
    chart.attrib.update({'x': '0', 'y': '48', 'width': '800', 'height': '357'})
    root.append(chart)
    label(438, note, 14)
    ET.indent(root)
    with (HERE / f'abstract_{language}.svg').open('xb') as stream:
        ET.ElementTree(root).write(stream, encoding='utf-8', xml_declaration=True)
