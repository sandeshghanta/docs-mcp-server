#!/usr/bin/env python3
# /// script
# dependencies = [
#   "fastmcp>=0.1.0",
# ]
# ///
"""MCP server for documentation reading and searching."""

from fastmcp import FastMCP

from reader.query import DocumentQuery
from reader.search import DocumentSearch
from shared.config import config
from shared.database import DatabaseManager

# Initialize FastMCP server
mcp = FastMCP("Documentation Reader")

# Initialize database manager in read-only mode
db_manager = DatabaseManager(config.DB_PATH, readonly=True)
db_manager.initialize_schema()

# Initialize search and query
search = DocumentSearch(db_manager)
query = DocumentQuery(db_manager)


@mcp.tool()
async def search_documentation(
    query_text: str,
    library: str | None = None,
    version: str | None = None,
    limit: int = 10,
) -> str:
    """
    Search documentation using keyword search.

    Args:
        query_text: Search query (keywords to search for)
        library: Optional library filter (e.g., "react", "django")
        version: Optional version filter (e.g., "18.0", "latest")
        limit: Maximum number of results (default: 10)

    Returns:
        Formatted search results with title, URL, and content snippets
    """
    try:
        results = search.search(query_text, library, version, limit)

        if not results:
            return f"No results found for query: '{query_text}'"

        # Format results
        output = [f"Found {len(results)} result(s) for '{query_text}':\n"]

        for i, doc in enumerate(results, 1):
            # Create content preview
            content_preview = doc.content[:300]
            if len(doc.content) > 300:
                content_preview += "..."

            output.append(f"{i}. {doc.title}")
            output.append(f"   Library: {doc.library} v{doc.version}")
            output.append(f"   URL: {doc.url}")
            output.append(f"   Preview: {content_preview}")
            output.append("")

        return "\n".join(output)

    except Exception as e:
        return f"Error during search: {str(e)}"


@mcp.tool()
async def list_libraries() -> str:
    """
    List all available libraries in the documentation database.

    Returns:
        Formatted list of library names
    """
    try:
        libraries = query.list_libraries()

        if not libraries:
            return "No libraries found in the database. Use the scraper server to add documentation."

        output = [f"Available libraries ({len(libraries)}):\n"]

        for lib in libraries:
            doc_count = query.get_document_count(lib)
            versions = query.list_versions(lib)
            output.append(f"  • {lib}")
            output.append(f"    Versions: {', '.join(versions)}")
            output.append(f"    Documents: {doc_count}")

        return "\n".join(output)

    except Exception as e:
        return f"Error listing libraries: {str(e)}"


@mcp.tool()
async def list_versions(library: str) -> str:
    """
    List all available versions for a specific library.

    Args:
        library: Library name (e.g., "react", "django")

    Returns:
        Formatted list of versions
    """
    try:
        versions = query.list_versions(library)

        if not versions:
            return f"No versions found for library: {library}"

        output = [f"Available versions for {library}:\n"]

        for ver in versions:
            doc_count = query.get_document_count(library)
            output.append(f"  • {ver} ({doc_count} documents)")

        return "\n".join(output)

    except Exception as e:
        return f"Error listing versions: {str(e)}"


@mcp.tool()
async def get_document(url: str) -> str:
    """
    Retrieve a specific document by its URL.

    Args:
        url: The URL of the document to retrieve

    Returns:
        Full document content
    """
    try:
        doc = query.get_document_by_url(url)

        if not doc:
            return f"No document found with URL: {url}"

        output = [
            f"# {doc.title}",
            "",
            f"**Library:** {doc.library} v{doc.version}",
            f"**URL:** {doc.url}",
            "",
            "---",
            "",
            doc.content,
        ]

        return "\n".join(output)

    except Exception as e:
        return f"Error retrieving document: {str(e)}"


@mcp.tool()
async def browse_library(library: str, version: str | None = None) -> str:
    """
    Browse all documents for a library, optionally filtered by version.

    Args:
        library: Library name (e.g., "react", "django")
        version: Optional version filter (e.g., "18.0")

    Returns:
        List of documents with titles and URLs
    """
    try:
        documents = query.browse_by_library(library, version)

        if not documents:
            filter_text = f" (version {version})" if version else ""
            return f"No documents found for {library}{filter_text}"

        filter_text = f" v{version}" if version else ""
        output = [f"Documents for {library}{filter_text} ({len(documents)}):\n"]

        for doc in documents:
            output.append(f"  • {doc.title}")
            output.append(f"    {doc.url}")

        return "\n".join(output)

    except Exception as e:
        return f"Error browsing library: {str(e)}"


def main() -> None:
    """Run the MCP server."""
    import os

    # Use streamable-http transport for Docker/HTTP, stdio for local development
    transport = os.getenv("MCP_TRANSPORT", "streamable-http")

    if transport == "streamable-http":
        # Streamable HTTP transport for HTTP access (Docker containers)
        mcp.run(transport="streamable-http", host="0.0.0.0", port=6282)
    else:
        # stdio transport for local MCP clients
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
