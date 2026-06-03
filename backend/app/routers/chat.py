"""
Chat router — main conversation endpoint.

POST /api/chat  — send a message and get AI response.
GET  /api/chat/history — retrieve past messages for a session.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("")
async def send_message():
    """
    Send a user message to the AI agent.

    Request:
        { "message": "...", "session_id": "..." }

    Response:
        {
            "session_id": "...",
            "reply": "...",
            "memory_updates": [...]
        }
    """
    raise NotImplementedError


@router.get("/history")
async def get_history():
    """
    Get recent chat history for a session.

    Query params:
        session_id: str
        limit: int (default 50)

    Response:
        { "messages": [...], "has_more": bool }
    """
    raise NotImplementedError
