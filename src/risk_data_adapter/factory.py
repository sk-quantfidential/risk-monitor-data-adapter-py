"""Factory for creating data adapter instances."""
from typing import Optional

import structlog

from risk_data_adapter.config import AdapterConfig, ConnectionStatus
from risk_data_adapter.interfaces import (
    CacheRepository,
    PositionSnapshotsRepository,
    RiskAlertsRepository,
    RiskLimitsRepository,
    RiskMetricsRepository,
    ServiceDiscoveryRepository,
)

logger = structlog.get_logger()


class RiskDataAdapter:
    """Main data adapter facade providing access to all repositories."""

    def __init__(self, config: AdapterConfig):
        """Initialize the risk data adapter.

        Args:
            config: Adapter configuration
        """
        self.config = config
        self.connection_status = ConnectionStatus()

        # Repository instances (lazy initialization)
        self._risk_metrics_repo: Optional[RiskMetricsRepository] = None
        self._risk_alerts_repo: Optional[RiskAlertsRepository] = None
        self._risk_limits_repo: Optional[RiskLimitsRepository] = None
        self._position_snapshots_repo: Optional[PositionSnapshotsRepository] = None
        self._service_discovery_repo: Optional[ServiceDiscoveryRepository] = None
        self._cache_repo: Optional[CacheRepository] = None

        # Connection objects (to be initialized)
        self._postgres_engine = None
        self._redis_client = None

        logger.info("Risk data adapter initialized", config=config.model_dump(exclude={"postgres_url", "redis_url"}))

    async def connect(self) -> None:
        """Establish database connections."""
        try:
            # Import here to avoid circular dependencies and allow graceful degradation
            from sqlalchemy.ext.asyncio import create_async_engine
            import redis.asyncio as aioredis

            # PostgreSQL connection
            try:
                self._postgres_engine = create_async_engine(
                    self.config.postgres_url,
                    pool_size=self.config.postgres_pool_size,
                    max_overflow=self.config.postgres_max_overflow,
                    pool_timeout=self.config.postgres_pool_timeout,
                    pool_recycle=self.config.postgres_pool_recycle,
                    echo=self.config.log_sql_queries,
                )

                # Test connection
                from sqlalchemy import text
                async with self._postgres_engine.connect() as conn:
                    await conn.execute(text("SELECT 1"))

                self.connection_status.postgres_connected = True
                logger.info("PostgreSQL connection established")

            except Exception as e:
                self.connection_status.postgres_error = str(e)
                logger.warning("PostgreSQL connection failed", error=str(e))

            # Redis connection
            try:
                self._redis_client = await aioredis.from_url(
                    self.config.redis_url,
                    max_connections=self.config.redis_pool_size,
                    socket_timeout=self.config.redis_socket_timeout,
                    socket_connect_timeout=self.config.redis_socket_connect_timeout,
                    decode_responses=True,
                )

                # Test connection
                await self._redis_client.ping()

                self.connection_status.redis_connected = True
                logger.info("Redis connection established")

            except Exception as e:
                self.connection_status.redis_error = str(e)
                logger.warning("Redis connection failed", error=str(e))

        except Exception as e:
            logger.error("Failed to establish connections", error=str(e))
            raise

    async def disconnect(self) -> None:
        """Close database connections."""
        if self._postgres_engine:
            await self._postgres_engine.dispose()
            self.connection_status.postgres_connected = False
            logger.info("PostgreSQL connection closed")

        if self._redis_client:
            await self._redis_client.aclose()
            self.connection_status.redis_connected = False
            logger.info("Redis connection closed")

    async def health_check(self) -> dict:
        """Perform health check on all connections.

        Returns:
            dict: Health status information
        """
        health = {
            "status": "healthy",
            "postgres": {"connected": False, "error": None},
            "redis": {"connected": False, "error": None},
        }

        # Check PostgreSQL
        if self._postgres_engine:
            try:
                from sqlalchemy import text
                async with self._postgres_engine.connect() as conn:
                    result = await conn.execute(text("SELECT risk.health_check()"))
                    row = result.fetchone()
                    # The function returns JSON, asyncpg automatically parses it
                    schema_check = row[0] if row else None
                    health["postgres"] = {"connected": True, "schema_check": schema_check}
            except Exception as e:
                health["postgres"]["error"] = str(e)
                health["status"] = "degraded"
                logger.warning("PostgreSQL health check failed", error=str(e))

        # Check Redis
        if self._redis_client:
            try:
                await self._redis_client.ping()
                health["redis"] = {"connected": True}
            except Exception as e:
                health["redis"]["error"] = str(e)
                health["status"] = "degraded"

        return health

    def get_risk_metrics_repository(self) -> RiskMetricsRepository:
        """Get risk metrics repository instance."""
        if self._risk_metrics_repo is None:
            # Use stub implementation for graceful degradation
            from risk_data_adapter.adapters.stub.stub_repository import StubRiskMetricsRepository
            self._risk_metrics_repo = StubRiskMetricsRepository()
            logger.info("Using stub risk metrics repository")
        return self._risk_metrics_repo

    def get_risk_alerts_repository(self) -> RiskAlertsRepository:
        """Get risk alerts repository instance."""
        if self._risk_alerts_repo is None:
            from risk_data_adapter.adapters.stub.stub_repository import StubRiskAlertsRepository
            self._risk_alerts_repo = StubRiskAlertsRepository()
            logger.info("Using stub risk alerts repository")
        return self._risk_alerts_repo

    def get_risk_limits_repository(self) -> RiskLimitsRepository:
        """Get risk limits repository instance."""
        if self._risk_limits_repo is None:
            from risk_data_adapter.adapters.stub.stub_repository import StubRiskLimitsRepository
            self._risk_limits_repo = StubRiskLimitsRepository()
            logger.info("Using stub risk limits repository")
        return self._risk_limits_repo

    def get_position_snapshots_repository(self) -> PositionSnapshotsRepository:
        """Get position snapshots repository instance."""
        if self._position_snapshots_repo is None:
            from risk_data_adapter.adapters.stub.stub_repository import StubPositionSnapshotsRepository
            self._position_snapshots_repo = StubPositionSnapshotsRepository()
            logger.info("Using stub position snapshots repository")
        return self._position_snapshots_repo

    def get_service_discovery_repository(self) -> ServiceDiscoveryRepository:
        """Get service discovery repository instance."""
        if self._service_discovery_repo is None:
            from risk_data_adapter.adapters.stub.stub_repository import StubServiceDiscoveryRepository
            self._service_discovery_repo = StubServiceDiscoveryRepository()
            logger.info("Using stub service discovery repository")
        return self._service_discovery_repo

    def get_cache_repository(self) -> CacheRepository:
        """Get cache repository instance."""
        if self._cache_repo is None:
            from risk_data_adapter.adapters.stub.stub_repository import StubCacheRepository
            self._cache_repo = StubCacheRepository()
            logger.info("Using stub cache repository")
        return self._cache_repo


async def create_adapter(config: Optional[AdapterConfig] = None) -> RiskDataAdapter:
    """Factory function to create and connect a risk data adapter.

    Args:
        config: Optional adapter configuration. If None, loads from environment.

    Returns:
        Connected RiskDataAdapter instance
    """
    if config is None:
        config = AdapterConfig()

    adapter = RiskDataAdapter(config)
    await adapter.connect()

    return adapter
