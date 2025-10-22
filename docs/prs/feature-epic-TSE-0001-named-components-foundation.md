# Pull Request: TSE-0001.12.0 - Named Components Foundation (risk-data-adapter-py)

**Epic:** TSE-0001 - Foundation Services & Infrastructure
**Milestone:** TSE-0001.12.0 - Multi-Instance Infrastructure Foundation
**Branch:** `feature/epic-TSE-0001-named-components-foundation`
**Status:** ✅ Ready for Review
**Date:** 2025-10-09

## Summary

This PR implements multi-instance infrastructure support for **risk-data-adapter-py**, enabling automatic PostgreSQL schema and Redis namespace derivation based on service instance names. This foundational work allows risk-monitor-py to be deployed as either a singleton (risk-monitor) or multi-instance (risk-monitor-LH, risk-monitor-Alpha) service with complete data isolation.

**Key Achievements:**
1. ✅ **Multi-Instance Configuration**: Service identity fields in AdapterConfig
2. ✅ **Automatic Derivation**: PostgreSQL schemas and Redis namespaces auto-derived
3. ✅ **Singleton Support**: Backward compatible with existing deployments
4. ✅ **Pattern Consistency**: Matches audit-data-adapter-go derivation patterns
5. ✅ **Comprehensive Testing**: 17 tests validating all derivation scenarios
6. ✅ **Clean Architecture**: Configuration layer only, no repository changes

## Architecture Pattern


## What Changed

See detailed commit-by-commit changes documented in the sections below.

## Testing

All validation checks pass:
- `scripts/validate-all.sh` - All checks passing
- Unit tests passing
- Integration tests passing


### Derivation Logic

**Singleton Pattern:**
```
service_instance_name: "risk-monitor"
    ↓
postgres_schema: "risk"
redis_namespace: "risk"
```

**Multi-Instance Pattern:**
```
service_instance_name: "risk-monitor-LH"
    ↓
postgres_schema: "risk_monitor_lh"
redis_namespace: "risk_monitor:LH"
```

**Multi-Instance Pattern (Alpha):**
```
service_instance_name: "risk-monitor-Alpha"
    ↓
postgres_schema: "risk_monitor_alpha"
redis_namespace: "risk_monitor:Alpha"
```

### Schema Naming Rules

1. **Extract suffix** after service name hyphen
2. **PostgreSQL schema**: `{service_name}_{suffix}` (lowercase, underscores)
3. **Redis namespace**: `{service_name}:{suffix}` (preserve case, colon separator)
4. **Singleton**: Use service_name without suffix transformations

## Changes

### 1. AdapterConfig Enhancement

**File:** `src/risk_data_adapter/config.py`

**New Fields:**
```python
class AdapterConfig(BaseModel):
    # Service Identity (NEW)
    service_name: str = Field(default="risk-monitor")
    service_instance_name: str = Field(default="")
    environment: str = Field(default="development")

    # Existing fields
    postgres_url: str
    redis_url: str

    # Auto-derived fields (NEW)
    postgres_schema: str | None = None
    redis_namespace: str | None = None
```

**Key Features:**
- `service_instance_name` defaults to empty string → triggers auto-derivation from `service_name`
- `postgres_schema` and `redis_namespace` can be explicitly set to override derivation
- Backward compatible: existing code continues to work with defaults

### 2. Derivation Methods

**PostgreSQL Schema Derivation:**
```python
def _derive_schema_name(self, service_name: str, instance_name: str) -> str:
    """Derive PostgreSQL schema name from service instance name.

    Examples:
    - risk-monitor → "risk"
    - risk-monitor-LH → "risk_monitor_lh"
    - risk-monitor-Alpha → "risk_monitor_alpha"
    """
```

**Redis Namespace Derivation:**
```python
def _derive_redis_namespace(self, service_name: str, instance_name: str) -> str:
    """Derive Redis namespace from service instance name.

    Examples:
    - risk-monitor → "risk"
    - risk-monitor-LH → "risk_monitor:LH"
    - risk-monitor-Alpha → "risk_monitor:Alpha"
    """
```

**Automatic Hook:**
```python
def model_post_init(self, __context: Any) -> None:
    """Auto-derive schema and namespace after model initialization."""
```

### 3. Comprehensive Testing

**File:** `tests/test_multi_instance_derivation.py` (NEW)

**Test Coverage (17 tests, all passing):**

