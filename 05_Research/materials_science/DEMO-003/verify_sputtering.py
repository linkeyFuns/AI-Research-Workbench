"""Compare archived DEMO-003 exports with a fresh render and record results."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree as ET

import pymupdf
from PIL import Image, ImageChops


CASE = Path(__file__).resolve().parent
SVG_NAMESPACE = 'http://www.w3.org/2000/svg'
ARROWS = {'argon-flow', 'oxygen-flow', 'vacuum-flow',
          'sputtered-flux-364', 'sputtered-flux-400', 'sputtered-flux-436'}


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def luminance(color):
    srgb = [int(color[index:index+2], 16) / 255 for index in (1, 3, 5)]
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
              for value in srgb]
    return sum(value * weight for value, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def inspect_exports(language, replay):
    stem = f'sputtering_{language}'
    out = CASE / 'outputs'
    svg = out / f'{stem}.svg'
    assert svg.read_bytes() == (replay / 'source' / svg.name).read_bytes(), stem
    elements = list(ET.parse(svg).getroot().iter())
    labels = [element for element in elements if element.tag == f'{{{SVG_NAMESPACE}}}text']
    assert len(labels) == 14
    assert {el.attrib['id'] for el in elements if 'marker-end' in el.attrib} == ARROWS
    geometry = [(el.tag, el.attrib) for el in elements[1:]
                if not el.tag.endswith(('}title', '}desc', '}text'))]
    with pymupdf.open(out / f'{stem}.pdf') as pdf:
        assert len(pdf) == 1
        size_mm = [round(value * 25.4 / 72, 2) for value in tuple(pdf[0].rect)[2:]]
        assert size_mm == [150, 78]
        text = pdf[0].get_text()
        missing = [element.text for element in labels if element.text not in text]
        assert not missing, missing
    with Image.open(out / f'{stem}.png') as image, Image.open(replay / 'rendered' / f'{stem}.png') as duplicate:
        assert image.mode == duplicate.mode
        assert ImageChops.difference(image.convert('RGB'), duplicate.convert('RGB')).getbbox() is None
        assert all(abs(dpi - 300) < 0.01 for dpi in image.info['dpi'])
        size_px = list(image.size)

    def qa(name):
        return json.loads(read_json(CASE / f'qa_{language}' / f'{name}.json')['stdout'])

    raw = qa('pdf_collisions')['summary']
    adjusted = qa('pdf_collisions_line_traces')['summary']
    fonts = qa('pdf_text')
    svg_alerts = Counter(finding['kind'] for finding in qa('svg')['findings'])
    assert qa('style_consistency')['status'] == 'PASS'
    assert adjusted['fail'] == adjusted['warn'] == fonts['below_minimum_count'] == 0
    assert svg_alerts == {'text.large': 14, 'canvas.width': 1}
    return {
        'pdf_mm': size_mm, 'png_px': size_px, 'pdf_minimum_text_pt': fonts['minimum_found_pt'],
        'svg_live_text': len(labels), 'svg_warnings': svg_alerts, 'raw_pdf_collision': raw,
        'line_trace_pdf_collision': adjusted, 'svg_replay_bytes_equal': True, 'png_replay_pixels_equal': True,
    }, geometry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    negative = read_json(CASE / 'negative_control.json')
    assert negative['summary']['fail'] > 0 and any(f['kind'] == 'text-text' for f in negative['findings'])
    roles = read_json(CASE / 'profile.json')['roles']
    contrast = {}
    for role, background in [('body', 'canvas'), ('emphasis', 'canvas'), ('secondary', 'canvas'),
                             ('heading', 'canvas'), ('focal-heading', 'focal-node')]:
        ratio = (luminance(roles[background]['fill']) + 0.05) / (luminance(roles[role]['fill']) + 0.05)
        assert ratio >= 4.5
        contrast[f'{role}/{background}'] = round(ratio, 2)
    zh, zh_geometry = inspect_exports('zh', args.replay)
    en, en_geometry = inspect_exports('en', args.replay)
    assert zh_geometry == en_geometry
    hashed_files = [CASE / 'draw_sputtering.py', CASE / 'profile.json', *sorted((CASE / 'outputs').iterdir())]
    report = {
        'artifacts': {'zh': zh, 'en': en}, 'bilingual_geometry_equal': True,
        'negative_control': negative['summary'], 'actual_text_contrast': contrast,
        'sha256': {path.relative_to(CASE).as_posix(): sha256(path) for path in hashed_files},
    }
    with args.out.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, indent=2)
        stream.write('\n')
    print(json.dumps({key: value for key, value in report.items() if key != 'sha256'}))


if __name__ == '__main__':
    main()
