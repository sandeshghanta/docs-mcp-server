# Python Documentation MCP Servers - Implementation Plan

**Created:** 2025-11-12
**Status:** Draft
**Goal:** Create two simple Python MCP servers (scraper and reader) for documentation management

---

## Overview

This plan outlines the implementation of two Python-based MCP servers that work together to scrape, store, and search documentation. The implementation is inspired by the existing TypeScript `docs-mcp-server` but starts with a simpler, more minimal approach while maintaining modularity for future feature parity.

### Servers

1. **Scraper Server** (`docs-scraper-mcp`): Crawls documentation sites and stores content
2. **Reader Server** (`docs-reader-mcp`): Searches and retrieves stored documentation

### Key Principles

- **Start simple, design for growth**: Minimal viable features with modular architecture
- **Shared storage**: Both servers use the same SQLite database
- **Dual interfaces**: MCP tools for Claude + CLI for direct usage
- **Modular scraping**: Strategy pattern for easy addition of new scraper types

---

## Architecture

### High-Level Design

```
┌─────────────────────┐         ┌─────────────────────┐
│  Scraper Server     │         │  Reader Server      │
│                     │         │                     │
│  - MCP Tools        │         │  - MCP Tools        │
│  - CLI Commands     │         │  - Query Interface  │
│  - Site Crawler     │         │  - Search Engine    │
│  - Content Extractor│         │                     │
└──────────┬──────────┘         └──────────┬──────────┘
           │                               │
           │        Shared Database        │
           │     ┌─────────────────┐       │
           └────►│  SQLite DB      │◄──────┘
                 │  - documents    │
                 │  - metadata     │
                 └─────────────────┘
```

### Technology Stack

- **MCP Framework**: fastmcp (Python MCP SDK)
- **Web Scraping**: requests + BeautifulSoup4 (MVP), Playwright (future)
- **Database**: SQLite3 with Python stdlib
- **CLI**: Click or Typer
- **Testing**: pytest
- **Type Checking**: mypy
- **Code Quality**: ruff (linting + formatting)

### Project Structure

```
docs-mcp-server-python/
├── scraper/
│   ├── __init__.py
│   ├── server.py              # MCP server entry point
│   ├── cli.py                 # CLI commands
│   ├── crawler.py             # Site crawling logic
│   ├── extractors/
│   │   ├── __init__.py
│   │   ├── base.py           # BaseExtractor interface
│   │   ├── html.py           # HTML content extraction
│   │   └── markdown.py       # Markdown extraction (future)
│   └── strategies/
│       ├── __init__.py
│       ├── base.py           # BaseScraper interface
│       └── site_crawler.py   # MVP site crawler strategy
├── reader/
│   ├── __init__.py
│   ├── server.py              # MCP server entry point
│   ├── search.py              # Search implementation
│   └── query.py               # Query builder
├── shared/
│   ├── __init__.py
│   ├── database.py            # Database connection & setup
│   ├── models.py              # Data models (Document, etc.)
│   ├── schema.py              # Database schema
│   └── config.py              # Shared configuration
├── tests/
│   ├── scraper/
│   ├── reader/
│   └── shared/
├── docs/
│   └── plans/
│       └── python-mcp-servers-implementation-plan.md
├── pyproject.toml             # Project metadata & dependencies
├── README.md
└── .gitignore
```

### Database Schema (Simplified)

```sql
CREATE TABLE documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    library TEXT NOT NULL,           -- e.g., "react", "python"
    version TEXT NOT NULL,            -- e.g., "18.0", "3.11"
    url TEXT NOT NULL UNIQUE,         -- Source URL
    title TEXT NOT NULL,              -- Page title
    content TEXT NOT NULL,            -- Extracted text content
    raw_html TEXT,                    -- Optional: store original HTML
    metadata TEXT,                    -- JSON blob for flexible metadata
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_library_version ON documents(library, version);
CREATE INDEX idx_url ON documents(url);
CREATE VIRTUAL TABLE documents_fts USING fts5(
    title, content,
    content='documents',
    content_rowid='id'
);
```

