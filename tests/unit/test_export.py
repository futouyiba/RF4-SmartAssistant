"""Unit tests for data export module."""

import pytest
import tempfile
from pathlib import Path
from datetime import datetime
import json
import csv

from rf4_assistant.data.export.exporter import DataExporter, create_exporter
from rf4_assistant.data.storage.sqlite import SQLiteStorage
from rf4_assistant.data.models.catch import CatchRecord
from rf4_assistant.data.models.session import SessionRecord


class TestDataExporter:
    """Tests for DataExporter class."""
    
    @pytest.fixture
    def temp_dir(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)
    
    @pytest.fixture
    def storage(self, temp_dir):
        db_path = temp_dir / "test.db"
        return SQLiteStorage(db_path)
    
    @pytest.fixture
    def exporter(self, storage):
        return DataExporter(storage=storage)
    
    @pytest.fixture
    def sample_data(self, storage):
        """Populate storage with sample data."""
        session = SessionRecord(
            id="export_test",
            profile_name="default",
            start_time=datetime.now(),
            total_casts=10,
            total_bites=8,
            total_landed=6,
            total_kept=5,
            total_released=1
        )
        storage.create_session(session)
        
        catches = [
            CatchRecord(
                session_id="export_test",
                fish_name="Common Carp",
                fish_weight=1500,
                map_name="Old Burg",
                game_time="14:30",
                action="kept"
            ),
            CatchRecord(
                session_id="export_test",
                fish_name="Pike",
                fish_weight=3000,
                map_name="Sura River",
                game_time="15:00",
                action="kept"
            ),
        ]
        
        for catch in catches:
            storage.add_catch(catch)
        
        return session, catches
    
    def test_export_catches_csv(self, exporter, sample_data, temp_dir):
        output_path = temp_dir / "catches.csv"
        
        count = exporter.export_catches_csv(str(output_path))
        
        assert count == 2
        assert output_path.exists()
        
        # Verify CSV content
        with open(output_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 2
        assert rows[0]["fish_name"] == "Pike"  # Most recent first
    
    def test_export_sessions_csv(self, exporter, sample_data, temp_dir):
        output_path = temp_dir / "sessions.csv"
        
        count = exporter.export_sessions_csv(str(output_path))
        
        assert count == 1
        assert output_path.exists()
        
        with open(output_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 1
        assert rows[0]["id"] == "export_test"
    
    def test_export_full_json(self, exporter, sample_data, temp_dir):
        output_path = temp_dir / "full_export.json"
        
        counts = exporter.export_full_json(str(output_path))
        
        assert counts["sessions"] == 1
        assert counts["catches"] == 2
        assert output_path.exists()
        
        with open(output_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        assert "export_time" in data
        assert len(data["sessions"]) == 1
        assert len(data["catches"]) == 2
    
    def test_export_empty_data(self, exporter, temp_dir):
        output_path = temp_dir / "empty.csv"
        
        count = exporter.export_catches_csv(str(output_path))
        
        assert count == 0


class TestCreateExporter:
    """Tests for create_exporter factory function."""
    
    def test_create_default(self):
        exporter = create_exporter()
        assert isinstance(exporter, DataExporter)
