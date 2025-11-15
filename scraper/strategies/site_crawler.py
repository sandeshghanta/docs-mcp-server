"""Site crawler strategy for scraping documentation."""

from typing import Any

import requests

from scraper.crawler import SiteCrawler
from scraper.extractors.base import BaseExtractor
from scraper.extractors.html import HTMLExtractor
from scraper.strategies.base import BaseScraper
from shared.config import config
from shared.database import DatabaseManager
from shared.models import Document


class SiteCrawlerStrategy(BaseScraper):
    """Scraping strategy that crawls entire documentation sites."""

    def __init__(
        self,
        db_manager: DatabaseManager,
        extractor: BaseExtractor | None = None,
        crawler: SiteCrawler | None = None,
    ) -> None:
        """
        Initialize the site crawler strategy.

        Args:
            db_manager: Database manager for storing documents
            extractor: Content extractor (defaults to HTMLExtractor)
            crawler: Site crawler (defaults to SiteCrawler with config defaults)
        """
        self.db_manager = db_manager
        self.extractor = extractor or HTMLExtractor()
        self.crawler = crawler

    async def scrape(
        self,
        start_url: str,
        library: str,
        version: str,
        options: dict[str, Any],
    ) -> list[Document]:
        """
        Scrape documentation from a website.

        Args:
            start_url: The URL to start crawling from
            library: Name of the library/project
            version: Version string
            options: Options including max_depth, max_pages, etc.

        Returns:
            List of scraped and stored documents
        """
        # Create crawler with options
        max_depth = options.get("max_depth", config.DEFAULT_MAX_DEPTH)
        max_pages = options.get("max_pages", config.DEFAULT_MAX_PAGES)
        delay = options.get("delay_seconds", config.DELAY_BETWEEN_REQUESTS)

        crawler = self.crawler or SiteCrawler(
            max_depth=max_depth,
            max_pages=max_pages,
            delay_seconds=delay,
        )

        # Step 1: Crawl site to discover URLs
        urls = await crawler.crawl(start_url)

        # Step 2: Fetch and extract content for each URL
        documents: list[Document] = []

        for url in urls:
            try:
                doc = await self._scrape_url(url, library, version)
                if doc:
                    # Step 3: Store in database
                    self._store_document(doc)
                    documents.append(doc)
            except Exception:
                # Skip URLs that fail to scrape
                continue

        return documents

    async def _scrape_url(self, url: str, library: str, version: str) -> Document | None:
        """
        Scrape a single URL.

        Args:
            url: URL to scrape
            library: Library name
            version: Version string

        Returns:
            Document instance or None if scraping fails
        """
        try:
            # Fetch HTML
            response = requests.get(
                url,
                headers={"User-Agent": config.USER_AGENT},
                timeout=config.REQUEST_TIMEOUT,
            )
            response.raise_for_status()
            html = response.text

            # Extract content
            title = self.extractor.extract_title(html)
            content = self.extractor.extract_content(html)
            metadata = self.extractor.extract_metadata(html)

            # Skip if content is too short (likely error page)
            if len(content) < 100:
                return None

            # Create document
            return Document(
                library=library,
                version=version,
                url=url,
                title=title,
                content=content,
                raw_html=html if len(html) < 500000 else None,  # Don't store huge HTML
                metadata=metadata,
            )

        except Exception:
            return None

    def _store_document(self, doc: Document) -> None:
        """
        Store a document in the database.

        If a document with the same URL exists, update it.

        Args:
            doc: Document to store
        """
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()

        # Check if document with this URL already exists
        cursor.execute("SELECT id FROM documents WHERE url = ?", (doc.url,))
        existing = cursor.fetchone()

        if existing:
            # Update existing document
            cursor.execute(
                """
                UPDATE documents
                SET library = ?, version = ?, title = ?, content = ?,
                    raw_html = ?, metadata = ?, updated_at = CURRENT_TIMESTAMP
                WHERE url = ?
                """,
                doc.to_db_params() + (doc.url,),
            )
        else:
            # Insert new document
            cursor.execute(
                """
                INSERT INTO documents (library, version, url, title, content, raw_html, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                doc.to_db_params(),
            )

        conn.commit()
