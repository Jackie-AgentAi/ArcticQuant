"""
Pytest configuration and fixtures
"""

import pytest
import sys
from pathlib import Path

# Add backend to path for imports
backend_path = Path(__file__).parent.parent / "backend"
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest.fixture
def mock_config():
    """Mock configuration for testing"""
    return {
        "database": {
            "host": "localhost",
            "port": 5432,
            "name": "test_arcticquant",
            "user": "test",
            "password": "test",
        },
        "redis": {
            "host": "localhost",
            "port": 6379,
        },
    }


@pytest.fixture
def sample_stock_data():
    """Sample stock data for testing"""
    import pandas as pd
    from datetime import date, timedelta

    base_date = date.today()
    dates = pd.date_range(end=base_date, periods=60, freq="B")

    return pd.DataFrame(
        {
            "code": ["600000.SH"] * 60,
            "trade_date": dates,
            "open": [10.0 + i * 0.01 for i in range(60)],
            "high": [10.5 + i * 0.01 for i in range(60)],
            "low": [9.5 + i * 0.01 for i in range(60)],
            "close": [10.2 + i * 0.01 for i in range(60)],
            "volume": [1000000 + i * 1000 for i in range(60)],
        }
    )


@pytest.fixture
def sample_factor_data():
    """Sample factor data for testing"""
    return {
        "code": "600000.SH",
        "factors": {
            "value": {
                "pe_ratio": 6.5,
                "pb_ratio": 0.8,
                "ps_ratio": 1.2,
            },
            "growth": {
                "revenue_growth": 0.12,
                "profit_growth": 0.08,
            },
            "quality": {
                "roe": 0.12,
                "gross_margin": 0.35,
            },
            "momentum": {
                "return_1m": 0.03,
                "return_3m": 0.08,
            },
            "volatility": {
                "std_20d": 0.02,
                "beta": 1.1,
            },
            "technical": {
                "ma5": 11.20,
                "ma10": 11.10,
                "rsi": 65,
            },
        },
    }
