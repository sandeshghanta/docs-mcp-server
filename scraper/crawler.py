"""Site crawler for discovering and fetching URLs."""

import asyncio
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from shared.config import config


class SiteCrawler:
    """Crawls websites to discover and fetch documentation pages."""

    def __init__(
        self,
        max_depth: int = 3,
        max_pages: int = 100,
        delay_seconds: float = 0.5,
        allowed_domains: list[str] | None = None,
    ) -> None:
        """
        Initialize the site crawler.

        Args:
            max_depth: Maximum link depth to follow
            max_pages: Maximum number of pages to crawl
            delay_seconds: Delay between requests in seconds
            allowed_domains: List of allowed domains (None = same domain as start URL)
        """
        self.max_depth = max_depth
        self.max_pages = max_pages
        self.delay_seconds = delay_seconds
        self.allowed_domains = allowed_domains
        self.visited_urls: set[str] = set()
        self.discovered_urls: list[str] = []

    async def crawl(self, start_url: str) -> list[str]:
        """
        Crawl a website starting from the given URL.

        Args:
            start_url: The URL to start crawling from

        Returns:
            List of discovered URLs
        """
        # Initialize allowed domains if not set
        if self.allowed_domains is None:
            parsed = urlparse(start_url)
            self.allowed_domains = [parsed.netloc]

        # Reset state
        self.visited_urls = set()
        self.discovered_urls = []

        # Start crawling
        await self._crawl_recursive(start_url, depth=0)

        return self.discovered_urls

    async def _crawl_recursive(self, url: str, depth: int) -> None:
        """
        Recursively crawl URLs up to max_depth.

        Args:
            url: Current URL to crawl
            depth: Current depth level
        """
        # Check limits
        if depth > self.max_depth:
            return
        if len(self.discovered_urls) >= self.max_pages:
            return

        # Normalize URL
        normalized_url = self._normalize_url(url)

        # Skip if already visited
        if normalized_url in self.visited_urls:
            return

        # Check if URL is valid
        if not self._is_valid_url(normalized_url):
            return

        # Mark as visited
        self.visited_urls.add(normalized_url)
        self.discovered_urls.append(normalized_url)

        # Fetch the page
        try:
            html = await self._fetch_url(normalized_url)
        except Exception:
            # Skip this URL if fetch fails
            return

        # Extract links from the page
        links = self._extract_links(html, normalized_url)

        # Crawl discovered links
        for link in links:
            if len(self.discovered_urls) >= self.max_pages:
                break
            await self._crawl_recursive(link, depth + 1)

    async def _fetch_url(self, url: str) -> str:
        """
        Fetch HTML content from a URL.

        Args:
            url: URL to fetch

        Returns:
            HTML content as string

        Raises:
            Exception: If fetch fails
        """
        # Add delay to be respectful
        if len(self.visited_urls) > 1:
            await asyncio.sleep(self.delay_seconds)

        # Fetch using requests (sync call in async function)
        # For MVP, we'll use sync requests; can upgrade to httpx later
        response = requests.get(
            url,
            headers={"User-Agent": config.USER_AGENT},
            timeout=config.REQUEST_TIMEOUT,
        )
        response.raise_for_status()

        return response.text

    def _extract_links(self, html: str, base_url: str) -> list[str]:
        """
        Extract links from HTML content.

        Args:
            html: HTML content
            base_url: Base URL for resolving relative links

        Returns:
            List of absolute URLs
        """
        soup = BeautifulSoup(html, "lxml")
        links = []

        for anchor in soup.find_all("a", href=True):
            href = anchor.get("href", "")

            # Skip if href is not a string
            if not isinstance(href, str):
                continue

            # Resolve relative URLs
            absolute_url = urljoin(base_url, href)

            # Normalize and validate
            normalized = self._normalize_url(absolute_url)
            if self._is_valid_url(normalized):
                links.append(normalized)

        return links

    def _normalize_url(self, url: str) -> str:
        """
        Normalize a URL by removing fragments and trailing slashes.

        Args:
            url: URL to normalize

        Returns:
            Normalized URL
        """
        parsed = urlparse(url)

        # Remove fragment
        normalized = parsed._replace(fragment="").geturl()

        # Remove trailing slash (except for root)
        if normalized.endswith("/") and parsed.path != "/":
            normalized = normalized.rstrip("/")

        return normalized

    def _is_valid_url(self, url: str) -> bool:
        """
        Check if a URL is valid for crawling.

        Args:
            url: URL to check

        Returns:
            True if valid, False otherwise
        """
        try:
            parsed = urlparse(url)

            # Must have http or https scheme
            if parsed.scheme not in ["http", "https"]:
                return False

            # Must have a netloc
            if not parsed.netloc:
                return False

            # Check domain restrictions
            if self.allowed_domains and parsed.netloc not in self.allowed_domains:
                return False

            # Skip common non-content URLs
            skip_extensions = [
                ".pdf",
                ".zip",
                ".jpg",
                ".jpeg",
                ".png",
                ".gif",
                ".svg",
                ".ico",
                ".css",
                ".js",
            ]
            if any(parsed.path.lower().endswith(ext) for ext in skip_extensions):
                return False

            return True

        except Exception:
            return False
