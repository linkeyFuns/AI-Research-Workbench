"""Build the editable bilingual DEMO-003 schematics from one geometry."""

import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET


LABELS = {
    "zh": {
        "title": "反应磁控溅射装置示意图",
        "description": "Ar/O₂ 直流反应磁控溅射示例，箭头表示气路或溅射通量方向，装置几何为示意。",
        "power": "直流电源", "chamber": "真空腔体", "argon": "Ar 进气",
        "oxygen": "O₂ 进气", "mfc": "质量流量控制器", "cathode": "磁控阴极",
        "target": "靶材", "plasma": "等离子体区", "flux": "溅射通量",
        "pump": "抽气组件", "film": "沉积膜", "substrate": "基片", "holder": "基片台",
    },
    "en": {
        "title": "Reactive magnetron sputtering setup",
        "description": "Schematic Ar/O₂ DC reactive magnetron sputtering example. Arrows indicate gas paths or sputtered flux. Geometry is illustrative.",
        "power": "DC power supply", "chamber": "Vacuum chamber", "argon": "Ar inlet",
        "oxygen": "O₂ inlet", "mfc": "Mass flow controller", "cathode": "Magnetron cathode",
        "target": "Target", "plasma": "Plasma region", "flux": "Sputtered flux",
        "pump": "Pumping system", "film": "Deposited film", "substrate": "Substrate", "holder": "Substrate holder",
    },
}


def build(profile, language):
    labels = LABELS[language]
    root = ET.Element("svg", {
        "xmlns": "http://www.w3.org/2000/svg", "width": "150mm", "height": "78mm",
        "viewBox": "0 0 800 416", "font-family": profile["typography"]["font_family"],
        "data-style-profile": profile["id"], "role": "img", "aria-labelledby": "title description",
        "xml:lang": language,
    })
    ET.SubElement(root, "title", id="title").text = labels["title"]
    ET.SubElement(root, "desc", id="description").text = labels["description"]

    def shape(tag, role, *, parent=root, **attributes):
        attributes["data-style-role"] = role
        attributes.update(profile["roles"][role])
        return ET.SubElement(parent, tag, {key: str(value) for key, value in attributes.items()})

    def label(key, x, y, role="body", anchor="middle", *, suffix=""):
        shape("text", role, x=x, y=y, id=f"label-{key}{suffix}",
              **{"text-anchor": anchor}).text = labels[key]

    def edge(name, path, role="edge", *, arrow=False):
        marker = {"marker-end": "url(#arrow)"} if arrow else {}
        shape("path", role, id=name, d=path, **marker)

    defs = ET.SubElement(root, "defs")
    marker = ET.SubElement(defs, "marker", id="arrow", viewBox="0 0 8 8", refX="8", refY="4",
                          markerWidth="8", markerHeight="8", orient="auto", markerUnits="userSpaceOnUse")
    shape("path", "arrowhead", parent=marker, d="M0 0 L8 4 L0 8 Z")
    shape("rect", "canvas", width=800, height=416)
    shape("rect", "node", id="chamber", x=200, y=68, width=400, height=317, rx=13)

    edge("dc-feed", "M400 55 V113")
    edge("argon-flow", "M159 157 H226", arrow=True)
    edge("oxygen-flow", "M159 238 H226", arrow=True)
    edge("vacuum-flow", "M600 256 H646", arrow=True)
    for x in (364, 400, 436):
        edge(f"sputtered-flux-{x}", f"M{x} 215 V302", "secondary-edge", arrow=True)
    edge("target-leader", "M469 155 H488")
    edge("film-leader", "M446 309 H472")
    edge("substrate-leader", "M457 326 H472")

    shape("rect", "node", id="power-supply", x=323, y=16, width=154, height=39)
    shape("rect", "node", id="argon-mfc", x=20, y=129, width=139, height=56)
    shape("rect", "node", id="oxygen-mfc", x=20, y=210, width=139, height=56)
    shape("rect", "node", id="pump", x=646, y=234, width=134, height=44)
    shape("rect", "node", id="magnetron", x=318, y=113, width=164, height=35)
    shape("rect", "focal-node", id="target", x=331, y=148, width=138, height=14)
    shape("ellipse", "focal-node", id="plasma", cx=400, cy=191, rx=83, ry=23)
    shape("rect", "focal-node", id="film", x=354, y=305, width=92, height=9)
    shape("rect", "node", id="substrate", x=343, y=314, width=114, height=19)
    shape("rect", "node", id="holder", x=312, y=333, width=176, height=29)

    label("power", 400, 40)
    label("chamber", 218, 92, "heading", "start")
    label("argon", 89.5, 151, "emphasis")
    label("oxygen", 89.5, 232, "emphasis")
    label("mfc", 89.5, 172, "secondary", suffix="-argon")
    label("mfc", 89.5, 253, "secondary", suffix="-oxygen")
    label("pump", 713, 261)
    label("cathode", 400, 136)
    label("target", 494, 159, anchor="start")
    label("plasma", 400, 197, "focal-heading")
    label("flux", 455, 263, "secondary", "start")
    label("film", 478, 313, anchor="start")
    label("substrate", 478, 330, anchor="start")
    label("holder", 400, 352)
    ET.indent(root)
    return ET.ElementTree(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="new output directory")
    args = parser.parse_args()
    profile = json.loads(Path(__file__).with_name("profile.json").read_text(encoding="utf-8-sig"))
    args.out.mkdir(parents=True, exist_ok=False)
    for language in LABELS:
        build(profile, language).write(args.out / f"sputtering_{language}.svg", encoding="utf-8",
                                       xml_declaration=True)


if __name__ == "__main__":
    main()
