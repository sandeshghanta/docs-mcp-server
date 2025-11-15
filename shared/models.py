"""Data models for documentation storage."""

import json
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Document:
    """Represents a documentation document."""

    library: str
    version: str
    url: str
    title: str
    content: str
    raw_html: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    id: int | None = None
    scraped_at: datetime | None = None
    updated_at: datetime | None = None

    @classmethod
    def from_db_row(cls, row: dict[str, Any]) -> "Document":
        """
        Create a Document instance from a database row.

        Args:
            row: Dictionary representing a database row (sqlite3.Row)

        Returns:
            Document instance
        """
        # Parse metadata JSON if present
        metadata = {}
        if row.get("metadata"):
            try:
                metadata = json.loads(row["metadata"])
            except json.JSONDecodeError:
                metadata = {}

        # Parse timestamps
        scraped_at = None
        if row.get("scraped_at"):
            try:
                scraped_at = datetime.fromisoformat(row["scraped_at"])
            except (ValueError, TypeError):
                pass

        updated_at = None
        if row.get("updated_at"):
            try:
                updated_at = datetime.fromisoformat(row["updated_at"])
            except (ValueError, TypeError):
                pass

        return cls(
            id=row.get("id"),
            library=row["library"],
            version=row["version"],
            url=row["url"],
            title=row["title"],
            content=row["content"],
            raw_html=row.get("raw_html"),
            metadata=metadata,
            scraped_at=scraped_at,
            updated_at=updated_at,
        )

    def to_db_params(self, include_id: bool = False) -> tuple[Any, ...]:
        """
        Convert Document to tuple of database parameters for INSERT/UPDATE.

        Args:
            include_id: Whether to include the id field (for UPDATE)

        Returns:
            Tuple of parameters in the correct order
        """
        metadata_json = json.dumps(self.metadata) if self.metadata else None

        params: tuple[Any, ...] = (
            self.library,
            self.version,
            self.url,
            self.title,
            self.content,
            self.raw_html,
            metadata_json,
        )

        if include_id and self.id is not None:
            params = params + (self.id,)

        return params

    def to_dict(self) -> dict[str, Any]:
        """
        Convert Document to a dictionary for serialization.

        Returns:
            Dictionary representation
        """
        return {
            "id": self.id,
            "library": self.library,
            "version": self.version,
            "url": self.url,
            "title": self.title,
            "content": self.content,
            "raw_html": self.raw_html,
            "metadata": self.metadata,
            "scraped_at": self.scraped_at.isoformat() if self.scraped_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def to_summary(self, content_preview_length: int = 200) -> dict[str, Any]:
        """
        Convert Document to a summary dictionary (without full content).

        Args:
            content_preview_length: Length of content preview

        Returns:
            Summary dictionary
        """
        content_preview = self.content[:content_preview_length]
        if len(self.content) > content_preview_length:
            content_preview += "..."

        return {
            "id": self.id,
            "library": self.library,
            "version": self.version,
            "url": self.url,
            "title": self.title,
            "content_preview": content_preview,
            "scraped_at": self.scraped_at.isoformat() if self.scraped_at else None,
        }

    def __str__(self) -> str:
        """String representation of Document."""
        return f"Document(library={self.library}, version={self.version}, url={self.url})"
