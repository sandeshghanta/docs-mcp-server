"""Tests for data models."""

from datetime import datetime

import pytest

from shared.models import Document


def test_document_creation() -> None:
    """Test creating a Document instance."""
    doc = Document(
        library="react",
        version="18.0",
        url="https://react.dev/learn",
        title="Learn React",
        content="React is a JavaScript library...",
    )

    assert doc.library == "react"
    assert doc.version == "18.0"
    assert doc.url == "https://react.dev/learn"
    assert doc.title == "Learn React"
    assert doc.content == "React is a JavaScript library..."
    assert doc.metadata == {}
    assert doc.id is None


def test_document_with_metadata() -> None:
    """Test Document with metadata."""
    metadata = {"author": "React Team", "category": "tutorial"}
    doc = Document(
        library="react",
        version="18.0",
        url="https://react.dev/learn",
        title="Learn React",
        content="React is a JavaScript library...",
        metadata=metadata,
    )

    assert doc.metadata == metadata


def test_document_to_dict() -> None:
    """Test converting Document to dictionary."""
    doc = Document(
        id=1,
        library="react",
        version="18.0",
        url="https://react.dev/learn",
        title="Learn React",
        content="React is a JavaScript library...",
        metadata={"author": "React Team"},
        scraped_at=datetime(2025, 1, 1, 12, 0, 0),
        updated_at=datetime(2025, 1, 1, 12, 0, 0),
    )

    result = doc.to_dict()

    assert result["id"] == 1
    assert result["library"] == "react"
    assert result["version"] == "18.0"
    assert result["url"] == "https://react.dev/learn"
    assert result["title"] == "Learn React"
    assert result["content"] == "React is a JavaScript library..."
    assert result["metadata"] == {"author": "React Team"}
    assert result["scraped_at"] == "2025-01-01T12:00:00"
    assert result["updated_at"] == "2025-01-01T12:00:00"


def test_document_to_summary() -> None:
    """Test converting Document to summary."""
    long_content = "x" * 500
    doc = Document(
        id=1,
        library="react",
        version="18.0",
        url="https://react.dev/learn",
        title="Learn React",
        content=long_content,
        scraped_at=datetime(2025, 1, 1, 12, 0, 0),
    )

    result = doc.to_summary(content_preview_length=100)

    assert result["id"] == 1
    assert result["library"] == "react"
    assert result["title"] == "Learn React"
    assert result["content_preview"] == "x" * 100 + "..."
    assert len(result["content_preview"]) == 103


def test_document_to_db_params() -> None:
    """Test converting Document to database parameters."""
    doc = Document(
        library="react",
        version="18.0",
        url="https://react.dev/learn",
        title="Learn React",
        content="React is a JavaScript library...",
        raw_html="<html>...</html>",
        metadata={"author": "React Team"},
    )

    params = doc.to_db_params()

    assert params[0] == "react"
    assert params[1] == "18.0"
    assert params[2] == "https://react.dev/learn"
    assert params[3] == "Learn React"
    assert params[4] == "React is a JavaScript library..."
    assert params[5] == "<html>...</html>"
    assert '{"author": "React Team"}' in params[6]  # JSON string


def test_document_to_db_params_with_id() -> None:
    """Test converting Document to database parameters with ID."""
    doc = Document(
        id=1,
        library="react",
        version="18.0",
        url="https://react.dev/learn",
        title="Learn React",
        content="React is a JavaScript library...",
    )

    params = doc.to_db_params(include_id=True)

    assert params[-1] == 1  # ID is last parameter


def test_document_from_db_row() -> None:
    """Test creating Document from database row."""
    row = {
        "id": 1,
        "library": "react",
        "version": "18.0",
        "url": "https://react.dev/learn",
        "title": "Learn React",
        "content": "React is a JavaScript library...",
        "raw_html": "<html>...</html>",
        "metadata": '{"author": "React Team"}',
        "scraped_at": "2025-01-01T12:00:00",
        "updated_at": "2025-01-01T12:00:00",
    }

    doc = Document.from_db_row(row)

    assert doc.id == 1
    assert doc.library == "react"
    assert doc.version == "18.0"
    assert doc.url == "https://react.dev/learn"
    assert doc.title == "Learn React"
    assert doc.content == "React is a JavaScript library..."
    assert doc.raw_html == "<html>...</html>"
    assert doc.metadata == {"author": "React Team"}
    assert doc.scraped_at == datetime(2025, 1, 1, 12, 0, 0)
    assert doc.updated_at == datetime(2025, 1, 1, 12, 0, 0)


def test_document_from_db_row_minimal() -> None:
    """Test creating Document from minimal database row."""
    row = {
        "library": "react",
        "version": "18.0",
        "url": "https://react.dev/learn",
        "title": "Learn React",
        "content": "React is a JavaScript library...",
    }

    doc = Document.from_db_row(row)

    assert doc.library == "react"
    assert doc.id is None
    assert doc.raw_html is None
    assert doc.metadata == {}
    assert doc.scraped_at is None


def test_document_str() -> None:
    """Test Document string representation."""
    doc = Document(
        library="react",
        version="18.0",
        url="https://react.dev/learn",
        title="Learn React",
        content="React is a JavaScript library...",
    )

    result = str(doc)

    assert "react" in result
    assert "18.0" in result
    assert "https://react.dev/learn" in result
