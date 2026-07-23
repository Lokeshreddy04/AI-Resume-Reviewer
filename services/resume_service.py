from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional
from io import BytesIO

import requests
from pypdf import PdfReader
from docx import Document
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from utils.logging_config import get_logger

logger = get_logger(__name__)


class ResumeAnalyzer:
    """Analyze a resume and generate structured review feedback."""

    def __init__(self) -> None:
        self.logger = logger

    def extract_text(self, content: bytes, filename: str) -> str:
        suffix = Path(filename).suffix.lower()
        if suffix == ".pdf":
            reader = PdfReader(BytesIO(content))
            text_chunks = [page.extract_text() or "" for page in reader.pages]
            return "\n".join(text_chunks)
        if suffix == ".docx":
            doc = Document(BytesIO(content))
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            return "\n".join(paragraphs)
        if suffix in {".txt", ".md"} or not suffix:
            try:
                return content.decode("utf-8")
            except UnicodeDecodeError:
                return content.decode("latin-1")
        raise ValueError("Unsupported file type")

    def _normalize(self, text: str) -> str:
        return re.sub(r"\s+", " ", text).strip().lower()

    def _keyword_tokens(self, text: str) -> List[str]:
        cleaned = re.sub(r"[^a-z0-9\s]", " ", self._normalize(text))
        return [token for token in cleaned.split() if len(token) > 2]

    def _score_ats(self, text: str) -> int:
        score = 0
        if re.search(r"\b(experience|education|skills|projects|summary)\b", text.lower()):
            score += 20
        if re.search(r"\b(java|python|sql|aws|docker|machine learning|api)\b", text.lower()):
            score += 20
        if len(text.split()) > 120:
            score += 20
        if re.search(r"\b(\d{4}|\d{4}-\d{4})\b", text):
            score += 20
        if re.search(r"\b(achieved|built|developed|led|improved)\b", text.lower()):
            score += 20
        return min(score, 100)

    def _score_grammar(self, text: str) -> int:
        sentences = [s for s in re.split(r"[.!?]\s+", text) if s.strip()]
        if not sentences:
            return 50
        fragments = sum(1 for s in sentences if len(s.split()) < 5)
        return max(55, 100 - fragments * 10)

    def _score_keywords(self, text: str, job_description: Optional[str]) -> int:
        if not job_description:
            return 70
        resume_tokens = set(self._keyword_tokens(text))
        jd_tokens = set(self._keyword_tokens(job_description))
        overlap = resume_tokens & jd_tokens
        if not jd_tokens:
            return 70
        score = int((len(overlap) / len(jd_tokens)) * 100)
        return min(score, 100)

    def _similarity_score(self, text: str, job_description: str) -> int:
        if not job_description:
            return 70
        vectorizer = TfidfVectorizer(stop_words="english")
        vectors = vectorizer.fit_transform([text, job_description])
        similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
        return max(0, min(100, int(similarity * 100)))

    def _extract_strengths(self, text: str) -> List[str]:
        strengths = []
        if re.search(r"\b(experience|worked|developed|built|lead)\b", text.lower()):
            strengths.append("Demonstrates concrete action-oriented experience")
        if re.search(r"\b(projects|portfolio|machine learning|python|api)\b", text.lower()):
            strengths.append("Includes technical depth relevant to AI/ML roles")
        if re.search(r"\b(education|degree|university|college)\b", text.lower()):
            strengths.append("Contains academic background")
        return strengths or ["Resume includes a clear professional narrative"]

    def _extract_weaknesses(self, text: str, job_description: Optional[str]) -> List[str]:
        weaknesses = []
        if len(text.split()) < 180:
            weaknesses.append("Resume could be expanded with more quantified achievements")
        if job_description and not re.search(r"\b(ml|machine learning|python|sql|api|docker|aws)\b", text.lower()):
            weaknesses.append("Missing several keywords emphasized in the job description")
        if not re.search(r"\b(achieved|built|developed|improved|led)\b", text.lower()):
            weaknesses.append("Action verbs and measurable outcomes are sparse")
        return weaknesses or ["No major issues detected"]

    def _suggestions(self, text: str, job_description: Optional[str]) -> List[str]:
        suggestions = []
        suggestions.append("Add 2-3 quantified impact bullets that highlight measurable outcomes")
        suggestions.append("Rewrite the summary to align with the target role and keywords")
        if job_description:
            suggestions.append("Integrate job-description keywords such as Python, SQL, APIs, and ML")
        suggestions.append("Use STAR-style bullets to make project and experience descriptions more compelling")
        suggestions.append("Tailor the top section of the resume to the specific target title and domain")
        return suggestions

    def _interview_questions(self, text: str) -> List[str]:
        questions = [
            "How would you explain a complex model you built to a non-technical stakeholder?",
            "What project best demonstrates your impact and why?",
            "How do you evaluate trade-offs between model accuracy and production readiness?",
        ]
        if re.search(r"\b(python|ml|machine learning)\b", text.lower()):
            questions.append("Describe a machine learning project where you handled data preprocessing and model evaluation.")
        return questions

    def _recruiter_comments(self, text: str) -> List[str]:
        return [
            "The resume conveys strong technical potential and a clear trajectory for AI/ML roles.",
            "Recruiters would benefit from more evidence of business impact and measurable achievements.",
            "The profile should be tailored further to the target job description."
        ]

    def _llm_feedback(self, text: str, job_description: Optional[str]) -> List[str]:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return []

        prompt = (
            "You are a senior technical recruiter and AI engineer. Review this resume and provide 3 concise "
            "improvement suggestions. Resume:\n"
            f"{text[:2500]}\n\nJob description:\n{job_description or 'General technical role'}"
        )
        try:
            payload = {
                "model": "gpt-4o-mini",
                "messages": [{"role": "system", "content": "You are a helpful resume coach."}, {"role": "user", "content": prompt}],
                "temperature": 0.3,
            }
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json=payload,
                timeout=20,
            )
            response.raise_for_status()
            message = response.json()["choices"][0]["message"]["content"]
            return [line.strip("- ") for line in message.splitlines() if line.strip()]
        except Exception as exc:  # pragma: no cover - network dependent
            self.logger.warning("LLM feedback unavailable: %s", exc)
            return []

    def analyze_resume(self, content: bytes, filename: str, job_description: Optional[str] = None) -> Dict[str, Any]:
        text = self.extract_text(content, filename)
        ats_score = self._score_ats(text)
        grammar_score = self._score_grammar(text)
        keyword_score = self._score_keywords(text, job_description)
        similarity_score = self._similarity_score(text, job_description or "") if job_description else 72
        strengths = self._extract_strengths(text)
        weaknesses = self._extract_weaknesses(text, job_description)
        suggestions = self._suggestions(text, job_description)
        llm_suggestions = self._llm_feedback(text, job_description)
        if llm_suggestions:
            suggestions.extend(llm_suggestions[:3])
        interview_questions = self._interview_questions(text)
        recruiter_comments = self._recruiter_comments(text)
        summary = (
            "The resume presents a promising technical profile and would benefit from stronger keyword tailoring "
            "and quantified impact statements for recruiter and interview readiness."
        )

        return {
            "ats_score": ats_score,
            "grammar_score": grammar_score,
            "keyword_score": keyword_score,
            "similarity_score": similarity_score,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "suggestions": suggestions,
            "interview_questions": interview_questions,
            "recruiter_comments": recruiter_comments,
            "summary": summary,
        }
