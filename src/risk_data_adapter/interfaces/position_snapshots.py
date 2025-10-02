"""Position snapshots repository interface."""
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional

from risk_data_adapter.models.position import PositionSnapshot, PositionQuery


class PositionSnapshotsRepository(ABC):
    """Repository interface for position snapshots persistence."""

    @abstractmethod
    async def create(self, snapshot: PositionSnapshot) -> None:
        """Store a new position snapshot."""
        pass

    @abstractmethod
    async def get_by_id(self, snapshot_id: str) -> Optional[PositionSnapshot]:
        """Retrieve a snapshot by ID."""
        pass

    @abstractmethod
    async def delete(self, snapshot_id: str) -> None:
        """Delete a snapshot by ID."""
        pass

    @abstractmethod
    async def query(self, query: PositionQuery) -> List[PositionSnapshot]:
        """Query snapshots with filters."""
        pass

    @abstractmethod
    async def count(self, query: PositionQuery) -> int:
        """Count snapshots matching query."""
        pass

    @abstractmethod
    async def get_latest_by_instrument(
        self,
        instrument_id: str,
        account_id: Optional[str] = None
    ) -> Optional[PositionSnapshot]:
        """Get the most recent snapshot for an instrument."""
        pass

    @abstractmethod
    async def get_latest_by_account(self, account_id: str) -> List[PositionSnapshot]:
        """Get the most recent snapshots for all instruments in an account."""
        pass

    @abstractmethod
    async def get_time_series(
        self,
        instrument_id: str,
        account_id: str,
        from_date: datetime,
        to_date: datetime
    ) -> List[PositionSnapshot]:
        """Get time-series snapshots for position tracking."""
        pass

    @abstractmethod
    async def create_batch(self, snapshots: List[PositionSnapshot]) -> None:
        """Store multiple snapshots efficiently."""
        pass

    @abstractmethod
    async def delete_older_than(self, timestamp: datetime) -> int:
        """Delete snapshots older than timestamp, return count deleted."""
        pass

    @abstractmethod
    async def get_snapshots_by_source(self, source: str) -> List[PositionSnapshot]:
        """Get snapshots from a specific data source (e.g., exchange, custodian)."""
        pass
