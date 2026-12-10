"""Knowledge notes rendered from registered research objects.

Every note is a deterministic rendering of what the index actually holds, with
links back to the objects it came from. Nothing here writes prose that is not
traceable to a registered object, a recorded event or a stated limitation.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from .config import Workspace
from .models import (Artifact, Claim, Experiment, Reference, ResearchObject, Run, utc_now)
from .registry import Registry

LITERATURE_CARD = "literature-card"
EXPERIMENT_REPORT = "experiment-report"
WEEKLY_REPORT = "weekly-report"


def _front_matter(title: str, obj: ResearchObject, kind: str) -> list[str]:
    return [
        "---",
        f"title: {title}",
        f"note_kind: {kind}",
        f"object_id: {obj.id}",
        f"object_kind: {obj.kind}",
        f"object_version: {obj.version}",
        f"content_hash: {obj.content_hash}",
        f"rendered_at: {utc_now()}",
        "---",
        "",
    ]


def _object_link(obj: ResearchObject) -> str:
    return f"[[{obj.id}]] ({obj.kind} v{obj.version})"


def _limitations(obj: ResearchObject) -> list[str]:
    if not obj.limitations:
        return []
    return ["", "## 已知局限", ""] + [f"- {item}" for item in obj.limitations]


def literature_card(registry: Registry, reference_id: str) -> str:
    """A card for one reference, with the exact position it was read at."""
    obj = registry.get(reference_id)
    if not isinstance(obj, Reference):
        from .errors import ValidationError

        raise ValidationError(f"{reference_id} is a {obj.kind}, not a reference")
    lines = _front_matter(obj.title, obj, LITERATURE_CARD)
    lines += [f"# {obj.title}", "", "## 标识", ""]
    lines.append(f"- DOI: {obj.doi or '未登记'}")
    lines.append(f"- URL: {obj.url or '未登记'}")
    lines.append(f"- 其他稳定标识: {obj.stable_id or '未登记'}")
    lines += ["", "## 阅读状态", ""]
    lines.append(f"- 状态: {obj.read_status.value}")
    lines.append(f"- 阅读位置: {obj.locator or '未登记'}")
    lines.append(f"- 阅读人: {obj.read_by or '未登记'}")
    lines.append(f"- 阅读时间: {obj.read_at or '未登记'}")
    lines.append(f"- 证据性质: {obj.evidence_kind.value}")
    if obj.read_status.value != "verified":
        lines.append("- **未核验**：本卡片不构成对该文献支持任何论断的确认。")
    if obj.excerpt:
        lines += ["", "## 摘录", "", f"> {obj.excerpt}"]

    claims = [registry.get(edge["id"]) for edge in registry.downstream(obj.id)
              if edge["relation"] in ("supports", "contradicts")]
    if claims:
        lines += ["", "## 关联论断", ""]
        for edge in registry.downstream(obj.id):
            if edge["relation"] not in ("supports", "contradicts"):
                continue
            claim = registry.get(edge["id"])
            label = "支持" if edge["relation"] == "supports" else "反对"
            lines.append(f"- {label} {_object_link(claim)}：{getattr(claim, 'statement', claim.title)}")
    lines += _limitations(obj)
    return "\n".join(lines) + "\n"


def experiment_report(registry: Registry, experiment_id: str) -> str:
    """A report for one experiment, linked to its data, runs and artifacts."""
    obj = registry.get(experiment_id)
    if not isinstance(obj, Experiment):
        from .errors import ValidationError

        raise ValidationError(f"{experiment_id} is a {obj.kind}, not an experiment")
    lines = _front_matter(obj.title, obj, EXPERIMENT_REPORT)
    lines += [f"# {obj.title}", "", "## 实验信息", ""]
    lines.append(f"- 目的: {obj.purpose}")
    lines.append(f"- 日期: {obj.performed_on or '未登记'}")
    lines.append(f"- 操作人: {obj.operator or '未登记'}")
    lines.append(f"- 仪器: {obj.instrument or '未登记'}")
    lines.append(f"- 样品: {', '.join(obj.sample_ids) or '未登记'}")
    if obj.procedure:
        lines += ["", "## 操作步骤", ""] + [f"{n}. {step}" for n, step in enumerate(obj.procedure, 1)]
    if obj.parameters:
        lines += ["", "## 参数", ""] + [f"- {k}: {v}" for k, v in sorted(obj.parameters.items())]
    if obj.anomalies:
        lines += ["", "## 异常事件", ""] + [f"- {item}" for item in obj.anomalies]
    if obj.domain:
        lines += ["", "## 领域元数据", ""] + [f"- {k}: {v}" for k, v in sorted(obj.domain.items())]

    related = registry.upstream(obj.id) + registry.downstream(obj.id)
    if related:
        lines += ["", "## 关联对象", ""]
        for edge in related:
            other = registry.get(edge["id"])
            lines.append(f"- {edge['relation']} {_object_link(other)}：{other.title}")
            for item in getattr(other, "files", []):
                lines.append(f"  - `{item.path}` sha256 `{item.sha256[:12]}…` ({item.role})")
    lines += _limitations(obj)
    return "\n".join(lines) + "\n"


def weekly_report(registry: Registry, project_id: str, since: date, until: date) -> str:
    """A period summary built from recorded events, objects and open items."""
    start = f"{since.isoformat()}T00:00:00+00:00"
    end = f"{until.isoformat()}T23:59:59+00:00"
    events = [item for item in registry.events()
              if start <= item["at"] <= end and item["object_id"] is not None]
    touched: dict[str, list[str]] = {}
    for item in events:
        touched.setdefault(item["object_id"], []).append(f"{item['action']}（{item['actor']}）")

    lines = ["---", f"title: 科研周报 {since.isoformat()} 至 {until.isoformat()}",
             f"note_kind: {WEEKLY_REPORT}", f"project_id: {project_id}",
             f"rendered_at: {utc_now()}", "---", "",
             f"# 科研周报 {since.isoformat()} 至 {until.isoformat()}", "",
             f"项目: {project_id}", "", "## 本期变动", ""]
    if not touched:
        lines.append("- 本期没有登记任何变动。")
    for object_id, actions in sorted(touched.items()):
        if not registry.exists(object_id):
            continue
        obj = registry.get(object_id)
        lines.append(f"- {_object_link(obj)}：{'、'.join(sorted(set(actions)))}")

    artifacts = [obj for obj in registry.list("artifact", project_id)]
    if artifacts:
        lines += ["", "## 成果状态", ""]
        for obj in artifacts:
            lines.append(f"- {_object_link(obj)}：{obj.state.value}")

    claims = [obj for obj in registry.list("claim", project_id) if isinstance(obj, Claim)]
    if claims:
        lines += ["", "## 论断状态", ""]
        for obj in claims:
            lines.append(f"- {_object_link(obj)}：{obj.claim_status.value} — {obj.statement}")

    unresolved = []
    for obj in registry.list(None, project_id):
        unresolved.extend(getattr(obj, "limitations", []))
    if unresolved:
        lines += ["", "## 未解决事项", ""] + [f"- {item}" for item in sorted(set(unresolved))]
    return "\n".join(lines) + "\n"


def write_note(workspace: Workspace, name: str, content: str) -> Path:
    directory = workspace.directory("knowledge")
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{name}.md"
    path.write_text(content, encoding="utf-8", newline="\n")
    return path


def default_week(today: date | None = None) -> tuple[date, date]:
    end = today or date.today()
    return end - timedelta(days=6), end


__all__ = ["literature_card", "experiment_report", "weekly_report", "write_note", "default_week"]
