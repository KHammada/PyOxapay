"""Behavior-first tests for OxaPayClient public methods."""

from __future__ import annotations

import asyncio
import hashlib
import hmac
from dataclasses import dataclass
from typing import Any

import pytest

from oxapay.client import OxaPayClient
from oxapay.models.exchange import (
    SwapCalculateRequest,
    SwapHistoryRequest,
    SwapRateRequest,
    SwapRequest,
)
from oxapay.models.merchant import (
    CreateInvoiceRequest,
    CreateStaticWalletRequest,
    CreateWhiteLabelRequest,
    PaymentHistoryRequest,
    PaymentStatsRequest,
    RevokeStaticWalletRequest,
    StaticWalletListRequest,
)
from oxapay.models.payout import CreatePayoutRequest, PayoutHistoryRequest


@dataclass
class RequestRecorder:
    """Capture outbound SDK request details."""

    return_value: Any
    calls: list[dict[str, Any]]

    def __init__(self, return_value: Any) -> None:
        self.return_value = return_value
        self.calls = []

    async def __call__(
        self,
        method: str,
        endpoint: str,
        data: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
        response_model: Any | None = None,
    ) -> Any:
        self.calls.append(
            {
                "method": method,
                "endpoint": endpoint,
                "data": data,
                "params": params,
                "headers": headers,
                "response_model": response_model,
            }
        )
        return self.return_value


def run(coro: Any) -> Any:
    """Run async coroutine from sync test context."""
    return asyncio.run(coro)


def test_verify_webhook_signature_payment_and_payout_keys() -> None:
    """Webhook signature verification works for both key types."""
    payload = '{"type":"invoice","status":"Paid"}'
    merchant_key = "merchant-key"
    payout_key = "payout-key"
    merchant_sig = hmac.new(
        merchant_key.encode(),
        payload.encode(),
        hashlib.sha512,
    ).hexdigest()
    payout_sig = hmac.new(
        payout_key.encode(),
        payload.encode(),
        hashlib.sha512,
    ).hexdigest()
    client = OxaPayClient(
        merchant_api_key=merchant_key,
        payout_api_key=payout_key,
    )

    assert client.verify_webhook_signature(merchant_sig, payload, is_payment=True)
    assert client.verify_webhook_signature(payout_sig, payload, is_payment=False)
    assert not client.verify_webhook_signature("invalid", payload, is_payment=True)


def test_verify_webhook_signature_raises_without_required_key() -> None:
    """Missing merchant/payout key raises clear error."""
    client = OxaPayClient()

    with pytest.raises(ValueError, match="Merchant API key is required"):
        client.verify_webhook_signature("sig", "payload", is_payment=True)

    with pytest.raises(ValueError, match="Payout API key is required"):
        client.verify_webhook_signature("sig", "payload", is_payment=False)


@pytest.mark.parametrize(
    ("method_name", "call_args"),
    [
        ("create_invoice", (CreateInvoiceRequest(amount=100.0, currency="USD"),)),
        (
            "create_white_label",
            (CreateWhiteLabelRequest(amount=50.0, pay_currency="BTC"),),
        ),
        ("create_static_wallet", (CreateStaticWalletRequest(network="Tron"),)),
        ("revoke_static_wallet", (RevokeStaticWalletRequest(address="addr"),)),
        ("get_static_wallets", (StaticWalletListRequest(),)),
        ("get_payment_info", ("track-id",)),
        ("get_payment_history", (PaymentHistoryRequest(),)),
        ("get_payment_stats", (PaymentStatsRequest(),)),
        ("get_accepted_coins", ()),
    ],
)
def test_merchant_methods_require_merchant_key(
    method_name: str,
    call_args: tuple[Any, ...],
) -> None:
    """Merchant endpoints fail fast when merchant key is missing."""
    client = OxaPayClient()
    method = getattr(client, method_name)

    with pytest.raises(ValueError, match="Merchant API key is required"):
        run(method(*call_args))


