"""Tests for database management."""

import sqlite3
import tempfile
from pathlib import Path

import pytest

from shared.database import DatabaseManager
from shared.schema import CURRENT_SCHEMA_VERSION


@pytest.fixture
def temp_db() -> Path:
    """Create a temporary database file."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = Path(f.name)
    yield db_path
    # Cleanup
    if db_path.exists():
        db_path.unlink()


def test_database_manager_init(temp_db: Path) -> None:
    """Test DatabaseManager initialization."""
    db_manager = DatabaseManager(temp_db)
    assert db_manager.db_path == temp_db
    assert db_manager._connection is None


def test_get_connection(temp_db: Path) -> None:
    """Test getting a database connection."""
    db_manager = DatabaseManager(temp_db)
    conn = db_manager.get_connection()

    assert isinstance(conn, sqlite3.Connection)
    assert conn.row_factory == sqlite3.Row

    # Verify foreign keys are enabled
    cursor = conn.execute("PRAGMA foreign_keys")
    assert cursor.fetchone()[0] == 1


def test_initialize_schema(temp_db: Path) -> None:
    """Test schema initialization."""
    db_manager = DatabaseManager(temp_db)
    db_manager.initialize_schema()

    conn = db_manager.get_connection()
    cursor = conn.cursor()

    # Check documents table exists
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='documents'"
    )
    assert cursor.fetchone() is not None

    # Check indexes exist
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='index' AND name='idx_library_version'"
    )
    assert cursor.fetchone() is not None

    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='index' AND name='idx_url'"
    )
    assert cursor.fetchone() is not None

    # Check FTS5 table exists
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='documents_fts'"
    )
    assert cursor.fetchone() is not None

    # Check triggers exist
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='trigger' AND name='documents_fts_insert'"
    )
    assert cursor.fetchone() is not None

    # Check schema version
    cursor.execute("SELECT MAX(version) as version FROM schema_version")
    row = cursor.fetchone()
    assert row["version"] == CURRENT_SCHEMA_VERSION


def test_execute_query(temp_db: Path) -> None:
    """Test executing queries."""
    db_manager = DatabaseManager(temp_db)
    db_manager.initialize_schema()

    # Insert a test document
    db_manager.execute(
        """
        INSERT INTO documents (library, version, url, title, content)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("test-lib", "1.0", "https://test.com", "Test Doc", "Test content"),
    )
    db_manager.commit()

    # Query it back
    cursor = db_manager.execute("SELECT * FROM documents WHERE library = ?", ("test-lib",))
    row = cursor.fetchone()

    assert row is not None
    assert row["library"] == "test-lib"
    assert row["version"] == "1.0"
    assert row["url"] == "https://test.com"
    assert row["title"] == "Test Doc"
    assert row["content"] == "Test content"


def test_context_manager(temp_db: Path) -> None:
    """Test using DatabaseManager as context manager."""
    with DatabaseManager(temp_db) as db_manager:
        db_manager.initialize_schema()
        conn = db_manager.get_connection()
        assert conn is not None

    # Connection should be closed after exiting context
    assert db_manager._connection is None


def test_rollback(temp_db: Path) -> None:
    """Test transaction rollback."""
    db_manager = DatabaseManager(temp_db)
    db_manager.initialize_schema()

    # Insert and rollback
    db_manager.execute(
        """
        INSERT INTO documents (library, version, url, title, content)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("test-lib", "1.0", "https://test.com", "Test Doc", "Test content"),
    )
    db_manager.rollback()

    # Verify document was not inserted
    cursor = db_manager.execute("SELECT COUNT(*) as count FROM documents")
    row = cursor.fetchone()
    assert row["count"] == 0
