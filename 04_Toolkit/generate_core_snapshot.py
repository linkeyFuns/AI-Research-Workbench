#!/usr/bin/env python3
"""Regenerate the portable Markdown snapshot of the seven core rule files."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

SOURCES = (
    "MASTER_PLAN.md",
    "PROJECT_INSTRUCTIONS.md",
    "TASK_ROUTER.md",
    "ASSET_MANAGEMENT.md",
    "SCIENTIFIC_FIGURE_STANDARD.md",
    "QUALITY_CONTROL.md",
    "STANDARDS_INDEX.md",
)


def render(root: Path, version: str, archived: str) -> str:
    sections = [
        f"# 科研素材工作站核心知识快照 v{version}",
        "",
        f"归档日期 {archived}。本快照由七份核心源文件生成。每节 SHA-256 对应本包内同名源文件；工作站内链接按解压后目录结构定位。正式用途须核对目标官方来源。",
        "",
    ]
    for name in SOURCES:
        data = (root / name).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        content = data.decode("utf-8-sig").rstrip("\r\n")
        sections.extend(
            [f"# 原文件 {name}", "", f"SHA-256 `{digest}`", "", "---", "", content, ""]
        )
    return "\n".join(sections).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--version", default="10.0")
    parser.add_argument("--date", default="2026-12-03")
    args = parser.parse_args()
    root = args.root.resolve()
    text = render(root, args.version, args.date)
    named = root / f"CHATGPT_CORE_SNAPSHOT_v{args.version}.md"
    alias = root / "CHATGPT_CORE_SNAPSHOT.md"
    named.write_text(text, encoding="utf-8", newline="\n")
    alias.write_text(text, encoding="utf-8", newline="\n")
    print(f"snapshot={named.name}")
    print(f"source_files={len(SOURCES)}")
    print(f"sha256={hashlib.sha256(named.read_bytes()).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
