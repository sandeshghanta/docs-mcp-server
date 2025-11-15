"""Configuration management for documentation MCP servers."""

import os
from pathlib import Path


class Config:
    """Configuration settings for documentation MCP servers."""

    # Database
    DEFAULT_DB_PATH = Path.home() / ".docs-mcp" / "documentation.db"
    DB_PATH: Path = Path(os.getenv("DOCS_MCP_DB_PATH", str(DEFAULT_DB_PATH)))

    # Scraping
    USER_AGENT: str = os.getenv(
        "DOCS_MCP_USER_AGENT",
        "Mozilla/5.0 (compatible; docs-mcp-scraper/0.1.0)",
    )
    REQUEST_TIMEOUT: int = int(os.getenv("DOCS_MCP_TIMEOUT", "30"))
    DELAY_BETWEEN_REQUESTS: float = float(
        os.getenv("DOCS_MCP_DELAY", "0.5")
    )  # seconds
    MAX_RETRIES: int = int(os.getenv("DOCS_MCP_MAX_RETRIES", "3"))

    # Crawler defaults
    DEFAULT_MAX_DEPTH: int = int(os.getenv("DOCS_MCP_MAX_DEPTH", "3"))
    DEFAULT_MAX_PAGES: int = int(os.getenv("DOCS_MCP_MAX_PAGES", "100"))

    # Logging
    LOG_LEVEL: str = os.getenv("DOCS_MCP_LOG_LEVEL", "INFO")

    @classmethod
    def get_db_path(cls, custom_path: str | None = None) -> Path:
        """
        Get the database path, using custom path if provided.

        Args:
            custom_path: Optional custom database path

        Returns:
            Path to database file
        """
        if custom_path:
            return Path(custom_path)
        return cls.DB_PATH

    @classmethod
    def ensure_db_directory(cls, db_path: Path | None = None) -> None:
        """
        Ensure the database directory exists.

        Args:
            db_path: Optional custom database path
        """
        path = db_path or cls.DB_PATH
        path.parent.mkdir(parents=True, exist_ok=True)


# Create singleton instance
config = Config()