@pytest.mark.parametrize(
    ("method_name", "call_args"),
    [
        (
            "create_payout",
            (CreatePayoutRequest(address="addr", amount=1.5, currency="BTC"),),
        ),
        ("get_payout_info", ("payout-track",)),
        ("get_payout_history", (PayoutHistoryRequest(),)),
    ],
)
def test_payout_methods_require_payout_key(
    method_name: str,
    call_args: tuple[Any, ...],
) -> None:
    """Payout endpoints fail fast when payout key is missing."""
    client = OxaPayClient()
    method = getattr(client, method_name)

    with pytest.raises(ValueError, match="Payout API key is required"):
        run(method(*call_args))


@pytest.mark.parametrize(
    ("method_name", "call_args"),
    [
        ("get_account_balance", ()),
        (
            "create_swap_request",
            (SwapRequest(from_currency="BTC", to_currency="USDT", amount=1.0),),
        ),
        ("get_swap_history", (SwapHistoryRequest(),)),
    ],
)
def test_general_key_methods_require_general_key(
    method_name: str,
    call_args: tuple[Any, ...],
) -> None:
    """General-key endpoints fail fast when general key is missing."""
    client = OxaPayClient()
    method = getattr(client, method_name)

    with pytest.raises(ValueError, match="General API key is required"):
        run(method(*call_args))


