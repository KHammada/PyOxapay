"""Webhook router behavior and security-focused tests."""

from __future__ import annotations

import hashlib
import hmac
import json
from typing import Any

import pytest

fastapi = pytest.importorskip("fastapi")
testclient = pytest.importorskip("fastapi.testclient")

from oxapay.webhook import WebhookRouter  # noqa: E402

FastAPI = fastapi.FastAPI
TestClient = testclient.TestClient


def _serialize_payload(payload: dict[str, Any]) -> str:
    return json.dumps(payload)


def _hmac_header(key: str, body: str) -> str:
    return hmac.new(
        key.encode(),
        body.encode(),
        hashlib.sha512,
    ).hexdigest()


def test_payment_webhook_valid_signature_returns_ok() -> None:
    """Valid payment webhook returns 200/ok and dispatches handler."""
    app = FastAPI()
    router = WebhookRouter(app=app, merchant_api_key="merchant-key", path="/webhook")
    captured: dict[str, Any] = {}

    @router.on_payment_paid
    def handle(event: Any) -> None:
        captured["track_id"] = event.track_id
        captured["status"] = event.status

    payload = {"type": "invoice", "status": "Paid", "track_id": "trk-1"}
    body = _serialize_payload(payload)
    sig = _hmac_header("merchant-key", body)
    with TestClient(app) as client:
        response = client.post("/webhook", content=body, headers={"HMAC": sig})

    assert response.status_code == 200
    assert response.text == "ok"
    assert captured == {"track_id": "trk-1", "status": "Paid"}


def test_payment_webhook_rejects_invalid_signature() -> None:
    """Webhook rejects requests when HMAC is invalid."""
    app = FastAPI()
    WebhookRouter(app=app, merchant_api_key="merchant-key", path="/webhook")
    payload = {"type": "invoice", "status": "Paid", "track_id": "trk-1"}
    body = _serialize_payload(payload)
    with TestClient(app) as client:
        response = client.post(
            "/webhook",
            content=body,
            headers={"HMAC": "bad-signature"},
        )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid signature"


def test_unknown_event_type_returns_bad_request() -> None:
    """Unsupported webhook type is rejected with 400."""
    app = FastAPI()
    WebhookRouter(app=app, merchant_api_key="merchant-key", path="/webhook")
    payload = {"type": "unknown", "status": "Paid", "track_id": "trk-1"}
    body = _serialize_payload(payload)
    sig = _hmac_header("merchant-key", body)
    with TestClient(app) as client:
        response = client.post("/webhook", content=body, headers={"HMAC": sig})

    assert response.status_code == 400
    assert "Unknown event type" in response.json()["detail"]


def test_missing_merchant_key_returns_server_error() -> None:
    """Payment webhook requires merchant key configuration."""
    app = FastAPI()
    WebhookRouter(app=app, merchant_api_key=None, path="/webhook")
    payload = {"type": "invoice", "status": "Paid", "track_id": "trk-1"}
    body = _serialize_payload(payload)
    sig = _hmac_header("merchant-key", body)
    with TestClient(app) as client:
        response = client.post("/webhook", content=body, headers={"HMAC": sig})

    assert response.status_code == 500
    assert response.json()["detail"] == "Merchant API key not configured"


def test_internal_error_does_not_leak_sensitive_details(monkeypatch: Any) -> None:
    """Unhandled callback errors return generic detail only."""
    app = FastAPI()
    router = WebhookRouter(app=app, merchant_api_key="merchant-key", path="/webhook")

    def blow_up(_: Any) -> None:
        msg = "sensitive-token-123"
        raise RuntimeError(msg)

    monkeypatch.setattr(router, "_handle_payment_event", blow_up)

    payload = {"type": "invoice", "status": "Paid", "track_id": "trk-1"}
    body = _serialize_payload(payload)
    sig = _hmac_header("merchant-key", body)
    with TestClient(app) as client:
        response = client.post("/webhook", content=body, headers={"HMAC": sig})

    assert response.status_code == 500
    assert response.json()["detail"] == "Error processing webhook"
    assert "sensitive-token-123" not in response.text


def test_payout_webhook_docs_payload_with_payout_key_returns_ok() -> None:
    """Payout IPN shaped like the docs, signed with the payout key, is accepted."""
    app = FastAPI()
    router = WebhookRouter(
        app=app, merchant_api_key="merchant-key", payout_api_key="payout-key"
    )
    captured: dict[str, Any] = {}

    @router.on_payout_complete
    def handle(event: Any) -> None:
        captured["track_id"] = event.track_id

    body = _serialize_payload(
        {
            "track_id": "227296189",
            "status": "Confirmed",
            "type": "payout",
            "tx_hash": "x",
            "address": "x",
            "amount": 10.0,
            "value": 4.01,
            "currency": "POL",
            "network": "Polygon Network",
            "description": "Order #12345",
            "date": 1738492316,
        }
    )
    client = TestClient(app)
    response = client.post(
        "/oxapay/webhook",
        content=body,
        headers={
            "HMAC": _hmac_header("payout-key", body),
            "Content-Type": "application/json",
        },
    )

    assert response.status_code == 200
    assert response.text == "ok"
    assert captured == {"track_id": "227296189"}


def test_payout_webhook_signed_with_merchant_key_is_rejected() -> None:
    """A payout IPN signed with the merchant key must not pass verification."""
    app = FastAPI()
    router = WebhookRouter(
        app=app, merchant_api_key="merchant-key", payout_api_key="payout-key"
    )

    @router.on_payout_complete
    def handle(_: Any) -> None:
        msg = "handler must not run"
        raise AssertionError(msg)

    body = _serialize_payload(
        {"track_id": "1", "status": "Confirmed", "type": "payout", "amount": 1.0}
    )
    client = TestClient(app)
    response = client.post(
        "/oxapay/webhook",
        content=body,
        headers={
            "HMAC": _hmac_header("merchant-key", body),
            "Content-Type": "application/json",
        },
    )

    assert response.status_code == 401
