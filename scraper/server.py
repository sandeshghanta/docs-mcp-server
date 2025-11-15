#!/usr/bin/env python3
# /// script
# dependencies = [
#   "fastmcp>=0.1.0",
#   "requests>=2.31.0",
#   "beautifulsoup4>=4.12.0",
#   "lxml>=5.0.0",
# ]
# ///
"""MCP server for documentation scraping."""


from fastmcp import FastMCP

from scraper.strategies.site_crawler import SiteCrawlerStrategy
from shared.config import config
from shared.database import DatabaseManager

# Initialize FastMCP server
mcp = FastMCP("Documentation Scraper")

# Initialize database manager
db_manager = DatabaseManager(config.DB_PATH)
db_manager.initialize_schema()


@mcp.tool()
async def scrape_documentation(
    start_url: str,
    library: str,
    version: str,
    max_depth: int = 3,
    max_pages: int = 100,
) -> str:
    """
    Scrape documentation from a website starting at the given URL.

    This tool crawls a documentation website, extracts content from pages,
    and stores them in the documentation database for later searching.

    Args:
        start_url: The URL to start crawling from (e.g., "https://react.dev")
        library: Name of the library/project (e.g., "react", "django")
        version: Version string (e.g., "18.0", "4.2", "latest")
        max_depth: Maximum link depth to follow (default: 3)
        max_pages: Maximum number of pages to scrape (default: 100)

    Returns:
        Summary of scraping results including pages scraped and any errors
    """
    try:
        # Create scraper strategy
        strategy = SiteCrawlerStrategy(db_manager)

        # Scrape documentation
        options = {
            "max_depth": max_depth,
            "max_pages": max_pages,
        }

        documents = await strategy.scrape(start_url, library, version, options)

        # Generate summary
        success_count = len(documents)
        summary = f"""Scraping completed successfully!

Library: {library}
Version: {version}
Start URL: {start_url}

Results:
- Pages scraped: {success_count}
- Max depth: {max_depth}
- Max pages: {max_pages}

The documentation has been stored in the database and is now searchable using the reader server.
"""
        return summary

    except Exception as e:
        return f"Error during scraping: {str(e)}"


def main() -> None:
    """Run the MCP server."""
    import os

    # Use streamable-http transport for Docker/HTTP, stdio for local development
    transport = os.getenv("MCP_TRANSPORT", "streamable-http")

    if transport == "streamable-http":
        # Streamable HTTP transport for HTTP access (Docker containers)
        mcp.run(transport="streamable-http", host="0.0.0.0", port=6281)
    else:
        # stdio transport for local MCP clients
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
