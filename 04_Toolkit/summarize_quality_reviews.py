#!/usr/bin/env python3
"""Create a read-only inventory and status summary of YAML quality reviews."""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
from pathlib import Path

import yaml


DIMENSIONS = (
    "scientific_correctness",
    "academic_compliance",
    "visual_communication",
    "editability",
    "reproducibility",
    "research_integrity",
)
STATUS_ORDER = ("pass", "needs_revision", "pending", "fail", "not_applicable")


def markdown_table(headers: list[str], rows: list[list[str]]) -> list[str]:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    lines.extend("| " + " | ".join(row) + " |" for row in rows)
    return lines


def load_reviews(review_dir: Path) -> list[dict]:
    reviews = []
    for path in sorted(review_dir.glob("*.yaml")):
        payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        review = payload.get("review", payload)
        if not isinstance(review, dict):
            raise ValueError(f"{path}: expected a YAML mapping named 'review'")
        missing = [key for key in ("asset_id", "overall", "dimensions") if key not in review]
        if missing:
            raise ValueError(f"{path}: missing required review fields: {', '.join(missing)}")
        if not isinstance(review["dimensions"], dict):
            raise ValueError(f"{path}: 'dimensions' must be a mapping")
        review = dict(review)
        review["_file"] = path.name
        reviews.append(review)
    return reviews


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="workstation root")
    parser.add_argument("--output", type=Path, default=None, help="output Markdown path")
    parser.add_argument("--as-of", default=date.today().isoformat(), help="report date YYYY-MM-DD")
    args = parser.parse_args()

    root = args.root.resolve()
    review_dir = root / "07_Quality_Reviews"
    output = args.output or root / "06_Deliverables" / f"质量审查状态汇总_{args.as_of}.md"
    reviews = load_reviews(review_dir)
    overall = Counter(review["overall"] for review in reviews)
    dimension_counts = {dimension: Counter() for dimension in DIMENSIONS}
    unresolved_counts: Counter[str] = Counter()
    rows = []

    for review in reviews:
        dimensions = review["dimensions"]
        states = []
        for name in DIMENSIONS:
            value = dimensions.get(name, {})
            status = value.get("status", "missing") if isinstance(value, dict) else "invalid"
            dimension_counts[name][status] += 1
            states.append(status)
        unresolved = review.get("unresolved") or []
        unresolved_counts.update(str(item).strip() for item in unresolved if str(item).strip())
        rows.append([
            review["_file"],
            str(review["asset_id"]),
            str(review.get("asset_version", "")),
            *states,
            str(len(unresolved)),
            str(review["overall"]),
        ])

    lines = [
        "---",
        "title: 科研成果质量审查状态汇总",
        "version: '1.0'",
        f"updated: '{args.as_of}'",
        "status: read_only_inventory",
        "scope: 六维状态及整体结论统计，不复核科学证据",
        "---",
        "",
        f"# 科研成果质量审查状态汇总（{args.as_of}）",
        "",
        "本报告按 `07_Quality_Reviews/*.yaml` 逐份汇总状态、未决项数量及整体结论。它是只读盘点，不更改单份审查记录，不代替独立科学、统计、规范、编辑器或跨平台复核。",
        "",
        f"- 审查记录：{len(reviews)} 份",
        f"- 整体结论：" + ("；".join(f"`{key}` {value} 份" for key, value in sorted(overall.items())) or "无记录"),
        "- 结构/摘要检查范围见质量检查器输出；本报告不推断证据正确性。",
        "",
        "## 六维状态",
        "",
    ]
    dim_rows = []
    for dimension in DIMENSIONS:
        counts = dimension_counts[dimension]
        dim_rows.append([dimension, *[str(counts.get(status, 0)) for status in STATUS_ORDER], str(counts.get("missing", 0))])
    lines += markdown_table(["维度", *STATUS_ORDER, "missing"], dim_rows)
    lines += ["", "分母为全部审查记录；`not_applicable` 单独计数，不并入通过。状态名称沿用各记录原值。", "", "## 逐份记录", ""]
    lines += markdown_table(
        ["审查记录", "资产", "版本", *DIMENSIONS, "未决项数", "整体"],
        rows,
    )
    recurring = [(item, count) for item, count in unresolved_counts.most_common() if count > 1]
    lines += ["", "## 多份记录重复出现的未决文字", ""]
    if recurring:
        lines += [f"- 出现 {count} 份：{item}" for item, count in recurring]
    else:
        lines.append("无完全相同的重复未决文字。")
    lines += [
        "",
        "## 解释边界",
        "",
        "- 多份记录出现同一项只表示原文重复出现，不说明其问题严重度或适用范围完全相同。",
        "- 本报告未重新检查审查记录所引用的文件、数据或证据；状态汇总不能提升任何资产的审查结论。",
        "- 目标期刊、机构、编辑器或独立复核未确定时，相关记录继续保留 `needs_revision` 或 `pending`。",
        "",
        "## 来源",
        "",
        "- `07_Quality_Reviews/*.yaml`",
        "- `QUALITY_CONTROL.md`",
        "- `04_Toolkit/quality_check.py` 的结构与摘要检查报告（另行运行时记录）",
        "",
    ]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"reviews={len(reviews)} output={output}")
    print("overall=" + ", ".join(f"{key}:{value}" for key, value in sorted(overall.items())))
    for dimension in DIMENSIONS:
        counts = dimension_counts[dimension]
        print(dimension + "=" + ", ".join(f"{key}:{counts[key]}" for key in STATUS_ORDER if counts[key]))
    print(f"repeated_unresolved_phrases={len(recurring)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
