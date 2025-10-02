# Risk Data Adapter (Python)

**Component**: risk-data-adapter-py
**Domain**: Risk management, compliance, alerting
**Epic**: TSE-0001.7a (Risk Monitor Data Collection), TSE-0001.7b (Risk Monitor Alert Generation)
**Tech Stack**: Python, PostgreSQL, Redis
**Schema Namespace**: `risk`

## Purpose

The Risk Data Adapter provides data persistence services for the risk-monitor-py component, following Clean Architecture principles. It exposes domain-driven APIs for position aggregation, risk monitoring, and alert management while abstracting database implementation details.

## Architecture Compliance

**Clean Architecture**:
- Exposes business domain concepts, not database artifacts
- Provides risk-specific APIs tailored to monitoring and compliance needs
- Maintains complete separation from risk-monitor business logic
- Uses shared infrastructure with logical namespace isolation

**Domain Focus**:
- Position aggregation across multiple venues
- Real-time P&L calculations and mark-to-market
- Risk limit definitions and breach tracking
- Alert history and escalation workflows
- Performance metrics and compliance reporting

## Data Requirements

### Risk Monitoring
- **Position Tracking**: Real-time position aggregation from exchange APIs
- **Balance Monitoring**: Balance tracking from custodian APIs
- **Market Data Integration**: Real-time market data feed integration for P&L calculation
- **P&L Calculation**: Real-time profit and loss calculations with mark-to-market
- **Risk Limits**: Risk limit definitions and breach detection

### Alert Management
- **Alert Generation**: Real-time alert generation and notification system
- **Alert History**: Complete history of alerts and escalations
- **Compliance Reporting**: Performance metrics and regulatory compliance reports
- **Threshold Monitoring**: Position and P&L threshold monitoring
- **Escalation Workflows**: Alert escalation and notification workflows

### Storage Patterns
- **Redis**: Real-time positions, active alerts, calculation cache, P&L snapshots
- **PostgreSQL**: Risk limits configuration, alert history, compliance reports, audit trails

## API Design Principles

### Domain-Driven APIs
The adapter exposes risk management and compliance concepts, not database implementation:

**Good Examples**:
```python
aggregate_positions(venues) -> PositionSummary
calculate_real_time_pnl(positions, market_data) -> PnLCalculation
monitor_risk_limits(positions) -> RiskStatus
generate_alert(breach) -> AlertID
track_compliance_metrics(period) -> ComplianceReport
```

**Avoid Database Artifacts**:
```python
# Don't expose these
get_position_table() -> List[PositionRow]
update_alert_record(id, fields) -> bool
query_compliance_history(sql) -> ResultSet
```

## Technology Standards

### Database Conventions
- **PostgreSQL**: snake_case for tables, columns, functions
- **Redis**: kebab-case with `risk:` namespace prefix
- **Python**: snake_case for all functions and variables

### Performance Requirements
- **Real-time Monitoring**: Sub-second position and P&L updates
- **Alert Generation**: Immediate alert generation on limit breaches
- **Data Collection**: Efficient API polling from production endpoints
- **Compliance Reporting**: Fast generation of regulatory compliance reports

## Integration Points

### Serves
- **Primary**: risk-monitor-py
- **Monitoring**: Monitors all trading activities across the ecosystem

### Dependencies
- **Shared Infrastructure**: Single PostgreSQL + Redis instances
- **Protocol Buffers**: Via protobuf-schemas for risk and compliance definitions
- **Service Discovery**: Via orchestrator-docker configuration
- **Production APIs**: Accesses production APIs from all trading services

## Production API Integration

### Data Sources
- **Exchange APIs**: Position and balance data from exchange-simulator-go
- **Custodian APIs**: Asset custody and settlement data from custodian-simulator-go
- **Market Data APIs**: Real-time price feeds from market-data-simulator-go
- **Trading APIs**: Strategy and execution data from trading-system-engine-py

### API Client Features
- **Resilience Patterns**: Circuit breakers and retry logic
- **Data Validation**: Comprehensive data validation and error handling
- **Rate Limiting**: Respect API rate limits and quotas
- **Health Monitoring**: Monitor API health and availability

## Risk Management Features

### Position Monitoring
- **Multi-Venue Aggregation**: Aggregate positions across all venues
- **Real-time Updates**: Continuous position tracking and updates
- **Asset Class Support**: BTC, ETH, USD, USDT position tracking
- **Cross-Venue Netting**: Net positions across multiple venues

### Limit Monitoring
- **Position Limits**: Maximum position size limits per asset
- **P&L Limits**: Daily and total P&L limit monitoring
- **Concentration Limits**: Asset concentration risk monitoring
- **Custom Thresholds**: Configurable risk thresholds and limits

## Development Status

**Repository**: Active (Repository Created)
**Branch**: feature/TSE-0003.0-data-adapter-foundation
**Epic Progress**: TSE-0001.7a (Risk Monitor Data Collection) - Not Started

## Next Steps

1. **Component Configuration**: Add `.claude/` configuration for risk-specific patterns
2. **Schema Design**: Design risk schema in `risk` PostgreSQL namespace
3. **API Definition**: Define position aggregation and risk monitoring APIs
4. **Implementation**: Implement adapter with comprehensive testing
5. **Integration**: Connect with risk-monitor-py component

## Configuration Management

- **Shared Configuration**: project-plan/.claude/ for global architecture patterns
- **Component Configuration**: .claude/ directory for risk-specific settings (to be created)
- **Database Schema**: `risk` namespace with real-time monitoring optimization

---

**Epic Context**: TSE-0001 Foundation Services & Infrastructure
**Last Updated**: 2025-09-18
**Architecture**: Clean Architecture with domain-driven data persistence