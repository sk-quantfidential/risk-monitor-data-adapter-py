"""Configuration for risk data adapter."""
import re
from typing import Any, Literal, Optional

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

    # Service Identity (NEW for multi-instance support)
    service_name: str = Field(default="risk-monitor", description="Service name (e.g., 'risk-monitor')")
    service_instance_name: str = Field(default="", description="Instance name (e.g., 'risk-monitor-LH')")
    environment: str = Field(default="development", description="Deployment environment")

    # Database connections
    postgres_url: str = Field(
        default="postgresql+asyncpg://risk_adapter:risk-adapter-db-pass@localhost:5432/trading_ecosystem",
        description="PostgreSQL connection URL"
    )
    redis_url: str = Field(
        default="redis://risk-adapter:risk-pass@localhost:6379/0",
        description="Redis connection URL"
    )

    # Multi-tenancy (derived from instance name)
    postgres_schema: Optional[str] = Field(default=None, description="PostgreSQL schema (auto-derived if not set)")
    redis_namespace: Optional[str] = Field(default=None, description="Redis key namespace (auto-derived if not set)")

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

    def model_post_init(self, __context: Any) -> None:
        """Post-initialization hook for automatic derivations and defaults."""
        # Backward compatibility: Default service_instance_name to service_name (singleton pattern)
        if not self.service_instance_name:
            self.service_instance_name = self.service_name

        # Derive PostgreSQL schema if not explicitly set
        if not self.postgres_schema:
            self.postgres_schema = self._derive_schema_name()

        # Derive Redis namespace if not explicitly set
        if not self.redis_namespace:
            self.redis_namespace = self._derive_redis_namespace()

    def _derive_schema_name(self) -> str:
        """Derive PostgreSQL schema name from service instance.

        Rules:
        - Singleton (serviceName == instanceName): "risk-monitor" → "risk"
        - Multi-instance (serviceName != instanceName): "risk-monitor-LH" → "risk_monitor_lh"

        Returns:
            Derived schema name
        """
        if self.service_name == self.service_instance_name:
            # Singleton: Take first part before hyphen
            # "risk-monitor" → "risk"
            parts = self.service_name.split('-')
            return parts[0]
        else:
            # Multi-instance: Replace hyphens with underscores, lowercase
            # "risk-monitor-LH" → "risk_monitor_lh"
            return self.service_instance_name.replace('-', '_').lower()

    def _derive_redis_namespace(self) -> str:
        """Derive Redis key namespace from service instance.

        Rules:
        - Singleton (serviceName == instanceName): "risk-monitor" → "risk"
        - Multi-instance (serviceName != instanceName): "risk-monitor-LH" → "risk_monitor:LH"

        Returns:
            Derived Redis namespace
        """
        if self.service_name == self.service_instance_name:
            # Singleton: Take first part before hyphen
            # "risk-monitor" → "risk"
            parts = self.service_name.split('-')
            return parts[0]
        else:
            # Multi-instance: Format as "<service_type>:<instance_id>"
            # "risk-monitor-LH" → "risk_monitor:LH"
            parts = self.service_instance_name.split('-', 2)
            if len(parts) >= 3:
                # "risk-monitor-LH" → ["risk", "monitor", "LH"]
                service_type = f"{parts[0]}_{parts[1]}"
                instance_id = parts[2]
                return f"{service_type}:{instance_id}"
            else:
                # Fallback: use underscore-replaced instance name
                return self.service_instance_name.replace('-', '_')

    def _mask_password(self, url: str) -> str:
        """Mask password in database URL for logging.

        Args:
            url: Database connection URL

        Returns:
            URL with masked password
        """
        # Pattern: user:password@host → user:***@host
        if '@' in url:
            # Match pattern: ://user:password@
            masked = re.sub(r'://([^:]+):([^@]+)@', r'://\1:***@', url)
            return masked
        return url

    def log_configuration(self, logger: Any) -> None:
        """Log adapter configuration for debugging (with masked passwords).

        Args:
            logger: Structlog logger instance
        """
        logger.info(
            "Risk data adapter configuration loaded",
            service_name=self.service_name,
            instance_name=self.service_instance_name,
            schema=self.postgres_schema,
            redis_namespace=self.redis_namespace,
            postgres_url=self._mask_password(self.postgres_url),
            redis_url=self._mask_password(self.redis_url),
            environment=self.environment,
        )


class ConnectionStatus(BaseSettings):
    """Connection status tracking."""
    postgres_connected: bool = False
    redis_connected: bool = False
    last_postgres_check: Optional[str] = None
    last_redis_check: Optional[str] = None
    postgres_error: Optional[str] = None
    redis_error: Optional[str] = None
