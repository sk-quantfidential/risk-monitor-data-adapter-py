"""Repository interfaces for risk data adapter."""

from risk_data_adapter.interfaces.cache import CacheRepository
from risk_data_adapter.interfaces.risk_alerts import RiskAlertsRepository
from risk_data_adapter.interfaces.risk_limits import RiskLimitsRepository
from risk_data_adapter.interfaces.risk_metrics import RiskMetricsRepository
from risk_data_adapter.interfaces.position_snapshots import PositionSnapshotsRepository
from risk_data_adapter.interfaces.service_discovery import ServiceDiscoveryRepository

__all__ = [
    "CacheRepository",
    "RiskAlertsRepository",
    "RiskLimitsRepository",
    "RiskMetricsRepository",
    "PositionSnapshotsRepository",
    "ServiceDiscoveryRepository",
]
