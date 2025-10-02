"""Stub repository implementations for testing and graceful degradation."""
from datetime import datetime
from typing import Any, List, Optional

import structlog

from risk_data_adapter.interfaces import (
    CacheRepository,
    PositionSnapshotsRepository,
    RiskAlertsRepository,
    RiskLimitsRepository,
    RiskMetricsRepository,
    ServiceDiscoveryRepository,
)
from risk_data_adapter.interfaces.service_discovery import ServiceInfo
from risk_data_adapter.models import (
    AlertQuery,
    AlertStatus,
    LimitQuery,
    MetricQuery,
    PositionQuery,
    PositionSnapshot,
    RiskAlert,
    RiskLimit,
    RiskMetric,
)

logger = structlog.get_logger()


class StubRiskMetricsRepository(RiskMetricsRepository):
    """Stub implementation of risk metrics repository."""

    async def create(self, metric: RiskMetric) -> None:
        logger.debug("StubRiskMetricsRepository.create", metric_id=metric.metric_id)

    async def get_by_id(self, metric_id: str) -> Optional[RiskMetric]:
        logger.debug("StubRiskMetricsRepository.get_by_id", metric_id=metric_id)
        return None

    async def update(self, metric: RiskMetric) -> None:
        logger.debug("StubRiskMetricsRepository.update", metric_id=metric.metric_id)

    async def delete(self, metric_id: str) -> None:
        logger.debug("StubRiskMetricsRepository.delete", metric_id=metric_id)

    async def query(self, query: MetricQuery) -> List[RiskMetric]:
        logger.debug("StubRiskMetricsRepository.query")
        return []

    async def count(self, query: MetricQuery) -> int:
        return 0

    async def get_latest_by_instrument(self, instrument_id: str) -> Optional[RiskMetric]:
        logger.debug("StubRiskMetricsRepository.get_latest_by_instrument", instrument_id=instrument_id)
        return None

    async def get_time_series(self, instrument_id: str, from_date: datetime, to_date: datetime) -> List[RiskMetric]:
        logger.debug("StubRiskMetricsRepository.get_time_series", instrument_id=instrument_id)
        return []

    async def create_batch(self, metrics: List[RiskMetric]) -> None:
        logger.debug("StubRiskMetricsRepository.create_batch", count=len(metrics))

    async def delete_older_than(self, timestamp: datetime) -> int:
        logger.debug("StubRiskMetricsRepository.delete_older_than", timestamp=timestamp)
        return 0


class StubRiskAlertsRepository(RiskAlertsRepository):
    """Stub implementation of risk alerts repository."""

    async def create(self, alert: RiskAlert) -> None:
        logger.debug("StubRiskAlertsRepository.create", alert_id=alert.alert_id)

    async def get_by_id(self, alert_id: str) -> Optional[RiskAlert]:
        logger.debug("StubRiskAlertsRepository.get_by_id", alert_id=alert_id)
        return None

    async def update(self, alert: RiskAlert) -> None:
        logger.debug("StubRiskAlertsRepository.update", alert_id=alert.alert_id)

    async def delete(self, alert_id: str) -> None:
        logger.debug("StubRiskAlertsRepository.delete", alert_id=alert_id)

    async def query(self, query: AlertQuery) -> List[RiskAlert]:
        logger.debug("StubRiskAlertsRepository.query")
        return []

    async def count(self, query: AlertQuery) -> int:
        return 0

    async def get_active_alerts(self, limit: int = 100) -> List[RiskAlert]:
        logger.debug("StubRiskAlertsRepository.get_active_alerts", limit=limit)
        return []

    async def acknowledge_alert(self, alert_id: str) -> None:
        logger.debug("StubRiskAlertsRepository.acknowledge_alert", alert_id=alert_id)

    async def resolve_alert(self, alert_id: str) -> None:
        logger.debug("StubRiskAlertsRepository.resolve_alert", alert_id=alert_id)

    async def update_status(self, alert_id: str, status: AlertStatus) -> None:
        logger.debug("StubRiskAlertsRepository.update_status", alert_id=alert_id, status=status)

    async def get_alerts_by_metric(self, metric_name: str) -> List[RiskAlert]:
        logger.debug("StubRiskAlertsRepository.get_alerts_by_metric", metric_name=metric_name)
        return []

    async def create_batch(self, alerts: List[RiskAlert]) -> None:
        logger.debug("StubRiskAlertsRepository.create_batch", count=len(alerts))


