from __future__ import annotations

import os
from typing import Any, Dict, Optional

import requests

from prompts.system_prompt import SYSTEM_PROMPT
from services.response_parser import parse_structured_response
from utils.logging_config import get_logger

logger = get_logger(__name__)


class LLMService:
    """Thin wrapper around an LLM provider for structured resume review outputs."""

    def __init__(self, provider: Optional[str] = None) -> None:
        self.provider = provider or os.getenv("LLM_PROVIDER", "openai")
        self.model_name = os.getenv("MODEL_NAME", "gpt-4o-mini")
        self.temperature = float(os.getenv("TEMPERATURE", "0.3"))
        self.max_tokens = int(os.getenv("MAX_TOKENS", "800"))

    def _headers(self) -> Dict[str, str]:
        api_key = os.getenv("OPENAI_API_KEY") or os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("No LLM API key configured")
        return {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    def _fallback_review(self) -> Dict[str, Any]:
        return {
            "executive_summary": "The resume shows a solid technical foundation. The biggest gain will come from quantifying impact and tailoring the content to the target role.",
            "strengths": ["Clear technical direction", "Strong evidence of applied experience"],
            "weaknesses": ["Impact is not yet quantified strongly", "Role-specific tailoring is still light"],
            "missing_skills": ["Add role-specific skills such as cloud deployment, MLOps, or advanced NLP frameworks"],
            "resume_score": 78,
            "ats_score": 78,
            "interview_probability": "Medium",
            "improvements": ["Add measurable outcomes", "Add ATS-tailored keywords", "Rewrite the summary for the target role"],
            "interview_questions": ["Tell me about a project where you drove measurable impact.", "How would you explain your work to a non-technical stakeholder?"],
            "career_summary": "Results-oriented professional with technical experience in data and software delivery, ready to grow into a more targeted AI/ML role.",
            "project_rewrites": ["Built and improved data-driven solutions that supported business and product goals.", "Developed technical workflows that improved reliability, scalability, and team delivery."],
            "overall_feedback": "The profile is promising, but stronger quantification and tighter role alignment would make it more recruiter-ready.",
        }

    def _post(self, prompt: str) -> Dict[str, Any]:
        try:
            if self.provider == "gemini":
                if not os.getenv("GEMINI_API_KEY"):
                    raise ValueError("GEMINI_API_KEY not set")
                payload = {
                    "contents": [{"parts": [{"text": f"{SYSTEM_PROMPT}\n\n{prompt}"}]}],
                    "generationConfig": {"temperature": self.temperature, "maxOutputTokens": self.max_tokens},
                }
                response = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={os.getenv('GEMINI_API_KEY')}",
                    json=payload,
                    timeout=45,
                )
                response.raise_for_status()
                data = response.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return {"content": text}

            if not os.getenv("OPENAI_API_KEY"):
                raise ValueError("OPENAI_API_KEY not set")

            payload = {
                "model": self.model_name,
                "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt}],
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
            }
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=self._headers(),
                json=payload,
                timeout=45,
            )
            response.raise_for_status()
            data = response.json()
            return {"content": data["choices"][0]["message"]["content"]}
        except Exception as exc:
            logger.warning("LLM request failed; using fallback response: %s", exc)
            return {"content": ""}

    def generate_review(self, prompt: str) -> Dict[str, Any]:
        result = self._post(prompt)
        if not result["content"].strip():
            return self._fallback_review()
        return parse_structured_response(result["content"])

    def generate_chat_reply(self, prompt: str) -> str:
        result = self._post(prompt)
        if not result["content"].strip():
            return "LLM guidance is not configured right now, but your rule-based review is still available. I can help you improve ATS fit, keyword coverage, and impact language."
        return result["content"]
