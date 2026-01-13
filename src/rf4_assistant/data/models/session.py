"""Data models for session records."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any
import uuid


@dataclass
class SessionRecord:
    """Record of a fishing session.
    
    Attributes:
        id: Unique session identifier
        profile_name: Name of the profile used
        start_time: When the session started
        end_time: When the session ended
        total_casts: Total number of casts
        total_bites: Total number of bites
        total_landed: Total number of fish landed
        total_kept: Total number of fish kept
        total_released: Total number of fish released
        total_broken: Total number of broken lines
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    profile_name: str = "default"
    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    total_casts: int = 0
    total_bites: int = 0
    total_landed: int = 0
    total_kept: int = 0
    total_released: int = 0
    total_broken: int = 0
    
    @property
    def duration_seconds(self) -> Optional[float]:
        """Get session duration in seconds.
        
        Returns:
            Duration in seconds, or None if not ended
        """
        if self.start_time is None:
            return None
        
        end = self.end_time or datetime.now()
        return (end - self.start_time).total_seconds()
    
    @property
    def bite_rate(self) -> float:
        """Calculate bite rate.
        
        Returns:
            Ratio of bites to casts
        """
        return self.total_bites / self.total_casts if self.total_casts > 0 else 0
    
    @property
    def landing_rate(self) -> float:
        """Calculate landing rate.
        
        Returns:
            Ratio of landed fish to bites
        """
        return self.total_landed / self.total_bites if self.total_bites > 0 else 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary.
        
        Returns:
            Dictionary representation
        """
        return {
            "id": self.id,
            "profile_name": self.profile_name,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "total_casts": self.total_casts,
            "total_bites": self.total_bites,
            "total_landed": self.total_landed,
            "total_kept": self.total_kept,
            "total_released": self.total_released,
            "total_broken": self.total_broken,
            "duration_seconds": self.duration_seconds,
            "bite_rate": self.bite_rate,
            "landing_rate": self.landing_rate,
        }
