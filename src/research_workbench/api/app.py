"""Local HTTP service over the shared scoped operations.

The service binds to the loopback interface only. It exposes the same
operations as the MCP server, with the same metadata, and it deliberately does
not expose approval or release: those stay a human action on the command line
until authentication is designed.
"""

from __future__ import annotations

import ipaddress
from pathlib import Path
from typing import Any

from ..config import Workspace
from ..errors import ValidationError, WorkbenchError
from ..operations import OPERATIONS, WITHHELD, Operation, open_session
from .page import WORKBENCH_PAGE

API_PREFIX = "/api"
LOOPBACK_ONLY = True


def _operation_map() -> dict[str, Operation]:
    return {operation.name: operation for operation in OPERATIONS}


def _is_loopback(host: str | None) -> bool:
    if not host:
        return False
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return host in {"localhost"}


def create_app(workspace_path: str | Path | Workspace | None = None,
               standards_root: Path | None = None):
    """Build the FastAPI application for one workspace."""
    from fastapi import FastAPI, HTTPException, Request
    from fastapi.responses import HTMLResponse

    app = FastAPI(
        title="AI Research Workbench",
        version="0.1.0",
        description=(
            "Scoped operations over a local research workspace. Approval and release "
            "are not available here; they require a person on the command line."
        ),
    )
    operations = _operation_map()

    @app.middleware("http")
    async def loopback_only(request: Request, call_next):
        if LOOPBACK_ONLY and not _is_loopback(request.client.host if request.client else None):
            from fastapi.responses import JSONResponse

            return JSONResponse(status_code=403,
                                content={"detail": "This service only answers loopback clients."})
        return await call_next(request)

    @app.get(f"{API_PREFIX}/operations")
    def list_operations() -> list[dict[str, Any]]:
        return [{"name": operation.name, "description": operation.description,
                 "parameters": operation.parameters, **operation.meta}
                for operation in OPERATIONS]

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    def index() -> str:
        return WORKBENCH_PAGE

    @app.post(f"{API_PREFIX}/operations/{{name}}")
    def run_operation(name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        operation = operations.get(name)
        if operation is None:
            withheld = " (this operation is human-only)" if name in WITHHELD else ""
            raise HTTPException(status_code=404, detail=f"Unknown operation: {name}{withheld}")
        try:
            with open_session(workspace_path, standards_root) as session:
                return {"operation": name, "result": operation.handler(session, **(arguments or {}))}
        except ValidationError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from None
        except WorkbenchError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from None

    return app


def serve(workspace_path: str | Path | None, standards_root: Path | None,
          host: str = "127.0.0.1", port: int = 8765) -> None:
    """Run the local service; only a loopback host is accepted."""
    if not _is_loopback(host):
        raise ValidationError(
            f"Refusing to bind {host}: this service is loopback-only until "
            "authentication and authorisation are designed.")
    import uvicorn

    uvicorn.run(create_app(workspace_path, standards_root), host=host, port=port,
                log_level="info")


__all__ = ["create_app", "serve", "API_PREFIX", "LOOPBACK_ONLY"]
