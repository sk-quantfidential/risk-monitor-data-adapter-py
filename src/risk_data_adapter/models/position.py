"""Position snapshot domain model."""
from datetime import datetime, UTC
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class PositionSnapshot(BaseModel):
    """Point-in-time position snapshot from production APIs."""

    snapshot_id: str = Field(..., description="Unique snapshot identifier")
    instrument_id: str = Field(..., description="Instrument/asset identifier")
    account_id: str = Field(..., description="Account identifier")

    # Position details
    quantity: Decimal = Field(..., description="Position quantity")
    market_value: Decimal = Field(..., description="Current market value in USD")
    average_entry_price: Decimal = Field(..., description="Average entry price")
    current_price: Decimal = Field(..., description="Current market price")

    # P&L
    unrealized_pnl: Decimal = Field(..., description="Unrealized P&L")
    realized_pnl: Decimal = Field(..., description="Realized P&L for the day")

    # Source metadata
    source: str = Field(..., description="API source (exchange, custodian, etc.)")
    venue: Optional[str] = Field(None, description="Trading venue name")

    # Snapshot timing
    snapshot_timestamp: datetime = Field(..., description="When snapshot was taken")

    # Audit fields
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    model_config = {"json_schema_extra": {"example": {
        "snapshot_id": "snap-001",
        "instrument_id": "BTC-USD",
        "account_id": "ACC-001",
        "quantity": "2.5",
        "market_value": "150000.00",
        "average_entry_price": "58000.00",
        "current_price": "60000.00",
        "unrealized_pnl": "5000.00",
        "realized_pnl": "2500.00",
        "source": "exchange-simulator",
        "venue": "BINANCE",
        "snapshot_timestamp": "2025-10-02T12:00:00Z"
    }}}


class PositionQuery(BaseModel):
    """Query parameters for position snapshots."""

    instrument_id: Optional[str] = None
    account_id: Optional[str] = None
    source: Optional[str] = None
    venue: Optional[str] = None
    from_date: Optional[datetime] = None
    to_date: Optional[datetime] = None
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)
    sort_by: str = Field(default="snapshot_timestamp")
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$")
