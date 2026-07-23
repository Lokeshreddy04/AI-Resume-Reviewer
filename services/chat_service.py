from __future__ import annotations

from typing import Dict, List, Optional

from services.llm_service import LLMService
from services.resume_context import ResumeContextStore
from utils.logging_config import get_logger

logger = get_logger(__name__)


class ChatService:
    """Conversation manager that reuses the parsed resume context."""

    def __init__(self, context_store: Optional[ResumeContextStore] = None) -> None:
        self.context_store = context_store or ResumeContextStore()
        self.llm_service = LLMService()

    def ask(self, session_id: str, question: str, resume_text: Optional[str] = None, job_description: Optional[str] = None) -> str:
        context = self.context_store.get(session_id) or {}
        resume = resume_text or str(context.get("resume_text") or "")
        job = job_description or str(context.get("job_description") or "")
        prompt = (
            f"You are a recruiter coach. Use this resume context and answer the user's question.\n"
            f"Resume: {resume[:6000]}\n\nJob Description: {job}\n\nQuestion: {question}"
        )
        return self.llm_service.generate_chat_reply(prompt)
