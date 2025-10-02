"""Risk alerts repository interface."""
from abc import ABC, abstractmethod
from typing import List, Optional

from risk_data_adapter.models.alert import RiskAlert, AlertQuery, AlertStatus


class RiskAlertsRepository(ABC):
    """Repository interface for risk alerts persistence."""

    @abstractmethod
    async def create(self, alert: RiskAlert) -> None:
        """Store a new risk alert."""
        pass

    @abstractmethod
    async def get_by_id(self, alert_id: str) -> Optional[RiskAlert]:
        """Retrieve an alert by ID."""
        pass

    @abstractmethod
    async def update(self, alert: RiskAlert) -> None:
        """Update an existing alert."""
        pass

    @abstractmethod
    async def delete(self, alert_id: str) -> None:
        """Delete an alert by ID."""
        pass

    @abstractmethod
    async def query(self, query: AlertQuery) -> List[RiskAlert]:
        """Query alerts with filters."""
        pass

    @abstractmethod
    async def count(self, query: AlertQuery) -> int:
        """Count alerts matching query."""
        pass

    @abstractmethod
    async def get_active_alerts(self, limit: int = 100) -> List[RiskAlert]:
        """Get all currently active alerts."""
        pass

    @abstractmethod
    async def acknowledge_alert(self, alert_id: str) -> None:
        """Mark an alert as acknowledged."""
        pass

    @abstractmethod
    async def resolve_alert(self, alert_id: str) -> None:
        """Mark an alert as resolved."""
        pass

    @abstractmethod
    async def update_status(self, alert_id: str, status: AlertStatus) -> None:
        """Update alert status."""
        pass

    @abstractmethod
    async def get_alerts_by_metric(self, metric_name: str) -> List[RiskAlert]:
        """Get all alerts for a specific metric."""
        pass

    @abstractmethod
    async def create_batch(self, alerts: List[RiskAlert]) -> None:
        """Store multiple alerts efficiently."""
        pass
