"""Tests for synchronous wrapper behavior."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from oxapay.sync import SyncOxaPayClient


@dataclass
class SyncProbe:
    """Track sync wrapper delegation calls."""

    calls: int = 0
    args: tuple[Any, ...] | None = None

    async def __call__(self, *args: Any) -> dict[str, Any]:
        self.calls += 1
        self.args = args
        return {"ok": True}


def test_sync_client_delegates_create_invoice(monkeypatch: Any) -> None:
    """Sync wrapper forwards to async client and returns result."""
    client = SyncOxaPayClient(merchant_api_key="k")
    probe = SyncProbe()
    monkeypatch.setattr(client._async_client, "create_invoice", probe)

    result = client.create_invoice(object())

    assert result == {"ok": True}
    assert probe.calls == 1


def test_sync_client_context_manager_returns_self() -> None:
    """Sync client context manager yields the same object."""
    client = SyncOxaPayClient(merchant_api_key="k")

    with client as entered:
        assert entered is client
