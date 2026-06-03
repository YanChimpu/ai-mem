"""
Pydantic schemas for API request/response models.

Defines the shape of data entering and leaving the API.
"""

from pydantic import BaseModel


# ── Request models ────────────────────────────────────

class ChatRequest(BaseModel):
    """POST /api/chat request."""
    message: str
    session_id: str | None = None


class LoginRequest(BaseModel):
    """POST /api/auth/login request."""
    code: str


# ── Response models ───────────────────────────────────

class MemoryUpdateItem(BaseModel):
    """Single memory change in a response."""
    action: str        # "created" | "updated" | "rejected"
    type: str          # "fact" | "todo" | "event" | "preference" | "person"
    title: str
    summary: str


class ChatResponse(BaseModel):
    """POST /api/chat response."""
    session_id: str
    reply: str
    memory_updates: list[MemoryUpdateItem] = []
    degraded: bool = False
    timestamp: str


class LoginResponse(BaseModel):
    """POST /api/auth/login response."""
    token: str
    openid: str
    is_new_user: bool


class MemoryListItem(BaseModel):
    """Single memory in a list response."""
    type: str
    title: str
    path: str
    summary: str
    updated: str
    tags: list[str] = []


class MemoryListResponse(BaseModel):
    """GET /api/memories response."""
    memories: list[MemoryListItem]
    total: int
    page: int


class MemoryDetailResponse(BaseModel):
    """GET /api/memories/{type}/{slug} response."""
    type: str
    title: str
    content: str          # raw markdown
    frontmatter: dict
    updated: str


class ErrorResponse(BaseModel):
    """Unified error response."""
    error: dict
    session_id: str | None = None
