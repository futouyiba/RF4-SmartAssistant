"""Unit tests for the core bot module."""

import pytest
from rf4_assistant.core.bot import FishingBot, BotConfig, BotStats
from rf4_assistant.core.session import Session


class TestBotConfig:
    """Tests for BotConfig dataclass."""
    
    def test_default_values(self):
        """Test default configuration values."""
        config = BotConfig()
        
        assert config.profile == "default"
        assert config.collect_data is True
        assert config.cast_power == 100
        assert config.auto_friction_brake is False
    
    def test_custom_values(self):
        """Test custom configuration values."""
        config = BotConfig(
            profile="my_profile",
            cast_power=95,
            auto_friction_brake=True
        )
        
        assert config.profile == "my_profile"
        assert config.cast_power == 95
        assert config.auto_friction_brake is True


class TestBotStats:
    """Tests for BotStats dataclass."""
    
    def test_initial_values(self):
        """Test initial statistics values."""
        stats = BotStats()
        
        assert stats.casts == 0
        assert stats.bites == 0
        assert stats.landed == 0
    
    def test_bite_rate_zero_casts(self):
        """Test bite rate with zero casts."""
        stats = BotStats()
        assert stats.bite_rate == 0
    
    def test_bite_rate_calculation(self):
        """Test bite rate calculation."""
        stats = BotStats(casts=10, bites=8)
        assert stats.bite_rate == 0.8
    
    def test_landing_rate_calculation(self):
        """Test landing rate calculation."""
        stats = BotStats(bites=10, landed=7)
        assert stats.landing_rate == 0.7


class TestSession:
    """Tests for Session class."""
    
    def test_session_creation(self):
        """Test session creation."""
        session = Session()
        
        assert session.id is not None
        assert len(session.id) == 8
        assert session.profile_name == "default"
        assert session.is_active is False
    
    def test_session_start_end(self):
        """Test session start and end."""
        session = Session()
        
        session.start()
        assert session.is_active is True
        assert session.start_time is not None
        
        session.end()
        assert session.is_active is False
        assert session.end_time is not None
    
    def test_session_duration(self):
        """Test session duration calculation."""
        session = Session()
        
        assert session.duration is None
        
        session.start()
        import time
        time.sleep(0.1)
        
        assert session.duration > 0
    
    def test_session_summary(self):
        """Test session summary generation."""
        session = Session(profile_name="test_profile")
        session.start()
        
        summary = session.get_summary()
        
        assert summary["id"] == session.id
        assert summary["profile"] == "test_profile"
        assert summary["total_catches"] == 0


class TestFishingBot:
    """Tests for FishingBot class."""
    
    def test_bot_initialization(self):
        """Test bot initialization."""
        bot = FishingBot(profile="test", collect_data=False)
        
        assert bot.config.profile == "test"
        assert bot.config.collect_data is False
        assert bot.running is False
        assert bot.collector is None
    
    def test_bot_with_collector(self):
        """Test bot with data collection enabled."""
        bot = FishingBot(collect_data=True)
        
        assert bot.collector is not None
    
    def test_bot_stop(self):
        """Test bot stop functionality."""
        bot = FishingBot()
        bot.session.start()
        bot.running = True
        
        bot.stop()
        
        assert bot.running is False
        assert bot.session.is_active is False
