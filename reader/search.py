"""Search functionality for documentation."""

from shared.database import DatabaseManager
from shared.models import Document


class DocumentSearch:
    """Handles full-text search across documentation."""

    def __init__(self, db_manager: DatabaseManager) -> None:
        """
        Initialize the document search.

        Args:
            db_manager: Database manager instance
        """
        self.db_manager = db_manager

    def search(
        self,
        query: str,
        library: str | None = None,
        version: str | None = None,
        limit: int = 10,
    ) -> list[Document]:
        """
        Search documentation using full-text search.

        Args:
            query: Search query string
            library: Optional library filter
            version: Optional version filter
            limit: Maximum number of results

        Returns:
            List of matching documents ordered by relevance
        """
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()

        # Build FTS5 query
        fts_query = self._build_fts_query(query)

        # Build SQL with optional filters
        sql = """
            SELECT d.*
            FROM documents d
            JOIN documents_fts fts ON d.id = fts.rowid
            WHERE documents_fts MATCH ?
        """
        params: list[str] = [fts_query]

        if library:
            sql += " AND d.library = ?"
            params.append(library)

        if version:
            sql += " AND d.version = ?"
            params.append(version)

        sql += " ORDER BY rank LIMIT ?"
        params.append(str(limit))

        cursor.execute(sql, tuple(params))

        # Convert rows to Document objects
        documents = []
        for row in cursor.fetchall():
            doc = Document.from_db_row(dict(row))
            documents.append(doc)

        return documents

    def _build_fts_query(self, query: str) -> str:
        """
        Build an FTS5 query from user input.

        For MVP, we just clean up the query. Future enhancements could
        add phrase matching, boolean operators, etc.

        Args:
            query: User search query

        Returns:
            FTS5-formatted query string
        """
        # Clean up query - remove special FTS5 characters
        # that could cause errors if not properly formatted
        cleaned = query.strip()

        # If query contains quotes, preserve them for phrase search
        # Otherwise, add wildcards for partial matching
        if '"' in cleaned:
            return cleaned

        # Split into terms and add wildcards
        terms = cleaned.split()
        if not terms:
            return "*"

        # Join terms with OR and add prefix wildcards
        wildcarded_terms = [f"{term}*" for term in terms]
        return " OR ".join(wildcarded_terms)
