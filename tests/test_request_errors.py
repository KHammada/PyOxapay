"""HTTP-level error handling of OxaPayClient._request against a local server."""

import asyncio
from collections.abc import Awaitable, Callable
from typing import Any

import pytest
from aiohttp import web

from oxapay.client import OxaPayClient
from oxapay.exceptions import OxaPayError


def _serve(handler: Callable[[web.Request], Awaitable[web.Response]]) -> dict[str, Any]:
    async def run() -> dict[str, Any]:
        app = web.Application()
        app.router.add_get("/common/monitor", handler)
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0)
        await site.start()
        port = runner.addresses[0][1]
        client = OxaPayClient()
        client.BASE_URL = f"http://127.0.0.1:{port}"
        try:
            return await client._request("GET", "/common/monitor")
        finally:
            await runner.cleanup()

    return asyncio.run(run())


def test_html_502_raises_oxapay_error_with_http_status() -> None:
    async def handler(_: web.Request) -> web.Response:
        return web.Response(
            status=502, text="<html>Bad Gateway</html>", content_type="text/html"
        )

    with pytest.raises(OxaPayError) as exc:
        _serve(handler)
    assert exc.value.code == 502


def test_json_error_without_status_field_raises() -> None:
    async def handler(_: web.Request) -> web.Response:
        return web.json_response({"message": "Too many requests"}, status=429)

    with pytest.raises(OxaPayError) as exc:
        _serve(handler)
    assert exc.value.code == 429


def test_enum_params_are_sent_as_values() -> None:
    from oxapay.models import PaymentHistoryRequest

    params = PaymentHistoryRequest().model_dump(
        mode="json", by_alias=True, exclude_none=True
    )
    assert params["sort_type"] == "desc"
    assert params["sort_by"] == "create_date"
