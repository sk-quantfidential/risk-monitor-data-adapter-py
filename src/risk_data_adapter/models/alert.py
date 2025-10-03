"""Risk alert domain model."""
from datetime import datetime, UTC
from decimal import Decimal
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class AlertSeverity(str, Enum):
    """Alert severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AlertStatus(str, Enum):
    """Alert status values."""
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    EXPIRED = "expired"


class RiskAlert(BaseModel):
    """Risk breach alert."""

    alert_id: str = Field(..., description="Unique alert identifier")
    severity: AlertSeverity = Field(..., description="Alert severity level")
    status: AlertStatus = Field(default=AlertStatus.ACTIVE, description="Current alert status")

    # Alert details
    metric_name: str = Field(..., description="Risk metric that triggered alert")
    message: str = Field(..., description="Human-readable alert message")
    current_value: Decimal = Field(..., description="Current value of monitored metric")
    threshold_value: Decimal = Field(..., description="Threshold that was breached")

    # Context
    instrument_id: Optional[str] = Field(None, description="Related instrument")
    account_id: Optional[str] = Field(None, description="Related account")

    # Lifecycle timestamps
    triggered_at: datetime = Field(..., description="When alert was triggered")
    acknowledged_at: Optional[datetime] = Field(None, description="When alert was acknowledged")
    resolved_at: Optional[datetime] = Field(None, description="When alert was resolved")
    expires_at: Optional[datetime] = Field(None, description="When alert expires")

    # Audit fields
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    model_config = {"json_schema_extra": {"example": {
        "alert_id": "alert-001",
        "severity": "high",
        "status": "active",
        "metric_name": "position_size",
        "message": "Position size exceeds limit for BTC-USD",
        "current_value": "1200000.00",
        "threshold_value": "1000000.00",
        "instrument_id": "BTC-USD",
        "account_id": "ACC-001",
        "triggered_at": "2025-10-02T12:00:00Z"
    }}}


class AlertQuery(BaseModel):
    """Query parameters for risk alerts."""

    severity: Optional[AlertSeverity] = None
    status: Optional[AlertStatus] = None
    metric_name: Optional[str] = None
    instrument_id: Optional[str] = None
    account_id: Optional[str] = None
    from_date: Optional[datetime] = None
    to_date: Optional[datetime] = None
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)
    sort_by: str = Field(default="triggered_at")
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$")
