"""Session Management Module.

This module handles fishing session lifecycle and statistics.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
import uuid


@dataclass
class Session:
    """Represents a fishing session.
    
    A session tracks all fishing activity from start to end,
    including catches, statistics, and metadata.
    
    Attributes:
        id: Unique session identifier
        profile_name: Name of the profile used
        start_time: When the session started
        end_time: When the session ended
        catches: List of catches during this session
    """
    
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    profile_name: str = "default"
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    catches: List = field(default_factory=list)
    _active: bool = False
    
    def start(self) -> None:
        """Start the session."""
        self.start_time = datetime.now()
        self._active = True
    
    def end(self) -> None:
        """End the session."""
        self.end_time = datetime.now()
        self._active = False
    
    @property
    def is_active(self) -> bool:
        """Check if session is active."""
        return self._active
    
    @property
    def duration(self) -> Optional[float]:
        """Get session duration in seconds."""
        if self.start_time is None:
            return None
        
        end = self.end_time or datetime.now()
        return (end - self.start_time).total_seconds()
    
    def add_catch(self, catch_record) -> None:
        """Add a catch record to this session.
        
        Args:
            catch_record: The catch record to add
        """
        self.catches.append(catch_record)
    
    def get_summary(self) -> dict:
        """Get a summary of the session.
        
        Returns:
            Dictionary with session summary
        """
        return {
            "id": self.id,
            "profile": self.profile_name,
            "duration": self.duration,
            "total_catches": len(self.catches),
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
        }
