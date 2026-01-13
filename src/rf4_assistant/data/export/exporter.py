"""Data Export Module.

Provides data export functionality in various formats.
"""

import csv
import json
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict, Any
from loguru import logger

from rf4_assistant.data.storage.sqlite import SQLiteStorage
from rf4_assistant.data.models.catch import CatchRecord
from rf4_assistant.data.models.session import SessionRecord


class DataExporter:
    """Data exporter for fishing data.
    
    Supports exporting to:
    - CSV (catches and sessions)
    - JSON (full export)
    
    Attributes:
        storage: Data storage backend
    """
    
    def __init__(self, storage: Optional[SQLiteStorage] = None):
        """Initialize exporter.
        
        Args:
            storage: Storage backend
        """
        self.storage = storage or SQLiteStorage()
    
    def export_catches_csv(
        self,
        output_path: str,
        session_id: Optional[str] = None,
        limit: int = 10000
    ) -> int:
        """Export catches to CSV file.
        
        Args:
            output_path: Path to output CSV file
            session_id: Filter by session ID (optional)
            limit: Maximum records to export
            
        Returns:
            Number of records exported
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Get catches
        if session_id:
            catches = self.storage.get_session_catches(session_id)
        else:
            catches = self.storage.get_recent_catches(limit=limit)
        
        if not catches:
            logger.warning("No catches to export")
            return 0
        
        # Define columns
        columns = [
            "timestamp",
            "session_id",
            "fish_name",
            "fish_weight",
            "map_name",
            "coordinates",
            "game_time",
            "temperature",
            "weather_condition",
            "weather_description",
            "bait_info",
            "fishing_type",
            "action",
            "fight_duration",
        ]
        
        # Write CSV
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
            writer.writeheader()
            
            for catch in catches:
                row = catch.to_dict()
                # Format timestamp
                if isinstance(row.get("timestamp"), datetime):
                    row["timestamp"] = row["timestamp"].isoformat()
                writer.writerow(row)
        
        logger.info(f"Exported {len(catches)} catches to {output_path}")
        return len(catches)
    
    def export_sessions_csv(
        self,
        output_path: str,
        limit: int = 100
    ) -> int:
        """Export sessions to CSV file.
        
        Args:
            output_path: Path to output CSV file
            limit: Maximum records to export
            
        Returns:
            Number of records exported
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        sessions = self.storage.get_recent_sessions(limit=limit)
        
        if not sessions:
            logger.warning("No sessions to export")
            return 0
        
        columns = [
            "id",
            "profile_name",
            "start_time",
            "end_time",
            "duration_seconds",
            "total_casts",
            "total_bites",
            "total_landed",
            "total_kept",
            "total_released",
            "total_broken",
            "bite_rate",
            "landing_rate",
        ]
        
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
            writer.writeheader()
            
            for session in sessions:
                row = session.to_dict()
                # Add computed properties
                row["duration_seconds"] = session.duration_seconds
                row["bite_rate"] = f"{session.bite_rate:.2%}"
                row["landing_rate"] = f"{session.landing_rate:.2%}"
                # Format timestamps
                for key in ["start_time", "end_time"]:
                    if isinstance(row.get(key), datetime):
                        row[key] = row[key].isoformat()
                writer.writerow(row)
        
        logger.info(f"Exported {len(sessions)} sessions to {output_path}")
        return len(sessions)
    
    def export_full_json(
        self,
        output_path: str,
        limit: int = 10000
    ) -> Dict[str, int]:
        """Export all data to JSON file.
        
        Args:
            output_path: Path to output JSON file
            limit: Maximum catches to include
            
        Returns:
            Dictionary with export counts
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        sessions = self.storage.get_recent_sessions(limit=100)
        catches = self.storage.get_recent_catches(limit=limit)
        stats = self.storage.get_statistics()
        
        export_data = {
            "export_time": datetime.now().isoformat(),
            "statistics": stats,
            "sessions": [],
            "catches": [],
        }
        
        # Add sessions
        for session in sessions:
            session_dict = session.to_dict()
            for key in ["start_time", "end_time"]:
                if isinstance(session_dict.get(key), datetime):
                    session_dict[key] = session_dict[key].isoformat()
            export_data["sessions"].append(session_dict)
        
        # Add catches
        for catch in catches:
            catch_dict = catch.to_dict()
            if isinstance(catch_dict.get("timestamp"), datetime):
                catch_dict["timestamp"] = catch_dict["timestamp"].isoformat()
            export_data["catches"].append(catch_dict)
        
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        counts = {
            "sessions": len(sessions),
            "catches": len(catches),
        }
        
        logger.info(f"Exported full data to {output_path}: {counts}")
        return counts
    
    def export_analytics_json(
        self,
        output_path: str
    ) -> None:
        """Export analytics summary to JSON.
        
        Args:
            output_path: Path to output JSON file
        """
        from rf4_assistant.data.analytics import FishingAnalytics
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        analytics = FishingAnalytics(storage=self.storage)
        
        export_data = {
            "export_time": datetime.now().isoformat(),
            "overall_summary": analytics.get_overall_summary(),
            "fish_ranking": analytics.get_fish_ranking(limit=20),
            "map_statistics": analytics.get_map_statistics(),
            "hourly_distribution": analytics.get_hourly_distribution(),
            "bait_effectiveness": analytics.get_bait_effectiveness(),
            "efficiency_metrics": analytics.get_efficiency_metrics(),
        }
        
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Exported analytics to {output_path}")


def create_exporter(storage: Optional[SQLiteStorage] = None) -> DataExporter:
    """Create a data exporter.
    
    Args:
        storage: Optional storage backend
        
    Returns:
        DataExporter instance
    """
    return DataExporter(storage=storage)
