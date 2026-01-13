"""Configuration Management Module.

Provides configuration loading, saving, and merging functionality.
"""

import os
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field, asdict
from loguru import logger

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False
    logger.warning("PyYAML not installed, using JSON fallback")
    import json


@dataclass
class BotSettings:
    """Bot-related settings."""
    cast_power: int = 100
    retrieval_timeout: int = 60
    bite_window: int = 120
    auto_friction_brake: bool = False
    coffee: bool = False
    refill: bool = False
    tag_only: bool = False
    click_lock: bool = False


@dataclass
class OCRSettings:
    """OCR-related settings."""
    language: str = "en"
    use_gpu: bool = False
    confidence_threshold: float = 0.5


@dataclass
class DataSettings:
    """Data storage settings."""
    auto_save: bool = True
    database_path: str = "data/databases/catches.db"


@dataclass
class DisplaySettings:
    """Display/UI settings."""
    theme: str = "blue"
    appearance_mode: str = "dark"
    font_size: int = 14


@dataclass
class AppConfig:
    """Complete application configuration."""
    profile_name: str = "default"
    bot: BotSettings = field(default_factory=BotSettings)
    ocr: OCRSettings = field(default_factory=OCRSettings)
    data: DataSettings = field(default_factory=DataSettings)
    display: DisplaySettings = field(default_factory=DisplaySettings)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary."""
        return {
            "profile_name": self.profile_name,
            "bot": asdict(self.bot),
            "ocr": asdict(self.ocr),
            "data": asdict(self.data),
            "display": asdict(self.display),
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AppConfig":
        """Create config from dictionary."""
        return cls(
            profile_name=data.get("profile_name", "default"),
            bot=BotSettings(**data.get("bot", {})),
            ocr=OCRSettings(**data.get("ocr", {})),
            data=DataSettings(**data.get("data", {})),
            display=DisplaySettings(**data.get("display", {})),
        )


class ConfigManager:
    """Configuration manager.
    
    Handles loading, saving, and merging configuration from multiple sources:
    1. Default config (built-in)
    2. User config (config/user.yaml)
    3. Profile config (config/profiles/<name>.yaml)
    4. Runtime overrides
    
    Attributes:
        config: Current active configuration
        config_dir: Directory containing config files
    """
    
    def __init__(self, config_dir: Optional[Path] = None):
        """Initialize config manager.
        
        Args:
            config_dir: Config directory path
        """
        if config_dir is None:
            config_dir = Path(__file__).parents[2] / "config"
        
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        self._profiles_dir = self.config_dir / "profiles"
        self._profiles_dir.mkdir(exist_ok=True)
        
        self.config = AppConfig()
        
        # Load user config if exists
        self._load_user_config()
    
    def _load_user_config(self) -> None:
        """Load user configuration file."""
        user_config_path = self.config_dir / "user.yaml"
        
        if user_config_path.exists():
            try:
                data = self._load_file(user_config_path)
                self.config = AppConfig.from_dict(data)
                logger.info(f"Loaded user config from {user_config_path}")
            except Exception as e:
                logger.error(f"Failed to load user config: {e}")
    
    def load_profile(self, profile_name: str) -> bool:
        """Load a profile configuration.
        
        Args:
            profile_name: Name of profile to load
            
        Returns:
            True if profile loaded successfully
        """
        profile_path = self._profiles_dir / f"{profile_name}.yaml"
        
        if not profile_path.exists():
            logger.warning(f"Profile not found: {profile_name}")
            return False
        
        try:
            data = self._load_file(profile_path)
            # Merge with current config
            self._merge_config(data)
            self.config.profile_name = profile_name
            logger.info(f"Loaded profile: {profile_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to load profile: {e}")
            return False
    
    def save_profile(self, profile_name: str) -> bool:
        """Save current config as a profile.
        
        Args:
            profile_name: Name for the profile
            
        Returns:
            True if saved successfully
        """
        profile_path = self._profiles_dir / f"{profile_name}.yaml"
        
        try:
            self.config.profile_name = profile_name
            self._save_file(profile_path, self.config.to_dict())
            logger.info(f"Saved profile: {profile_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to save profile: {e}")
            return False
    
    def save_user_config(self) -> bool:
        """Save current config as user config.
        
        Returns:
            True if saved successfully
        """
        user_config_path = self.config_dir / "user.yaml"
        
        try:
            self._save_file(user_config_path, self.config.to_dict())
            logger.info("Saved user config")
            return True
        except Exception as e:
            logger.error(f"Failed to save user config: {e}")
            return False
    
    def list_profiles(self) -> list:
        """List available profiles.
        
        Returns:
            List of profile names
        """
        profiles = []
        for f in self._profiles_dir.glob("*.yaml"):
            profiles.append(f.stem)
        return sorted(profiles)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a config value by dot-notation key.
        
        Args:
            key: Config key (e.g., "bot.cast_power")
            default: Default value if not found
            
        Returns:
            Config value
        """
        parts = key.split(".")
        obj = self.config
        
        for part in parts:
            if hasattr(obj, part):
                obj = getattr(obj, part)
            else:
                return default
        
        return obj
    
    def set(self, key: str, value: Any) -> None:
        """Set a config value by dot-notation key.
        
        Args:
            key: Config key (e.g., "bot.cast_power")
            value: Value to set
        """
        parts = key.split(".")
        obj = self.config
        
        # Navigate to parent
        for part in parts[:-1]:
            if hasattr(obj, part):
                obj = getattr(obj, part)
            else:
                logger.warning(f"Config key not found: {key}")
                return
        
        # Set value
        final_key = parts[-1]
        if hasattr(obj, final_key):
            setattr(obj, final_key, value)
        else:
            logger.warning(f"Config key not found: {key}")
    
    def _merge_config(self, data: Dict[str, Any]) -> None:
        """Merge dictionary data into current config."""
        for section, values in data.items():
            if section == "profile_name":
                continue
            if hasattr(self.config, section) and isinstance(values, dict):
                section_obj = getattr(self.config, section)
                for key, value in values.items():
                    if hasattr(section_obj, key):
                        setattr(section_obj, key, value)
    
    def _load_file(self, path: Path) -> Dict[str, Any]:
        """Load config from file."""
        with open(path, "r", encoding="utf-8") as f:
            if HAS_YAML:
                return yaml.safe_load(f) or {}
            else:
                return json.load(f)
    
    def _save_file(self, path: Path, data: Dict[str, Any]) -> None:
        """Save config to file."""
        with open(path, "w", encoding="utf-8") as f:
            if HAS_YAML:
                yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
            else:
                json.dump(data, f, indent=2, ensure_ascii=False)


# Global config instance
_config_manager: Optional[ConfigManager] = None


def get_config() -> ConfigManager:
    """Get global config manager instance.
    
    Returns:
        ConfigManager instance
    """
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager


def get_setting(key: str, default: Any = None) -> Any:
    """Get a config setting.
    
    Args:
        key: Dot-notation config key
        default: Default value
        
    Returns:
        Config value
    """
    return get_config().get(key, default)
