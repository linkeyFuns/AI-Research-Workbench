"""``rwb`` command line.

Humans and agents use the same commands. Every command supports ``--json`` for
structured output, returns a documented exit code, and never prints a raw
traceback as the only message.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

from . import doctor as doctor_module
from . import generation
from .config import WORKSPACE_FILE, Workspace, default_config, load_workspace, write_config
from .db import Database
from .errors import ConfigError, NotFound, SafetyError, ValidationError, WorkbenchError
from .gate import Gate
from .hashing import sha256_file
from .invalidation import Invalidator
from .models import DataClassification, SourceKind, utc_now
from .paths import resolve_within
from .pipeline import Loop
from .registry import Registry
from .safety import redact, scan_paths

EXIT_OK = 0


class Context:
    def __init__(self, args: argparse.Namespace):
        self.args = args
        self.workspace: Workspace | None = None
        self.database: Database | None = None
        self.registry: Registry | None = None
        self.gate: Gate | None = None

    def open(self) -> "Context":
        self.workspace = load_workspace(self.args.workspace)
        self.database = Database(self.workspace.database_path)
        self.registry = Registry(self.workspace, self.database)
        self.gate = Gate(self.registry)
        return self

    def close(self) -> None:
        if self.database is not None:
            self.database.close()

    def toolkit(self) -> Path:
        return generation.find_toolkit(self.args.toolkit)


def emit(args: argparse.Namespace, payload: Any, text: str) -> None:
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2, default=str))
    else:
        print(text)


def _actor(args: argparse.Namespace) -> str:
    if not args.actor:
        raise ValidationError("--actor is required so every change has a recorded author")
    return args.actor


# --------------------------------------------------------------------- doctor


def cmd_doctor(args: argparse.Namespace) -> int:
    workspace = None
    try:
        workspace = load_workspace(args.workspace)
    except ConfigError:
        workspace = None
    toolkit = None
    try:
        toolkit = generation.find_toolkit(args.toolkit)
    except WorkbenchError:
        toolkit = None
    report = doctor_module.doctor(workspace, toolkit)
    emit(args, report, doctor_module.format_doctor(report))
    return EXIT_OK


# ----------------------------------------------------------------------- init


def cmd_init(args: argparse.Namespace) -> int:
    root = Path(args.path).expanduser().resolve()
    config_path = root / WORKSPACE_FILE
    if config_path.exists() and not args.force:
        raise ConfigError(f"{config_path} already exists; pass --force to overwrite")
    root.mkdir(parents=True, exist_ok=True)
    write_config(config_path, default_config(args.id))
    workspace = load_workspace(config_path)
    workspace.create_directories()
    with Database(workspace.database_path):
        pass
    payload = {"workspace": str(root), "config": str(config_path),
               "directories": {name: str(path) for name, path in workspace.all_directories().items()}}
    emit(args, payload, f"Initialized workspace {args.id} at {root}")
    return EXIT_OK


def cmd_config_show(args: argparse.Namespace) -> int:
    workspace = load_workspace(args.workspace)
    payload = workspace.config.model_dump(mode="json")
    lines = [f"workspace_id: {payload['workspace_id']}",
             f"root: {workspace.root}",
             f"default_classification: {payload['default_classification']}",
             f"external_transfer: {payload['external_transfer']}",
             "directories:"]
    lines += [f"  {name}: {value}" for name, value in payload["directories"].items()]
    emit(args, payload, "\n".join(lines))
    return EXIT_OK


# -------------------------------------------------------------------- objects


def _create(ctx: Context, kind: str, payload: dict[str, Any]) -> int:
    obj = ctx.registry.create(kind, payload, _actor(ctx.args))
    emit(ctx.args, obj.model_dump(mode="json"),
         f"Created {obj.kind} {obj.id} (version {obj.version}, content hash {obj.content_hash[:12]}…)")
    return EXIT_OK


def _list(ctx: Context, kind: str) -> int:
    objects = ctx.registry.list(kind, getattr(ctx.args, "project", None))
    payload = [{"id": obj.id, "title": obj.title, "status": obj.status.value,
                "version": obj.version, "project_id": obj.project_id} for obj in objects]
    lines = [f"{item['id']}\t{item['status']}\tv{item['version']}\t{item['title']}" for item in payload]
    emit(ctx.args, payload, "\n".join(lines) or f"No {kind} objects")
    return EXIT_OK


def _show(ctx: Context, object_id: str) -> int:
    obj = ctx.registry.get(object_id)
    payload = obj.model_dump(mode="json")
    payload["versions"] = ctx.registry.versions(object_id)
    emit(ctx.args, payload, json.dumps(payload, ensure_ascii=False, indent=2, default=str))
    return EXIT_OK


def cmd_project_create(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        return _create(ctx, "project", {
            "id": args.id, "title": args.title, "created_by": _actor(args),
            "question": args.question, "hypothesis": args.hypothesis,
            "classification": args.classification, "limitations": args.limitation or [],
        })
    finally:
        ctx.close()


def cmd_project_list(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        return _list(ctx, "project")
    finally:
        ctx.close()


def cmd_project_show(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        return _show(ctx, args.id)
    finally:
        ctx.close()


def cmd_experiment_create(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        return _create(ctx, "experiment", {
            "id": args.id, "project_id": args.project, "title": args.title,
            "purpose": args.purpose, "created_by": _actor(args),
            "performed_on": args.date, "operator": args.operator,
            "sample_ids": args.sample or [], "instrument": args.instrument,
            "procedure": args.step or [], "anomalies": args.anomaly or [],
            "classification": args.classification, "limitations": args.limitation or [],
        })
    finally:
        ctx.close()


def cmd_experiment_list(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        return _list(ctx, "experiment")
    finally:
        ctx.close()


def cmd_experiment_show(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        return _show(ctx, args.id)
    finally:
        ctx.close()


# -------------------------------------------------------------------- dataset


def cmd_dataset_import(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        workspace = ctx.workspace
        target_root = workspace.directory("datasets_raw" if args.role == "raw" else "datasets_processed")
        destination_dir = target_root / args.id
        items: list[tuple[str, str]] = []
        for source in args.file:
            source_path = Path(source).expanduser().resolve()
            if not source_path.is_file():
                raise NotFound(f"File not found: {source}")
            destination = destination_dir / source_path.name
            if destination.exists():
                raise SafetyError(
                    f"Refusing to overwrite existing {'raw' if args.role == 'raw' else 'processed'} "
                    f"data: {destination.name}"
                )
            destination_dir.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source_path, destination)
            items.append((workspace.relative(destination), args.role))
        dataset = ctx.registry.create("dataset", {
            "id": args.id, "project_id": args.project, "experiment_id": args.experiment,
            "title": args.title, "created_by": _actor(args),
            "classification": args.classification,
            "source": {"kind": args.source_kind, "reference": args.source_reference,
                       "locator": args.locator, "doi": args.doi, "url": args.url,
                       "license": args.license},
            "units": dict(item.split("=", 1) for item in args.unit or []),
            "raw_protected": args.role == "raw",
            "limitations": args.limitation or [],
        }, _actor(args))
        ctx.registry.register_files(dataset.id, items, _actor(args))
        payload = ctx.registry.get(dataset.id).model_dump(mode="json")
        emit(args, payload, f"Imported dataset {dataset.id} with {len(items)} file(s)")
        return EXIT_OK
    finally:
        ctx.close()


def cmd_dataset_list(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        return _list(ctx, "dataset")
    finally:
        ctx.close()


def cmd_dataset_inspect(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        return _show(ctx, args.id)
    finally:
        ctx.close()


def cmd_dataset_verify(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        dataset = ctx.registry.get(args.id)
        results = []
        for reference in getattr(dataset, "files", []):
            path = resolve_within(ctx.workspace.root, reference.path)
            actual = sha256_file(path) if path.is_file() else None
            results.append({
                "path": reference.path,
                "role": reference.role,
                "recorded": reference.sha256,
                "actual": actual,
                "status": "match" if actual == reference.sha256 else "changed" if actual else "missing",
            })
        failed = [item for item in results if item["status"] != "match"]
        payload = {"dataset": dataset.id, "files": results, "verified": not failed}
        lines = [f"{item['status']}\t{item['path']}" for item in results]
        emit(args, payload, "\n".join(lines) or "No files registered")
        return EXIT_OK if not failed else 1
    finally:
        ctx.close()


# ------------------------------------------------------------------- artifact


def cmd_artifact_generate(args: argparse.Namespace) -> int:
    from .standards import find, load_registry

    ctx = Context(args).open()
    try:
        standard = None
        if args.standard:
            try:
                standard = find(load_registry(_standards_root(args)), args.standard)
            except NotFound:
                standard = None
        loop = Loop(ctx.workspace, ctx.registry, ctx.gate, ctx.toolkit())
        result = loop.generate(
            task=Path(args.task), project_id=args.project, artifact_id=args.id,
            title=args.title, artifact_type=args.type, actor=_actor(args),
            dataset_ids=args.dataset or [], standard_id=args.standard,
            caption=args.caption, inkscape=args.inkscape, reason=args.reason,
            standard=standard,
        )
        text = (f"Artifact {result['artifact_id']} is {result['artifact_state']}\n"
                f"  run: {result['run_id']} ({result['run_status']})\n"
                f"  generation: {result['generation_status']} (exit {result['exit_code']})\n"
                f"  output: {result['output_directory']}\n"
                f"  machine check: {result['machine_check']['result']}")
        if result["open_items"]:
            text += "\n  open items:\n" + "\n".join(f"    - {item}" for item in result["open_items"])
        emit(args, result, text)
        return EXIT_OK if result["exit_code"] == 0 else 1
    finally:
        ctx.close()


def cmd_artifact_reuse(args: argparse.Namespace) -> int:
    """Build a new presentation of an existing result without regenerating it."""
    import json as _json

    from .pipeline import Loop
    from .standards import find, load_registry

    ctx = Context(args).open()
    try:
        source = ctx.registry.get(args.source)
        outputs = {Path(item.path).name: item.path
                   for item in ctx.registry.registered_files(args.source)}
        if not outputs:
            raise ValidationError(f"{args.source} has no registered files to reuse")
        bindings = {}
        for entry in args.bind or []:
            name, equal, target = entry.partition("=")
            if not equal or name not in outputs and target not in outputs:
                raise ValidationError(
                    f"--bind expects INPUT_ID=SOURCE_FILE; known files: {', '.join(sorted(outputs))}")
            bindings[name] = outputs.get(target, target)
        task_path = Path(args.task).expanduser().resolve()
        payload = _json.loads(task_path.read_text(encoding="utf-8-sig"))
        for entry in payload.get("inputs", []):
            if entry["id"] in bindings:
                entry["path"] = str((ctx.workspace.root / bindings[entry["id"]]).resolve())
        derived = task_path.with_name(task_path.stem + "-reuse.json")
        derived.write_text(_json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8", newline="\n")

        standard = None
        if args.standard:
            try:
                standard = find(load_registry(_standards_root(args)), args.standard)
            except NotFound:
                standard = None
        loop = Loop(ctx.workspace, ctx.registry, ctx.gate, ctx.toolkit())
        result = loop.generate(
            task=derived, project_id=args.project, artifact_id=args.id,
            title=args.title, artifact_type=args.type, actor=_actor(args),
            standard_id=args.standard, inkscape=args.inkscape,
            reason=f"reuse of {args.source}", standard=standard,
        )
        ctx.registry.link(args.id, args.source, "derived_from", _actor(args))
        result["reused_from"] = args.source
        emit(args, result, f"{args.id} reuses {args.source}; status {result['artifact_state']}")
        return EXIT_OK if result["exit_code"] == 0 else 1
    finally:
        ctx.close()


def cmd_artifact_list(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        artifacts = ctx.registry.list("artifact", getattr(args, "project", None))
        payload = [{"id": obj.id, "title": obj.title, "state": obj.state.value,
                    "version": obj.version, "standard_id": obj.standard_id} for obj in artifacts]
        lines = [f"{item['id']}\t{item['state']}\tv{item['version']}\t{item['title']}" for item in payload]
        emit(args, payload, "\n".join(lines) or "No artifacts")
        return EXIT_OK
    finally:
        ctx.close()


def cmd_artifact_inspect(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        artifact = ctx.registry.get(args.id)
        payload = artifact.model_dump(mode="json")
        payload["machine_check"] = ctx.gate.latest_machine_check(args.id)
        payload["approval"] = ctx.gate.current_approval(args.id)
        payload["files"] = [item.model_dump(mode="json") for item in ctx.registry.registered_files(args.id)]
        emit(args, payload, json.dumps(payload, ensure_ascii=False, indent=2, default=str))
        return EXIT_OK
    finally:
        ctx.close()


def cmd_trace(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        payload = ctx.registry.trace(args.id)
        lines = [f"{payload['object']['id']} ({payload['object']['kind']} v{payload['object']['version']})", "", "upstream:"]
        lines += [f"  {item['relation']} <- {item['id']} ({item['kind']})" for item in payload["upstream"]]
        lines += ["", "downstream:"]
        lines += [f"  {item['relation']} -> {item['id']} ({item['kind']})" for item in payload["downstream"]]
        lines += ["", "files:"]
        lines += [f"  {item['role']}\t{item['path']}\t{item['sha256'][:12]}…" for item in payload["files"]]
        emit(args, payload, "\n".join(lines))
        return EXIT_OK
    finally:
        ctx.close()


# --------------------------------------------------------------------- review


def cmd_review_check(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        artifact = ctx.registry.get(args.id)
        machine = ctx.gate.latest_machine_check(args.id)
        approval = ctx.gate.current_approval(args.id)
        missing = []
        if machine is None:
            missing.append("machine check for the current content")
        if approval is None:
            missing.append("current human approval")
        if not artifact.standard_id:
            missing.append("bound academic standard version")
        payload = {
            "artifact": artifact.id, "state": artifact.state.value,
            "machine_check": machine, "approval": approval, "missing_for_release": missing,
        }
        text = (f"{artifact.id}: {artifact.state.value}\n"
                f"  machine check: {machine['result'] if machine else 'none for current content'}\n"
                f"  approval: {approval['decision'] if approval else 'none for current content'}\n"
                f"  missing for release: {', '.join(missing) or 'nothing'}")
        emit(args, payload, text)
        return EXIT_OK
    finally:
        ctx.close()


def cmd_review_submit(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        import yaml

        payload = yaml.safe_load(Path(args.file).read_text(encoding="utf-8-sig"))
        review = ctx.gate.record_human_review(payload, _actor(args))
        emit(args, review.model_dump(mode="json"),
             f"Recorded review {review.id} (overall {review.overall.value})")
        return EXIT_OK
    finally:
        ctx.close()


def cmd_review_approve(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        artifact = ctx.gate.approve(
            args.id, reviewer=args.reviewer, scope=args.scope, standard=args.standard,
            evidence=args.evidence, unresolved=args.unresolved or [], decision=args.decision,
            actor=_actor(args),
        )
        emit(args, artifact.model_dump(mode="json"),
             f"{artifact.id} is now {artifact.state.value}")
        return EXIT_OK
    finally:
        ctx.close()


def cmd_review_release(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        artifact = ctx.gate.release(args.id, _actor(args))
        emit(args, artifact.model_dump(mode="json"), f"Released {artifact.id}")
        return EXIT_OK
    finally:
        ctx.close()


# ------------------------------------------------------------- workspace-wide


def cmd_invalidate(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        report = Invalidator(ctx.registry, ctx.gate).check(_actor(args))
        payload = report.as_dict()
        lines = [f"changes: {len(report.changes)}", f"stale artifacts: {len(report.stale)}"]
        lines += [f"  {item.object_id}: {item.detail}" for item in report.changes]
        lines += [f"  stale: {item}" for item in sorted(report.stale)]
        if report.reminders:
            lines += ["re-check: " + ", ".join(report.reminders)]
        emit(args, payload, "\n".join(lines))
        return EXIT_OK if not report.changes else 1
    finally:
        ctx.close()


def cmd_export(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        payload = ctx.database.export_json()
        destination = Path(args.out).expanduser().resolve()
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(payload, ensure_ascii=False, indent=2, default=str) + "\n",
                               encoding="utf-8", newline="\n")
        emit(args, {"path": str(destination), "objects": len(payload["objects"])},
             f"Exported {len(payload['objects'])} objects to {destination}")
        return EXIT_OK
    finally:
        ctx.close()


def cmd_backup(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        destination = ctx.database.backup_to(Path(args.out).expanduser().resolve())
        emit(args, {"path": str(destination)}, f"Backup written to {destination}")
        return EXIT_OK
    finally:
        ctx.close()


def cmd_task_validate(args: argparse.Namespace) -> int:
    from .task_schema import validate_task

    path = Path(args.file).expanduser().resolve()
    try:
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValidationError(f"Cannot read task file: {exc}") from None
    task = validate_task(payload)
    summary = {"file": str(path), "title": task.title, "inputs": len(task.inputs),
               "outputs": len(task.outputs),
               "output_types": [item.type for item in task.outputs]}
    emit(args, summary, f"Valid task: {task.title} ({len(task.inputs)} inputs, {len(task.outputs)} outputs)")
    return EXIT_OK


def _load_definition(path: Path):
    from .workflow import parse_definition

    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        raise ValidationError(f"Cannot read workflow file: {exc}") from None
    if path.suffix.lower() in {".yaml", ".yml"}:
        import yaml

        payload = yaml.safe_load(text)
    else:
        payload = json.loads(text)
    return parse_definition(payload)


def cmd_workflow_validate(args: argparse.Namespace) -> int:
    from .workflow import find_cycle, topological_order, validate_dependencies

    definition = _load_definition(Path(args.file).expanduser().resolve())
    validate_dependencies(definition)
    order = topological_order(definition)
    payload = {"workflow": definition.id, "title": definition.title,
               "nodes": len(definition.nodes), "order": order,
               "cycle": find_cycle(definition)}
    emit(args, payload, f"Valid workflow {definition.id}: {len(definition.nodes)} nodes\n"
                       f"order: {' -> '.join(order)}")
    return EXIT_OK


def cmd_workflow_run(args: argparse.Namespace) -> int:
    from datetime import datetime, timezone

    from .hashing import content_hash
    from .models import RunStatus
    from .external_tools import register_external_tools
    from .tools import default_tools
    from .workflow_run import WorkflowRunner

    ctx = Context(args).open()
    try:
        definition = _load_definition(Path(args.file).expanduser().resolve())
        resume = args.resume is not None
        if resume:
            run_id = args.resume
            if not ctx.registry.exists(run_id):
                raise NotFound(f"No such run: {run_id}")
        else:
            stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
            run_id = f"run-{stamp}-{content_hash(definition.id)[:8]}"
            counter = 1
            while ctx.registry.exists(run_id):
                counter += 1
                run_id = f"run-{stamp}-{content_hash(definition.id)[:8]}-{counter}"
            ctx.registry.create("run", {
                "id": run_id,
                "project_id": definition.project_id,
                "title": f"Workflow {definition.id}",
                "created_by": _actor(args),
                "tool": "research_workbench.workflow",
                "parameters": {"workflow": definition.id, "nodes": len(definition.nodes)},
                "limitations": [],
                "started_at": utc_now(),
                "run_status": RunStatus.running.value,
            }, _actor(args))
        tools = default_tools(ctx.toolkit(), args.inkscape)
        spectra = (args.spectra_cli, args.spectra_version) if args.spectra_cli else None
        register_external_tools(tools, spectra=spectra, arspec=args.arspec_cli)
        runner = WorkflowRunner(ctx.workspace, ctx.registry, ctx.gate, tools,
                                code_revision=args.code_revision)
        report = runner.run(definition, _actor(args), run_id, resume=resume)
        ctx.registry.update(run_id, {
            "run_status": RunStatus.succeeded.value if report["status"] == "succeeded"
            else RunStatus.cancelled.value if report["status"] == "cancelled"
            else RunStatus.failed.value,
            "finished_at": utc_now(),
        }, _actor(args))
        lines = [f"Workflow {definition.id}: {report['status']}",
                 *[f"  {item['node']}: {item['status']}" for item in report["nodes"]]]
        emit(args, report, "\n".join(lines))
        return EXIT_OK if report["status"] == "succeeded" else 1
    finally:
        ctx.close()


def cmd_workflow_cancel(args: argparse.Namespace) -> int:
    from .tools import default_tools
    from .workflow_run import WorkflowRunner

    ctx = Context(args).open()
    try:
        runner = WorkflowRunner(ctx.workspace, ctx.registry, ctx.gate,
                                default_tools(ctx.toolkit(), args.inkscape))
        path = runner.request_cancel(args.run_id)
        emit(args, {"run_id": args.run_id, "cancel_marker": str(path)},
             f"Cancellation requested for {args.run_id}; the run stops before its next node.")
        return EXIT_OK
    finally:
        ctx.close()


def cmd_workflow_status(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        rows = ctx.registry.db.execute(
            "SELECT node_id, status, cache_key, outputs, log, attempts, artifact_id, recorded_at "
            "FROM workflow_nodes WHERE run_id = ? ORDER BY id", (args.run_id,))
        nodes = [dict(row) for row in rows]
        payload = {"run_id": args.run_id, "nodes": nodes}
        lines = [f"{item['node_id']}\t{item['status']}\tattempts={item['attempts']}" for item in nodes]
        emit(args, payload, "\n".join(lines) or f"No recorded nodes for run {args.run_id}")
        return EXIT_OK
    finally:
        ctx.close()


def _standards_root(args: argparse.Namespace) -> Path:
    if args.standards_root:
        return Path(args.standards_root).expanduser().resolve()
    return Path(__file__).resolve().parents[2]


def cmd_standards_list(args: argparse.Namespace) -> int:
    from .standards import load_registry, registry_report

    records = load_registry(_standards_root(args))
    report = registry_report(records)
    lines = [f"{item['id']}\t{item['status'] or '-'}\tmissing={len(item['missing'])}"
             for item in report["records"]]
    emit(args, report, "\n".join(lines))
    return EXIT_OK


def cmd_standards_show(args: argparse.Namespace) -> int:
    from .standards import find, load_registry

    record = find(load_registry(_standards_root(args)), args.id)
    payload = record.model_dump(mode="json")
    payload["binding_problems"] = record.binding_problems()
    lines = [f"{record.id}  ({record.source_file})",
             f"  name: {record.name or '未登记'}",
             f"  publisher: {record.publisher or '未登记'}",
             f"  version: {record.version or '未登记'}",
             f"  verified: {record.verified_date or '未登记'}",
             f"  url: {record.official_url or '未登记'}"]
    if record.figure:
        lines.append(f"  figure: {record.figure.model_dump(mode='json')}")
    if record.binding_problems():
        lines.append("  绑定问题:")
        lines += [f"    - {item}" for item in record.binding_problems()]
    emit(args, payload, "\n".join(lines))
    return EXIT_OK


def cmd_standards_check(args: argparse.Namespace) -> int:
    from .standards import load_registry, registry_report

    report = registry_report(load_registry(_standards_root(args)))
    problems = [item for item in report["records"] if item["binding_problems"]]
    lines = [f"standards: {report['standards']}",
             f"bindable: {report['bindable']}",
             f"with figure constraints: {report['with_figure_constraints']}",
             f"with pending items: {report['with_pending_items']}",
             "", "not yet bindable:"]
    lines += [f"  {item['id']}: {'; '.join(item['binding_problems'])}" for item in problems]
    emit(args, report, "\n".join(lines))
    return EXIT_OK if not problems else 1


def cmd_reference_create(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        return _create(ctx, "reference", {
            "id": args.id, "title": args.title, "created_by": _actor(args),
            "project_id": args.project, "doi": args.doi, "url": args.url,
            "stable_id": args.stable_id, "locator": args.locator,
            "evidence_kind": args.evidence_kind, "excerpt": args.excerpt,
            "read_status": args.read_status, "read_by": args.read_by, "read_at": args.read_at,
            "classification": args.classification, "limitations": args.limitation or [],
        })
    finally:
        ctx.close()


def cmd_reference_import_zotero(args: argparse.Namespace) -> int:
    from .zotero import locate_library, read_items, to_reference_payload

    ctx = Context(args).open()
    try:
        library = locate_library(args.zotero_data)
        items = read_items(library, args.collection)
        created, skipped = [], []
        for index, item in enumerate(items, start=1):
            reference_id = f"{args.prefix}{index:04d}"
            if ctx.registry.exists(reference_id):
                skipped.append({"key": item.key, "reason": f"{reference_id} already exists"})
                continue
            try:
                payload = to_reference_payload(item, reference_id,
                                               classification=args.classification)
            except ValidationError as exc:
                skipped.append({"key": item.key, "reason": str(exc)})
                continue
            obj = ctx.registry.create("reference", payload, _actor(args))
            created.append({"id": obj.id, "key": item.key, "title": obj.title})
        report = {"library": str(library), "read": len(items),
                  "created": created, "skipped": skipped}
        lines = [f"Read {len(items)} item(s) from {library.name}",
                 f"created {len(created)}, skipped {len(skipped)}"]
        lines += [f"  {entry['id']}  {entry['title'][:60]}" for entry in created]
        lines += [f"  skipped {entry['key']}: {entry['reason']}" for entry in skipped]
        emit(args, report, "\n".join(lines))
        return EXIT_OK
    finally:
        ctx.close()


def cmd_reference_list(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        return _list(ctx, "reference")
    finally:
        ctx.close()


def cmd_reference_show(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        return _show(ctx, args.id)
    finally:
        ctx.close()


def cmd_claim_create(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        return _create(ctx, "claim", {
            "id": args.id, "title": args.title, "created_by": _actor(args),
            "project_id": args.project, "statement": args.statement,
            "applicability": args.applicability,
            "model_assumptions": args.assumption or [],
            "uncertainty": args.uncertainty,
            "alternative_explanations": args.alternative or [],
            "classification": args.classification, "limitations": args.limitation or [],
        })
    finally:
        ctx.close()


def cmd_claim_list(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        return _list(ctx, "claim")
    finally:
        ctx.close()


def cmd_claim_show(args: argparse.Namespace) -> int:
    from .claims import evidence, problems

    ctx = Context(args).open()
    try:
        claim = ctx.registry.get(args.id)
        payload = claim.model_dump(mode="json")
        payload["evidence"] = evidence(ctx.registry, args.id)
        payload["problems"] = problems(ctx.registry, args.id)
        lines = [f"{claim.id}  [{claim.claim_status.value}]",
                 f"  {claim.statement}",
                 f"  supporting: {', '.join(item['id'] for item in payload['evidence']['supporting']) or 'none'}",
                 f"  contradicting: {', '.join(item['id'] for item in payload['evidence']['contradicting']) or 'none'}"]
        if payload["problems"]:
            lines.append("  阻碍接受:")
            lines += [f"    - {item}" for item in payload["problems"]]
        emit(args, payload, "\n".join(lines))
        return EXIT_OK
    finally:
        ctx.close()


def cmd_claim_link(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        ctx.registry.link(args.evidence_id, args.id, args.relation, _actor(args))
        emit(args, {"claim": args.id, "evidence": args.evidence_id, "relation": args.relation},
             f"{args.evidence_id} {args.relation} {args.id}")
        return EXIT_OK
    finally:
        ctx.close()


def cmd_claim_review(args: argparse.Namespace) -> int:
    from .claims import review_claim

    ctx = Context(args).open()
    try:
        claim = review_claim(ctx.registry, args.id, reviewer=args.reviewer,
                             decision=args.decision, evidence_text=args.evidence,
                             actor=_actor(args), rationale=args.rationale)
        emit(args, claim.model_dump(mode="json"),
             f"{claim.id} is now {claim.claim_status.value}")
        return EXIT_OK
    finally:
        ctx.close()


def cmd_standards_check_artifact(args: argparse.Namespace) -> int:
    from .compliance import check_artifact
    from .standards import find, load_registry

    ctx = Context(args).open()
    try:
        record = find(load_registry(_standards_root(args)), args.standard)
        report = check_artifact(ctx.registry, args.id, record)
        lines = [f"{report['artifact']} against {report['standard']}"]
        for item in report["findings"]:
            level = item.get("requirement_level") or "unspecified"
            lines.append(f"  [{item['status']}] {item['rule']} ({level}): {item['detail']}")
        lines.append("  仍需人工核验:")
        lines += [f"    - {item}" for item in report["manual_checks"]]
        emit(args, report, "\n".join(lines))
        findings = [item for item in report["findings"] if item["status"] == "finding"]
        return EXIT_OK if not findings else 1
    finally:
        ctx.close()


def cmd_standards_check_references(args: argparse.Namespace) -> int:
    from .compliance import check_reference_list
    from .standards import find, load_registry

    record = find(load_registry(_standards_root(args)), args.standard)
    path = Path(args.file).expanduser().resolve()
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        raise ValidationError(f"Cannot read the reference list: {exc}") from None
    report = check_reference_list(text, record, label=str(path))
    lines = [f"{path.name} against {record.id}: {report.get('entries', 0)} entries"]
    for item in report["findings"]:
        entry = f"entry {item['entry']}: " if "entry" in item else ""
        lines.append(f"  [{item['status']}] {item['rule']} {entry}{item['detail']}")
    lines.append("  仍需人工核验:")
    lines += [f"    - {item}" for item in report["manual_checks"]]
    emit(args, report, "\n".join(lines))
    findings = [item for item in report["findings"] if item["status"] == "finding"]
    return EXIT_OK if not findings else 1


def cmd_knowledge_card(args: argparse.Namespace) -> int:
    from .knowledge import literature_card, write_note

    ctx = Context(args).open()
    try:
        content = literature_card(ctx.registry, args.id)
        path = write_note(ctx.workspace, f"card-{args.id}", content)
        emit(args, {"path": str(path), "object": args.id},
             f"Wrote {path}")
        return EXIT_OK
    finally:
        ctx.close()


def cmd_knowledge_experiment_report(args: argparse.Namespace) -> int:
    from .knowledge import experiment_report, write_note

    ctx = Context(args).open()
    try:
        content = experiment_report(ctx.registry, args.id)
        path = write_note(ctx.workspace, f"experiment-{args.id}", content)
        emit(args, {"path": str(path), "object": args.id},
             f"Wrote {path}")
        return EXIT_OK
    finally:
        ctx.close()


def cmd_knowledge_weekly(args: argparse.Namespace) -> int:
    from datetime import date

    from .knowledge import default_week, weekly_report, write_note

    ctx = Context(args).open()
    try:
        if args.since and args.until:
            since, until = date.fromisoformat(args.since), date.fromisoformat(args.until)
        else:
            since, until = default_week()
        content = weekly_report(ctx.registry, args.project, since, until)
        path = write_note(ctx.workspace, f"weekly-{since.isoformat()}-{until.isoformat()}", content)
        emit(args, {"path": str(path), "since": since.isoformat(), "until": until.isoformat()},
             f"Wrote {path}")
        return EXIT_OK
    finally:
        ctx.close()


# (command, object kind, required options, optional options)
# An option is (flag, attribute, append?) or (flag, attribute, append?, "key=value").
OBJECT_GROUPS: tuple[tuple[str, str, tuple, tuple], ...] = (
    ("question", "research_question", (("--question", "question", False),),
     (("--motivation", "motivation", False), ("--scope", "scope", False))),
    ("hypothesis", "hypothesis",
     (("--statement", "statement", False), ("--falsification", "falsification", False)),
     (("--question-id", "question_id", False), ("--prediction", "predictions", True),
      ("--assumption", "assumptions", True))),
    ("sample", "sample", (("--sample-code", "sample_code", False),),
     (("--composition", "composition", False), ("--preparation", "preparation", False),
      ("--storage", "storage", False), ("--parent-sample", "parent_sample_id", False))),
    ("instrument", "instrument", (("--instrument-type", "instrument_type", False),),
     (("--manufacturer", "manufacturer", False), ("--model-name", "model", False),
      ("--serial", "serial", False), ("--configuration", "configuration", True, "key=value"),
      ("--calibration", "calibration", False), ("--calibration-due", "calibration_due", False))),
    ("model", "model", (("--model-type", "model_type", False),),
     (("--equations", "equations", False), ("--assumption", "assumptions", True),
      ("--parameter", "parameters", True, "key=value"),
      ("--validity-range", "validity_range", False), ("--software", "software", False),
      ("--reference-id", "reference_ids", True))),
    ("agent-activity", "agent_activity",
     (("--agent", "agent", False), ("--action", "action", False)),
     (("--target", "target_id", False), ("--input", "inputs", True),
      ("--output", "outputs", True), ("--rationale", "rationale", False),
      ("--approved-by", "approved_by", False), ("--approved-at", "approved_at", False))),
)


def _make_create(kind: str):
    def handler(args: argparse.Namespace) -> int:
        ctx = Context(args).open()
        try:
            payload = {
                "id": args.id, "title": args.title, "created_by": _actor(args),
                "project_id": args.project, "classification": args.classification,
                "limitations": args.limitation or [],
            }
            for spec in OBJECT_GROUPS[next(
                    index for index, item in enumerate(OBJECT_GROUPS) if item[1] == kind)][2:]:
                for flag, attribute, *rest in spec:
                    value = getattr(args, attribute, None)
                    if value in (None, [], ""):
                        continue
                    if len(rest) == 2:  # key=value pairs
                        payload[attribute] = dict(item.split("=", 1) for item in value)
                    else:
                        payload[attribute] = value
            return _create(ctx, kind, payload)
        finally:
            ctx.close()

    return handler


def _make_list(kind: str):
    def handler(args: argparse.Namespace) -> int:
        ctx = Context(args).open()
        try:
            return _list(ctx, kind)
        finally:
            ctx.close()

    return handler


def _make_show(kind: str):
    def handler(args: argparse.Namespace) -> int:
        ctx = Context(args).open()
        try:
            return _show(ctx, args.id)
        finally:
            ctx.close()

    return handler


def cmd_mcp(args: argparse.Namespace) -> int:
    from .mcp import main as mcp_main

    return mcp_main(args.workspace, _standards_root(args) if args.standards_root else None)


def cmd_web(args: argparse.Namespace) -> int:
    from .api import serve

    workspace = args.workspace
    if workspace is None:
        workspace = str(load_workspace(None).config_path)
    serve(workspace, _standards_root(args) if args.standards_root else None,
          host=args.host, port=args.port)
    return EXIT_OK


def cmd_standards_check_table(args: argparse.Namespace) -> int:
    from .compliance import check_table_file
    from .standards import find, load_registry

    record = None
    if args.standard:
        record = find(load_registry(_standards_root(args)), args.standard)
    path = Path(args.file).expanduser().resolve()
    report = check_table_file(path, record)
    lines = [f"{path.name}: {report['rows']} rows x {report['columns']} columns"]
    for item in report["findings"]:
        lines.append(f"  [{item['status']}] {item['rule']} ({item['requirement_level']}): "
                     f"{item['detail']}")
    lines.append("  仍需人工核验:")
    lines += [f"    - {item}" for item in report["manual_checks"]]
    emit(args, report, "\n".join(lines))
    findings = [item for item in report["findings"] if item["status"] == "finding"]
    return EXIT_OK if not findings else 1


def cmd_scan(args: argparse.Namespace) -> int:
    ctx = Context(args).open()
    try:
        paths = sorted(ctx.workspace.root.rglob("*"))
        findings = scan_paths(paths, ctx.workspace.root)
        payload = {"scanned_root": str(ctx.workspace.root), "findings": [item.as_dict() for item in findings]}
        lines = [f"{item.path}:{item.line}\t{item.rule}\t{item.preview}" for item in findings]
        emit(args, payload, "\n".join(lines) or "No credential-like content found")
        return EXIT_OK if not findings else 1
    finally:
        ctx.close()


# --------------------------------------------------------------------- parser


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--workspace", help="workspace directory or workspace.yaml")
    common.add_argument("--actor", help="who is performing the change (required for mutations)")
    common.add_argument("--toolkit", help="repository root that contains 04_Toolkit")
    common.add_argument("--json", action="store_true", help="structured JSON output")

    parser = argparse.ArgumentParser(prog="rwb", description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    doctor_parser = subparsers.add_parser("doctor", parents=[common], help="probe this machine")
    doctor_parser.set_defaults(handler=cmd_doctor)

    init_parser = subparsers.add_parser("init", parents=[common], help="create a private workspace")
    init_parser.add_argument("path")
    init_parser.add_argument("--id", required=True)
    init_parser.add_argument("--force", action="store_true")
    init_parser.set_defaults(handler=cmd_init)

    config_parser = subparsers.add_parser("config", parents=[common])
    config_sub = config_parser.add_subparsers(dest="config_command", required=True)
    show_parser = config_sub.add_parser("show", parents=[common])
    show_parser.set_defaults(handler=cmd_config_show)

    project = subparsers.add_parser("project", parents=[common])
    project_sub = project.add_subparsers(dest="project_command", required=True)
    create = project_sub.add_parser("create", parents=[common])
    create.add_argument("--id", required=True)
    create.add_argument("--title", required=True)
    create.add_argument("--question")
    create.add_argument("--hypothesis")
    create.add_argument("--classification", choices=[item.value for item in DataClassification],
                        default=DataClassification.internal.value)
    create.add_argument("--limitation", action="append")
    create.set_defaults(handler=cmd_project_create)
    listing = project_sub.add_parser("list", parents=[common])
    listing.set_defaults(handler=cmd_project_list)
    show = project_sub.add_parser("show", parents=[common])
    show.add_argument("id")
    show.set_defaults(handler=cmd_project_show)

    experiment = subparsers.add_parser("experiment", parents=[common])
    experiment_sub = experiment.add_subparsers(dest="experiment_command", required=True)
    create = experiment_sub.add_parser("create", parents=[common])
    create.add_argument("--id", required=True)
    create.add_argument("--project", required=True)
    create.add_argument("--title", required=True)
    create.add_argument("--purpose", required=True)
    create.add_argument("--date")
    create.add_argument("--operator")
    create.add_argument("--instrument")
    create.add_argument("--sample", action="append")
    create.add_argument("--step", action="append")
    create.add_argument("--anomaly", action="append")
    create.add_argument("--classification", choices=[item.value for item in DataClassification],
                        default=DataClassification.internal.value)
    create.add_argument("--limitation", action="append")
    create.set_defaults(handler=cmd_experiment_create)
    listing = experiment_sub.add_parser("list", parents=[common])
    listing.add_argument("--project")
    listing.set_defaults(handler=cmd_experiment_list)
    show = experiment_sub.add_parser("show", parents=[common])
    show.add_argument("id")
    show.set_defaults(handler=cmd_experiment_show)

    dataset = subparsers.add_parser("dataset", parents=[common])
    dataset_sub = dataset.add_subparsers(dest="dataset_command", required=True)
    importer = dataset_sub.add_parser("import", parents=[common])
    importer.add_argument("--id", required=True)
    importer.add_argument("--project", required=True)
    importer.add_argument("--experiment")
    importer.add_argument("--title", required=True)
    importer.add_argument("--file", action="append", required=True)
    importer.add_argument("--role", choices=("raw", "processed"), default="raw")
    importer.add_argument("--source-kind", choices=[item.value for item in SourceKind], required=True)
    importer.add_argument("--source-reference", required=True)
    importer.add_argument("--locator")
    importer.add_argument("--doi")
    importer.add_argument("--url")
    importer.add_argument("--license")
    importer.add_argument("--unit", action="append", help="name=unit")
    importer.add_argument("--classification", choices=[item.value for item in DataClassification],
                          default=DataClassification.internal.value)
    importer.add_argument("--limitation", action="append")
    importer.set_defaults(handler=cmd_dataset_import)
    listing = dataset_sub.add_parser("list", parents=[common])
    listing.add_argument("--project")
    listing.set_defaults(handler=cmd_dataset_list)
    inspect = dataset_sub.add_parser("inspect", parents=[common])
    inspect.add_argument("id")
    inspect.set_defaults(handler=cmd_dataset_inspect)
    verify = dataset_sub.add_parser("verify", parents=[common])
    verify.add_argument("id")
    verify.set_defaults(handler=cmd_dataset_verify)

    artifact = subparsers.add_parser("artifact", parents=[common])
    artifact_sub = artifact.add_subparsers(dest="artifact_command", required=True)
    generate_parser = artifact_sub.add_parser("generate", parents=[common])
    generate_parser.add_argument("--task", required=True, help="task JSON for 04_Toolkit")
    generate_parser.add_argument("--project", required=True)
    generate_parser.add_argument("--id", required=True)
    generate_parser.add_argument("--title", required=True)
    generate_parser.add_argument("--type", default="figure")
    generate_parser.add_argument("--dataset", action="append")
    generate_parser.add_argument("--standard")
    generate_parser.add_argument("--caption")
    generate_parser.add_argument("--reason")
    generate_parser.add_argument("--inkscape")
    generate_parser.add_argument("--standards-root",
                                help="repository root that contains 00_Standards")
    generate_parser.set_defaults(handler=cmd_artifact_generate)
    reuse = artifact_sub.add_parser(
        "reuse", parents=[common],
        help="build a new presentation of an existing artifact without regenerating it")
    reuse.add_argument("source", help="artifact whose result is reused")
    reuse.add_argument("--task", required=True, help="task describing the new presentation")
    reuse.add_argument("--project", required=True)
    reuse.add_argument("--id", required=True)
    reuse.add_argument("--title", required=True)
    reuse.add_argument("--type", default="presentation")
    reuse.add_argument("--bind", action="append", metavar="INPUT_ID=SOURCE_FILE",
                       help="bind a task input to a file of the source artifact")
    reuse.add_argument("--standard")
    reuse.add_argument("--standards-root")
    reuse.add_argument("--inkscape")
    reuse.set_defaults(handler=cmd_artifact_reuse)
    listing = artifact_sub.add_parser("list", parents=[common])
    listing.add_argument("--project")
    listing.set_defaults(handler=cmd_artifact_list)
    inspect = artifact_sub.add_parser("inspect", parents=[common])
    inspect.add_argument("id")
    inspect.set_defaults(handler=cmd_artifact_inspect)

    task_parser = subparsers.add_parser("task", parents=[common])
    task_sub = task_parser.add_subparsers(dest="task_command", required=True)
    task_validate = task_sub.add_parser("validate", parents=[common],
                                        help="check a task file against the versioned contract")
    task_validate.add_argument("file")
    task_validate.set_defaults(handler=cmd_task_validate)

    workflow = subparsers.add_parser("workflow", parents=[common])
    workflow_sub = workflow.add_subparsers(dest="workflow_command", required=True)
    workflow_validate = workflow_sub.add_parser("validate", parents=[common])
    workflow_validate.add_argument("file")
    workflow_validate.set_defaults(handler=cmd_workflow_validate)
    workflow_run = workflow_sub.add_parser("run", parents=[common])
    workflow_run.add_argument("file")
    workflow_run.add_argument("--inkscape")
    workflow_run.add_argument("--code-revision", help="commit or version that identifies the code")
    workflow_run.add_argument("--spectra-cli", help="path to the spectra-platform CLI")
    workflow_run.add_argument("--spectra-version", default="unknown",
                              help="spectra-platform version; part of the cache key")
    workflow_run.add_argument("--arspec-cli", help="path to the ArSpecTwin arspec CLI")
    workflow_run.add_argument("--resume", metavar="RUN_ID",
                              help="continue an earlier run, reusing nodes that already finished")
    workflow_run.set_defaults(handler=cmd_workflow_run)
    workflow_status = workflow_sub.add_parser("status", parents=[common])
    workflow_status.add_argument("run_id")
    workflow_status.set_defaults(handler=cmd_workflow_status)
    workflow_cancel = workflow_sub.add_parser("cancel", parents=[common],
                                              help="ask a running workflow to stop")
    workflow_cancel.add_argument("run_id")
    workflow_cancel.add_argument("--inkscape")
    workflow_cancel.set_defaults(handler=cmd_workflow_cancel)

    trace_parser = subparsers.add_parser("trace", parents=[common], help="evidence chain for one object")
    trace_parser.add_argument("id")
    trace_parser.set_defaults(handler=cmd_trace)

    review = subparsers.add_parser("review", parents=[common])
    review_sub = review.add_subparsers(dest="review_command", required=True)
    check = review_sub.add_parser("check", parents=[common])
    check.add_argument("id")
    check.set_defaults(handler=cmd_review_check)
    submit = review_sub.add_parser("submit", parents=[common], help="record a six-dimension review")
    submit.add_argument("--file", required=True)
    submit.set_defaults(handler=cmd_review_submit)
    approve = review_sub.add_parser("approve", parents=[common], help="formal human decision")
    approve.add_argument("id")
    approve.add_argument("--reviewer", required=True)
    approve.add_argument("--scope", required=True)
    approve.add_argument("--standard", required=True)
    approve.add_argument("--evidence", required=True)
    approve.add_argument("--unresolved", action="append")
    approve.add_argument("--decision", choices=("approved", "needs_revision", "rejected"), required=True)
    approve.set_defaults(handler=cmd_review_approve)
    release = review_sub.add_parser("release", parents=[common])
    release.add_argument("id")
    release.set_defaults(handler=cmd_review_release)

    invalidate = subparsers.add_parser("invalidate", parents=[common],
                                       help="detect changed inputs and mark downstream artifacts stale")
    invalidate.set_defaults(handler=cmd_invalidate)

    export_parser = subparsers.add_parser("export", parents=[common])
    export_parser.add_argument("--out", required=True)
    export_parser.set_defaults(handler=cmd_export)

    backup_parser = subparsers.add_parser("backup", parents=[common])
    backup_parser.add_argument("--out", required=True)
    backup_parser.set_defaults(handler=cmd_backup)

    scan_parser = subparsers.add_parser("scan-secrets", parents=[common])
    scan_parser.set_defaults(handler=cmd_scan)

    reference = subparsers.add_parser("reference", parents=[common])
    reference_sub = reference.add_subparsers(dest="reference_command", required=True)
    reference_create = reference_sub.add_parser("create", parents=[common])
    reference_create.add_argument("--id", required=True)
    reference_create.add_argument("--title", required=True)
    reference_create.add_argument("--project")
    reference_create.add_argument("--doi")
    reference_create.add_argument("--url")
    reference_create.add_argument("--stable-id")
    reference_create.add_argument("--locator", help="page, section, figure or table")
    reference_create.add_argument("--evidence-kind",
                                  choices=("quote", "transcription", "paraphrase", "ai_inference"),
                                  default="paraphrase")
    reference_create.add_argument("--excerpt")
    reference_create.add_argument("--read-status", choices=("unread", "read", "verified"),
                                  default="unread")
    reference_create.add_argument("--read-by")
    reference_create.add_argument("--read-at")
    reference_create.add_argument("--classification", choices=[item.value for item in DataClassification],
                                  default=DataClassification.internal.value)
    reference_create.add_argument("--limitation", action="append")
    reference_create.set_defaults(handler=cmd_reference_create)
    reference_list = reference_sub.add_parser("list", parents=[common])
    reference_list.set_defaults(handler=cmd_reference_list)
    reference_zotero = reference_sub.add_parser(
        "import-zotero", parents=[common],
        help="read a local Zotero library and register its items as references")
    reference_zotero.add_argument("--zotero-data", help="Zotero data directory or zotero.sqlite")
    reference_zotero.add_argument("--collection", help="only items in this collection")
    reference_zotero.add_argument("--prefix", default="zotero-")
    reference_zotero.add_argument("--classification",
                                 choices=[item.value for item in DataClassification],
                                 default=DataClassification.internal.value)
    reference_zotero.set_defaults(handler=cmd_reference_import_zotero)
    reference_show = reference_sub.add_parser("show", parents=[common])
    reference_show.add_argument("id")
    reference_show.set_defaults(handler=cmd_reference_show)

    claim = subparsers.add_parser("claim", parents=[common])
    claim_sub = claim.add_subparsers(dest="claim_command", required=True)
    claim_create = claim_sub.add_parser("create", parents=[common])
    claim_create.add_argument("--id", required=True)
    claim_create.add_argument("--title", required=True)
    claim_create.add_argument("--statement", required=True)
    claim_create.add_argument("--project")
    claim_create.add_argument("--applicability")
    claim_create.add_argument("--assumption", action="append")
    claim_create.add_argument("--uncertainty")
    claim_create.add_argument("--alternative", action="append")
    claim_create.add_argument("--classification", choices=[item.value for item in DataClassification],
                              default=DataClassification.internal.value)
    claim_create.add_argument("--limitation", action="append")
    claim_create.set_defaults(handler=cmd_claim_create)
    claim_list = claim_sub.add_parser("list", parents=[common])
    claim_list.set_defaults(handler=cmd_claim_list)
    claim_show = claim_sub.add_parser("show", parents=[common])
    claim_show.add_argument("id")
    claim_show.set_defaults(handler=cmd_claim_show)
    claim_link = claim_sub.add_parser("link", parents=[common],
                                      help="attach evidence to a claim")
    claim_link.add_argument("id")
    claim_link.add_argument("evidence_id")
    claim_link.add_argument("--relation", choices=("supports", "contradicts"), default="supports")
    claim_link.set_defaults(handler=cmd_claim_link)
    claim_review = claim_sub.add_parser("review", parents=[common],
                                        help="record the human decision on a claim")
    claim_review.add_argument("id")
    claim_review.add_argument("--reviewer", required=True)
    claim_review.add_argument("--decision", choices=("accepted", "contested", "refuted", "withdrawn"),
                              required=True)
    claim_review.add_argument("--evidence", required=True)
    claim_review.add_argument("--rationale")
    claim_review.set_defaults(handler=cmd_claim_review)

    for name, kind, required, optional in OBJECT_GROUPS:
        group = subparsers.add_parser(name, parents=[common])
        group_sub = group.add_subparsers(dest=f"{name}_command", required=True)
        create = group_sub.add_parser("create", parents=[common])
        create.add_argument("--id", required=True)
        create.add_argument("--title", required=True)
        create.add_argument("--project")
        create.add_argument("--classification",
                            choices=[item.value for item in DataClassification],
                            default=DataClassification.internal.value)
        create.add_argument("--limitation", action="append")
        for flag, attribute, *rest in required + optional:
            create.add_argument(flag, action="append" if rest and rest[0] else None,
                                dest=attribute)
        create.set_defaults(handler=_make_create(kind))
        listing = group_sub.add_parser("list", parents=[common])
        listing.set_defaults(handler=_make_list(kind))
        show = group_sub.add_parser("show", parents=[common])
        show.add_argument("id")
        show.set_defaults(handler=_make_show(kind))

    knowledge = subparsers.add_parser("knowledge", parents=[common],
                                       help="render Markdown notes from registered objects")
    knowledge_sub = knowledge.add_subparsers(dest="knowledge_command", required=True)
    knowledge_card = knowledge_sub.add_parser("card", parents=[common],
                                              help="literature card for one reference")
    knowledge_card.add_argument("id")
    knowledge_card.set_defaults(handler=cmd_knowledge_card)
    knowledge_experiment = knowledge_sub.add_parser("experiment-report", parents=[common])
    knowledge_experiment.add_argument("id")
    knowledge_experiment.set_defaults(handler=cmd_knowledge_experiment_report)
    knowledge_weekly = knowledge_sub.add_parser("weekly", parents=[common])
    knowledge_weekly.add_argument("--project", required=True)
    knowledge_weekly.add_argument("--since", help="ISO date; defaults to seven days ago")
    knowledge_weekly.add_argument("--until", help="ISO date; defaults to today")
    knowledge_weekly.set_defaults(handler=cmd_knowledge_weekly)

    web_parser = subparsers.add_parser(
        "web", parents=[common],
        help="serve the same scoped operations over loopback HTTP")
    web_parser.add_argument("--standards-root")
    web_parser.add_argument("--host", default="127.0.0.1",
                            help="loopback address only; remote access needs authentication")
    web_parser.add_argument("--port", type=int, default=8765)
    web_parser.set_defaults(handler=cmd_web)

    mcp_parser = subparsers.add_parser(
        "mcp", parents=[common],
        help="serve scoped research tools to an AI agent over stdio")
    mcp_parser.add_argument("--standards-root")
    mcp_parser.set_defaults(handler=cmd_mcp)

    standards = subparsers.add_parser("standards", parents=[common])
    standards.add_argument("--standards-root", help="repository root that contains 00_Standards")
    standards_sub = standards.add_subparsers(dest="standards_command", required=True)
    standards_list = standards_sub.add_parser("list", parents=[common])
    standards_list.add_argument("--standards-root")
    standards_list.set_defaults(handler=cmd_standards_list)
    standards_show = standards_sub.add_parser("show", parents=[common])
    standards_show.add_argument("--standards-root")
    standards_show.add_argument("id")
    standards_show.set_defaults(handler=cmd_standards_show)
    standards_check = standards_sub.add_parser("check", parents=[common])
    standards_check.add_argument("--standards-root")
    standards_check.set_defaults(handler=cmd_standards_check)
    standards_check_artifact = standards_sub.add_parser(
        "check-artifact", parents=[common],
        help="compare a registered artifact with a standard's checkable figure limits")
    standards_check_artifact.add_argument("--standards-root")
    standards_check_artifact.add_argument("--standard", required=True)
    standards_check_artifact.add_argument("id")
    standards_check_artifact.set_defaults(handler=cmd_standards_check_artifact)
    standards_check_references = standards_sub.add_parser(
        "check-references", parents=[common],
        help="check identifier codes in a reference list against a standard's tables")
    standards_check_references.add_argument("--standards-root")
    standards_check_references.add_argument("--standard", required=True)
    standards_check_references.add_argument("file")
    standards_check_references.set_defaults(handler=cmd_standards_check_references)
    standards_check_table = standards_sub.add_parser(
        "check-table", parents=[common],
        help="check the structure of a CSV table and list what stays manual")
    standards_check_table.add_argument("--standards-root")
    standards_check_table.add_argument("--standard")
    standards_check_table.add_argument("file")
    standards_check_table.set_defaults(handler=cmd_standards_check_table)

    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            # A legacy console code page must not turn a report into a crash.
            reconfigure(errors="replace")
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.handler(args)
    except WorkbenchError as exc:
        print(f"error: {redact(str(exc))}", file=sys.stderr)
        return exc.exit_code
    except KeyboardInterrupt:
        print("interrupted", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
