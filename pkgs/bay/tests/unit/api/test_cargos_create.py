"""Unit tests for POST /v1/cargos request body handling."""

from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.dependencies import authenticate, get_cargo_manager, get_idempotency_service
from app.api.v1 import cargos as cargos_api


def test_create_cargo_accepts_empty_body():
    """POST /v1/cargos should accept an empty request body (older SDK compatibility)."""
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    cargo = SimpleNamespace(
        id="ws-123",
        managed=False,
        managed_by_sandbox_id=None,
        backend="local",
        size_limit_mb=1024,
        created_at=now,
        last_accessed_at=now,
    )
    cargo_mgr = SimpleNamespace(create=AsyncMock(return_value=cargo))
    idem_svc = SimpleNamespace(check=AsyncMock(return_value=None), save=AsyncMock())

    app = FastAPI()
    app.include_router(cargos_api.router, prefix="/v1/cargos")
    app.dependency_overrides[authenticate] = lambda: "owner-1"
    app.dependency_overrides[get_cargo_manager] = lambda: cargo_mgr
    app.dependency_overrides[get_idempotency_service] = lambda: idem_svc

    client = TestClient(app)
    resp = client.post("/v1/cargos")
    assert resp.status_code == 201
    assert resp.json()["id"] == "ws-123"
    cargo_mgr.create.assert_awaited_once_with(
        owner="owner-1",
        managed=False,
        managed_by_sandbox_id=None,
        size_limit_mb=None,
    )
