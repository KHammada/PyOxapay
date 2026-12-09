"""Models for OxaPay Balance API."""

from pydantic import BaseModel, Field

from .common import DataResponse


class AccountBalanceRequest(BaseModel):
    """Request model for account balance."""

    currency: str | None = Field(
        None,
        description="Specific currency to get balance for",
    )


class AccountBalanceResponse(DataResponse[dict[str, float]]):
    """Response model for account balance."""
