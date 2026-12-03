from __future__ import annotations
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
DEFAULT_PALETTE = HERE.parents[1] / '01_Design_System' / 'series_palette_6.json'


def main() -> None:
    parser = argparse.ArgumentParser(description='Render the workbench six-series palette preview.')
    parser.add_argument('--palette', type=Path, default=DEFAULT_PALETTE)
    parser.add_argument('--out-dir', type=Path, default=HERE)
    args = parser.parse_args()
    palette = json.loads(args.palette.read_text(encoding='utf-8-sig'))
    colors = palette['colors']
    if len(colors) != 6 or len({x['hex'] for x in colors}) != 6:
        raise ValueError('Expected six distinct color entries.')
    if len({x['line_style'] for x in colors}) != 6 or len({x['marker'] for x in colors}) != 6:
        raise ValueError('Each series must have a unique line style and marker.')

    fig, ax = plt.subplots(figsize=(6.3, 3.9), layout='constrained')
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.6, len(colors)-0.4)
    ax.set_yticks(range(len(colors)), [x['id'] for x in colors])
    ax.set_xticks([])
    ax.set_xlabel('Illustrative category key — no measured or simulated research data')
    ax.set_title(f"{palette['id']} v{palette['version']} | color + line + marker")
    ax.grid(axis='y', color='#D9DEE5', linewidth=0.45)
    ax.set_axisbelow(True)
    for i, item in enumerate(colors):
        style = item['matplotlib_linestyle']
        if isinstance(style, list):
            style = (style[0], tuple(style[1]))
        xs = [0.08 + step * 0.084 for step in range(11)]
        ys = [i] * len(xs)
        ax.plot(xs, ys, color=item['hex'], linewidth=2.0,
                linestyle=style, marker=item['matplotlib_marker'],
                markersize=5.5, markevery=[1, 3, 5, 7, 9],
                label=f"{item['id']} {item['hex']}")
        ax.text(0.95, i, item['hex'], va='center', ha='left', fontsize=7.5, color='#25313B')
    ax.set_xlim(0.02, 1.12)
    for side in ['top', 'right', 'bottom']:
        ax.spines[side].set_visible(False)
    ax.spines['left'].set_color('#7C8793')
    args.out_dir.mkdir(parents=True, exist_ok=True)
    png = args.out_dir / 'preview.png'
    fig.savefig(png, dpi=300, facecolor='white')
    fig.savefig(args.out_dir / 'preview.svg', facecolor='white')
    plt.close(fig)
    image = Image.open(png).convert('RGB')
    ImageOps.grayscale(image).save(args.out_dir / 'preview_grayscale.png')
    print(f"Rendered {len(colors)} series to {args.out_dir.resolve()}")

if __name__ == '__main__':
    main()
