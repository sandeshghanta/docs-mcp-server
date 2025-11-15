"""Database connection and management."""

import sqlite3
from pathlib import Path

from shared.schema import ALL_SCHEMA_STATEMENTS, CURRENT_SCHEMA_VERSION


class DatabaseManager:
    """Manages SQLite database connections and schema initialization."""

    def __init__(self, db_path: str | Path, readonly: bool = False) -> None:
        """
        Initialize the database manager.

        Args:
            db_path: Path to the SQLite database file
            readonly: If True, open database in read-only mode (default: False)
        """
        self.db_path = Path(db_path)
        self.readonly = readonly
        self._connection: sqlite3.Connection | None = None

    def get_connection(self) -> sqlite3.Connection:
        """
        Get or create a database connection.

        Returns:
            SQLite connection object
        """
        if self._connection is None:
            if self.readonly:
                # Open in read-only mode using URI syntax
                # Database must already exist
                self._connection = sqlite3.connect(
                    f"file:{self.db_path}?mode=ro",
                    uri=True,
                    check_same_thread=False,
                )
            else:
                # Ensure parent directory exists for read-write mode
                self.db_path.parent.mkdir(parents=True, exist_ok=True)

                # Create connection with row factory for dict-like access
                self._connection = sqlite3.connect(
                    str(self.db_path),
                    check_same_thread=False,  # Allow use across threads
                )

            self._connection.row_factory = sqlite3.Row

            # Enable foreign keys (read-only mode can still read FK constraints)
            self._connection.execute("PRAGMA foreign_keys = ON")

        return self._connection

    def initialize_schema(self) -> None:
        """
        Initialize the database schema if not already present.

        Creates all tables, indexes, and triggers defined in schema.py.
        Uses schema versioning to track migrations.

        Note: Skipped when in read-only mode.
        """
        # Skip schema initialization in read-only mode
        if self.readonly:
            return

        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            # Execute all schema statements
            for statement in ALL_SCHEMA_STATEMENTS:
                cursor.execute(statement)

            # Check current schema version
            cursor.execute("SELECT MAX(version) as version FROM schema_version")
            row = cursor.fetchone()
            current_version = row["version"] if row["version"] is not None else 0

            # If schema version is not current, record it
            if current_version < CURRENT_SCHEMA_VERSION:
                cursor.execute(
                    "INSERT INTO schema_version (version) VALUES (?)",
                    (CURRENT_SCHEMA_VERSION,),
                )

            conn.commit()
        except Exception as e:
            conn.rollback()
            raise RuntimeError(f"Failed to initialize database schema: {e}") from e

    def close(self) -> None:
        """Close the database connection if open."""
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    def execute(
        self, query: str, params: tuple[object, ...] | None = None
    ) -> sqlite3.Cursor:
        """
        Execute a SQL query.

        Args:
            query: SQL query string
            params: Optional query parameters

        Returns:
            Cursor object with query results
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        if params:
            return cursor.execute(query, params)
        return cursor.execute(query)

    def executemany(
        self, query: str, params_list: list[tuple[object, ...]]
    ) -> sqlite3.Cursor:
        """
        Execute a SQL query multiple times with different parameters.

        Args:
            query: SQL query string
            params_list: List of parameter tuples

        Returns:
            Cursor object
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        return cursor.executemany(query, params_list)

    def commit(self) -> None:
        """Commit the current transaction."""
        if self._connection is not None:
            self._connection.commit()

    def rollback(self) -> None:
        """Rollback the current transaction."""
        if self._connection is not None:
            self._connection.rollback()

    def __enter__(self) -> "DatabaseManager":
        """Context manager entry."""
        return self

    def __exit__(self, exc_type: object, exc_val: object, exc_tb: object) -> None:
        """Context manager exit - closes connection."""
        self.close()
