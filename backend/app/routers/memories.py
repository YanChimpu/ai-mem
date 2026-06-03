"""
Memories router — browse and read stored memory pages.

GET /api/memories          — list memories with optional filtering.
GET /api/memories/{type}/{slug} — read a specific memory page.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/api/memories", tags=["memories"])


@router.get("")
async def list_memories():
    """
    Browse stored memories. Supports filtering by type and keyword search.

    Query params:
        type: "fact" | "todo" | "event" | "preference" | "person" (optional)
        q: str (optional search query)
        page: int (default 1)
        limit: int (default 20)

    Response:
        { "memories": [...], "total": int, "page": int }
    """
    raise NotImplementedError


@router.get("/{type}/{slug}")
async def get_memory():
    """
    Get a specific memory page with full content.

    Response:
        {
            "type": "fact",
            "title": "Dog Max",
            "content": "...",      # raw markdown
            "frontmatter": {...},
            "updated": "ISO timestamp"
        }
    """
    raise NotImplementedError
