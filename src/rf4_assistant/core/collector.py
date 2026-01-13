"""Data Collector Module.

This module handles automatic data collection during fishing,
integrating OCR and data storage.
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from loguru import logger

from rf4_assistant.data.models.catch import CatchRecord
from rf4_assistant.data.storage.sqlite import SQLiteStorage


class DataCollector:
    """Collects fishing data during bot operation.
    
    This class coordinates:
    - OCR for screen data extraction
    - Data parsing and validation
    - Storage to database
    
    Attributes:
        storage: Data storage backend
        current_catch: Partially collected catch data
    """
    
    def __init__(self, storage: Optional[SQLiteStorage] = None):
        """Initialize the data collector.
        
        Args:
            storage: Storage backend. Creates default SQLiteStorage if None.
        """
        self.storage = storage or SQLiteStorage()
        self.current_catch: Optional[Dict] = None
        self._ocr_enabled = True
        logger.info("DataCollector initialized with SQLite storage")
    
    def collect_on_event(self, event_type: str, context: Dict[str, Any]) -> None:
        """Collect data based on game events.
        
        Args:
            event_type: Type of event that triggered collection
            context: Additional context for the event
        """
        logger.debug(f"Collecting data for event: {event_type}")
        
        if event_type == "ON_FISH_HOOKED":
            # Start collecting environment data
            self._collect_environment()
            
        elif event_type == "ON_FISH_LANDED":
            # Collect fish data
            self._collect_fish_info()
            
            # Complete the record
            self._save_current_record(context)
    
    def _collect_environment(self) -> None:
        """Collect environment data (time, weather, temp).
        
        TODO: Integrate with OCR service
        """
        logger.debug("Collecting environment data...")
        
        self.current_catch = {
            "timestamp": datetime.now(),
            "game_time": "14:30",  # TODO: OCR
            "temperature": 18.5,    # TODO: OCR
            "weather_condition": "cloudy",  # TODO: Template matching
            "weather_description": "NE 3.2 m/s",  # TODO: OCR
        }
    
    def _collect_fish_info(self) -> None:
        """Collect fish information (name, weight, bait).
        
        TODO: Integrate with OCR service
        """
        logger.debug("Collecting fish info...")
        
        if self.current_catch is None:
            self.current_catch = {"timestamp": datetime.now()}
        
        # TODO: Implement actual OCR
        self.current_catch.update({
            "fish_name": "Common Carp",  # TODO: OCR
            "fish_weight": 1234,          # TODO: OCR
            "bait_info": "Corn",          # TODO: OCR
            "map_name": "Old Burg",       # TODO: OCR
        })
    
    def _save_current_record(self, context: Dict[str, Any]) -> None:
        """Save the current catch record to storage.
        
        Args:
            context: Additional context (session_id, etc.)
        """
        if self.current_catch is None:
            logger.warning("No catch data to save")
            return
        
        # Add context
        self.current_catch["session_id"] = context.get("session_id", "")
        self.current_catch["action"] = context.get("action", "kept")
        
        # Create record
        record = CatchRecord.from_dict(self.current_catch)
        
        # Save to database
        try:
            catch_id = self.storage.add_catch(record)
            logger.info(f"Recorded catch #{catch_id}: {record.fish_name} ({record.fish_weight}g)")
        except Exception as e:
            logger.error(f"Failed to save catch: {e}")
        
        # Reset for next catch
        self.current_catch = None
    
    def get_session_records(self, session_id: str) -> List[CatchRecord]:
        """Get all records for a session.
        
        Args:
            session_id: Session ID to query
            
        Returns:
            List of CatchRecord objects
        """
        return self.storage.get_session_catches(session_id)
    
    def get_recent_catches(self, limit: int = 10) -> List[CatchRecord]:
        """Get most recent catches.
        
        Args:
            limit: Maximum number of catches
            
        Returns:
            List of CatchRecord objects
        """
        return self.storage.get_recent_catches(limit)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics.
        
        Returns:
            Dictionary with statistics
        """
        return self.storage.get_statistics()
    
    def get_fish_statistics(self, fish_name: str) -> Dict[str, Any]:
        """Get statistics for a specific fish.
        
        Args:
            fish_name: Name of the fish
            
        Returns:
            Dictionary with fish statistics
        """
        return self.storage.get_fish_statistics(fish_name)
