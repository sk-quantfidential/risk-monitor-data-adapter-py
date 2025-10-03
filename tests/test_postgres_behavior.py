"""Behavior tests for PostgreSQL integration with orchestrator infrastructure."""
import os
from datetime import datetime, UTC
from decimal import Decimal

import pytest
import pytest_asyncio

from risk_data_adapter.config import AdapterConfig
from risk_data_adapter.factory import create_adapter
from risk_data_adapter.models import (
    AlertSeverity,
    AlertStatus,
    LimitType,
    RiskAlert,
    RiskLimit,
    RiskMetric,
    PositionSnapshot,
)


# Skip tests if orchestrator is not available
POSTGRES_URL = os.getenv(
    "RISK_ADAPTER_POSTGRES_URL",
    "postgresql+asyncpg://risk_adapter:risk-adapter-db-pass@localhost:5432/trading_ecosystem"
)
SKIP_INTEGRATION = os.getenv("SKIP_INTEGRATION_TESTS", "false").lower() == "true"


@pytest_asyncio.fixture
async def adapter():
    """Create adapter connected to orchestrator PostgreSQL."""
    config = AdapterConfig(postgres_url=POSTGRES_URL)
    adapter = await create_adapter(config)
    yield adapter
    await adapter.disconnect()


@pytest.mark.skipif(SKIP_INTEGRATION, reason="Integration tests disabled")
@pytest.mark.asyncio
class TestPostgreSQLConnection:
    """Test PostgreSQL connection and schema validation."""

    async def test_postgres_connection_succeeds(self, adapter):
        """Given orchestrator is running
        When adapter connects to PostgreSQL
        Then connection should succeed."""
        assert adapter.connection_status.postgres_connected is True
        assert adapter.connection_status.postgres_error is None

    async def test_risk_schema_exists(self, adapter):
        """Given orchestrator PostgreSQL is initialized
        When checking schema health
        Then risk schema should exist with all tables."""
        health = await adapter.health_check()

        assert health["status"] in ["healthy", "degraded"]
        assert health["postgres"]["connected"] is True

        # Check schema health returned by risk.health_check() function
        schema_check = health["postgres"].get("schema_check")
        if schema_check:
            assert "tables" in schema_check
            tables = schema_check["tables"]
            assert "metrics" in tables
            assert "alerts" in tables
            assert "limits" in tables
            assert "position_snapshots" in tables


@pytest.mark.skipif(SKIP_INTEGRATION, reason="Integration tests disabled")
@pytest.mark.asyncio
class TestRiskMetricsRepository:
    """Test risk metrics repository behavior against real PostgreSQL."""

    async def test_stub_repository_operations(self, adapter):
        """Given adapter is connected
        When using stub repository (implementation deferred)
        Then operations should log but not persist."""
        repo = adapter.get_risk_metrics_repository()

        metric = RiskMetric(
            metric_id="test-metric-001",
            instrument_id="BTC-USD",
            portfolio_value=Decimal("1000000.00"),
            unrealized_pnl=Decimal("5000.00"),
            realized_pnl=Decimal("2500.00"),
            total_exposure=Decimal("950000.00"),
            leverage_ratio=Decimal("2.1"),
            var_95=Decimal("25000.00"),
            calculation_timestamp=datetime.now(UTC)
        )

        # Stub operations should not raise exceptions
        await repo.create(metric)
        result = await repo.get_by_id("test-metric-001")

        # Stub returns None (implementation deferred)
        assert result is None


@pytest.mark.skipif(SKIP_INTEGRATION, reason="Integration tests disabled")
@pytest.mark.asyncio
class TestRiskAlertsRepository:
    """Test risk alerts repository behavior against real PostgreSQL."""

    async def test_stub_repository_operations(self, adapter):
        """Given adapter is connected
        When using stub repository (implementation deferred)
        Then operations should log but not persist."""
        repo = adapter.get_risk_alerts_repository()

        alert = RiskAlert(
            alert_id="test-alert-001",
            severity=AlertSeverity.HIGH,
            status=AlertStatus.ACTIVE,
            metric_name="position_size",
            message="Test alert",
            current_value=Decimal("1200000"),
            threshold_value=Decimal("1000000"),
            triggered_at=datetime.now(UTC)
        )

        await repo.create(alert)
        result = await repo.get_by_id("test-alert-001")

        # Stub returns None (implementation deferred)
        assert result is None


@pytest.mark.skipif(SKIP_INTEGRATION, reason="Integration tests disabled")
@pytest.mark.asyncio
class TestRiskLimitsRepository:
    """Test risk limits repository behavior against real PostgreSQL."""

    async def test_stub_repository_operations(self, adapter):
        """Given adapter is connected
        When using stub repository (implementation deferred)
        Then operations should log but not persist."""
        repo = adapter.get_risk_limits_repository()

        limit = RiskLimit(
            limit_id="test-limit-001",
            limit_type=LimitType.POSITION_SIZE,
            threshold_value=Decimal("1000000"),
            enabled=True
        )

        await repo.create(limit)
        result = await repo.get_by_id("test-limit-001")

        # Stub returns None (implementation deferred)
        assert result is None


@pytest.mark.skipif(SKIP_INTEGRATION, reason="Integration tests disabled")
@pytest.mark.asyncio
class TestPositionSnapshotsRepository:
    """Test position snapshots repository behavior against real PostgreSQL."""

    async def test_stub_repository_operations(self, adapter):
        """Given adapter is connected
        When using stub repository (implementation deferred)
        Then operations should log but not persist."""
        repo = adapter.get_position_snapshots_repository()

        snapshot = PositionSnapshot(
            snapshot_id="test-snap-001",
            instrument_id="BTC-USD",
            account_id="ACC-001",
            quantity=Decimal("2.5"),
            market_value=Decimal("150000"),
            average_entry_price=Decimal("58000"),
            current_price=Decimal("60000"),
            unrealized_pnl=Decimal("5000"),
            realized_pnl=Decimal("2500"),
            source="exchange-simulator",
            snapshot_timestamp=datetime.now(UTC)
        )

        await repo.create(snapshot)
        result = await repo.get_by_id("test-snap-001")

        # Stub returns None (implementation deferred)
        assert result is None