class StubRiskLimitsRepository(RiskLimitsRepository):
    """Stub implementation of risk limits repository."""

    async def create(self, limit: RiskLimit) -> None:
        logger.debug("StubRiskLimitsRepository.create", limit_id=limit.limit_id)

    async def get_by_id(self, limit_id: str) -> Optional[RiskLimit]:
        logger.debug("StubRiskLimitsRepository.get_by_id", limit_id=limit_id)
        return None

    async def update(self, limit: RiskLimit) -> None:
        logger.debug("StubRiskLimitsRepository.update", limit_id=limit.limit_id)

    async def delete(self, limit_id: str) -> None:
        logger.debug("StubRiskLimitsRepository.delete", limit_id=limit_id)

    async def query(self, query: LimitQuery) -> List[RiskLimit]:
        logger.debug("StubRiskLimitsRepository.query")
        return []

    async def count(self, query: LimitQuery) -> int:
        return 0

    async def get_by_type(self, limit_type: Any) -> List[RiskLimit]:
        logger.debug("StubRiskLimitsRepository.get_by_type", limit_type=limit_type)
        return []

    async def get_enabled_limits(self) -> List[RiskLimit]:
        logger.debug("StubRiskLimitsRepository.get_enabled_limits")
        return []

    async def get_global_limits(self) -> List[RiskLimit]:
        logger.debug("StubRiskLimitsRepository.get_global_limits")
        return []

    async def get_limits_for_instrument(self, instrument_id: str) -> List[RiskLimit]:
        logger.debug("StubRiskLimitsRepository.get_limits_for_instrument", instrument_id=instrument_id)
        return []

    async def get_limits_for_account(self, account_id: str) -> List[RiskLimit]:
        logger.debug("StubRiskLimitsRepository.get_limits_for_account", account_id=account_id)
        return []

    async def enable_limit(self, limit_id: str) -> None:
        logger.debug("StubRiskLimitsRepository.enable_limit", limit_id=limit_id)

    async def disable_limit(self, limit_id: str) -> None:
        logger.debug("StubRiskLimitsRepository.disable_limit", limit_id=limit_id)


class StubPositionSnapshotsRepository(PositionSnapshotsRepository):
    """Stub implementation of position snapshots repository."""

    async def create(self, snapshot: PositionSnapshot) -> None:
        logger.debug("StubPositionSnapshotsRepository.create", snapshot_id=snapshot.snapshot_id)

    async def get_by_id(self, snapshot_id: str) -> Optional[PositionSnapshot]:
        logger.debug("StubPositionSnapshotsRepository.get_by_id", snapshot_id=snapshot_id)
        return None

    async def delete(self, snapshot_id: str) -> None:
        logger.debug("StubPositionSnapshotsRepository.delete", snapshot_id=snapshot_id)

    async def query(self, query: PositionQuery) -> List[PositionSnapshot]:
        logger.debug("StubPositionSnapshotsRepository.query")
        return []

    async def count(self, query: PositionQuery) -> int:
        return 0

    async def get_latest_by_instrument(self, instrument_id: str, account_id: Optional[str] = None) -> Optional[PositionSnapshot]:
        logger.debug("StubPositionSnapshotsRepository.get_latest_by_instrument", instrument_id=instrument_id)
        return None

    async def get_latest_by_account(self, account_id: str) -> List[PositionSnapshot]:
        logger.debug("StubPositionSnapshotsRepository.get_latest_by_account", account_id=account_id)
        return []

    async def get_time_series(self, instrument_id: str, account_id: str, from_date: datetime, to_date: datetime) -> List[PositionSnapshot]:
        logger.debug("StubPositionSnapshotsRepository.get_time_series")
        return []

    async def create_batch(self, snapshots: List[PositionSnapshot]) -> None:
        logger.debug("StubPositionSnapshotsRepository.create_batch", count=len(snapshots))

    async def delete_older_than(self, timestamp: datetime) -> int:
        logger.debug("StubPositionSnapshotsRepository.delete_older_than", timestamp=timestamp)
        return 0

    async def get_snapshots_by_source(self, source: str) -> List[PositionSnapshot]:
        logger.debug("StubPositionSnapshotsRepository.get_snapshots_by_source", source=source)
        return []


