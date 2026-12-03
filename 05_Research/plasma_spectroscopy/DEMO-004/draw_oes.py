"""Generate bilingual optical emission measurement-chain schematics."""
import json
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
profile = json.loads((HERE / 'profile.json').read_text(encoding='utf-8-sig'))
ns = 'http://www.w3.org/2000/svg'
ET.register_namespace('', ns)
labels = {
    'zh': ['等离子体', '光学视窗', '采集光纤', '光谱仪', '光谱数据'],
    'en': ['Plasma', 'Viewport', 'Optical fiber', 'Spectrometer', 'Spectrum data'],
}

for language, names in labels.items():
    root = ET.Element(f'{{{ns}}}svg', {'width': '150mm', 'height': '52mm', 'viewBox': '0 0 800 277',
        'data-style-profile': profile['id'], 'font-family': profile['typography']['font_family']})
    ET.SubElement(root, f'{{{ns}}}title').text = '光发射光谱采集链' if language == 'zh' else 'Optical emission spectroscopy acquisition chain'
    def element(tag, role, **attrs):
        values = dict(attrs, **{'data-style-role': role}, **profile['roles'][role])
        return ET.SubElement(root, f'{{{ns}}}{tag}', {key: str(value) for key, value in values.items()})
    defs = ET.SubElement(root, f'{{{ns}}}defs')
    marker = ET.SubElement(defs, f'{{{ns}}}marker', {'id': 'arrow', 'viewBox': '0 0 8 8', 'refX': '8', 'refY': '4', 'markerWidth': '8', 'markerHeight': '8', 'orient': 'auto', 'markerUnits': 'userSpaceOnUse'})
    ET.SubElement(marker, f'{{{ns}}}path', {'d': 'M0 0 L8 4 L0 8 Z', 'data-style-role': 'arrowhead', 'fill': profile['roles']['arrowhead']['fill']})
    element('rect', 'canvas', width=800, height=277)
    for i, name in enumerate(names):
        x = 20 + i * 156
        if i:
            element('path', 'edge', d=f'M{x-20} 138 H{x}', **{'marker-end': 'url(#arrow)'})
        element('rect', 'focal-node' if i == 0 else 'node', x=x, y=105, width=136, height=66)
        element('text', 'body', x=x+68, y=143, **{'text-anchor': 'middle'}).text = name
    ET.indent(root)
    with (HERE / f'oes_{language}.svg').open('xb') as stream:
        ET.ElementTree(root).write(stream, encoding='utf-8', xml_declaration=True)
