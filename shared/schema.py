"""Database schema definitions for documentation storage."""

# Main documents table
CREATE_DOCUMENTS_TABLE = """
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    library TEXT NOT NULL,
    version TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    raw_html TEXT,
    metadata TEXT,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

# Indexes for efficient querying
CREATE_LIBRARY_VERSION_INDEX = """
CREATE INDEX IF NOT EXISTS idx_library_version ON documents(library, version);
"""

CREATE_URL_INDEX = """
CREATE INDEX IF NOT EXISTS idx_url ON documents(url);
"""

# Full-text search virtual table using FTS5
CREATE_FTS_TABLE = """
CREATE VIRTUAL TABLE IF NOT EXISTS documents_fts USING fts5(
    title,
    content,
    content='documents',
    content_rowid='id'
);
"""

# Triggers to keep FTS5 table in sync with documents table
CREATE_FTS_INSERT_TRIGGER = """
CREATE TRIGGER IF NOT EXISTS documents_fts_insert AFTER INSERT ON documents
BEGIN
    INSERT INTO documents_fts(rowid, title, content)
    VALUES (new.id, new.title, new.content);
END;
"""

CREATE_FTS_UPDATE_TRIGGER = """
CREATE TRIGGER IF NOT EXISTS documents_fts_update AFTER UPDATE ON documents
BEGIN
    UPDATE documents_fts
    SET title = new.title, content = new.content
    WHERE rowid = new.id;
END;
"""

CREATE_FTS_DELETE_TRIGGER = """
CREATE TRIGGER IF NOT EXISTS documents_fts_delete AFTER DELETE ON documents
BEGIN
    DELETE FROM documents_fts WHERE rowid = old.id;
END;
"""

# Schema version table for migrations
CREATE_SCHEMA_VERSION_TABLE = """
CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER PRIMARY KEY,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

# Current schema version
CURRENT_SCHEMA_VERSION = 1

# All schema statements in order
ALL_SCHEMA_STATEMENTS = [
    CREATE_DOCUMENTS_TABLE,
    CREATE_LIBRARY_VERSION_INDEX,
    CREATE_URL_INDEX,
    CREATE_FTS_TABLE,
    CREATE_FTS_INSERT_TRIGGER,
    CREATE_FTS_UPDATE_TRIGGER,
    CREATE_FTS_DELETE_TRIGGER,
    CREATE_SCHEMA_VERSION_TABLE,
]
