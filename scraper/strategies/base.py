"""Base interface for scraping strategies."""

from abc import ABC, abstractmethod
from typing import Any

from shared.models import Document


class BaseScraper(ABC):
    """Abstract base class for scraping strategies."""

    @abstractmethod
    async def scrape(
        self,
        start_url: str,
        library: str,
        version: str,
        options: dict[str, Any],
    ) -> list[Document]:
        """
        Scrape documentation from a source.

        Args:
            start_url: The URL to start scraping from
            library: Name of the library/project
            version: Version string
            options: Strategy-specific options

        Returns:
            List of scraped documents
        """
        ...
