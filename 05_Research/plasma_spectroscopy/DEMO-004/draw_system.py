"""Draw a bilingual illustrative OES setup using the shared style profile."""
import json
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
profile = json.loads((HERE / 'profile.json').read_text(encoding='utf-8-sig'))
NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
labels = {
    'zh': ['真空腔体', '等离子体', '视窗', '光纤', '光谱仪', '数据采集', '发光'],
    'en': ['Vacuum chamber', 'Plasma', 'Viewport', 'Optical fiber', 'Spectrometer', 'Acquisition', 'Emission'],
}

for language, names in labels.items():
    root = ET.Element(f'{{{NS}}}svg', {'width': '150mm', 'height': '75mm', 'viewBox': '0 0 800 400',
        'font-family': profile['typography']['font_family'], 'data-style-profile': profile['id']})
    ET.SubElement(root, f'{{{NS}}}title').text = 'OES 装置示意' if language == 'zh' else 'OES setup schematic'
    def element(tag, role, **attrs):
        values = dict(attrs, **{'data-style-role': role}, **profile['roles'][role])
        return ET.SubElement(root, f'{{{NS}}}{tag}', {key: str(value) for key, value in values.items()})
    element('rect', 'canvas', width=800, height=400)
    element('rect', 'node', x=45, y=85, width=270, height=230, rx=12)
    element('ellipse', 'focal-node', cx=178, cy=196, rx=68, ry=45)
    element('rect', 'focal-node', x=307, y=172, width=16, height=48)
    element('path', 'secondary-edge', d='M246 196 H307')
    element('path', 'edge', d='M323 196 H395 V265 H474')
    element('rect', 'node', x=474, y=232, width=135, height=66)
    element('path', 'edge', d='M609 265 H648')
    element('rect', 'node', x=648, y=232, width=120, height=66)
    for i, (x, y) in enumerate([(180,115),(178,201),(360,143),(395,176),(541,259),(708,277),(277,182)]):
        element('text', 'body', x=x, y=y, **{'text-anchor': 'middle'}).text = names[i]
    ET.indent(root)
    with (HERE / f'system_v2_{language}.svg').open('xb') as stream:
        ET.ElementTree(root).write(stream, encoding='utf-8', xml_declaration=True)
