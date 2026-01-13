"""Unit tests for analytics module."""

import pytest
import tempfile
from pathlib import Path
from datetime import datetime

from rf4_assistant.data.analytics.analytics import FishingAnalytics, create_analytics
from rf4_assistant.data.storage.sqlite import SQLiteStorage
from rf4_assistant.data.models.catch import CatchRecord
from rf4_assistant.data.models.session import SessionRecord


class TestFishingAnalytics:
    """Tests for FishingAnalytics class."""
    
    @pytest.fixture
    def storage(self):
        """Create temporary storage."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            storage = SQLiteStorage(db_path)
            yield storage
    
    @pytest.fixture
    def analytics(self, storage):
        """Create analytics with temporary storage."""
        return FishingAnalytics(storage=storage)
    
    @pytest.fixture
    def sample_data(self, storage):
        """Populate storage with sample data."""
        # Create session
        session = SessionRecord(
            id="test123",
            profile_name="default",
            start_time=datetime.now(),
            total_casts=10,
            total_bites=8,
            total_landed=6,
            total_kept=5,
            total_released=1
        )
        storage.create_session(session)
        
        # Create catches
        catches = [
            CatchRecord(
                session_id="test123",
                fish_name="Common Carp",
                fish_weight=1500,
                bait_info="Corn",
                map_name="Old Burg",
                game_time="14:30",
                action="kept"
            ),
            CatchRecord(
                session_id="test123",
                fish_name="Common Carp",
                fish_weight=2000,
                bait_info="Corn",
                map_name="Old Burg",
                game_time="15:00",
                action="kept"
            ),
            CatchRecord(
                session_id="test123",
                fish_name="Crucian Carp",
                fish_weight=500,
                bait_info="Worm",
                map_name="Old Burg",
                game_time="15:30",
                action="released"
            ),
        ]
        
        for catch in catches:
            storage.add_catch(catch)
        
        return session, catches
    
    def test_overall_summary(self, analytics, sample_data):
        """Test overall summary."""
        summary = analytics.get_overall_summary()
        
        assert summary["total_catches"] == 3
        assert summary["total_sessions"] == 1
    
    def test_session_summary(self, analytics, sample_data):
        """Test session summary."""
        summary = analytics.get_session_summary("test123")
        
        assert summary["total_catches"] == 3
        assert summary["avg_weight_g"] > 0
        assert summary["unique_fish"] == 2  # Common Carp and Crucian Carp
        assert summary["kept_count"] == 2
        assert summary["released_count"] == 1
    
    def test_fish_ranking(self, analytics, sample_data):
        """Test fish ranking."""
        ranking = analytics.get_fish_ranking(limit=5)
        
        assert len(ranking) == 2
        assert ranking[0]["fish_name"] == "Common Carp"
        assert ranking[0]["count"] == 2
    
    def test_fish_weight_distribution(self, analytics, sample_data):
        """Test fish weight distribution."""
        dist = analytics.get_fish_weight_distribution("Common Carp")
        
        assert dist["count"] == 2
        assert dist["min_weight"] == 1500
        assert dist["max_weight"] == 2000
        assert dist["avg_weight"] == 1750
    
    def test_map_statistics(self, analytics, sample_data):
        """Test map statistics."""
        stats = analytics.get_map_statistics()
        
        assert len(stats) == 1
        assert stats[0]["map_name"] == "Old Burg"
        assert stats[0]["total_catches"] == 3
    
    def test_hourly_distribution(self, analytics, sample_data):
        """Test hourly distribution."""
        hourly = analytics.get_hourly_distribution()
        
        assert hourly[14] == 1  # 14:30
        assert hourly[15] == 2  # 15:00 and 15:30
    
    def test_bait_effectiveness(self, analytics, sample_data):
        """Test bait effectiveness."""
        baits = analytics.get_bait_effectiveness()
        
        assert len(baits) == 2
        # Corn should be first (2 catches)
        assert baits[0]["bait"] == "Corn"
        assert baits[0]["total_catches"] == 2
    
    def test_empty_analytics(self, analytics):
        """Test analytics with no data."""
        summary = analytics.get_overall_summary()
        
        assert summary["total_catches"] == 0
        assert summary["total_sessions"] == 0


class TestCreateAnalytics:
    """Tests for create_analytics factory function."""
    
    def test_create_default(self):
        """Test creating analytics with default storage."""
        analytics = create_analytics()
        assert isinstance(analytics, FishingAnalytics)
