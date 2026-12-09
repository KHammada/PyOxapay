"""Models for OxaPay Payout API."""

from enum import Enum

from pydantic import BaseModel, Field

from .base import OrderDirection, PaginatedResponse, SortField
from .common import (
    DataResponse,
)


class PayoutStatus(str, Enum):
    """Payout status enum."""

    PROCESSING = "processing"
    PENDING = "pending"
    CONFIRMING = "confirming"
    CONFIRMED = "confirmed"
    COMPLETE = (
        "complete"  # Keeping for backward compat if needed, but docs say confirmed
    )
    REJECTED = "rejected"
    CANCELED = "canceled"


class PayoutType(str, Enum):
    """Payout type enum."""

    INTERNAL = "internal"
    EXTERNAL = "external"


class CreatePayoutRequest(BaseModel):
    """Request model for creating a payout."""

    address: str = Field(..., description="Cryptocurrency address of the recipient")
    amount: float = Field(..., description="Amount of cryptocurrency to send")
    currency: str = Field(..., description="Cryptocurrency symbol")
    network: str | None = Field(None, description="Blockchain network")
    callback_url: str | None = Field(
        None,
        description="URL for payout notifications",
    )
    memo: str | None = Field(None, description="Memo / tag for supported networks")
    description: str | None = Field(None, description="Additional information")


class CreatePayoutData(BaseModel):
    """Data returned when a payout is created."""

    track_id: str = Field(..., description="Payout track ID")
    status: str = Field(..., description="Payout status")


class PayoutData(BaseModel):
    """Data model for payout information."""

    track_id: str = Field(..., description="Payout track ID")
    address: str = Field(..., description="Recipient address")
    currency: str = Field(..., description="Currency symbol")
    network: str | None = Field(None, description="Blockchain network")
    amount: float = Field(..., description="Payout amount")
    fee: float | None = Field(None, description="Processing fee")
    status: str = Field(..., description="Current status")
    tx_hash: str | None = Field(None, description="Transaction hash")
    description: str | None = Field(None, description="Description")
    internal: bool | None = Field(None, description="Internal transaction flag")
    memo: str | None = Field(None, description="Memo")
    date: int = Field(..., description="Creation date (unix)")


class CreatePayoutResponse(DataResponse[CreatePayoutData]):
    """Response model for payout creation."""


class PayoutInfoRequest(BaseModel):
    """Request model for getting payout information."""

    track_id: str = Field(
        ...,
        description="Unique identifier of the payout",
    )


class PayoutInfoResponse(DataResponse[PayoutData]):
    """Response model for payout information."""


class PayoutHistoryRequest(BaseModel):
    """Request model for getting payout history."""

    status: str | None = Field(None, description="Filter by status")
    type: str | None = Field(None, description="Filter by type")
    currency: str | None = Field(None, description="Filter by currency")
    network: str | None = Field(None, description="Filter by network")
    from_amount: float | None = Field(None, description="Min amount")
    to_amount: float | None = Field(None, description="Max amount")
    from_date: int | None = Field(None, description="Start date (unix)")
    to_date: int | None = Field(None, description="End date (unix)")
    sort_by: SortField | None = Field(
        SortField.CREATE_DATE,
        description="Sort field",
    )
    sort_type: OrderDirection | None = Field(
        OrderDirection.DESC,
        description="Sort direction",
    )
    size: int | None = Field(10, ge=1, le=200, description="Page size")
    page: int | None = Field(1, ge=1, description="Page number")


class PayoutHistoryResponse(PaginatedResponse[PayoutData]):
    """Response model for payout history."""
