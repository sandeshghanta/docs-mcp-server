#!/usr/bin/env python3
# /// script
# dependencies = [
#   "click>=8.1.0",
#   "requests>=2.31.0",
#   "beautifulsoup4>=4.12.0",
#   "lxml>=5.0.0",
# ]
# ///
"""CLI for documentation scraper."""

import asyncio

import click

from scraper.strategies.site_crawler import SiteCrawlerStrategy
from shared.config import config
from shared.database import DatabaseManager


@click.group()
def cli() -> None:
    """Documentation scraper CLI."""
    pass


@cli.command()
@click.option(
    "--url",
    required=True,
    help="The URL to start crawling from (e.g., https://react.dev)",
)
@click.option(
    "--library",
    required=True,
    help="Name of the library/project (e.g., react, django)",
)
@click.option(
    "--version",
    required=True,
    help="Version string (e.g., 18.0, 4.2, latest)",
)
@click.option(
    "--max-depth",
    default=config.DEFAULT_MAX_DEPTH,
    help=f"Maximum link depth to follow (default: {config.DEFAULT_MAX_DEPTH})",
)
@click.option(
    "--max-pages",
    default=config.DEFAULT_MAX_PAGES,
    help=f"Maximum number of pages to scrape (default: {config.DEFAULT_MAX_PAGES})",
)
@click.option(
    "--db-path",
    default=None,
    help=f"Path to database file (default: {config.DB_PATH})",
)
@click.option(
    "--verbose",
    is_flag=True,
    help="Enable verbose output",
)
def scrape(
    url: str,
    library: str,
    version: str,
    max_depth: int,
    max_pages: int,
    db_path: str | None,
    verbose: bool,
) -> None:
    """Scrape documentation from a website."""
    click.echo("Starting documentation scrape...")
    click.echo(f"  Library: {library}")
    click.echo(f"  Version: {version}")
    click.echo(f"  Start URL: {url}")
    click.echo(f"  Max depth: {max_depth}")
    click.echo(f"  Max pages: {max_pages}")
    click.echo()

    # Initialize database
    db_path_to_use = config.get_db_path(db_path)
    config.ensure_db_directory(db_path_to_use)

    db_manager = DatabaseManager(db_path_to_use)
    db_manager.initialize_schema()

    if verbose:
        click.echo(f"Database: {db_path_to_use}")
        click.echo()

    # Create scraper strategy
    strategy = SiteCrawlerStrategy(db_manager)

    # Scrape documentation
    options = {
        "max_depth": max_depth,
        "max_pages": max_pages,
    }

    try:
        documents = asyncio.run(strategy.scrape(url, library, version, options))

        click.echo("✓ Scraping completed successfully!")
        click.echo(f"  Pages scraped: {len(documents)}")
        click.echo()
        click.echo(
            "The documentation has been stored and is now searchable using the reader server."
        )

    except Exception as e:
        click.echo(f"✗ Error during scraping: {e}", err=True)
        raise click.Abort()


def main() -> None:
    """Run the CLI."""
    cli()


if __name__ == "__main__":
    main()
