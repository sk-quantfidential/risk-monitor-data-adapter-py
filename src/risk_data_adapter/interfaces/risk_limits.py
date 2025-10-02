"""Risk limits repository interface."""
from abc import ABC, abstractmethod
from typing import List, Optional

from risk_data_adapter.models.limit import RiskLimit, LimitQuery, LimitType


class RiskLimitsRepository(ABC):
    """Repository interface for risk limits persistence."""

    @abstractmethod
    async def create(self, limit: RiskLimit) -> None:
        """Store a new risk limit configuration."""
        pass

    @abstractmethod
    async def get_by_id(self, limit_id: str) -> Optional[RiskLimit]:
        """Retrieve a limit by ID."""
        pass

    @abstractmethod
    async def update(self, limit: RiskLimit) -> None:
        """Update an existing limit configuration."""
        pass

    @abstractmethod
    async def delete(self, limit_id: str) -> None:
        """Delete a limit by ID."""
        pass

    @abstractmethod
    async def query(self, query: LimitQuery) -> List[RiskLimit]:
        """Query limits with filters."""
        pass

    @abstractmethod
    async def count(self, query: LimitQuery) -> int:
        """Count limits matching query."""
        pass

    @abstractmethod
    async def get_by_type(self, limit_type: LimitType) -> List[RiskLimit]:
        """Get all limits of a specific type."""
        pass

    @abstractmethod
    async def get_enabled_limits(self) -> List[RiskLimit]:
        """Get all currently enabled limits."""
        pass

    @abstractmethod
    async def get_global_limits(self) -> List[RiskLimit]:
        """Get all global (non-instrument/account specific) limits."""
        pass

    @abstractmethod
    async def get_limits_for_instrument(self, instrument_id: str) -> List[RiskLimit]:
        """Get all limits applicable to an instrument."""
        pass

    @abstractmethod
    async def get_limits_for_account(self, account_id: str) -> List[RiskLimit]:
        """Get all limits applicable to an account."""
        pass

    @abstractmethod
    async def enable_limit(self, limit_id: str) -> None:
        """Enable a limit."""
        pass

    @abstractmethod
    async def disable_limit(self, limit_id: str) -> None:
        """Disable a limit."""
        pass
