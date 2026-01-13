"""SQLite Storage Backend.

Provides persistent storage for fishing data using SQLite.
"""

import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import contextmanager
from loguru import logger

from rf4_assistant.data.models.catch import CatchRecord
from rf4_assistant.data.models.session import SessionRecord


class SQLiteStorage:
    """SQLite storage backend for fishing data.
    
    Handles all database operations including:
    - Session management
    - Catch records
    - Statistics queries
    
    Attributes:
        db_path: Path to the SQLite database file
    """
    
    def __init__(self, db_path: Optional[Path] = None):
        """Initialize SQLite storage.
        
        Args:
            db_path: Path to database file. Defaults to data/databases/catches.db
        """
        if db_path is None:
            db_path = Path(__file__).parents[3] / "data" / "databases" / "catches.db"
        
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self._init_database()
        logger.info(f"SQLite storage initialized: {self.db_path}")
    
    @contextmanager
    def _get_connection(self):
        """Get database connection context manager.
        
        Yields:
            sqlite3.Connection with row_factory set
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()
    
    def _init_database(self) -> None:
        """Initialize database tables."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Sessions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    profile_name TEXT,
                    start_time DATETIME NOT NULL,
                    end_time DATETIME,
                    total_casts INTEGER DEFAULT 0,
                    total_bites INTEGER DEFAULT 0,
                    total_landed INTEGER DEFAULT 0,
                    total_kept INTEGER DEFAULT 0,
                    total_released INTEGER DEFAULT 0,
                    total_broken INTEGER DEFAULT 0
                )
            """)
            
            # Catches table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS catches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    timestamp DATETIME NOT NULL,
                    game_time TEXT,
                    map_name TEXT,
                    coordinates TEXT,
                    fish_name TEXT,
                    fish_weight INTEGER,
                    fish_tagged INTEGER DEFAULT 0,
                    temperature REAL,
                    weather_condition TEXT,
                    weather_description TEXT,
                    fishing_type TEXT,
                    bait_info TEXT,
                    clip_distance INTEGER,
                    float_depth REAL,
                    action TEXT,
                    fight_duration REAL,
                    broken INTEGER DEFAULT 0,
                    FOREIGN KEY (session_id) REFERENCES sessions(id)
                )
            """)
            
            # Create indexes
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_catches_timestamp 
                ON catches(timestamp)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_catches_fish_name 
                ON catches(fish_name)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_catches_session 
                ON catches(session_id)
            """)
            
            logger.debug("Database tables initialized")
    
    # ==================== Session Operations ====================
    
    def create_session(self, session: SessionRecord) -> str:
        """Create a new session record.
        
        Args:
            session: Session record to create
            
        Returns:
            Session ID
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO sessions (id, profile_name, start_time)
                VALUES (?, ?, ?)
            """, (session.id, session.profile_name, session.start_time))
        
        logger.debug(f"Created session: {session.id}")
        return session.id
    
    def update_session(self, session: SessionRecord) -> None:
        """Update an existing session record.
        
        Args:
            session: Session record with updated values
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE sessions SET
                    end_time = ?,
                    total_casts = ?,
                    total_bites = ?,
                    total_landed = ?,
                    total_kept = ?,
                    total_released = ?,
                    total_broken = ?
                WHERE id = ?
            """, (
                session.end_time,
                session.total_casts,
                session.total_bites,
                session.total_landed,
                session.total_kept,
                session.total_released,
                session.total_broken,
                session.id
            ))
        
        logger.debug(f"Updated session: {session.id}")
    
    def get_session(self, session_id: str) -> Optional[SessionRecord]:
        """Get a session by ID.
        
        Args:
            session_id: Session ID to retrieve
            
        Returns:
            SessionRecord if found, None otherwise
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM sessions WHERE id = ?", (session_id,))
            row = cursor.fetchone()
        
        if row:
            data = dict(row)
            # Parse datetime fields
            if isinstance(data.get('start_time'), str):
                data['start_time'] = datetime.fromisoformat(data['start_time'])
            if isinstance(data.get('end_time'), str):
                data['end_time'] = datetime.fromisoformat(data['end_time'])
            return SessionRecord(**data)
        return None

    
    def get_recent_sessions(self, limit: int = 10) -> List[SessionRecord]:
        """Get recent sessions.
        
        Args:
            limit: Maximum number of sessions to return
            
        Returns:
            List of SessionRecord objects
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM sessions 
                ORDER BY start_time DESC 
                LIMIT ?
            """, (limit,))
            rows = cursor.fetchall()
        
        return [self._row_to_session(row) for row in rows]
    
    def _row_to_session(self, row: sqlite3.Row) -> SessionRecord:
        """Convert database row to SessionRecord.
        
        Args:
            row: Database row
            
        Returns:
            SessionRecord object
        """
        data = dict(row)
        # Parse datetime fields
        if isinstance(data.get('start_time'), str):
            data['start_time'] = datetime.fromisoformat(data['start_time'])
        if isinstance(data.get('end_time'), str):
            data['end_time'] = datetime.fromisoformat(data['end_time'])
        return SessionRecord(**data)

    
    # ==================== Catch Operations ====================
    
    def add_catch(self, catch: CatchRecord) -> int:
        """Add a catch record.
        
        Args:
            catch: Catch record to add
            
        Returns:
            Catch ID
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO catches (
                    session_id, timestamp, game_time, map_name, coordinates,
                    fish_name, fish_weight, fish_tagged, temperature,
                    weather_condition, weather_description, fishing_type,
                    bait_info, clip_distance, float_depth, action,
                    fight_duration, broken
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                catch.session_id,
                catch.timestamp,
                catch.game_time,
                catch.map_name,
                catch.coordinates,
                catch.fish_name,
                catch.fish_weight,
                1 if catch.fish_tagged else 0,
                catch.temperature,
                catch.weather_condition,
                catch.weather_description,
                catch.fishing_type,
                catch.bait_info,
                catch.clip_distance,
                catch.float_depth,
                catch.action,
                catch.fight_duration,
                1 if catch.broken else 0
            ))
            catch_id = cursor.lastrowid
        
        logger.info(f"Added catch: {catch.fish_name} ({catch.fish_weight}g)")
        return catch_id
    
    def get_session_catches(self, session_id: str) -> List[CatchRecord]:
        """Get all catches for a session.
        
        Args:
            session_id: Session ID to query
            
        Returns:
            List of CatchRecord objects
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM catches 
                WHERE session_id = ?
                ORDER BY timestamp ASC
            """, (session_id,))
            rows = cursor.fetchall()
        
        return [self._row_to_catch(row) for row in rows]
    
    def get_recent_catches(self, limit: int = 10) -> List[CatchRecord]:
        """Get most recent catches.
        
        Args:
            limit: Maximum number of catches to return
            
        Returns:
            List of CatchRecord objects
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM catches 
                ORDER BY timestamp DESC 
                LIMIT ?
            """, (limit,))
            rows = cursor.fetchall()
        
        return [self._row_to_catch(row) for row in rows]
    
    def _row_to_catch(self, row: sqlite3.Row) -> CatchRecord:
        """Convert database row to CatchRecord.
        
        Args:
            row: Database row
            
        Returns:
            CatchRecord object
        """
        data = dict(row)
        data['fish_tagged'] = bool(data.get('fish_tagged', 0))
        data['broken'] = bool(data.get('broken', 0))
        
        # Parse timestamp
        if isinstance(data['timestamp'], str):
            data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        
        # Remove id field (not in CatchRecord)
        data.pop('id', None)
        
        return CatchRecord(**data)
    
    # ==================== Statistics ====================
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics.
        
        Returns:
            Dictionary with statistics
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Total counts
            cursor.execute("SELECT COUNT(*) as count FROM catches")
            total_catches = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(*) as count FROM sessions")
            total_sessions = cursor.fetchone()['count']
            
            # Most caught fish
            cursor.execute("""
                SELECT fish_name, COUNT(*) as count 
                FROM catches 
                GROUP BY fish_name 
                ORDER BY count DESC 
                LIMIT 1
            """)
            row = cursor.fetchone()
            most_caught = dict(row) if row else None
            
            # Heaviest fish
            cursor.execute("""
                SELECT fish_name, fish_weight 
                FROM catches 
                ORDER BY fish_weight DESC 
                LIMIT 1
            """)
            row = cursor.fetchone()
            heaviest = dict(row) if row else None
            
            # Total weight
            cursor.execute("SELECT SUM(fish_weight) as total FROM catches")
            total_weight = cursor.fetchone()['total'] or 0
        
        return {
            "total_catches": total_catches,
            "total_sessions": total_sessions,
            "most_caught_fish": most_caught,
            "heaviest_fish": heaviest,
            "total_weight_kg": total_weight / 1000,
        }
    
    def get_fish_statistics(self, fish_name: str) -> Dict[str, Any]:
        """Get statistics for a specific fish.
        
        Args:
            fish_name: Name of the fish
            
        Returns:
            Dictionary with fish statistics
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    COUNT(*) as count,
                    AVG(fish_weight) as avg_weight,
                    MAX(fish_weight) as max_weight,
                    MIN(fish_weight) as min_weight
                FROM catches 
                WHERE fish_name = ?
            """, (fish_name,))
            row = cursor.fetchone()
        
        if row and row['count'] > 0:
            return {
                "fish_name": fish_name,
                "count": row['count'],
                "avg_weight": row['avg_weight'],
                "max_weight": row['max_weight'],
                "min_weight": row['min_weight'],
            }
        return {"fish_name": fish_name, "count": 0}
