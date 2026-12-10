"""MCP server exposing the shared scoped operations.

The operations live in :mod:`research_workbench.operations`; this module only
adapts them to the MCP protocol, so the MCP surface cannot drift from the HTTP
one. Tools that would let an agent approve a conclusion, run external software
or write data files are deliberately absent.
"""

from __future__ import annotations

import inspect
from pathlib import Path
from typing import Any

from ..config import Workspace
from ..errors import WorkbenchError
from ..operations import OPERATIONS, RISK_LEVELS, WITHHELD, Operation, open_session

SERVER_NAME = "ai-research-workbench"


class Context:
    """The workspace a server works on."""

    def __init__(self, workspace_path: str | Path | Workspace | None = None,
                 standards_root: Path | None = None):
        self.workspace_path = workspace_path
        self.standards_root = standards_root

    @property
    def workspace(self) -> Workspace:
        """The resolved workspace, loaded once for callers that need it."""
        if isinstance(self.workspace_path, Workspace):
            return self.workspace_path
        from ..config import load_workspace

        resolved = load_workspace(self.workspace_path)
        self.workspace_path = resolved
        return resolved

    def close(self) -> None:
        """Kept for symmetry; sessions are opened per call."""


def _wrapper(operation: Operation, context: Context):
    """A callable with the operation's signature but a session bound per call."""
    signature = inspect.signature(operation.handler)
    parameters = [item for name, item in signature.parameters.items() if name != "session"]

    def call(**arguments: Any) -> str:
        with open_session(context.workspace_path, context.standards_root) as session:
            return operation.handler(session, **arguments)

    call.__signature__ = signature.replace(parameters=parameters)
    call.__name__ = operation.name
    call.__doc__ = operation.description
    return call


def build_server(context: Context):
    """Create the MCP server from the shared operation list."""
    from mcp.server import MCPServer

    server = MCPServer(
        name=SERVER_NAME,
        version="0.1.0",
        instructions=(
            "Inspect a local research workspace: projects, experiments, datasets, "
            "artifacts, claims, references, standards and the evidence chain. "
            "Formal approval and release are not available here; they require a person."
        ),
    )
    for operation in OPERATIONS:
        server.tool(name=operation.name, description=operation.description,
                    meta=operation.meta)(_wrapper(operation, context))
    return server


def main(workspace: str | Path | None = None, standards_root: Path | None = None) -> int:
    """Run the server over stdio."""
    import sys

    context = Context(workspace, standards_root)
    try:
        build_server(context).run("stdio")
    except WorkbenchError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return exc.exit_code
    return 0


__all__ = ["build_server", "Context", "main", "SERVER_NAME", "WITHHELD", "RISK_LEVELS"]
