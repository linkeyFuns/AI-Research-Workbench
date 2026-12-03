"""Create an A3 teaching poster with an embedded, editable apparatus SVG."""

from copy import deepcopy
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)

root = ET.Element(f'{{{NS}}}svg', {'width': '297mm', 'height': '420mm', 'viewBox': '0 0 1000 1414',
    'data-style-profile': 'academic-compact-color', 'font-family': "'Times New Roman', SimSun, serif"})
ET.SubElement(root, f'{{{NS}}}title').text = '反应磁控溅射装置示意（教学草稿）'
ET.SubElement(root, f'{{{NS}}}rect', {'width': '1000', 'height': '1414', 'fill': '#ffffff', 'data-style-role': 'canvas'})


def text(x, y, value, role='body', scale=1.6):
    heading = role == 'heading'
    attrs = {'x': str(x / scale), 'y': str(y / scale), 'transform': f'scale({scale})',
             'data-style-role': role, 'fill': '#2d4f70' if heading else '#202020',
             'font-size': '16' if heading else '15', 'font-weight': '700' if heading else '400',
             'font-style': 'normal'}
    if heading:
        attrs['font-family'] = "'Times New Roman', SimHei, serif"
    ET.SubElement(root, f'{{{NS}}}text', attrs).text = value


text(72, 96, '反应磁控溅射装置与气路示意', 'heading', 2.4)
text(72, 150, '内部教学示例    作者与单位待填写', scale=1.4)
text(72, 220, '研究背景', 'heading', 1.7)
text(72, 262, '反应磁控溅射引入反应气体，以制备化合物薄膜。')
text(72, 300, '本示例展示 Ar/O₂ 直流装置的组成和气路。')
text(72, 365, '装置示意', 'heading', 1.7)

source = ET.parse(HERE.parent / 'source_svg' / 'sputtering_zh.svg').getroot()
figure = deepcopy(source)
figure.attrib.update({'x': '70', 'y': '390', 'width': '860', 'height': '447'})
root.append(figure)

text(72, 868, '图示为通用构型，器件几何及膜厚未按比例绘制。', scale=1.35)
text(72, 940, '适用范围与待核验事项', 'heading', 1.7)
text(72, 985, '实验谱图、膜厚、组分和性能数据待提供。')
text(72, 1023, '气流、压强、功率、靶基距及实际管路以机台资料为准。')
text(72, 1100, '资料来源', 'heading', 1.7)
text(72, 1143, 'Kaziev et al., Applied Sciences 15, 4305 (2025)', scale=1.25)
text(72, 1180, 'Kurt J. Lesker Company, reactive sputtering gas FAQ', scale=1.25)
text(72, 1270, 'A3 纵向为工作草稿尺寸，正式尺寸及格式待核验。', scale=1.25)

out = HERE / 'poster_zh.svg'
with out.open('xb') as stream:
    ET.ElementTree(root).write(stream, encoding='utf-8', xml_declaration=True)