class StubServiceDiscoveryRepository(ServiceDiscoveryRepository):
    """Stub implementation of service discovery repository."""

    async def register(self, service: ServiceInfo) -> None:
        logger.debug("StubServiceDiscoveryRepository.register", service_id=service.service_id)

    async def deregister(self, service_id: str) -> None:
        logger.debug("StubServiceDiscoveryRepository.deregister", service_id=service_id)

    async def update_heartbeat(self, service_id: str) -> None:
        logger.debug("StubServiceDiscoveryRepository.update_heartbeat", service_id=service_id)

    async def get_service(self, service_name: str) -> Optional[ServiceInfo]:
        logger.debug("StubServiceDiscoveryRepository.get_service", service_name=service_name)
        return None

    async def get_service_by_id(self, service_id: str) -> Optional[ServiceInfo]:
        logger.debug("StubServiceDiscoveryRepository.get_service_by_id", service_id=service_id)
        return None

    async def list_services(self) -> List[ServiceInfo]:
        logger.debug("StubServiceDiscoveryRepository.list_services")
        return []

    async def list_healthy_services(self) -> List[ServiceInfo]:
        logger.debug("StubServiceDiscoveryRepository.list_healthy_services")
        return []

    async def cleanup_stale_services(self, stale_threshold_seconds: int = 300) -> int:
        logger.debug("StubServiceDiscoveryRepository.cleanup_stale_services")
        return 0

    async def update_status(self, service_id: str, status: str) -> None:
        logger.debug("StubServiceDiscoveryRepository.update_status", service_id=service_id, status=status)


class StubCacheRepository(CacheRepository):
    """Stub implementation of cache repository."""

    async def get(self, key: str) -> Optional[str]:
        logger.debug("StubCacheRepository.get", key=key)
        return None

    async def set(self, key: str, value: str, ttl: Optional[int] = None) -> None:
        logger.debug("StubCacheRepository.set", key=key, ttl=ttl)

    async def delete(self, key: str) -> None:
        logger.debug("StubCacheRepository.delete", key=key)

    async def exists(self, key: str) -> bool:
        logger.debug("StubCacheRepository.exists", key=key)
        return False

    async def get_json(self, key: str) -> Optional[Any]:
        logger.debug("StubCacheRepository.get_json", key=key)
        return None

    async def set_json(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        logger.debug("StubCacheRepository.set_json", key=key, ttl=ttl)

    async def get_many(self, keys: List[str]) -> List[Optional[str]]:
        logger.debug("StubCacheRepository.get_many", count=len(keys))
        return [None] * len(keys)

    async def set_many(self, items: dict[str, str], ttl: Optional[int] = None) -> None:
        logger.debug("StubCacheRepository.set_many", count=len(items), ttl=ttl)

    async def delete_pattern(self, pattern: str) -> int:
        logger.debug("StubCacheRepository.delete_pattern", pattern=pattern)
        return 0

    async def keys(self, pattern: str) -> List[str]:
        logger.debug("StubCacheRepository.keys", pattern=pattern)
        return []

    async def ttl(self, key: str) -> int:
        logger.debug("StubCacheRepository.ttl", key=key)
        return -2

    async def expire(self, key: str, ttl: int) -> None:
        logger.debug("StubCacheRepository.expire", key=key, ttl=ttl)

    async def increment(self, key: str, amount: int = 1) -> int:
        logger.debug("StubCacheRepository.increment", key=key, amount=amount)
        return amount

    async def decrement(self, key: str, amount: int = 1) -> int:
        logger.debug("StubCacheRepository.decrement", key=key, amount=amount)
        return -amount