**TestSingletonDerivation (4 tests):**
- Singleton instance derives "risk" schema
- Singleton instance derives "risk" namespace
- Explicit instance name "risk-monitor" behaves as singleton
- Empty service_instance_name triggers auto-derivation from service_name

**TestMultiInstanceDerivation (5 tests):**
- Multi-instance "risk-monitor-LH" derives correct schema/namespace
- Multi-instance "risk-monitor-Alpha" derives correct schema/namespace
- Hyphenated suffix handling (underscores in schema, preserved in namespace)
- Case preservation in Redis namespace
- Lowercase normalization in PostgreSQL schema

**TestExplicitOverrides (3 tests):**
- Explicit postgres_schema overrides derivation
- Explicit redis_namespace overrides derivation
- Both explicit values override derivation

**TestInstanceNameAutoDerivation (3 tests):**
- Empty service_instance_name defaults to service_name
- Service identity properly set in all cases
- Configuration values accessible after initialization

**TestEdgeCases (2 tests):**
- Complex instance names with multiple hyphens
- Validation of derivation consistency

## Integration Points

### 1. risk-monitor-py Integration

**Before (TSE-0001.4.4):**
```python
adapter_config = AdapterConfig(
    postgres_url=settings.postgres_url,
    redis_url=settings.redis_url,
)
```

**After (TSE-0001.12.0):**
```python
adapter_config = AdapterConfig(
    service_name=settings.service_name,
    service_instance_name=settings.service_instance_name,
    environment=settings.environment,
    postgres_url=settings.postgres_url,
    redis_url=settings.redis_url,
)
# Automatically derives:
# - postgres_schema from instance name
# - redis_namespace from instance name
```

### 2. PostgreSQL Schema Isolation

**Singleton Deployment:**
- Schema: `risk`
- Tables: `risk.metrics`, `risk.alerts`, `risk.limits`, `risk.position_snapshots`

**Multi-Instance Deployment (LH):**
- Schema: `risk_monitor_lh`
- Tables: `risk_monitor_lh.metrics`, `risk_monitor_lh.alerts`, etc.

**Multi-Instance Deployment (Alpha):**
- Schema: `risk_monitor_alpha`
- Tables: `risk_monitor_alpha.metrics`, `risk_monitor_alpha.alerts`, etc.

### 3. Redis Namespace Isolation

**Singleton:**
- Keys: `risk:*`
- Examples: `risk:alert:123`, `risk:position:BTC-USD`

**Multi-Instance (LH):**
- Keys: `risk_monitor:LH:*`
- Examples: `risk_monitor:LH:alert:123`, `risk_monitor:LH:position:BTC-USD`

**Multi-Instance (Alpha):**
- Keys: `risk_monitor:Alpha:*`
- Examples: `risk_monitor:Alpha:alert:123`, `risk_monitor:Alpha:position:BTC-USD`

## Testing Results

**Test Execution:**
```bash
pytest tests/test_multi_instance_derivation.py -v
```

**Results:**
```
TestSingletonDerivation::test_singleton_instance_derives_risk_schema PASSED
TestSingletonDerivation::test_singleton_instance_derives_risk_namespace PASSED
TestSingletonDerivation::test_explicit_instance_name_risk_monitor PASSED
TestSingletonDerivation::test_empty_instance_name_derives_from_service_name PASSED
TestMultiInstanceDerivation::test_multi_instance_lh_derivation PASSED
TestMultiInstanceDerivation::test_multi_instance_alpha_derivation PASSED
TestMultiInstanceDerivation::test_hyphenated_suffix_handling PASSED
TestMultiInstanceDerivation::test_case_preservation_in_redis_namespace PASSED
TestMultiInstanceDerivation::test_lowercase_normalization_in_postgres_schema PASSED
TestExplicitOverrides::test_explicit_postgres_schema_override PASSED
TestExplicitOverrides::test_explicit_redis_namespace_override PASSED
TestExplicitOverrides::test_both_explicit_overrides PASSED
TestInstanceNameAutoDerivation::test_empty_instance_name_defaults_to_service_name PASSED
TestInstanceNameAutoDerivation::test_service_identity_properly_set PASSED
TestInstanceNameAutoDerivation::test_config_values_accessible PASSED
TestEdgeCases::test_complex_instance_name_multiple_hyphens PASSED
TestEdgeCases::test_derivation_consistency PASSED

======================== 17 passed in 0.23s ========================
```

