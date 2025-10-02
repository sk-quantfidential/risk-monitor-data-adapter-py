"""Smoke tests for risk data adapter - basic functionality validation."""
import pytest

from risk_data_adapter.config import AdapterConfig
from risk_data_adapter.factory import RiskDataAdapter, create_adapter
from risk_data_adapter.models import (
    AlertSeverity,
    AlertStatus,
    LimitType,
    RiskAlert,
    RiskLimit,
    RiskMetric,
    PositionSnapshot,
)
from decimal import Decimal
from datetime import datetime, UTC


class TestAdapterConfiguration:
    """Test adapter configuration."""

    def test_config_defaults(self):
        """Test default configuration values."""
        config = AdapterConfig()

        assert "postgresql+asyncpg" in config.postgres_url
        assert "risk_adapter" in config.postgres_url
        assert "redis://" in config.redis_url
        assert config.postgres_pool_size == 10
        assert config.cache_ttl_default == 300
        assert config.service_name == "risk-monitor"

    def test_config_from_env_prefix(self, monkeypatch):
        """Test configuration from environment with prefix."""
        monkeypatch.setenv("RISK_ADAPTER_SERVICE_NAME", "test-service")
        monkeypatch.setenv("RISK_ADAPTER_CACHE_TTL_DEFAULT", "600")

        config = AdapterConfig()

        assert config.service_name == "test-service"
        assert config.cache_ttl_default == 600


class TestAdapterInitialization:
    """Test adapter initialization and connection management."""

    def test_adapter_initialization(self):
        """Test adapter can be initialized."""
        config = AdapterConfig()
        adapter = RiskDataAdapter(config)

        assert adapter.config == config
        assert adapter.connection_status is not None
        assert not adapter.connection_status.postgres_connected
        assert not adapter.connection_status.redis_connected

    @pytest.mark.asyncio
    async def test_adapter_graceful_degradation(self):
        """Test adapter operates in stub mode when infrastructure unavailable."""
        config = AdapterConfig(
            postgres_url="postgresql+asyncpg://invalid:invalid@localhost:9999/invalid",
            redis_url="redis://invalid:invalid@localhost:9999/0"
        )
        adapter = RiskDataAdapter(config)

        # Attempt connection (will fail gracefully)
        await adapter.connect()

        # Should still be able to get stub repositories
        metrics_repo = adapter.get_risk_metrics_repository()
        alerts_repo = adapter.get_risk_alerts_repository()
        limits_repo = adapter.get_risk_limits_repository()
        snapshots_repo = adapter.get_position_snapshots_repository()
        service_discovery_repo = adapter.get_service_discovery_repository()
        cache_repo = adapter.get_cache_repository()

        assert metrics_repo is not None
        assert alerts_repo is not None
        assert limits_repo is not None
        assert snapshots_repo is not None
        assert service_discovery_repo is not None
        assert cache_repo is not None

        # Test stub operations don't raise exceptions
        test_metric = RiskMetric(
            metric_id="test-001",
            instrument_id="BTC-USD",
            portfolio_value=Decimal("1000000"),
            unrealized_pnl=Decimal("5000"),
            realized_pnl=Decimal("2500"),
            total_exposure=Decimal("950000"),
            leverage_ratio=Decimal("2.1"),
            var_95=Decimal("25000"),
            calculation_timestamp=datetime.now(UTC)
        )

        await metrics_repo.create(test_metric)
        result = await metrics_repo.get_by_id("test-001")
        assert result is None  # Stub returns None

        await adapter.disconnect()


class TestDomainModels:
    """Test domain model validation."""

    def test_risk_metric_model(self):
        """Test RiskMetric model validation."""
        metric = RiskMetric(
            metric_id="metric-001",
            instrument_id="BTC-USD",
            portfolio_value=Decimal("1000000.00"),
            unrealized_pnl=Decimal("5000.00"),
            realized_pnl=Decimal("2500.00"),
            total_exposure=Decimal("950000.00"),
            leverage_ratio=Decimal("2.1"),
            var_95=Decimal("25000.00"),
            calculation_timestamp=datetime.now(UTC)
        )

        assert metric.metric_id == "metric-001"
        assert metric.instrument_id == "BTC-USD"
        assert metric.portfolio_value == Decimal("1000000.00")

    def test_risk_alert_model(self):
        """Test RiskAlert model validation."""
        alert = RiskAlert(
            alert_id="alert-001",
            severity=AlertSeverity.HIGH,
            status=AlertStatus.ACTIVE,
            metric_name="position_size",
            message="Position exceeds limit",
            current_value=Decimal("1200000"),
            threshold_value=Decimal("1000000"),
            triggered_at=datetime.now(UTC)
        )

        assert alert.alert_id == "alert-001"
        assert alert.severity == AlertSeverity.HIGH
        assert alert.status == AlertStatus.ACTIVE

    def test_risk_limit_model(self):
        """Test RiskLimit model validation."""
        limit = RiskLimit(
            limit_id="limit-001",
            limit_type=LimitType.POSITION_SIZE,
            threshold_value=Decimal("1000000"),
            warning_value=Decimal("900000"),
            enabled=True
        )

        assert limit.limit_id == "limit-001"
        assert limit.limit_type == LimitType.POSITION_SIZE
        assert limit.enabled is True

    def test_position_snapshot_model(self):
        """Test PositionSnapshot model validation."""
        snapshot = PositionSnapshot(
            snapshot_id="snap-001",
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

        assert snapshot.snapshot_id == "snap-001"
        assert snapshot.instrument_id == "BTC-USD"
        assert snapshot.quantity == Decimal("2.5")
