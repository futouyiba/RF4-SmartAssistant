"""Data Analytics Module.

Provides data analysis and visualization for fishing statistics.
"""

from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from collections import Counter
from loguru import logger

from rf4_assistant.data.storage.sqlite import SQLiteStorage
from rf4_assistant.data.models.catch import CatchRecord


class FishingAnalytics:
    """Analytics service for fishing data.
    
    Provides methods for:
    - Statistical summaries
    - Time-based analysis
    - Location analysis
    - Fish type analysis
    - Performance metrics
    
    Attributes:
        storage: Data storage backend
    """
    
    def __init__(self, storage: Optional[SQLiteStorage] = None):
        """Initialize analytics service.
        
        Args:
            storage: Storage backend. Creates default if None.
        """
        self.storage = storage or SQLiteStorage()
    
    # ==================== Summary Statistics ====================
    
    def get_overall_summary(self) -> Dict[str, Any]:
        """Get overall fishing summary.
        
        Returns:
            Dictionary with overall statistics
        """
        stats = self.storage.get_statistics()
        
        return {
            "total_catches": stats.get("total_catches", 0),
            "total_sessions": stats.get("total_sessions", 0),
            "total_weight_kg": stats.get("total_weight_kg", 0),
            "most_caught_fish": stats.get("most_caught_fish"),
            "heaviest_fish": stats.get("heaviest_fish"),
        }
    
    def get_session_summary(self, session_id: str) -> Dict[str, Any]:
        """Get summary for a specific session.
        
        Args:
            session_id: Session ID to analyze
            
        Returns:
            Dictionary with session statistics
        """
        catches = self.storage.get_session_catches(session_id)
        session = self.storage.get_session(session_id)
        
        if not catches:
            return {
                "session_id": session_id,
                "total_catches": 0
            }
        
        weights = [c.fish_weight for c in catches if c.fish_weight > 0]
        fish_names = [c.fish_name for c in catches if c.fish_name]
        
        return {
            "session_id": session_id,
            "profile": session.profile_name if session else "unknown",
            "duration_minutes": session.duration_seconds / 60 if session else 0,
            "total_catches": len(catches),
            "total_weight_g": sum(weights),
            "avg_weight_g": sum(weights) / len(weights) if weights else 0,
            "max_weight_g": max(weights) if weights else 0,
            "min_weight_g": min(weights) if weights else 0,
            "unique_fish": len(set(fish_names)),
            "most_caught": Counter(fish_names).most_common(1)[0] if fish_names else None,
            "kept_count": sum(1 for c in catches if c.action == "kept"),
            "released_count": sum(1 for c in catches if c.action == "released"),
        }
    
    # ==================== Fish Analysis ====================
    
    def get_fish_ranking(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get fish ranking by catch count.
        
        Args:
            limit: Maximum number of fish to return
            
        Returns:
            List of fish with catch counts
        """
        catches = self.storage.get_recent_catches(limit=9999)
        
        fish_counter = Counter(c.fish_name for c in catches if c.fish_name)
        
        ranking = []
        for fish_name, count in fish_counter.most_common(limit):
            fish_stats = self.storage.get_fish_statistics(fish_name)
            ranking.append({
                "fish_name": fish_name,
                "count": count,
                "avg_weight": fish_stats.get("avg_weight", 0),
                "max_weight": fish_stats.get("max_weight", 0),
            })
        
        return ranking
    
    def get_fish_weight_distribution(
        self,
        fish_name: str
    ) -> Dict[str, Any]:
        """Get weight distribution for a fish species.
        
        Args:
            fish_name: Name of the fish
            
        Returns:
            Dictionary with weight statistics and buckets
        """
        catches = self.storage.get_recent_catches(limit=9999)
        fish_catches = [c for c in catches if c.fish_name == fish_name]
        
        if not fish_catches:
            return {"fish_name": fish_name, "count": 0}
        
        weights = [c.fish_weight for c in fish_catches if c.fish_weight > 0]
        
        if not weights:
            return {"fish_name": fish_name, "count": len(fish_catches)}
        
        # Calculate distribution buckets
        min_w = min(weights)
        max_w = max(weights)
        avg_w = sum(weights) / len(weights)
        
        # Create weight buckets (10 buckets)
        bucket_size = (max_w - min_w) / 10 if max_w > min_w else 1
        buckets = [0] * 10
        
        for w in weights:
            bucket_idx = min(int((w - min_w) / bucket_size), 9)
            buckets[bucket_idx] += 1
        
        return {
            "fish_name": fish_name,
            "count": len(weights),
            "min_weight": min_w,
            "max_weight": max_w,
            "avg_weight": avg_w,
            "median_weight": sorted(weights)[len(weights) // 2],
            "weight_buckets": buckets,
            "bucket_size": bucket_size,
        }
    
    # ==================== Location Analysis ====================
    
    def get_map_statistics(self) -> List[Dict[str, Any]]:
        """Get statistics by map/location.
        
        Returns:
            List of maps with catch statistics
        """
        catches = self.storage.get_recent_catches(limit=9999)
        
        map_data = {}
        for catch in catches:
            if not catch.map_name:
                continue
            
            if catch.map_name not in map_data:
                map_data[catch.map_name] = {
                    "catches": 0,
                    "weights": [],
                    "fish": []
                }
            
            map_data[catch.map_name]["catches"] += 1
            if catch.fish_weight > 0:
                map_data[catch.map_name]["weights"].append(catch.fish_weight)
            if catch.fish_name:
                map_data[catch.map_name]["fish"].append(catch.fish_name)
        
        result = []
        for map_name, data in map_data.items():
            weights = data["weights"]
            fish = data["fish"]
            
            result.append({
                "map_name": map_name,
                "total_catches": data["catches"],
                "total_weight_g": sum(weights),
                "avg_weight_g": sum(weights) / len(weights) if weights else 0,
                "unique_fish": len(set(fish)),
                "top_fish": Counter(fish).most_common(3) if fish else [],
            })
        
        return sorted(result, key=lambda x: x["total_catches"], reverse=True)
    
    # ==================== Time Analysis ====================
    
    def get_hourly_distribution(self) -> Dict[int, int]:
        """Get catch distribution by hour of day (game time).
        
        Returns:
            Dictionary mapping hour (0-23) to catch count
        """
        catches = self.storage.get_recent_catches(limit=9999)
        
        hourly = {h: 0 for h in range(24)}
        
        for catch in catches:
            if catch.game_time:
                try:
                    hour = int(catch.game_time.split(":")[0])
                    if 0 <= hour <= 23:
                        hourly[hour] += 1
                except (ValueError, IndexError):
                    pass
        
        return hourly
    
    def get_daily_catches(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get catch counts by day.
        
        Args:
            days: Number of days to include
            
        Returns:
            List of daily catch summaries
        """
        catches = self.storage.get_recent_catches(limit=9999)
        
        cutoff = datetime.now() - timedelta(days=days)
        recent = [c for c in catches if c.timestamp and c.timestamp >= cutoff]
        
        daily_data = {}
        for catch in recent:
            date_str = catch.timestamp.strftime("%Y-%m-%d")
            if date_str not in daily_data:
                daily_data[date_str] = {"count": 0, "weight": 0}
            
            daily_data[date_str]["count"] += 1
            daily_data[date_str]["weight"] += catch.fish_weight or 0
        
        result = []
        for date_str, data in sorted(daily_data.items()):
            result.append({
                "date": date_str,
                "catches": data["count"],
                "total_weight_g": data["weight"],
            })
        
        return result
    
    # ==================== Performance Metrics ====================
    
    def get_efficiency_metrics(self) -> Dict[str, Any]:
        """Get fishing efficiency metrics.
        
        Returns:
            Dictionary with efficiency statistics
        """
        sessions = self.storage.get_recent_sessions(limit=100)
        
        if not sessions:
            return {"sessions": 0}
        
        total_casts = sum(s.total_casts for s in sessions)
        total_bites = sum(s.total_bites for s in sessions)
        total_landed = sum(s.total_landed for s in sessions)
        total_kept = sum(s.total_kept for s in sessions)
        total_broken = sum(s.total_broken for s in sessions)
        
        total_duration = sum(s.duration_seconds or 0 for s in sessions)
        
        return {
            "sessions": len(sessions),
            "total_casts": total_casts,
            "total_duration_hours": total_duration / 3600,
            "bite_rate": total_bites / total_casts if total_casts > 0 else 0,
            "landing_rate": total_landed / total_bites if total_bites > 0 else 0,
            "keep_rate": total_kept / total_landed if total_landed > 0 else 0,
            "break_rate": total_broken / total_bites if total_bites > 0 else 0,
            "casts_per_hour": total_casts / (total_duration / 3600) if total_duration > 0 else 0,
            "catches_per_hour": total_kept / (total_duration / 3600) if total_duration > 0 else 0,
        }
    
    # ==================== Bait Analysis ====================
    
    def get_bait_effectiveness(self) -> List[Dict[str, Any]]:
        """Get bait effectiveness statistics.
        
        Returns:
            List of baits with effectiveness metrics
        """
        catches = self.storage.get_recent_catches(limit=9999)
        
        bait_data = {}
        for catch in catches:
            if not catch.bait_info:
                continue
            
            if catch.bait_info not in bait_data:
                bait_data[catch.bait_info] = {
                    "catches": 0,
                    "weights": [],
                    "fish": []
                }
            
            bait_data[catch.bait_info]["catches"] += 1
            if catch.fish_weight > 0:
                bait_data[catch.bait_info]["weights"].append(catch.fish_weight)
            if catch.fish_name:
                bait_data[catch.bait_info]["fish"].append(catch.fish_name)
        
        result = []
        for bait, data in bait_data.items():
            weights = data["weights"]
            fish = data["fish"]
            
            result.append({
                "bait": bait,
                "total_catches": data["catches"],
                "avg_weight_g": sum(weights) / len(weights) if weights else 0,
                "unique_fish": len(set(fish)),
                "top_fish": Counter(fish).most_common(3) if fish else [],
            })
        
        return sorted(result, key=lambda x: x["total_catches"], reverse=True)


def create_analytics(storage: Optional[SQLiteStorage] = None) -> FishingAnalytics:
    """Create an analytics service.
    
    Args:
        storage: Optional storage backend
        
    Returns:
        FishingAnalytics instance
    """
    return FishingAnalytics(storage=storage)
