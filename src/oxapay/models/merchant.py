"""Models for OxaPay Merchant API."""

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

from .base import OrderDirection, PaginatedResponse, ResultResponse, SortField
from .common import (
    DataResponse,
)


# Common enums
class PaymentType(str, Enum):
    """Payment type enum."""

    INVOICE = "invoice"
    WHITE_LABEL = "white_label"
    STATIC_ADDRESS = "static_address"


class PaymentStatus(str, Enum):
    """Payment status enum."""

    NEW = "new"
    WAITING = "waiting"
    CONFIRMING = "confirming"
    PAID = "paid"
    EXPIRED = "expired"
    FAILED = "failed"
    REJECTED = "rejected"


# Invoice creation
class CreateInvoiceRequest(BaseModel):
    """Request model for creating an invoice."""

    amount: float = Field(..., description="The amount for the payment")
    currency: str | None = Field(
        None,
        description="Invoice currency",
    )
    lifetime: int | None = Field(
        None,
        ge=15,
        le=2880,
        description="Expiration time in minutes (15-2880)",
    )
    fee_paid_by_payer: int | None = Field(
        None,
        description="Fee paid by payer (1) or merchant (0)",
    )
    under_paid_coverage: float | None = Field(
        None,
        ge=0,
        le=60,
        description="Acceptable inaccuracy (0-60%)",
    )
    email: str | None = Field(None, description="Payer's email")
    thanks_message: str | None = Field(
        None,
        description="Message shown to the payer after payment",
    )
    description: str | None = Field(None, description="Order description")
    callback_url: str | None = Field(
        None,
        description="Callback URL",
    )
    return_url: str | None = Field(
        None,
        description="Return URL",
    )
    order_id: str | None = Field(
        None,
        description="Order ID",
    )
    to_currency: str | None = Field(
        None,
        description="Target currency for payment",
    )
    auto_withdrawal: bool | None = Field(
        None,
        description="Enable auto withdrawal",
    )
    mixed_payment: bool | None = Field(
        None,
        description="Allow mixed payments",
    )
    sandbox: bool | None = Field(
        None,
        description="Enable sandbox mode",
    )


class InvoiceData(BaseModel):
    """Data model for invoice response.

    Note: Sandbox mode returns minimal fields (track_id, payment_url, expired_at, date).
    Production mode may return additional fields (amount, currency, address, etc.).
    """

    # Always returned fields
    track_id: str = Field(
        ..., description="Payment track ID", validation_alias="track_id"
    )
    payment_url: str = Field(
        ..., description="Payment URL", validation_alias="payment_url"
    )
    expired_at: int = Field(
        ..., description="Expiration timestamp", validation_alias="expired_at"
    )
    date: int = Field(..., description="Creation timestamp")

    # Optional fields (may be returned in production mode)
    address: str | None = Field(None, description="Payment address")
    amount: float | None = Field(None, description="Invoice amount")
    currency: str | None = Field(None, description="Invoice currency")
    pay_amount: float | None = Field(
        None,
        description="Payment amount",
        validation_alias="pay_amount",
    )
    pay_currency: str | None = Field(
        None,
        description="Payment currency",
        validation_alias="pay_currency",
    )
    network: str | None = Field(None, description="Blockchain network")
    rate: float | None = Field(None, description="Exchange rate")
    qr_code: str | None = Field(None, description="QR code", validation_alias="qr_code")


class CreateInvoiceResponse(DataResponse[InvoiceData]):
    """Response model for invoice creation."""


