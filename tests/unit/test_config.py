"""Unit tests for config module."""

import pytest
import tempfile
from pathlib import Path

from rf4_assistant.config.manager import (
    ConfigManager,
    AppConfig,
    BotSettings,
    OCRSettings,
    get_config,
    get_setting,
)


class TestAppConfig:
    """Tests for AppConfig class."""
    
    def test_default_values(self):
        config = AppConfig()
        
        assert config.profile_name == "default"
        assert config.bot.cast_power == 100
        assert config.ocr.use_gpu is False
        assert config.data.auto_save is True
    
    def test_to_dict(self):
        config = AppConfig()
        data = config.to_dict()
        
        assert data["profile_name"] == "default"
        assert "bot" in data
        assert data["bot"]["cast_power"] == 100
    
    def test_from_dict(self):
        data = {
            "profile_name": "custom",
            "bot": {"cast_power": 80},
            "ocr": {"use_gpu": True},
        }
        
        config = AppConfig.from_dict(data)
        
        assert config.profile_name == "custom"
        assert config.bot.cast_power == 80
        assert config.ocr.use_gpu is True
        # Defaults for missing values
        assert config.data.auto_save is True


class TestConfigManager:
    """Tests for ConfigManager class."""
    
    @pytest.fixture
    def temp_config_dir(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)
    
    @pytest.fixture
    def manager(self, temp_config_dir):
        return ConfigManager(config_dir=temp_config_dir)
    
    def test_initialization(self, manager, temp_config_dir):
        assert manager.config_dir == temp_config_dir
        assert isinstance(manager.config, AppConfig)
    
    def test_get_set(self, manager):
        # Get
        assert manager.get("bot.cast_power") == 100
        assert manager.get("nonexistent", "default") == "default"
        
        # Set
        manager.set("bot.cast_power", 80)
        assert manager.get("bot.cast_power") == 80
    
    def test_save_and_load_profile(self, manager):
        # Modify config
        manager.config.bot.cast_power = 75
        
        # Save profile
        result = manager.save_profile("test_profile")
        assert result is True
        
        # List profiles
        profiles = manager.list_profiles()
        assert "test_profile" in profiles
        
        # Reset and load
        manager.config.bot.cast_power = 100
        result = manager.load_profile("test_profile")
        
        assert result is True
        assert manager.config.bot.cast_power == 75
    
    def test_save_user_config(self, manager, temp_config_dir):
        manager.config.display.theme = "green"
        
        result = manager.save_user_config()
        assert result is True
        
        # Verify file exists
        user_config = temp_config_dir / "user.yaml"
        assert user_config.exists()


class TestGlobalConfig:
    """Tests for global config functions."""
    
    def test_get_config(self):
        config = get_config()
        assert isinstance(config, ConfigManager)
    
    def test_get_setting(self):
        value = get_setting("bot.cast_power")
        assert value == 100
        
        value = get_setting("nonexistent", "fallback")
        assert value == "fallback"
