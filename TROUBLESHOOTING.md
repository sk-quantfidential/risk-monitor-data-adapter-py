# Troubleshooting Guide - risk-data-adapter-py

## Database Connection Issues

### Problem: `adapter.health_check()["postgres"]["connected"]` Returns False

**Symptoms:**
- Health check shows PostgreSQL disconnected
- Error: `function risk.health_check() does not exist`
- Connection timeouts or authentication failures

**Root Causes:**

#### 1. Missing Database Schema Initialization

The `risk` schema may exist but lack tables and functions.

**Diagnosis:**
```bash
# Check if risk schema exists
docker exec trading-ecosystem-postgres-infra psql -U postgres -d trading_ecosystem -c "\dn"

# Check if risk tables exist
docker exec trading-ecosystem-postgres-infra psql -U postgres -d trading_ecosystem -c "\dt risk.*"

# Test health_check function
docker exec trading-ecosystem-postgres-infra psql -U postgres -d trading_ecosystem -c "SELECT risk.health_check();"
```

**Solution:**
```bash
cd /path/to/orchestrator-docker

# Execute risk schema initialization
docker exec -i trading-ecosystem-postgres-infra psql -U postgres -d trading_ecosystem < postgres/init/04-risk-schema.sql
```

**Why it happens:**
PostgreSQL init scripts in `postgres/init/` only run when the database is first created. If you:
- Started with an existing database volume
- Updated schema files after initial creation
- Manually created the schema without running init scripts

Then the tables and functions won't exist.

**Prevention:**
```bash
# Complete database reset (WARNING: destroys all data)
docker-compose down -v
docker-compose up -d postgres

# Wait for postgres to be healthy
docker-compose ps postgres
```

#### 2. Wrong Connection URL (Development vs Docker)

**Development (outside Docker):**
```python
postgres_url = "postgresql+asyncpg://risk_adapter:risk-adapter-db-pass@localhost:5432/trading_ecosystem"
redis_url = "redis://risk-adapter:risk-pass@localhost:6379/0"
```

**Inside Docker Container:**
```python
postgres_url = "postgresql+asyncpg://risk_adapter:risk-adapter-db-pass@172.20.0.20:5432/trading_ecosystem"
redis_url = "redis://risk-adapter:risk-pass@172.20.0.10:6379/0"
```

The adapter defaults to `localhost` which is correct for development. Docker containers use internal IPs.

### Problem: Redis Authentication Failed

**Symptoms:**
- Error: `invalid username-password pair or user is disabled`
- Redis connection fails even though server is running

**Root Cause:**
Incorrect Redis credentials or username.

**Solution:**
Check the Redis ACL configuration in `orchestrator-docker/redis/users.acl`:

```acl
user risk-adapter on >risk-pass ~risk:* +@read +@write +@keyspace +ping -@dangerous
```

**Correct credentials:**
- Username: `risk-adapter` (NOT `default`)
- Password: `risk-pass`
- Namespace: `risk:*`

**Verification:**
```bash
# Test Redis connection with correct credentials
redis-cli -u "redis://risk-adapter:risk-pass@localhost:6379" PING

# Should return: PONG
```

## Testing Connections

### Quick Test Script

Use the provided test script:

```bash
cd /path/to/risk-data-adapter-py
python scripts/test-connection.py
```

**Expected output:**
```
============================================================
Risk Data Adapter - Connection Test
============================================================

✅ Overall Status: HEALTHY

PostgreSQL:
  ✅ Connected: True
  📊 Schema: risk
  📊 Status: healthy
  📊 Tables: position_snapshots, metrics, alerts, limits

Redis:
  ✅ Connected: True

============================================================
✅ All connections successful!
============================================================
```

### Manual Test

```python
import asyncio
from risk_data_adapter import create_adapter, AdapterConfig

async def test():
    config = AdapterConfig(
        postgres_url="postgresql+asyncpg://risk_adapter:risk-adapter-db-pass@localhost:5432/trading_ecosystem",
        redis_url="redis://risk-adapter:risk-pass@localhost:6379/0"
    )
    adapter = await create_adapter(config)
    health = await adapter.health_check()
    print(f"Status: {health['status']}")
    print(f"PostgreSQL: {health['postgres']['connected']}")
    print(f"Redis: {health['redis']['connected']}")
    await adapter.disconnect()

asyncio.run(test())
```

## Common Configuration Issues

### Environment Variables

The adapter uses environment variables with the `RISK_ADAPTER_` prefix:

```bash
# PostgreSQL
export RISK_ADAPTER_POSTGRES_URL="postgresql+asyncpg://risk_adapter:risk-adapter-db-pass@localhost:5432/trading_ecosystem"

# Redis
export RISK_ADAPTER_REDIS_URL="redis://risk-adapter:risk-pass@localhost:6379/0"

# Service identity
export RISK_ADAPTER_SERVICE_NAME="risk-monitor"
export RISK_ADAPTER_SERVICE_INSTANCE_NAME="risk-monitor"
export RISK_ADAPTER_ENVIRONMENT="development"
```

### Docker Compose Configuration

For services running in Docker (like risk-monitor-py):

```yaml
environment:
  - POSTGRES_URL=postgresql+asyncpg://risk_adapter:risk-adapter-db-pass@172.20.0.20:5432/trading_ecosystem
  - REDIS_URL=redis://risk-adapter:risk-pass@172.20.0.10:6379/0
```

Note: `POSTGRES_URL` (without prefix) is used by risk-monitor-py which passes it to the adapter.

## Verification Checklist

- [ ] PostgreSQL container is running: `docker ps | grep postgres`
- [ ] Redis container is running: `docker ps | grep redis`
- [ ] Risk schema exists: `\dn` in psql
- [ ] Risk tables exist: `\dt risk.*` in psql
- [ ] Health check function exists: `SELECT risk.health_check();`
- [ ] Correct database credentials in configuration
- [ ] Correct Redis username: `risk-adapter` (not `default`)
- [ ] Test script passes: `python scripts/test-connection.py`

## Getting Help

If issues persist:

1. Check container logs:
   ```bash
   docker logs trading-ecosystem-postgres-infra
   docker logs trading-ecosystem-redis-infra
   ```

2. Verify network connectivity:
   ```bash
   # From outside Docker
   nc -zv localhost 5432  # PostgreSQL
   nc -zv localhost 6379  # Redis
   ```

3. Check ACL permissions:
   ```bash
   docker exec trading-ecosystem-redis-infra redis-cli ACL GETUSER risk-adapter
   ```

4. Review configuration:
   ```python
   from risk_data_adapter import AdapterConfig
   config = AdapterConfig()
   config.log_configuration(logger)
   ```