# White-label payment
class CreateWhiteLabelRequest(BaseModel):
    """Request model for creating a white-label payment."""

    amount: float = Field(..., description="The amount for the payment")
    pay_currency: str = Field(
        ...,
        description="Specific currency for payment",
    )
    currency: str | None = Field(
        None,
        description="Invoice currency",
    )
    network: str | None = Field(
        None,
        description="Blockchain network for the payment",
    )
    email: str | None = Field(None, description="Payer's email address")
    order_id: str | None = Field(
        None,
        description="Unique order ID",
    )
    description: str | None = Field(None, description="Additional information")
    callback_url: str | None = Field(
        None,
        description="Callback notification URL",
    )
    return_url: str | None = Field(
        None,
        description="Redirect URL",
    )
    under_paid_coverage: float | None = Field(
        None,
        ge=0,
        le=60,
        description="Acceptable inaccuracy (0-60%)",
    )
    fee_paid_by_payer: int | None = Field(
        None,
        description="Fee paid by payer (1) or merchant (0)",
    )
    lifetime: int | None = Field(
        None,
        ge=15,
        le=2880,
        description="Expiration time in minutes (15-2880)",
    )
    auto_withdrawal: bool | None = Field(
        None,
        description="Enable auto withdrawal",
    )
    sandbox: bool | None = Field(
        None,
        description="Enable sandbox mode",
    )


class WhiteLabelData(BaseModel):
    """Data model for white-label response."""

    track_id: str = Field(..., description="Payment session ID")
    amount: float = Field(..., description="Invoice amount")
    currency: str = Field(..., description="Invoice currency")
    pay_amount: float = Field(..., description="Amount to pay in pay_currency")
    pay_currency: str = Field(..., description="Payment currency")
    network: str = Field(..., description="Blockchain network")
    address: str = Field(..., description="Payment address")
    memo: str | None = Field(None, description="Memo / destination tag")
    callback_url: str | None = Field(None, description="Callback URL")
    description: str | None = Field(None, description="Description")
    email: str | None = Field(None, description="Payer email")
    fee_paid_by_payer: float | None = Field(None, description="1 if payer pays fee")
    lifetime: int | None = Field(None, description="Lifetime in minutes")
    order_id: str | None = Field(None, description="Merchant order ID")
    under_paid_coverage: float | None = Field(None, description="Underpay tolerance")
    rate: float = Field(..., description="Exchange rate")
    qr_code: str | None = Field(None, description="QR code URL")
    expired_at: int = Field(..., description="Expiry (unix)")
    date: int = Field(..., description="Creation date (unix)")


class CreateWhiteLabelResponse(DataResponse[WhiteLabelData]):
    """Response model for white-label payment creation."""


# Static wallet
class CreateStaticWalletRequest(BaseModel):
    """Request model for creating a static address."""

    network: str = Field(..., description="Blockchain network")
    to_currency: str | None = Field(None, description="Currency to convert to")
    auto_withdrawal: int | None = Field(
        None,
        ge=0,
        le=1,
        description="1 sends funds to your address list, 0 credits the balance",
    )
    callback_url: str | None = Field(
        None,
        description="URL for payment notifications",
    )
    email: str | None = Field(None, description="Email address")
    order_id: str | None = Field(None, description="Order ID")
    description: str | None = Field(None, description="Description")


class StaticWalletData(BaseModel):
    """Data model for static address response."""

    track_id: str = Field(..., description="Track ID")
    network: str = Field(..., description="Network")
    address: str = Field(..., description="Generated address")
    memo: str | None = Field(None, description="Memo / destination tag")
    qr_code: str | None = Field(None, description="QR code URL")
    date: int = Field(..., description="Creation date (unix)")


class CreateStaticWalletResponse(DataResponse[StaticWalletData]):
    """Response model for static wallet creation."""


class RevokeStaticWalletRequest(BaseModel):
    """Request model for revoking a static wallet."""

    address: str = Field(..., description="Address of the static wallet to revoke")


class RevokeStaticWalletResponse(ResultResponse):
    """Response model for static wallet revocation."""


class StaticWallet(BaseModel):
    """Model for static address information."""

    track_id: str = Field(..., description="Track ID")
    address: str = Field(..., description="Address")
    network: str = Field(..., description="Blockchain network")
    callback_url: str | None = Field(None, description="Callback URL")
    email: str | None = Field(None, description="Email")
    order_id: str | None = Field(None, description="Order ID")
    description: str | None = Field(None, description="Description")
    date: int = Field(..., description="Creation date (unix)")


