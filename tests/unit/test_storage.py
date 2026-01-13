"""Unit tests for SQLite storage."""

import pytest
import tempfile
from pathlib import Path
from datetime import datetime

from rf4_assistant.data.storage.sqlite import SQLiteStorage
from rf4_assistant.data.models.catch import CatchRecord
from rf4_assistant.data.models.session import SessionRecord


class TestSQLiteStorage:
    """Tests for SQLite storage backend."""
    
    @pytest.fixture
    def storage(self):
        """Create temporary storage for testing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            storage = SQLiteStorage(db_path)
            yield storage
    
    @pytest.fixture
    def sample_session(self):
        """Create sample session."""
        return SessionRecord(
            id="test1234",
            profile_name="test_profile",
            start_time=datetime.now()
        )
    
    @pytest.fixture
    def sample_catch(self):
        """Create sample catch."""
        return CatchRecord(
            timestamp=datetime.now(),
            session_id="test1234",
            fish_name="Common Carp",
            fish_weight=1234,
            bait_info="Corn",
            map_name="Old Burg",
            action="kept"
        )
    
    def test_storage_initialization(self, storage):
        """Test storage initializes correctly."""
        assert storage.db_path.exists()
    
    def test_create_session(self, storage, sample_session):
        """Test creating a session."""
        session_id = storage.create_session(sample_session)
        assert session_id == sample_session.id
    
    def test_get_session(self, storage, sample_session):
        """Test retrieving a session."""
        storage.create_session(sample_session)
        
        retrieved = storage.get_session(sample_session.id)
        
        assert retrieved is not None
        assert retrieved.id == sample_session.id
        assert retrieved.profile_name == sample_session.profile_name
    
    def test_update_session(self, storage, sample_session):
        """Test updating a session."""
        storage.create_session(sample_session)
        
        sample_session.total_casts = 10
        sample_session.total_bites = 8
        sample_session.total_landed = 6
        sample_session.end_time = datetime.now()
        
        storage.update_session(sample_session)
        
        retrieved = storage.get_session(sample_session.id)
        assert retrieved.total_casts == 10
        assert retrieved.total_bites == 8
        assert retrieved.total_landed == 6
    
    def test_add_catch(self, storage, sample_session, sample_catch):
        """Test adding a catch."""
        storage.create_session(sample_session)
        
        catch_id = storage.add_catch(sample_catch)
        
        assert catch_id is not None
        assert catch_id > 0
    
    def test_get_session_catches(self, storage, sample_session, sample_catch):
        """Test getting catches for a session."""
        storage.create_session(sample_session)
        storage.add_catch(sample_catch)
        storage.add_catch(sample_catch)
        
        catches = storage.get_session_catches(sample_session.id)
        
        assert len(catches) == 2
        assert catches[0].fish_name == "Common Carp"
    
    def test_get_recent_catches(self, storage, sample_session, sample_catch):
        """Test getting recent catches."""
        storage.create_session(sample_session)
        storage.add_catch(sample_catch)
        
        catches = storage.get_recent_catches(limit=5)
        
        assert len(catches) == 1
        assert catches[0].fish_name == "Common Carp"
    
    def test_get_statistics(self, storage, sample_session, sample_catch):
        """Test getting overall statistics."""
        storage.create_session(sample_session)
        storage.add_catch(sample_catch)
        
        stats = storage.get_statistics()
        
        assert stats["total_catches"] == 1
        assert stats["total_sessions"] == 1
    
    def test_get_fish_statistics(self, storage, sample_session, sample_catch):
        """Test getting fish-specific statistics."""
        storage.create_session(sample_session)
        storage.add_catch(sample_catch)
        
        stats = storage.get_fish_statistics("Common Carp")
        
        assert stats["count"] == 1
        assert stats["avg_weight"] == 1234


class TestCatchRecord:
    """Tests for CatchRecord dataclass."""
    
    def test_default_values(self):
        """Test default values."""
        catch = CatchRecord()
        
        assert catch.fish_name == ""
        assert catch.fish_weight == 0
        assert catch.broken is False
    
    def test_to_dict(self):
        """Test converting to dictionary."""
        catch = CatchRecord(
            fish_name="Common Carp",
            fish_weight=1234
        )
        
        data = catch.to_dict()
        
        assert data["fish_name"] == "Common Carp"
        assert data["fish_weight"] == 1234
    
    def test_from_dict(self):
        """Test creating from dictionary."""
        data = {
            "fish_name": "Common Carp",
            "fish_weight": 1234,
            "action": "kept"
        }
        
        catch = CatchRecord.from_dict(data)
        
        assert catch.fish_name == "Common Carp"
        assert catch.fish_weight == 1234
        assert catch.action == "kept"


class TestSessionRecord:
    """Tests for SessionRecord dataclass."""
    
    def test_default_values(self):
        """Test default values."""
        session = SessionRecord()
        
        assert session.id is not None
        assert len(session.id) == 8
        assert session.profile_name == "default"
    
    def test_bite_rate(self):
        """Test bite rate calculation."""
        session = SessionRecord(total_casts=10, total_bites=8)
        assert session.bite_rate == 0.8
    
    def test_landing_rate(self):
        """Test landing rate calculation."""
        session = SessionRecord(total_bites=10, total_landed=7)
        assert session.landing_rate == 0.7
    
    def test_to_dict(self):
        """Test converting to dictionary."""
        session = SessionRecord(
            id="test1234",
            profile_name="my_profile",
            total_casts=10
        )
        
        data = session.to_dict()
        
        assert data["id"] == "test1234"
        assert data["profile_name"] == "my_profile"
        assert data["total_casts"] == 10
