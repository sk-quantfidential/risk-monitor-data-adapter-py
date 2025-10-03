"""Risk limit domain model."""
from datetime import datetime, UTC
from decimal import Decimal
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class LimitType(str, Enum):
    """Types of risk limits."""
    POSITION_SIZE = "position_size"
    LEVERAGE = "leverage"
    VAR = "var"
    DAILY_LOSS = "daily_loss"
    TOTAL_EXPOSURE = "total_exposure"


class RiskLimit(BaseModel):
    """Risk limit configuration."""

    limit_id: str = Field(..., description="Unique limit identifier")
    limit_type: LimitType = Field(..., description="Type of risk limit")

    # Limit value
    threshold_value: Decimal = Field(..., description="Limit threshold value")
    warning_value: Optional[Decimal] = Field(None, description="Warning threshold (before breach)")

    # Scope
    instrument_id: Optional[str] = Field(None, description="Instrument-specific limit")
    account_id: Optional[str] = Field(None, description="Account-specific limit")
    global_limit: bool = Field(default=False, description="Global limit across all instruments/accounts")

    # Configuration
    enabled: bool = Field(default=True, description="Whether limit is actively monitored")
    version: int = Field(default=1, description="Configuration version for audit trail")

    # Metadata
    description: Optional[str] = Field(None, description="Human-readable description")

    # Audit fields
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    model_config = {"json_schema_extra": {"example": {
        "limit_id": "limit-001",
        "limit_type": "position_size",
        "threshold_value": "1000000.00",
        "warning_value": "900000.00",
        "instrument_id": "BTC-USD",
        "global_limit": False,
        "enabled": True,
        "version": 1,
        "description": "Maximum position size for BTC-USD"
    }}}


class LimitQuery(BaseModel):
    """Query parameters for risk limits."""

    limit_type: Optional[LimitType] = None
    instrument_id: Optional[str] = None
    account_id: Optional[str] = None
    enabled: Optional[bool] = None
    global_limit: Optional[bool] = None
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)
    sort_by: str = Field(default="created_at")
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$")
