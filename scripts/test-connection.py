#!/usr/bin/env python3
"""Test script to verify risk-data-adapter database connections.

This script tests both PostgreSQL and Redis connections and displays
detailed health check information.

Usage:
    python scripts/test-connection.py

    # Or with custom configuration
    RISK_ADAPTER_POSTGRES_URL=<url> RISK_ADAPTER_REDIS_URL=<url> python scripts/test-connection.py
"""
import asyncio
import sys
from pathlib import Path

# Add src to path for development
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from risk_data_adapter import create_adapter, AdapterConfig


async def main():
    """Test database connections and display health check."""
    print("=" * 60)
    print("Risk Data Adapter - Connection Test")
    print("=" * 60)
    print()

    # Create adapter with default or environment configuration
    config = AdapterConfig()

    print("Configuration:")
    print(f"  Service Name: {config.service_name}")
    print(f"  Instance Name: {config.service_instance_name}")
    print(f"  Environment: {config.environment}")
    print(f"  PostgreSQL Schema: {config.postgres_schema}")
    print(f"  Redis Namespace: {config.redis_namespace}")
    print()

    print("Connecting to databases...")
    adapter = await create_adapter(config)
    print()

    print("Running health check...")
    health = await adapter.health_check()
    print()

    # Display results
    print("=" * 60)
    print("Health Check Results")
    print("=" * 60)
    print()

    status_emoji = "✅" if health["status"] == "healthy" else "⚠️"
    print(f"{status_emoji} Overall Status: {health['status'].upper()}")
    print()

    # PostgreSQL
    print("PostgreSQL:")
    pg = health["postgres"]
    pg_emoji = "✅" if pg["connected"] else "❌"
    print(f"  {pg_emoji} Connected: {pg['connected']}")

    if pg.get("schema_check"):
        schema = pg["schema_check"]
        print(f"  📊 Schema: {schema.get('schema')}")
        print(f"  📊 Status: {schema.get('status')}")
        print(f"  📊 Tables: {', '.join(schema.get('tables', []))}")
        print(f"  📊 Metrics Count: {schema.get('metrics_count', 0)}")
        print(f"  📊 Alerts Count: {schema.get('alerts_count', 0)}")
        print(f"  📊 Limits Count: {schema.get('limits_count', 0)}")
        print(f"  📊 Snapshots Count: {schema.get('snapshots_count', 0)}")

    if pg.get("error"):
        print(f"  ❌ Error: {pg['error']}")
    print()

    # Redis
    print("Redis:")
    redis = health["redis"]
    redis_emoji = "✅" if redis["connected"] else "❌"
    print(f"  {redis_emoji} Connected: {redis['connected']}")

    if redis.get("error"):
        print(f"  ❌ Error: {redis['error']}")
    print()

    # Disconnect
    await adapter.disconnect()

    print("=" * 60)
    if health["status"] == "healthy":
        print("✅ All connections successful!")
    else:
        print("⚠️  Some connections failed - check errors above")
    print("=" * 60)
    print()

    # Exit with appropriate code
    sys.exit(0 if health["status"] == "healthy" else 1)


if __name__ == "__main__":
    asyncio.run(main())
