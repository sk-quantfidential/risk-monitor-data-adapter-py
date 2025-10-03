"""Behavior tests for Redis integration with orchestrator infrastructure."""
import os

import pytest
import pytest_asyncio

from risk_data_adapter.config import AdapterConfig
from risk_data_adapter.factory import create_adapter
from risk_data_adapter.interfaces.service_discovery import ServiceInfo
from datetime import datetime, UTC


# Skip tests if orchestrator is not available
REDIS_URL = os.getenv(
    "RISK_ADAPTER_REDIS_URL",
    "redis://risk-adapter:risk-pass@localhost:6379/0"
)
SKIP_INTEGRATION = os.getenv("SKIP_INTEGRATION_TESTS", "false").lower() == "true"


@pytest_asyncio.fixture
async def adapter():
    """Create adapter connected to orchestrator Redis."""
    config = AdapterConfig(redis_url=REDIS_URL)
    adapter = await create_adapter(config)
    yield adapter
    await adapter.disconnect()


@pytest.mark.skipif(SKIP_INTEGRATION, reason="Integration tests disabled")
@pytest.mark.asyncio
class TestRedisConnection:
    """Test Redis connection with orchestrator infrastructure."""

    async def test_redis_connection_succeeds(self, adapter):
        """Given orchestrator is running
        When adapter connects to Redis
        Then connection should succeed."""
        assert adapter.connection_status.redis_connected is True
        assert adapter.connection_status.redis_error is None

    async def test_redis_ping_succeeds(self, adapter):
        """Given adapter is connected to Redis
        When performing health check
        Then Redis should respond to ping."""
        health = await adapter.health_check()

        assert health["redis"]["connected"] is True
        assert health["redis"].get("error") is None


@pytest.mark.skipif(SKIP_INTEGRATION, reason="Integration tests disabled")
@pytest.mark.asyncio
class TestServiceDiscoveryRepository:
    """Test service discovery repository behavior against real Redis."""

    async def test_stub_repository_operations(self, adapter):
        """Given adapter is connected
        When using stub repository (implementation deferred)
        Then operations should log but not persist."""
        repo = adapter.get_service_discovery_repository()

        service = ServiceInfo(
            service_id="test-service-001",
            service_name="risk-monitor",
            version="0.1.0",
            host="localhost",
            grpc_port=50054,
            http_port=8084,
            status="healthy",
            last_seen=datetime.now(UTC),
            registered_at=datetime.now(UTC)
        )

        # Stub operations should not raise exceptions
        await repo.register(service)
        result = await repo.get_service("risk-monitor")

        # Stub returns None (implementation deferred)
        assert result is None


@pytest.mark.skipif(SKIP_INTEGRATION, reason="Integration tests disabled")
@pytest.mark.asyncio
class TestCacheRepository:
    """Test cache repository behavior against real Redis."""

    async def test_stub_repository_operations(self, adapter):
        """Given adapter is connected
        When using stub repository (implementation deferred)
        Then operations should log but not persist."""
        repo = adapter.get_cache_repository()

        # Stub operations should not raise exceptions
        await repo.set("test:key", "test-value", ttl=300)
        result = await repo.get("test:key")

        # Stub returns None (implementation deferred)
        assert result is None

    async def test_stub_json_operations(self, adapter):
        """Given adapter is connected
        When using stub JSON cache operations (implementation deferred)
        Then operations should log but not persist."""
        repo = adapter.get_cache_repository()

        test_data = {"metric": "var_95", "value": 25000.0}

        await repo.set_json("test:metric:001", test_data, ttl=60)
        result = await repo.get_json("test:metric:001")

        # Stub returns None (implementation deferred)
        assert result is None

    async def test_stub_pattern_operations(self, adapter):
        """Given adapter is connected
        When using stub pattern operations (implementation deferred)
        Then operations should log but not persist."""
        repo = adapter.get_cache_repository()

        # Stub operations should not raise exceptions
        keys = await repo.keys("risk:*")
        deleted = await repo.delete_pattern("test:*")

        # Stub returns empty/zero (implementation deferred)
        assert keys == []
        assert deleted == 0
