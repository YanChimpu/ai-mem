"""
Wiki Manager — CRUD operations on Markdown wiki files.

Core service that reads, writes, searches, and maintains the wiki.
Handles index updates, log appending, and sensitive content validation.
"""

from pathlib import Path


class WikiManager:
    """
    Manages the Markdown wiki knowledge base.

    Responsibilities:
    - CRUD: create, read, update page files with YAML frontmatter
    - Index: maintain wiki/index.md as the master navigation
    - Log: append to wiki/log.md for all operations and rejections
    - Validation: hard-gate regex scan for sensitive content before writes
    - Search: keyword matching across filenames, tags, and content
    - Atomicity: write to temp file then rename
    """

    def __init__(self, wiki_root: str):
        self.root = Path(wiki_root)
        self._sensitive_patterns = []  # compiled regex patterns

    # ── Read ────────────────────────────────────────────

    def read_page(self, relative_path: str) -> tuple[dict, str]:
        """Return (frontmatter_dict, markdown_body)."""
        raise NotImplementedError

    def read_index(self, page_type: str | None = None, full: bool = False) -> str:
        """Read wiki/index.md. Returns summary when full=False and pages > 50."""
        raise NotImplementedError

    def read_log(self, limit: int = 50) -> str:
        """Return recent entries from wiki/log.md."""
        raise NotImplementedError

    # ── Write ───────────────────────────────────────────

    def create_page(self, page_type: str, title: str,
                    content: str, tags: list[str],
                    source_date: str) -> str:
        """
        Create a new wiki page. Returns the assigned page id.

        Validates content against sensitive patterns before writing.
        Writes to temp file, then renames for atomicity.
        """
        raise NotImplementedError

    def update_page(self, page_id: str, content: str, reason: str) -> None:
        """
        Overwrite an existing wiki page with new content.

        Validates content against sensitive patterns before writing.
        Updates frontmatter `updated` field.
        """
        raise NotImplementedError

    # ── Index & Log ─────────────────────────────────────

    def update_index(self, changes: list[dict]) -> None:
        """Update wiki/index.md with new or changed page entries."""
        raise NotImplementedError

    def append_log(self, operation: str, details: dict) -> None:
        """
        Append entry to wiki/log.md.

        Supported operations: ingest, query, reject, reject_partial, lint, maintenance
        """
        raise NotImplementedError

    # ── Search ──────────────────────────────────────────

    def search(self, query: str,
               page_types: list[str] | None = None,
               limit: int = 10) -> list[dict]:
        """
        Search wiki pages by keyword.

        Matches filename (weight 3), tags/title (weight 2), first paragraph (weight 1).
        Uses jieba for Chinese word segmentation.
        """
        raise NotImplementedError

    # ── Validation ──────────────────────────────────────

    def validate_content(self, content: str) -> tuple[bool, str | None]:
        """
        Hard-gate sensitive content scan.

        Returns (is_safe, reason_if_unsafe).
        """
        raise NotImplementedError