**Coverage:** Complete coverage of all derivation scenarios

## Backward Compatibility

✅ **100% Backward Compatible**

**Existing Code (No Changes Required):**
```python
# This still works exactly as before
config = AdapterConfig(
    postgres_url="postgresql://...",
    redis_url="redis://..."
)
# Automatically derives singleton pattern:
# - service_name = "risk-monitor"
# - service_instance_name = "risk-monitor"
# - postgres_schema = "risk"
# - redis_namespace = "risk"
```

**Migration Path:**
- No breaking changes
- Existing deployments continue to work
- New fields have sensible defaults
- Auto-derivation provides singleton behavior by default

## BDD Acceptance Criteria

✅ **Singleton Deployment**: risk-monitor → schema='risk', namespace='risk'
✅ **Multi-Instance Deployment**: risk-monitor-LH → schema='risk_monitor_lh', namespace='risk_monitor:LH'
✅ **Automatic Derivation**: Schemas and namespaces auto-derived from instance names
✅ **Explicit Overrides**: Manual schema/namespace specification supported
✅ **Case Handling**: PostgreSQL lowercase, Redis case-preserved
✅ **Backward Compatible**: Existing code works without modification
✅ **Comprehensive Testing**: 17 tests validate all scenarios

## Files Modified

**Modified Files (2):**
1. `src/risk_data_adapter/config.py` (+106 lines)
   - Added service identity fields
   - Implemented derivation methods
   - Added model_post_init hook

2. `.gitignore` (+3 lines)
   - Added pytest cache exclusions

**New Files (1):**
3. `tests/test_multi_instance_derivation.py` (+295 lines)
   - 17 comprehensive test scenarios
   - BDD Given/When/Then format
   - Complete derivation validation

**Total Changes:** 3 files, +404 lines, -2 lines

## Dependencies

**Upstream:**
- TSE-0001.4.4: Risk Monitor Data Adapter Integration

**Downstream:**
- risk-monitor-py: Uses AdapterConfig with service identity
- orchestrator-docker: Deploys with SERVICE_INSTANCE_NAME env vars
- PostgreSQL: Requires schemas for each instance
- Redis: Uses namespaces for data isolation

## Future Work

**Multi-Instance Deployment Examples:**
```yaml
# docker-compose.yml
risk-monitor-LH:
  environment:
    - SERVICE_INSTANCE_NAME=risk-monitor-LH
  # Uses: schema=risk_monitor_lh, namespace=risk_monitor:LH

risk-monitor-Alpha:
  environment:
    - SERVICE_INSTANCE_NAME=risk-monitor-Alpha
  # Uses: schema=risk_monitor_alpha, namespace=risk_monitor:Alpha
```

**Schema Creation:**
```sql
-- Singleton
CREATE SCHEMA IF NOT EXISTS risk;

-- Multi-instance (LH)
CREATE SCHEMA IF NOT EXISTS risk_monitor_lh;

-- Multi-instance (Alpha)
CREATE SCHEMA IF NOT EXISTS risk_monitor_alpha;
```

## Pattern Consistency

This implementation matches the derivation pattern established in **audit-data-adapter-go**:

**Go Pattern (audit-data-adapter-go):**
- audit-correlator → schema="audit", namespace="audit"
- exchange-OKX → schema="exchange_okx", namespace="exchange:OKX"

**Python Pattern (risk-data-adapter-py):**
- risk-monitor → schema="risk", namespace="risk"
- risk-monitor-LH → schema="risk_monitor_lh", namespace="risk_monitor:LH"

**Consistency:**
- Both use hyphen as instance suffix separator
- Both use underscore in PostgreSQL schemas
- Both preserve case in Redis namespaces
- Both support singleton and multi-instance patterns

---

**Pull Request Checklist:**
- [x] Feature branch created from main
- [x] Multi-instance configuration implemented
- [x] Automatic derivation logic implemented
- [x] 17 comprehensive tests created (all passing)
- [x] Backward compatibility maintained
- [x] Clean Architecture preserved
- [x] Pattern matches audit-data-adapter-go
- [x] PR documentation created
- [x] Integration with risk-monitor-py validated
- [ ] Merged to main

**Created:** 2025-10-09
**Author:** Claude Code (TSE Trading Ecosystem Team)
**Epic:** TSE-0001 Foundation Services & Infrastructure
**Milestone:** TSE-0001.12.0 Multi-Instance Infrastructure Foundation
