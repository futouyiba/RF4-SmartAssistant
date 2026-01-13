"""Data models for catch records."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any


@dataclass
class CatchRecord:
    """Record of a single catch.
    
    Attributes:
        timestamp: When the catch occurred
        session_id: Session this catch belongs to
        game_time: In-game time
        map_name: Map/location name
        coordinates: Fishing spot coordinates
        fish_name: Name of the fish
        fish_weight: Weight in grams
        fish_tagged: Whether fish had a tag
        temperature: Water/air temperature
        weather_condition: Weather icon type
        weather_description: Weather text description
        fishing_type: Type of fishing (bottom/spin/float)
        bait_info: Bait used
        clip_distance: Clip distance for bottom fishing
        float_depth: Float depth setting
        action: What was done (kept/released)
        fight_duration: Time spent fighting the fish
        broken: Whether line broke
    """
    timestamp: datetime = field(default_factory=datetime.now)
    session_id: str = ""
    game_time: str = ""
    map_name: str = ""
    coordinates: str = ""
    fish_name: str = ""
    fish_weight: int = 0
    fish_tagged: bool = False
    temperature: float = 0.0
    weather_condition: str = ""
    weather_description: str = ""
    fishing_type: str = ""
    bait_info: str = ""
    clip_distance: Optional[int] = None
    float_depth: Optional[float] = None
    action: str = ""
    fight_duration: float = 0.0
    broken: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary.
        
        Returns:
            Dictionary representation
        """
        return {
            "timestamp": self.timestamp.isoformat(),
            "session_id": self.session_id,
            "game_time": self.game_time,
            "map_name": self.map_name,
            "coordinates": self.coordinates,
            "fish_name": self.fish_name,
            "fish_weight": self.fish_weight,
            "fish_tagged": self.fish_tagged,
            "temperature": self.temperature,
            "weather_condition": self.weather_condition,
            "weather_description": self.weather_description,
            "fishing_type": self.fishing_type,
            "bait_info": self.bait_info,
            "clip_distance": self.clip_distance,
            "float_depth": self.float_depth,
            "action": self.action,
            "fight_duration": self.fight_duration,
            "broken": self.broken,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CatchRecord":
        """Create from dictionary.
        
        Args:
            data: Dictionary with catch data
            
        Returns:
            CatchRecord instance
        """
        # Handle timestamp
        timestamp = data.get("timestamp")
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        elif timestamp is None:
            timestamp = datetime.now()
        
        return cls(
            timestamp=timestamp,
            session_id=data.get("session_id", ""),
            game_time=data.get("game_time", ""),
            map_name=data.get("map_name", ""),
            coordinates=data.get("coordinates", ""),
            fish_name=data.get("fish_name", ""),
            fish_weight=data.get("fish_weight", 0),
            fish_tagged=data.get("fish_tagged", False),
            temperature=data.get("temperature", 0.0),
            weather_condition=data.get("weather_condition", ""),
            weather_description=data.get("weather_description", ""),
            fishing_type=data.get("fishing_type", ""),
            bait_info=data.get("bait_info", ""),
            clip_distance=data.get("clip_distance"),
            float_depth=data.get("float_depth"),
            action=data.get("action", ""),
            fight_duration=data.get("fight_duration", 0.0),
            broken=data.get("broken", False),
        )
