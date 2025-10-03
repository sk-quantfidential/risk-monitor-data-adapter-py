"""Risk metrics repository interface."""
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional

from risk_data_adapter.models.metric import RiskMetric, MetricQuery


class RiskMetricsRepository(ABC):
    """Repository interface for risk metrics persistence."""

    @abstractmethod
    async def create(self, metric: RiskMetric) -> None:
        """Store a new risk metric calculation."""
        pass

    @abstractmethod
    async def get_by_id(self, metric_id: str) -> Optional[RiskMetric]:
        """Retrieve a risk metric by ID."""
        pass

    @abstractmethod
    async def update(self, metric: RiskMetric) -> None:
        """Update an existing risk metric."""
        pass

    @abstractmethod
    async def delete(self, metric_id: str) -> None:
        """Delete a risk metric by ID."""
        pass

    @abstractmethod
    async def query(self, query: MetricQuery) -> List[RiskMetric]:
        """Query risk metrics with filters."""
        pass

    @abstractmethod
    async def count(self, query: MetricQuery) -> int:
        """Count risk metrics matching query."""
        pass

    @abstractmethod
    async def get_latest_by_instrument(self, instrument_id: str) -> Optional[RiskMetric]:
        """Get the most recent metric for an instrument."""
        pass

    @abstractmethod
    async def get_time_series(
        self,
        instrument_id: str,
        from_date: datetime,
        to_date: datetime
    ) -> List[RiskMetric]:
        """Get time-series metrics for an instrument."""
        pass

    @abstractmethod
    async def create_batch(self, metrics: List[RiskMetric]) -> None:
        """Store multiple metrics efficiently."""
        pass

    @abstractmethod
    async def delete_older_than(self, timestamp: datetime) -> int:
        """Delete metrics older than timestamp, return count deleted."""
        pass
