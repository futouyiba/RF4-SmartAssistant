"""Pytest configuration and fixtures."""

import pytest
import sys
from pathlib import Path

# Add src to path for imports
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))


@pytest.fixture
def sample_catch_data():
    """Sample catch data for testing."""
    return {
        "fish_name": "Common Carp",
        "fish_weight": 1234,
        "bait_info": "Corn",
        "map_name": "Old Burg",
        "game_time": "14:30",
        "temperature": 18.5,
    }


@pytest.fixture
def bot_config():
    """Sample bot configuration."""
    from rf4_assistant.core.bot import BotConfig
    return BotConfig(
        profile="test_profile",
        collect_data=True,
        cast_power=95
    )
