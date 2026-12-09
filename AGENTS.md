# AGENTS.md

Async Python client for the OxaPay v1 API (`src/oxapay`). Sync wrapper in `sync.py`, FastAPI webhook in `webhook.py`.

## Commands
- `uv run --extra dev --extra webhook pytest`
- `uv run ruff check . && uv run ruff format --check . && uv run ty check` (CI runs the same, plus examples)

## API facts the docs get wrong or omit
- Docs: `https://docs.oxapay.com/llms.txt`, append `.md` to pages. curl is blocked by Cloudflare, use the `read` tool.
- Keys go in headers: `merchant_api_key`, `payout_api_key`, `general_api_key`.
- Server rejects docs values: swap history `type` is `manual|auto_convert|swap_by_api`; network is `Tron`, not `Tron Network`.
- `/payout/balance` does not exist. Account balance is `/general/account/balance` and returns plain numbers.
- Replies are snake_case. Lists come as `{"list": [...], "meta": {...}}`.
- Sandbox invoices can be paid via the "Simulate Payment" button, but no callback reached a Cloudflare quick tunnel in testing.

## Testing
- Unit tests monkeypatch `_request`, so they prove request shape, not server compatibility. Check new endpoints or models live with `.env` keys.
- `.env` (git-ignored) holds `OXAPAY_MERCHANT_API_KEY`, `OXAPAY_PAYOUT_API_KEY`, `OXAPAY_GENERAL_API_KEY`. Never print them.
- Never call anything that moves money (`create_payout`, `create_swap_request`). Use `sandbox=True` for invoices; revoke static addresses right after creating them (quota).

## Gotchas
- `SyncOxaPayClient` raises `RuntimeError` inside a running event loop; use `OxaPayClient` there.
- `uv run --python X` can recreate `.venv`; restore with `uv sync --extra dev --extra webhook`.
- `git stash` is blocked in this workspace.

## Release
- Remotes: `github` (primary), `origin` (Codeberg, legacy).
- Bump `version` in `pyproject.toml`, `__version__` in `src/oxapay/__init__.py`, then `uv lock`. Push tag `vX.Y.Z`; `publish.yml` publishes via PyPI trusted publishing and fails if the tag differs from the version.
