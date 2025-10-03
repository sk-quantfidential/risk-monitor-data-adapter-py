"""Configuration for risk data adapter."""
from typing import Literal, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AdapterConfig(BaseSettings):
    """Configuration for risk data adapter."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_prefix="RISK_ADAPTER_",
        extra="ignore",
    )

    # Database connections
    postgres_url: str = Field(
        default="postgresql+asyncpg://risk_adapter:risk-adapter-db-pass@localhost:5432/trading_ecosystem",
        description="PostgreSQL connection URL"
    )
    redis_url: str = Field(
        default="redis://risk-adapter:risk-pass@localhost:6379/0",
        description="Redis connection URL"
    )

    # Connection pool settings
    postgres_pool_size: int = Field(default=10, ge=1, le=100)
    postgres_max_overflow: int = Field(default=20, ge=0, le=100)
    postgres_pool_timeout: int = Field(default=30, ge=1)
    postgres_pool_recycle: int = Field(default=3600, ge=60)

    redis_pool_size: int = Field(default=10, ge=1, le=100)
    redis_socket_timeout: int = Field(default=5, ge=1)
    redis_socket_connect_timeout: int = Field(default=5, ge=1)

    # Cache settings
    cache_ttl_default: int = Field(default=300, ge=0, description="Default cache TTL in seconds")
    cache_ttl_metrics: int = Field(default=60, ge=0, description="Metrics cache TTL in seconds")
    cache_ttl_limits: int = Field(default=600, ge=0, description="Limits cache TTL in seconds")

    # Service discovery settings
    service_name: str = Field(default="risk-monitor", description="Service name for registration")
    service_version: str = Field(default="0.1.0", description="Service version")
    heartbeat_interval: int = Field(default=30, ge=5, description="Heartbeat interval in seconds")
    stale_service_threshold: int = Field(default=300, ge=60, description="Stale service threshold in seconds")

    # Performance settings
    batch_size: int = Field(default=100, ge=1, le=1000, description="Batch operation size")
    query_timeout: int = Field(default=30, ge=1, description="Query timeout in seconds")

    # Retention settings
    metrics_retention_days: int = Field(default=90, ge=1, description="Metrics retention in days")
    snapshots_retention_days: int = Field(default=30, ge=1, description="Snapshots retention in days")
    alerts_retention_days: int = Field(default=365, ge=1, description="Alerts retention in days")

    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_sql_queries: bool = Field(default=False, description="Log SQL queries for debugging")

    # Health check
    health_check_timeout: int = Field(default=5, ge=1, description="Health check timeout in seconds")


class ConnectionStatus(BaseSettings):
    """Connection status tracking."""
    postgres_connected: bool = False
    redis_connected: bool = False
    last_postgres_check: Optional[str] = None
    last_redis_check: Optional[str] = None
    postgres_error: Optional[str] = None
    redis_error: Optional[str] = None
