"""
Tests for multi-instance infrastructure configuration derivation.

This module tests the automatic schema and namespace derivation logic
for singleton and multi-instance deployment patterns.

TSE-0001.12.0: Multi-Instance Infrastructure Foundation
"""
import pytest

from risk_data_adapter.config import AdapterConfig


class TestSchemaDerivation:
    """Test PostgreSQL schema name derivation."""

    def test_singleton_schema_derivation(self):
        """Singleton service derives schema from first part of service name.

        Given: service_name = "risk-monitor", service_instance_name = "risk-monitor"
        When: Config is initialized
        Then: postgres_schema = "risk"
        """
        config = AdapterConfig(
            service_name="risk-monitor",
            service_instance_name="risk-monitor",
        )

        assert config.postgres_schema == "risk"
        assert config.service_name == config.service_instance_name

    def test_singleton_schema_derivation_with_default(self):
        """Singleton service with empty instance name defaults to service name.

        Given: service_name = "risk-monitor", service_instance_name = ""
        When: Config is initialized
        Then: service_instance_name defaults to service_name
        And: postgres_schema = "risk"
        """
        config = AdapterConfig(
            service_name="risk-monitor",
            service_instance_name="",
        )

        assert config.service_instance_name == "risk-monitor"
        assert config.postgres_schema == "risk"

    def test_multi_instance_schema_derivation(self):
        """Multi-instance service derives schema with underscores and lowercase.

        Given: service_name = "risk-monitor", service_instance_name = "risk-monitor-LH"
        When: Config is initialized
        Then: postgres_schema = "risk_monitor_lh"
        """
        config = AdapterConfig(
            service_name="risk-monitor",
            service_instance_name="risk-monitor-LH",
        )

        assert config.postgres_schema == "risk_monitor_lh"
        assert config.service_name != config.service_instance_name

    def test_multi_instance_schema_derivation_alpha(self):
        """Multi-instance Alpha strategy derives correct schema.

        Given: service_name = "risk-monitor", service_instance_name = "risk-monitor-Alpha"
        When: Config is initialized
        Then: postgres_schema = "risk_monitor_alpha"
        """
        config = AdapterConfig(
            service_name="risk-monitor",
            service_instance_name="risk-monitor-Alpha",
        )

        assert config.postgres_schema == "risk_monitor_alpha"

    def test_explicit_schema_override(self):
        """Explicit schema configuration overrides auto-derivation.

        Given: Explicit postgres_schema provided
        When: Config is initialized
        Then: postgres_schema uses explicit value (not derived)
        """
        config = AdapterConfig(
            service_name="risk-monitor",
            service_instance_name="risk-monitor",
            postgres_schema="custom_schema",
        )

        assert config.postgres_schema == "custom_schema"


class TestRedisNamespaceDerivation:
    """Test Redis namespace derivation."""

    def test_singleton_namespace_derivation(self):
        """Singleton service derives namespace from first part of service name.

        Given: service_name = "risk-monitor", service_instance_name = "risk-monitor"
        When: Config is initialized
        Then: redis_namespace = "risk"
        """
        config = AdapterConfig(
            service_name="risk-monitor",
            service_instance_name="risk-monitor",
        )

        assert config.redis_namespace == "risk"
        assert config.service_name == config.service_instance_name

    def test_singleton_namespace_derivation_with_default(self):
        """Singleton service with empty instance name defaults correctly.

        Given: service_name = "risk-monitor", service_instance_name = ""
        When: Config is initialized
        Then: service_instance_name defaults to service_name
        And: redis_namespace = "risk"
        """
        config = AdapterConfig(
            service_name="risk-monitor",
            service_instance_name="",
        )

        assert config.service_instance_name == "risk-monitor"
        assert config.redis_namespace == "risk"

    def test_multi_instance_namespace_derivation(self):
        """Multi-instance service derives namespace with colon separator.

        Given: service_name = "risk-monitor", service_instance_name = "risk-monitor-LH"
        When: Config is initialized
        Then: redis_namespace = "risk_monitor:LH"
        """
        config = AdapterConfig(
            service_name="risk-monitor",
            service_instance_name="risk-monitor-LH",
        )

        assert config.redis_namespace == "risk_monitor:LH"
        assert config.service_name != config.service_instance_name

    def test_multi_instance_namespace_derivation_alpha(self):
        """Multi-instance Alpha strategy derives correct namespace.

        Given: service_name = "risk-monitor", service_instance_name = "risk-monitor-Alpha"
        When: Config is initialized
        Then: redis_namespace = "risk_monitor:Alpha"
        """
        config = AdapterConfig(
            service_name="risk-monitor",
            service_instance_name="risk-monitor-Alpha",
        )

        assert config.redis_namespace == "risk_monitor:Alpha"

    def test_explicit_namespace_override(self):
        """Explicit namespace configuration overrides auto-derivation.

        Given: Explicit redis_namespace provided
        When: Config is initialized
        Then: redis_namespace uses explicit value (not derived)
        """
        config = AdapterConfig(
            service_name="risk-monitor",
            service_instance_name="risk-monitor",
            redis_namespace="custom:namespace",
        )

        assert config.redis_namespace == "custom:namespace"


