from __future__ import annotations

from typing import Dict, Optional


class ResumeContextStore:
    """Store parsed resume context for chat and rewrite workflows."""

    def __init__(self) -> None:
        self._store: Dict[str, Dict[str, object]] = {}

    def save(self, session_id: str, payload: Dict[str, object]) -> None:
        self._store[session_id] = payload

    def get(self, session_id: str) -> Optional[Dict[str, object]]:
        return self._store.get(session_id)

    def clear(self, session_id: str) -> None:
        self._store.pop(session_id, None)
