"""Models for OxaPay API."""

from .balance import AccountBalanceRequest, AccountBalanceResponse
from .base import OrderDirection, PaginatedResponse, ResultResponse, SortField
from .exchange import (
    SwapCalculateRequest,
    SwapCalculateResponse,
    SwapHistoryRequest,
    SwapHistoryResponse,
    SwapPairsResponse,
    SwapRateRequest,
    SwapRateResponse,
    SwapRequest,
    SwapResponse,
    SwapType,
)
from .merchant import (
    AcceptedCoinsRequest,
    AcceptedCoinsResponse,
    CreateInvoiceRequest,
    CreateInvoiceResponse,
    CreateStaticWalletRequest,
    CreateStaticWalletResponse,
    CreateWhiteLabelRequest,
    CreateWhiteLabelResponse,
    PaymentHistoryRequest,
    PaymentHistoryResponse,
    PaymentInfoRequest,
    PaymentInfoResponse,
    PaymentStatus,
    PaymentType,
    RevokeStaticWalletRequest,
    RevokeStaticWalletResponse,
    StaticWalletListRequest,
    StaticWalletListResponse,
)
from .payout import (
    CreatePayoutRequest,
    CreatePayoutResponse,
    PayoutHistoryRequest,
    PayoutHistoryResponse,
    PayoutInfoRequest,
    PayoutInfoResponse,
    PayoutStatus,
    PayoutType,
)
from .system import (
    NetworksResponse,
    PriceResponse,
    SupportedCurrenciesResponse,
    SupportedFiatsResponse,
    SystemStatusResponse,
)

__all__ = [  # noqa: RUF022
    # Base models
    "ResultResponse",
    "PaginatedResponse",
    "OrderDirection",
    "SortField",
    # Merchant models
    "CreateInvoiceRequest",
    "CreateInvoiceResponse",
    "CreateWhiteLabelRequest",
    "CreateWhiteLabelResponse",
    "CreateStaticWalletRequest",
    "CreateStaticWalletResponse",
    "RevokeStaticWalletRequest",
    "RevokeStaticWalletResponse",
    "StaticWalletListRequest",
    "StaticWalletListResponse",
    "PaymentInfoRequest",
    "PaymentInfoResponse",
    "PaymentHistoryRequest",
    "PaymentHistoryResponse",
    "AcceptedCoinsRequest",
    "AcceptedCoinsResponse",
    "PaymentStatus",
    "PaymentType",
    # Payout models
    "CreatePayoutRequest",
    "CreatePayoutResponse",
    "PayoutInfoRequest",
    "PayoutInfoResponse",
    "PayoutHistoryRequest",
    "PayoutHistoryResponse",
    "PayoutStatus",
    "PayoutType",
    # Balance models
    "AccountBalanceRequest",
    "AccountBalanceResponse",
    # Swap models
    "SwapRateRequest",
    "SwapRateResponse",
    "SwapCalculateRequest",
    "SwapCalculateResponse",
    "SwapPairsResponse",
    "SwapRequest",
    "SwapResponse",
    "SwapHistoryRequest",
    "SwapHistoryResponse",
    "SwapType",
    # System models
    "SupportedCurrenciesResponse",
    "SupportedFiatsResponse",
    "NetworksResponse",
    "SystemStatusResponse",
    "PriceResponse",
]
