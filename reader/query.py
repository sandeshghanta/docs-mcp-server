"""Query builder for documentation database."""

from shared.database import DatabaseManager
from shared.models import Document


class DocumentQuery:
    """Handles database queries for documentation."""

    def __init__(self, db_manager: DatabaseManager) -> None:
        """
        Initialize the document query builder.

        Args:
            db_manager: Database manager instance
        """
        self.db_manager = db_manager

    def list_libraries(self) -> list[str]:
        """
        List all available libraries in the database.

        Returns:
            List of library names
        """
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT DISTINCT library FROM documents ORDER BY library")

        return [row["library"] for row in cursor.fetchall()]

    def list_versions(self, library: str) -> list[str]:
        """
        List all available versions for a specific library.

        Args:
            library: Library name

        Returns:
            List of version strings
        """
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT DISTINCT version FROM documents WHERE library = ? ORDER BY version",
            (library,),
        )

        return [row["version"] for row in cursor.fetchall()]

    def get_document_by_url(self, url: str) -> Document | None:
        """
        Retrieve a specific document by its URL.

        Args:
            url: Document URL

        Returns:
            Document instance or None if not found
        """
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM documents WHERE url = ?", (url,))

        row = cursor.fetchone()
        if row:
            return Document.from_db_row(dict(row))

        return None

    def browse_by_library(
        self, library: str, version: str | None = None
    ) -> list[Document]:
        """
        Browse all documents for a library, optionally filtered by version.

        Args:
            library: Library name
            version: Optional version string

        Returns:
            List of documents
        """
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()

        if version:
            cursor.execute(
                "SELECT * FROM documents WHERE library = ? AND version = ? ORDER BY title",
                (library, version),
            )
        else:
            cursor.execute(
                "SELECT * FROM documents WHERE library = ? ORDER BY version, title",
                (library,),
            )

        documents = []
        for row in cursor.fetchall():
            doc = Document.from_db_row(dict(row))
            documents.append(doc)

        return documents

    def get_document_count(self, library: str | None = None) -> int:
        """
        Get the total number of documents, optionally filtered by library.

        Args:
            library: Optional library filter

        Returns:
            Document count
        """
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()

        if library:
            cursor.execute(
                "SELECT COUNT(*) as count FROM documents WHERE library = ?", (library,)
            )
        else:
            cursor.execute("SELECT COUNT(*) as count FROM documents")

        row = cursor.fetchone()
        return int(row["count"]) if row else 0