class TestBackwardCompatibility:
    """Test backward compatibility with existing deployments."""

    def test_default_values_work(self):
        """Default configuration works without explicit instance name.

        Given: No service_instance_name provided (defaults to empty string)
        When: Config is initialized with defaults
        Then: service_instance_name defaults to service_name
        And: Schema and namespace derive correctly for singleton
        """
        config = AdapterConfig()

        assert config.service_name == "risk-monitor"
        assert config.service_instance_name == "risk-monitor"
        assert config.postgres_schema == "risk"
        assert config.redis_namespace == "risk"

    def test_legacy_singleton_deployment(self):
        """Legacy singleton deployment continues to work.

        Given: Traditional singleton configuration (same name/instance)
        When: Config is initialized
        Then: Derivations work as expected for singleton pattern
        """
        config = AdapterConfig(
            service_name="risk-monitor",
            service_instance_name="risk-monitor",
        )

        assert config.postgres_schema == "risk"
        assert config.redis_namespace == "risk"


class TestPasswordMasking:
    """Test password masking in logs."""

    def test_postgres_password_masking(self):
        """PostgreSQL password is masked in log output.

        Given: Config with PostgreSQL URL containing password
        When: _mask_password is called
        Then: Password is replaced with ***
        """
        config = AdapterConfig()

        masked = config._mask_password(
            "postgresql+asyncpg://risk_adapter:secret-password@localhost:5432/trading_ecosystem"
        )

        assert "***" in masked
        assert "secret-password" not in masked
        assert "risk_adapter" in masked
        assert "localhost" in masked

    def test_redis_password_masking(self):
        """Redis password is masked in log output.

        Given: Config with Redis URL containing password
        When: _mask_password is called
        Then: Password is replaced with ***
        """
        config = AdapterConfig()

        masked = config._mask_password("redis://risk-adapter:risk-secret@localhost:6379/0")

        assert "***" in masked
        assert "risk-secret" not in masked
        assert "risk-adapter" in masked
        assert "localhost" in masked

    def test_url_without_password(self):
        """URLs without passwords are returned unchanged.

        Given: URL without password
        When: _mask_password is called
        Then: URL is returned unchanged
        """
        config = AdapterConfig()

        url = "redis://localhost:6379/0"
        masked = config._mask_password(url)

        assert masked == url


class TestLogConfiguration:
    """Test configuration logging."""

    def test_log_configuration_singleton(self):
        """Configuration logging works for singleton instance.

        Given: Singleton configuration
        When: log_configuration is called
        Then: No exceptions are raised (manual log inspection required)
        """
        import structlog

        logger = structlog.get_logger()
        config = AdapterConfig(
            service_name="risk-monitor",
            service_instance_name="risk-monitor",
        )

        # Should not raise any exceptions
        config.log_configuration(logger)

    def test_log_configuration_multi_instance(self):
        """Configuration logging works for multi-instance.

        Given: Multi-instance configuration
        When: log_configuration is called
        Then: No exceptions are raised (manual log inspection required)
        """
        import structlog

        logger = structlog.get_logger()
        config = AdapterConfig(
            service_name="risk-monitor",
            service_instance_name="risk-monitor-LH",
        )

        # Should not raise any exceptions
        config.log_configuration(logger)