class StaticWalletListRequest(BaseModel):
    """Request model for listing static wallets."""

    track_id: int | None = Field(None, description="Filter by track ID")
    network: str | None = Field(None, description="Filter by network")
    currency: str | None = Field(None, description="Filter by currency")
    address: str | None = Field(None, description="Filter by address")
    have_tx: bool | None = Field(None, description="Only addresses with transactions")
    order_id: str | None = Field(None, description="Filter by order ID")
    email: str | None = Field(None, description="Filter by email")
    page: int | None = Field(1, ge=1, description="Page number")
    size: int | None = Field(10, ge=1, le=200, description="Records per page")


class StaticWalletListResponse(PaginatedResponse[StaticWallet]):
    """Response model for listing static wallets."""


# Payment information
class PaymentInfoRequest(BaseModel):
    """Request model for getting payment information."""

    track_id: str = Field(
        ...,
        description="Unique identifier of the payment session",
    )


class PaymentData(BaseModel):
    """Data model for payment information."""

    track_id: str = Field(..., description="Payment session ID")
    type: str | None = Field(None, description="Payment type")
    amount: float = Field(..., description="Invoice amount")
    currency: str = Field(..., description="Invoice currency")
    status: str = Field(..., description="Payment status")
    mixed_payment: bool | None = Field(None, description="Mixed payment flag")
    callback_url: str | None = Field(None, description="Callback URL")
    description: str | None = Field(None, description="Description")
    email: str | None = Field(None, description="Payer email")
    fee_paid_by_payer: float | None = Field(None, description="1 if payer pays fee")
    lifetime: int | None = Field(None, description="Lifetime in minutes")
    order_id: str | None = Field(None, description="Merchant order ID")
    under_paid_coverageage: float | None = Field(None, description="Underpay tolerance")
    return_url: str | None = Field(None, description="Return URL")
    thanks_message: str | None = Field(None, description="Thanks message")
    expired_at: int | None = Field(None, description="Expiry (unix)")
    date: int = Field(..., description="Creation date (unix)")
    txs: list[dict[str, Any]] = Field(default_factory=list, description="Transactions")


class PaymentInfoResponse(DataResponse[PaymentData]):
    """Response model for payment information."""


# Payment history
class PaymentHistoryRequest(BaseModel):
    """Request model for getting payment history."""

    track_id: int | None = Field(None, description="Filter by track ID")
    pay_currency: str | None = Field(None, description="Filter by pay currency")
    address: str | None = Field(None, description="Filter by address")
    status: str | None = Field(None, description="Filter by status")
    type: str | None = Field(None, description="Filter by payment type")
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


class PaymentHistoryResponse(PaginatedResponse[PaymentData]):
    """Response model for payment history."""


# Payment statistics
class PaymentStatsRequest(BaseModel):
    """Request model for aggregated payment statistics."""

    type: str | None = Field(
        None,
        description="Filter by type: invoice, white_label or static_address",
    )
    network: str | None = Field(None, description="Filter by network")
    pay_currency: str | None = Field(None, description="Filter by pay currency")
    from_date: int | None = Field(None, description="Start date (unix)")
    to_date: int | None = Field(None, description="End date (unix)")


class PaymentStat(BaseModel):
    """Aggregated payments for one pay currency."""

    pay_currency: str = Field(..., description="Cryptocurrency symbol")
    total: int = Field(..., description="Number of payments")
    received_amount: str = Field(..., description="Total received, decimal string")


class PaymentStatsResponse(PaginatedResponse[PaymentStat]):
    """Response model for payment statistics."""


# Accepted coins
class AcceptedCoinsRequest(BaseModel):
    """Request model for getting accepted coins."""


class AcceptedCoinsData(BaseModel):
    """Accepted currency symbols."""

    currencies: list[str] = Field(..., validation_alias="list")


class AcceptedCoinsResponse(DataResponse[AcceptedCoinsData]):
    """Response model for accepted coins."""