---

## Implementation Tasks

### Phase 1: Foundation & Shared Components

#### Task 1.1: Project Setup
- [ ] Create project directory structure
- [ ] Initialize `pyproject.toml` with uv/pip dependencies
- [ ] Configure ruff for linting/formatting
- [ ] Configure mypy for type checking
- [ ] Create `.gitignore` for Python projects
- [ ] Set up pytest configuration

**Files to create:**
- `pyproject.toml`
- `.gitignore`
- `pytest.ini` or `pyproject.toml` [tool.pytest] section

**Dependencies:**
```toml
[project]
dependencies = [
    "fastmcp>=0.1.0",
    "requests>=2.31.0",
    "beautifulsoup4>=4.12.0",
    "lxml>=5.0.0",
    "click>=8.1.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.23.0",
    "mypy>=1.8.0",
    "ruff>=0.2.0",
]
```

#### Task 1.2: Shared Database Layer
- [ ] Create `shared/schema.py` with schema SQL
- [ ] Create `shared/database.py` with connection manager
- [ ] Implement database initialization (create tables)
- [ ] Implement FTS5 setup for full-text search
- [ ] Add database migration helper (simple version tracking)

**Files:**
- `shared/schema.py` - SQL schema definitions
- `shared/database.py` - `DatabaseManager` class

**Key functions:**
```python
class DatabaseManager:
    def __init__(self, db_path: str)
    def initialize_schema(self) -> None
    def get_connection(self) -> sqlite3.Connection
    def close(self) -> None
```

#### Task 1.3: Shared Data Models
- [ ] Create `shared/models.py` with Document model
- [ ] Implement model validation using dataclasses or Pydantic
- [ ] Add serialization/deserialization methods
- [ ] Create helper functions for model <-> DB mapping

**Files:**
- `shared/models.py`

**Key classes:**
```python
@dataclass
class Document:
    id: Optional[int]
    library: str
    version: str
    url: str
    title: str
    content: str
    raw_html: Optional[str]
    metadata: Dict[str, Any]
    scraped_at: datetime
    updated_at: datetime
```

#### Task 1.4: Shared Configuration
- [ ] Create `shared/config.py` for environment variables
- [ ] Define default database path
- [ ] Add configuration for scraping (user agent, timeout, etc.)
- [ ] Add configuration for logging

**Files:**
- `shared/config.py`

### Phase 2: Scraper Server

#### Task 2.1: Base Scraper Infrastructure
- [ ] Create `scraper/extractors/base.py` with `BaseExtractor` interface
- [ ] Create `scraper/strategies/base.py` with `BaseScraper` interface
- [ ] Define clear contracts for extensibility

**Files:**
- `scraper/extractors/base.py`
- `scraper/strategies/base.py`

**Key interfaces:**
```python
class BaseExtractor(ABC):
    @abstractmethod
    def extract_title(self, html: str) -> str: ...

    @abstractmethod
    def extract_content(self, html: str) -> str: ...

    @abstractmethod
    def extract_metadata(self, html: str) -> Dict[str, Any]: ...

class BaseScraper(ABC):
    @abstractmethod
    async def scrape(
        self,
        start_url: str,
        library: str,
        version: str,
        options: Dict[str, Any]
    ) -> List[Document]: ...
```

#### Task 2.2: HTML Content Extractor
- [ ] Implement `scraper/extractors/html.py`
- [ ] Extract text from HTML using BeautifulSoup
- [ ] Clean up navigation, footers, scripts
- [ ] Extract title from `<title>` or `<h1>`
- [ ] Extract metadata (description, keywords, etc.)
- [ ] Handle encoding issues gracefully

**Files:**
- `scraper/extractors/html.py`

