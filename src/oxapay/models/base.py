"""Base models for OxaPay API."""

from datetime import datetime
from enum import Enum
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field, model_validator

from .common import BaseResponse

T = TypeVar("T")


def timestamp_to_datetime(value: int | str | None) -> datetime | str | None:
    """Convert a Unix timestamp to a datetime object."""
    if value is None:
        return None
    # Convert string to int if needed
    if isinstance(value, str) and value.isdigit():
        value = int(value)
    # Handle timestamp as int
    if isinstance(value, int | float):
        return datetime.fromtimestamp(value)  # noqa: DTZ006
    return value  # Return as is if already a datetime or incompatible format


class TimestampModelMixin:
    """Mixin for models with timestamp fields."""

    @model_validator(mode="before")
    @classmethod
    def convert_timestamps(cls, data: Any) -> Any:  # noqa: ANN401
        """Convert all timestamp fields to datetime objects."""
        if not isinstance(data, dict):
            return data

        # Standard timestamp field names to convert
        timestamp_fields = ["date", "payDate", "createdAt", "expiredAt"]

        # Process known timestamp fields
        for field in timestamp_fields:
            if field in data and data[field] is not None:
                data[field] = timestamp_to_datetime(data[field])

        # Process fields ending with 'Date' or 'At'
        for field in list(data.keys()):
            if (
                (field.endswith(("Date", "At")))
                and field not in timestamp_fields
                and data[field] is not None
            ):
                data[field] = timestamp_to_datetime(data[field])

        return data


class ResultResponse(BaseResponse):
    """Base response for successful operations returning data.

    Deprecated: Use DataResponse[T] directly.
    """


class PaginatedData(BaseModel, Generic[T]):
    """Data structure for paginated responses."""

    items: list[T] = Field(
        ..., description="The list of items", validation_alias="list"
    )
    meta: dict[str, int] | None = Field(
        None,
        description="Pagination metadata (page, last_page, total)",
    )


class PaginatedResponse(BaseResponse, Generic[T]):
    """Base model for paginated responses."""

    data: PaginatedData[T] = Field(..., description="The paginated data container")


class OrderDirection(str, Enum):
    """Order direction for listings."""

    ASC = "asc"
    DESC = "desc"


class SortField(str, Enum):
    """Sort field options for listings."""

    CREATE_DATE = "create_date"
    PAY_DATE = "pay_date"
    AMOUNT = "amount"
