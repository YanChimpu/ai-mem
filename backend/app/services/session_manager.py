"""
Session Manager — chat session lifecycle and state.

Handles session creation, retrieval, update, and cleanup.
"""

import uuid
import time
from pathlib import Path


class SessionManager:
    """
    Manages chat session lifecycle.

    Lifecycle:
        create → active → idle(30min) → expired(24h) → cleanup

    Storage: in-memory dict + JSON file persistence.
    """

    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self._sessions: dict[str, dict] = {}

    def create(self) -> dict:
        """Create a new session, return session dict with id."""
        raise NotImplementedError

    def get(self, session_id: str) -> dict | None:
        """Get session by id. Returns None if not found or expired."""
        raise NotImplementedError

    def update(self, session_id: str, updates: dict) -> None:
        """Update session fields (e.g., last_active, context_snapshot)."""
        raise NotImplementedError

    def cleanup_expired(self) -> int:
        """Remove expired sessions from memory. Returns count removed."""
        raise NotImplementedError