**Key class:**
```python
class HTMLExtractor(BaseExtractor):
    def __init__(self, parser: str = "lxml")
    def extract_title(self, html: str) -> str
    def extract_content(self, html: str) -> str
    def extract_metadata(self, html: str) -> Dict[str, Any]
    def _clean_html(self, soup: BeautifulSoup) -> BeautifulSoup
```

#### Task 2.3: Site Crawler Implementation
- [ ] Implement `scraper/crawler.py` with URL discovery
- [ ] Fetch URLs using requests
- [ ] Follow links with configurable depth limit
- [ ] Respect robots.txt (basic implementation)
- [ ] Handle URL normalization and deduplication
- [ ] Add rate limiting (simple delay between requests)
- [ ] Handle common errors (404, timeout, etc.)

**Files:**
- `scraper/crawler.py`

**Key class:**
```python
class SiteCrawler:
    def __init__(
        self,
        max_depth: int = 3,
        max_pages: int = 100,
        delay_seconds: float = 0.5,
        allowed_domains: Optional[List[str]] = None
    )

    async def crawl(self, start_url: str) -> List[str]:
        """Returns list of discovered URLs"""

    def _is_valid_url(self, url: str) -> bool
    def _normalize_url(self, url: str) -> str
    def _extract_links(self, html: str, base_url: str) -> List[str]
```

#### Task 2.4: Site Crawler Strategy
- [ ] Implement `scraper/strategies/site_crawler.py`
- [ ] Integrate crawler + extractor
- [ ] Store documents in database
- [ ] Handle duplicates (update if URL exists)
- [ ] Add progress reporting

**Files:**
- `scraper/strategies/site_crawler.py`

**Key class:**
```python
class SiteCrawlerStrategy(BaseScraper):
    def __init__(
        self,
        db_manager: DatabaseManager,
        extractor: BaseExtractor,
        crawler: SiteCrawler
    )

    async def scrape(
        self,
        start_url: str,
        library: str,
        version: str,
        options: Dict[str, Any]
    ) -> List[Document]:
        """
        1. Crawl site to discover URLs
        2. Fetch each URL
        3. Extract content
        4. Store in database
        5. Return list of created documents
        """
```

#### Task 2.5: Scraper MCP Server
- [ ] Create `scraper/server.py` with fastmcp server
- [ ] Implement `scrape_documentation` MCP tool
- [ ] Add input validation
- [ ] Return scraping results to Claude
- [ ] Handle errors gracefully with user-friendly messages

**Files:**
- `scraper/server.py`

**MCP Tools:**
```python
@mcp.tool()
async def scrape_documentation(
    start_url: str,
    library: str,
    version: str,
    max_depth: int = 3,
    max_pages: int = 100
) -> str:
    """
    Scrapes documentation from a website starting at the given URL.

    Args:
        start_url: The URL to start crawling from
        library: Name of the library/project (e.g., "react", "django")
        version: Version string (e.g., "18.0", "4.2")
        max_depth: Maximum link depth to follow (default: 3)
        max_pages: Maximum number of pages to scrape (default: 100)

    Returns:
        Summary of scraping results (pages scraped, errors, etc.)
    """
```

#### Task 2.6: Scraper CLI
- [ ] Create `scraper/cli.py` with Click/Typer commands
- [ ] Add `scrape` command matching MCP tool functionality
- [ ] Add `--help` documentation
- [ ] Support common options (depth, pages, verbose)

**Files:**
- `scraper/cli.py`

**Commands:**
```bash
uv run scraper scrape \
    --url https://react.dev \
    --library react \
    --version 18.0 \
    --max-depth 3 \
    --max-pages 100
```

### Phase 3: Reader Server

#### Task 3.1: Search Implementation
- [ ] Create `reader/search.py` with search logic
- [ ] Implement keyword search using SQLite FTS5
- [ ] Return ranked results
- [ ] Support filtering by library and/or version
- [ ] Handle empty results gracefully

**Files:**
- `reader/search.py`