def test_merchant_methods_build_expected_requests(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Merchant methods include expected auth fields and endpoint details."""
    client = OxaPayClient(merchant_api_key="merchant-key")
    recorder = RequestRecorder(return_value={"ok": True})
    monkeypatch.setattr(client, "_request", recorder)

    run(client.create_invoice(CreateInvoiceRequest(amount=10, currency="USD")))
    run(
        client.create_white_label(
            CreateWhiteLabelRequest(amount=10, pay_currency="BTC")
        )
    )
    run(client.create_static_wallet(CreateStaticWalletRequest(network="Tron")))
    run(client.revoke_static_wallet(RevokeStaticWalletRequest(address="wallet")))
    run(client.get_static_wallets(StaticWalletListRequest(page=2, size=3)))
    run(client.get_payment_info("abc123"))
    run(client.get_payment_history(PaymentHistoryRequest(page=4)))
    run(client.get_accepted_coins())

    assert recorder.calls[0]["method"] == "POST"
    assert recorder.calls[0]["endpoint"] == "/payment/invoice"
    assert recorder.calls[0]["headers"] == {"merchant_api_key": "merchant-key"}
    assert "merchant" not in recorder.calls[0]["data"]

    assert recorder.calls[1]["endpoint"] == "/payment/white-label"
    assert recorder.calls[1]["headers"] == {"merchant_api_key": "merchant-key"}

    assert recorder.calls[2]["endpoint"] == "/payment/static-address"
    assert recorder.calls[2]["headers"] == {"merchant_api_key": "merchant-key"}

    assert recorder.calls[3]["endpoint"] == "/payment/static-address/revoke"
    assert recorder.calls[3]["headers"] == {"merchant_api_key": "merchant-key"}

    assert recorder.calls[4]["method"] == "GET"
    assert recorder.calls[4]["endpoint"] == "/payment/static-address"
    assert recorder.calls[4]["headers"] == {"merchant_api_key": "merchant-key"}
    assert recorder.calls[4]["params"]["page"] == 2

    assert recorder.calls[5]["endpoint"] == "/payment/abc123"
    assert recorder.calls[5]["headers"] == {"merchant_api_key": "merchant-key"}

    assert recorder.calls[6]["endpoint"] == "/payment"
    assert recorder.calls[6]["headers"] == {"merchant_api_key": "merchant-key"}
    assert recorder.calls[6]["params"]["page"] == 4

    assert recorder.calls[7]["endpoint"] == "/payment/accepted-currencies"
    assert recorder.calls[7]["headers"] == {"merchant_api_key": "merchant-key"}

    run(client.get_payment_stats(PaymentStatsRequest(type="invoice", from_date=1)))
    assert recorder.calls[8]["endpoint"] == "/payment/stats"
    assert recorder.calls[8]["headers"] == {"merchant_api_key": "merchant-key"}
    assert recorder.calls[8]["params"] == {"type": "invoice", "from_date": 1}


def test_payout_methods_build_expected_requests(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Payout methods add key in request payload/params."""
    client = OxaPayClient(payout_api_key="payout-key")
    recorder = RequestRecorder(return_value={"ok": True})
    monkeypatch.setattr(client, "_request", recorder)

    run(
        client.create_payout(
            CreatePayoutRequest(address="addr", amount=1, currency="BTC")
        )
    )
    run(client.get_payout_info("track"))
    run(client.get_payout_history(PayoutHistoryRequest(page=2)))

    assert recorder.calls[0]["endpoint"] == "/payout"
    assert recorder.calls[0]["headers"] == {"payout_api_key": "payout-key"}

    assert recorder.calls[1]["endpoint"] == "/payout/track"
    assert recorder.calls[1]["headers"] == {"payout_api_key": "payout-key"}

    assert recorder.calls[2]["endpoint"] == "/payout"
    assert recorder.calls[2]["headers"] == {"payout_api_key": "payout-key"}
    assert recorder.calls[2]["params"]["page"] == 2


def test_swap_and_system_methods_build_expected_requests(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Swap and common/system methods map to expected endpoints."""
    client = OxaPayClient(general_api_key="general-key")
    recorder = RequestRecorder(return_value={"ok": True})
    monkeypatch.setattr(client, "_request", recorder)

    run(client.get_account_balance("BTC"))
    run(client.get_swap_rate(SwapRateRequest(from_currency="BTC", to_currency="USDT")))
    run(
        client.calculate_swap(
            SwapCalculateRequest(from_currency="BTC", to_currency="USDT", amount=2)
        )
    )
    run(client.get_swap_pairs())
    run(
        client.create_swap_request(
            SwapRequest(from_currency="BTC", to_currency="USDT", amount=1)
        )
    )
    run(client.get_swap_history(SwapHistoryRequest(page=7)))
    run(client.get_prices())
    run(client.get_supported_currencies())
    run(client.get_supported_fiats())
    run(client.get_networks())

    assert recorder.calls[0]["endpoint"] == "/general/account/balance"
    assert recorder.calls[0]["params"] == {"currency": "BTC"}
    assert recorder.calls[0]["headers"] == {"general_api_key": "general-key"}

    assert recorder.calls[1]["endpoint"] == "/general/swap/rate"
    assert recorder.calls[1]["method"] == "POST"
    assert recorder.calls[1]["data"] == {"from_currency": "BTC", "to_currency": "USDT"}

    assert recorder.calls[2]["endpoint"] == "/general/swap/calculate"
    assert recorder.calls[2]["data"]["amount"] == 2

    assert recorder.calls[3]["endpoint"] == "/general/swap/pairs"
    assert recorder.calls[3]["method"] == "GET"

    assert recorder.calls[4]["endpoint"] == "/general/swap"
    assert recorder.calls[4]["headers"] == {"general_api_key": "general-key"}

    assert recorder.calls[5]["endpoint"] == "/general/swap"
    assert recorder.calls[5]["headers"] == {"general_api_key": "general-key"}
    assert recorder.calls[5]["params"]["page"] == 7

    assert recorder.calls[6]["endpoint"] == "/common/prices"
    assert recorder.calls[7]["endpoint"] == "/common/currencies"
    assert recorder.calls[8]["endpoint"] == "/common/fiats"
    assert recorder.calls[9]["endpoint"] == "/common/networks"


def test_check_system_status_translates_healthy_message(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Health endpoint returns normalized status for known healthy message."""
    client = OxaPayClient()
    recorder = RequestRecorder(
        return_value={"message": "System is running smoothly."},
    )
    monkeypatch.setattr(client, "_request", recorder)

    assert run(client.check_system_status()) == "OK"


def test_check_system_status_returns_message_or_string(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Health endpoint gracefully handles alternate response shapes."""
    client = OxaPayClient()

    recorder = RequestRecorder(return_value={"message": "maintenance"})
    monkeypatch.setattr(client, "_request", recorder)
    assert run(client.check_system_status()) == "maintenance"

    recorder = RequestRecorder(return_value={"status": 200})
    monkeypatch.setattr(client, "_request", recorder)
    assert run(client.check_system_status()) == "{'status': 200}"
