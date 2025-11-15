"""Base interface for content extractors."""

from abc import ABC, abstractmethod
from typing import Any


class BaseExtractor(ABC):
    """Abstract base class for content extractors."""

    @abstractmethod
    def extract_title(self, html: str) -> str:
        """
        Extract the title from HTML content.

        Args:
            html: Raw HTML string

        Returns:
            Extracted title
        """
        ...

    @abstractmethod
    def extract_content(self, html: str) -> str:
        """
        Extract the main content from HTML.

        Args:
            html: Raw HTML string

        Returns:
            Extracted text content
        """
        ...

    @abstractmethod
    def extract_metadata(self, html: str) -> dict[str, Any]:
        """
        Extract metadata from HTML (description, keywords, etc.).

        Args:
            html: Raw HTML string

        Returns:
            Dictionary of metadata
        """
        ...