**Key class:**
```python
class DocumentSearch:
    def __init__(self, db_manager: DatabaseManager)

    def search(
        self,
        query: str,
        library: Optional[str] = None,
        version: Optional[str] = None,
        limit: int = 10
    ) -> List[Document]:
        """Full-text search across documents"""

    def _build_fts_query(self, query: str) -> str:
        """Build FTS5 query from user input"""
```

#### Task 3.2: Query Builder
- [ ] Create `reader/query.py` for database queries
- [ ] Implement list_libraries()
- [ ] Implement list_versions(library)
- [ ] Implement get_document_by_url(url)
- [ ] Implement browse_by_library(library, version)

**Files:**
- `reader/query.py`

**Key class:**
```python
class DocumentQuery:
    def __init__(self, db_manager: DatabaseManager)

    def list_libraries(self) -> List[str]
    def list_versions(self, library: str) -> List[str]
    def get_document_by_url(self, url: str) -> Optional[Document]
    def browse_by_library(
        self,
        library: str,
        version: Optional[str] = None
    ) -> List[Document]
```

#### Task 3.3: Reader MCP Server
- [ ] Create `reader/server.py` with fastmcp server
- [ ] Implement `search_documentation` MCP tool
- [ ] Implement `list_libraries` MCP tool
- [ ] Implement `list_versions` MCP tool
- [ ] Implement `get_document` MCP tool
- [ ] Implement `browse_library` MCP tool
- [ ] Format results for Claude readability

**Files:**
- `reader/server.py`

**MCP Tools:**
```python
@mcp.tool()
async def search_documentation(
    query: str,
    library: Optional[str] = None,
    version: Optional[str] = None,
    limit: int = 10
) -> str:
    """
    Searches documentation using keyword search.

    Returns formatted results with title, URL, and content snippets.
    """

@mcp.tool()
async def list_libraries() -> str:
    """Lists all available libraries in the documentation database."""

@mcp.tool()
async def list_versions(library: str) -> str:
    """Lists all available versions for a specific library."""

@mcp.tool()
async def get_document(url: str) -> str:
    """Retrieves a specific document by its URL."""

@mcp.tool()
async def browse_library(
    library: str,
    version: Optional[str] = None
) -> str:
    """
    Browses all documents for a library, optionally filtered by version.
    """
```

### Phase 4: Testing

#### Task 4.1: Shared Component Tests
- [ ] Test database schema creation
- [ ] Test database connection management
- [ ] Test document model serialization
- [ ] Test configuration loading

**Files:**
- `tests/shared/test_database.py`
- `tests/shared/test_models.py`
- `tests/shared/test_config.py`

#### Task 4.2: Scraper Tests
- [ ] Test HTML extractor with sample HTML
- [ ] Test site crawler with mock responses
- [ ] Test scraper strategy end-to-end (with test DB)
- [ ] Test MCP tool input validation
- [ ] Test CLI command parsing

**Files:**
- `tests/scraper/test_extractor.py`
- `tests/scraper/test_crawler.py`
- `tests/scraper/test_strategy.py`
- `tests/scraper/test_server.py`
- `tests/scraper/test_cli.py`

#### Task 4.3: Reader Tests
- [ ] Test search with various queries
- [ ] Test query builder functions
- [ ] Test MCP tools with sample data
- [ ] Test empty database handling
- [ ] Test result formatting

**Files:**
- `tests/reader/test_search.py`
- `tests/reader/test_query.py`
- `tests/reader/test_server.py`

#### Task 4.4: Integration Tests
- [ ] Test scraper -> reader workflow
- [ ] Test shared database access from both servers
- [ ] Test concurrent access (if applicable)
- [ ] Test with real documentation site (small subset)

**Files:**
- `tests/integration/test_scraper_reader.py`

### Phase 5: Documentation & Polish

