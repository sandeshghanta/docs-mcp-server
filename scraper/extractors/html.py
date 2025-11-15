"""HTML content extractor using BeautifulSoup."""

from typing import Any

from bs4 import BeautifulSoup, Tag

from scraper.extractors.base import BaseExtractor


class HTMLExtractor(BaseExtractor):
    """Extracts content from HTML pages."""

    def __init__(self, parser: str = "lxml") -> None:
        """
        Initialize the HTML extractor.

        Args:
            parser: BeautifulSoup parser to use (lxml, html.parser, etc.)
        """
        self.parser = parser

    def extract_title(self, html: str) -> str:
        """
        Extract the title from HTML content.

        Tries <title> tag first, then falls back to first <h1>.

        Args:
            html: Raw HTML string

        Returns:
            Extracted title or "Untitled" if not found
        """
        soup = BeautifulSoup(html, self.parser)

        # Try <title> tag first
        if soup.title and soup.title.string:
            return soup.title.string.strip()

        # Fall back to first <h1>
        h1 = soup.find("h1")
        if h1 and h1.get_text():
            return h1.get_text().strip()

        return "Untitled"

    def extract_content(self, html: str) -> str:
        """
        Extract the main content from HTML.

        Cleans up navigation, footers, scripts, and styles before
        extracting text content.

        Args:
            html: Raw HTML string

        Returns:
            Extracted text content
        """
        soup = BeautifulSoup(html, self.parser)

        # Clean up unwanted elements
        soup = self._clean_html(soup)

        # Extract text from the cleaned HTML
        text = soup.get_text(separator="\n", strip=True)

        # Clean up extra whitespace
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        return "\n".join(lines)

    def extract_metadata(self, html: str) -> dict[str, Any]:
        """
        Extract metadata from HTML (description, keywords, etc.).

        Args:
            html: Raw HTML string

        Returns:
            Dictionary of metadata
        """
        soup = BeautifulSoup(html, self.parser)
        metadata: dict[str, Any] = {}

        # Extract meta description
        meta_desc = soup.find("meta", attrs={"name": "description"})
        if meta_desc and isinstance(meta_desc, Tag):
            content = meta_desc.get("content")
            if content:
                metadata["description"] = str(content)

        # Extract meta keywords
        meta_keywords = soup.find("meta", attrs={"name": "keywords"})
        if meta_keywords and isinstance(meta_keywords, Tag):
            content = meta_keywords.get("content")
            if content:
                metadata["keywords"] = str(content)

        # Extract Open Graph metadata
        og_title = soup.find("meta", attrs={"property": "og:title"})
        if og_title and isinstance(og_title, Tag):
            content = og_title.get("content")
            if content:
                metadata["og_title"] = str(content)

        og_description = soup.find("meta", attrs={"property": "og:description"})
        if og_description and isinstance(og_description, Tag):
            content = og_description.get("content")
            if content:
                metadata["og_description"] = str(content)

        return metadata

    def _clean_html(self, soup: BeautifulSoup) -> BeautifulSoup:
        """
        Remove unwanted elements from HTML.

        Args:
            soup: BeautifulSoup object

        Returns:
            Cleaned BeautifulSoup object
        """
        # Remove scripts and styles
        for element in soup(["script", "style", "noscript"]):
            element.decompose()

        # Remove common navigation and footer elements
        for element in soup.find_all(
            ["nav", "header", "footer", "aside"],
            class_=lambda x: x
            and any(
                keyword in x.lower()
                for keyword in ["nav", "menu", "footer", "sidebar", "ads", "banner"]
            ),
        ):
            element.decompose()

        # Remove elements with common class names for navigation/ads
        for class_name in ["navigation", "nav-menu", "sidebar", "ads", "advertisement"]:
            for element in soup.find_all(class_=class_name):
                element.decompose()

        return soup
