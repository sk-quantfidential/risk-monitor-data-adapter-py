"""Risk Data Adapter - Clean architecture persistence for risk monitoring."""

from risk_data_adapter.config import AdapterConfig
from risk_data_adapter.factory import RiskDataAdapter, create_adapter

__version__ = "0.1.0"
__all__ = ["AdapterConfig", "RiskDataAdapter", "create_adapter"]