#### Task 5.1: README Documentation
- [ ] Create comprehensive README.md
- [ ] Document installation instructions
- [ ] Document usage examples for both servers
- [ ] Add MCP configuration examples for Claude Desktop
- [ ] Document CLI usage
- [ ] Add troubleshooting section

**Files:**
- `README.md`

#### Task 5.2: Code Documentation
- [ ] Add docstrings to all public functions/classes
- [ ] Add type hints throughout codebase
- [ ] Add inline comments for complex logic
- [ ] Ensure code passes mypy type checking

#### Task 5.3: Configuration Examples
- [ ] Create example MCP server configuration
- [ ] Create example CLI usage scripts
- [ ] Add .env.example if using environment variables

**Files:**
- `examples/mcp-config.json`
- `examples/scrape-example.sh`
- `.env.example`

---

## Success Criteria

### Scraper Server
- ✅ Can scrape a documentation site (e.g., https://react.dev)
- ✅ Extracts titles and content correctly
- ✅ Stores documents in SQLite database
- ✅ Handles duplicate URLs (updates instead of creating duplicates)
- ✅ Works via both MCP tools and CLI
- ✅ Respects depth and page limits
- ✅ Handles common errors gracefully

### Reader Server
- ✅ Can search documentation with keyword queries
- ✅ Returns relevant results with snippets
- ✅ Can list available libraries and versions
- ✅ Can retrieve specific documents by URL
- ✅ Can browse all documents for a library
- ✅ All MCP tools work correctly with Claude

### Shared Components
- ✅ Database schema is created correctly
- ✅ FTS5 search index works
- ✅ Both servers can access the same database
- ✅ No data corruption or locking issues

### Code Quality
- ✅ All tests pass
- ✅ Type checking passes (mypy)
- ✅ Linting passes (ruff)
- ✅ Code is well-documented
- ✅ README is comprehensive

---

## Future Enhancements (Post-MVP)

### Scraper Enhancements
- [ ] Playwright integration for JavaScript-heavy sites
- [ ] Sitemap.xml parser strategy
- [ ] API documentation scraper (OpenAPI/Swagger)
- [ ] Incremental updates (only scrape changed pages)
- [ ] Configurable content selectors per site
- [ ] Screenshot capture for visual reference

### Reader Enhancements
- [ ] Vector embeddings for semantic search
- [ ] Hybrid search (keyword + semantic)
- [ ] Result highlighting and context windows
- [ ] Pagination for large result sets
- [ ] Document versioning and diffs
- [ ] Export documentation (PDF, Markdown)

### Infrastructure
- [ ] Async job queue for large scraping tasks
- [ ] Progress tracking and status updates
- [ ] Retry logic with exponential backoff
- [ ] Distributed scraping (multiple workers)
- [ ] Redis cache for frequently accessed documents
- [ ] PostgreSQL support as alternative to SQLite

### Developer Experience
- [ ] Web UI for browsing scraped documentation
- [ ] Admin panel for managing libraries
- [ ] Scraping profiles/templates for common doc sites
- [ ] Docker containers for easy deployment
- [ ] GitHub Actions for automated scraping

---

## Timeline Estimate

**Phase 1 (Foundation):** 4-6 hours
**Phase 2 (Scraper):** 6-8 hours
**Phase 3 (Reader):** 4-6 hours
**Phase 4 (Testing):** 4-6 hours
**Phase 5 (Documentation):** 2-3 hours

**Total:** ~20-29 hours for complete MVP implementation

---

## Notes

- This plan prioritizes simplicity and modularity
- Each task should be independently testable
- Follow Python best practices (PEP 8, type hints, etc.)
- Use uv for dependency management and script execution
- Keep the TypeScript implementation as reference, but don't be afraid to simplify
- Design for the future feature parity, but implement minimal for MVP

---

## Next Steps

1. Review this plan and identify any gaps or concerns
2. Set up development environment
3. Begin with Phase 1: Foundation & Shared Components
4. Implement one phase at a time, testing as you go
5. Iterate based on learnings from MVP usage
