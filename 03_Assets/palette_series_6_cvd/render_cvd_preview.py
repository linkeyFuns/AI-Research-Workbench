from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
DEFAULT_PALETTE = HERE.parents[1] / '01_Design_System' / 'series_palette_6.json'
MATRICES = HERE / 'cvd_matrices_severity_100.json'


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def srgb_to_linear(rgb: np.ndarray) -> np.ndarray:
    return np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(rgb: np.ndarray) -> np.ndarray:
    rgb = np.clip(rgb, 0.0, 1.0)
    return np.where(rgb <= 0.0031308, 12.92 * rgb, 1.055 * np.power(rgb, 1 / 2.4) - 0.055)


def parse_color(value: str) -> np.ndarray:
    value = value.lstrip('#')
    if len(value) != 6:
        raise ValueError(f'Expected #RRGGBB color, got {value!r}')
    return np.array([int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)], dtype=float)


def to_hex(rgb: np.ndarray) -> str:
    values = np.rint(linear_to_srgb(rgb) * 255).astype(int)
    return '#' + ''.join(f'{value:02X}' for value in values)


def simulate(rgb: np.ndarray, matrix: np.ndarray) -> np.ndarray:
    # Apply the Machado CVD transform to linear-light sRGB as documented by
    # colorspace::simulate_cvd(linear=TRUE), then convert the result for display.
    linear = matrix @ srgb_to_linear(rgb)
    return np.clip(linear, 0.0, 1.0)


def main() -> None:
    parser = argparse.ArgumentParser(description='Render model-based CVD previews for the six-series palette.')
    parser.add_argument('--palette', type=Path, default=DEFAULT_PALETTE)
    parser.add_argument('--out-dir', type=Path, default=HERE)
    args = parser.parse_args()

    palette = json.loads(args.palette.read_text(encoding='utf-8-sig'))
    model = json.loads(MATRICES.read_text(encoding='utf-8'))
    colors = palette['colors']
    if len(colors) != 6 or len({item['hex'] for item in colors}) != 6:
        raise ValueError('Expected six distinct color entries.')
    if len({item['line_style'] for item in colors}) != 6 or len({item['marker'] for item in colors}) != 6:
        raise ValueError('Each series must have a unique line style and marker.')

    kinds = [
        ('Original palette', None),
        ('Protanomaly model', 'protanomaly'),
        ('Deuteranomaly model', 'deuteranomaly'),
        ('Tritanomaly model', 'tritanomaly'),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(13.0, 5.0), layout='constrained', sharey=True)
    fig.suptitle(f"{palette['id']} v{palette['version']} | Machado et al. 2009 model preview (severity 100)", fontsize=12)
    used = {}
    for ax, (heading, cvd_kind) in zip(axes, kinds):
        ax.set_title(heading, fontsize=10)
        ax.set_xlim(0, 1.05)
        ax.set_ylim(-0.5, len(colors) - 0.5)
        ax.set_yticks(range(len(colors)), [item['id'] for item in colors])
        ax.invert_yaxis()
        ax.set_xticks([])
        ax.grid(axis='y', color='#D9DEE5', linewidth=0.45)
        ax.set_axisbelow(True)
        for i, item in enumerate(colors):
            rgb = parse_color(item['hex'])
            if cvd_kind:
                rgb_linear = simulate(rgb, np.array(model['types'][cvd_kind], dtype=float))
                shown_color = to_hex(rgb_linear)
                used.setdefault(cvd_kind, {})[item['id']] = shown_color
            else:
                shown_color = item['hex']
            style = item['matplotlib_linestyle']
            if isinstance(style, list):
                style = (style[0], tuple(style[1]))
            marker = item['matplotlib_marker']
            xs = np.linspace(0.08, 0.86, 11)
            ax.plot(xs, np.full(xs.shape, i), color=shown_color, linewidth=2.4,
                    linestyle=style, marker=marker, markersize=6.0, markevery=[2, 8])
            ax.text(0.91, i, shown_color.upper(), va='center', ha='left', fontsize=7.5, color='#25313B')
        for side in ('top', 'right', 'bottom'):
            ax.spines[side].set_visible(False)
        ax.spines['left'].set_color('#7C8793')

    args.out_dir.mkdir(parents=True, exist_ok=True)
    png = args.out_dir / 'preview_cvd.png'
    fig.savefig(png, dpi=220, facecolor='white')
    plt.close(fig)
    metadata = {
        'asset_id': 'palette-series-6-cvd-preview-v0.1',
        'model': model['model'],
        'severity': model['severity'],
        'input_palette': Path(os.path.relpath(args.palette.resolve(), args.out_dir.resolve())).as_posix(),
        'input_palette_sha256': sha256(args.palette),
        'matrix_file': MATRICES.name,
        'matrix_sha256': sha256(MATRICES),
        'script_sha256': sha256(Path(__file__).resolve()),
        'output_png': png.name,
        'output_png_sha256': sha256(png),
        'simulated_hex': used,
        'notes': [
            'Model-based design preview only; not a representation of any individual observer.',
            'severity 100 corresponds to complete dichromacy in the Colorspacious model documentation.',
            'tritanomaly model use is especially limited; detailed effects and prevalence are uncertain.',
            'No palette values were changed. Line styles and markers remain redundant category cues.',
        ],
    }
    (args.out_dir / 'cvd_simulation.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"Rendered four-column palette comparison: {png.resolve()}")


if __name__ == '__main__':
    main()
