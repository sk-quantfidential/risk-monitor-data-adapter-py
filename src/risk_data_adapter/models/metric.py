"""Risk metric domain model."""
from datetime import datetime, UTC
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class RiskMetric(BaseModel):
    """Risk metric calculation result."""

    metric_id: str = Field(..., description="Unique metric identifier")
    instrument_id: str = Field(..., description="Instrument/asset identifier")
    account_id: Optional[str] = Field(None, description="Account identifier (optional)")

    # Core metrics
    portfolio_value: Decimal = Field(..., description="Total portfolio value in USD")
    unrealized_pnl: Decimal = Field(..., description="Unrealized P&L in USD")
    realized_pnl: Decimal = Field(..., description="Realized P&L in USD")
    total_exposure: Decimal = Field(..., description="Total exposure in USD")
    leverage_ratio: Decimal = Field(..., description="Current leverage ratio")

    # Risk metrics
    var_95: Decimal = Field(..., description="Value at Risk (95% confidence)")
    var_99: Optional[Decimal] = Field(None, description="Value at Risk (99% confidence)")
    expected_shortfall: Optional[Decimal] = Field(None, description="Expected shortfall (CVaR)")

    # Calculation metadata
    calculation_timestamp: datetime = Field(..., description="When metrics were calculated")
    lookback_days: int = Field(default=30, description="Historical lookback period")
    confidence_level: float = Field(default=0.95, description="VaR confidence level")

    # Audit fields
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    model_config = {"json_schema_extra": {"example": {
        "metric_id": "metric-001",
        "instrument_id": "BTC-USD",
        "account_id": "ACC-001",
        "portfolio_value": "1000000.00",
        "unrealized_pnl": "5000.00",
        "realized_pnl": "2500.00",
        "total_exposure": "950000.00",
        "leverage_ratio": "2.1",
        "var_95": "25000.00",
        "calculation_timestamp": "2025-10-02T12:00:00Z",
        "lookback_days": 30,
        "confidence_level": 0.95
    }}}


class MetricQuery(BaseModel):
    """Query parameters for risk metrics."""

    instrument_id: Optional[str] = None
    account_id: Optional[str] = None
    from_date: Optional[datetime] = None
    to_date: Optional[datetime] = None
    min_var: Optional[Decimal] = None
    max_var: Optional[Decimal] = None
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)
    sort_by: str = Field(default="calculation_timestamp")
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$")
