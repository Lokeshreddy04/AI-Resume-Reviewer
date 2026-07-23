from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel


class ResumeReview(BaseModel):
    ats_score: int
    grammar_score: int
    keyword_score: int
    similarity_score: int
    strengths: List[str]
    weaknesses: List[str]
    suggestions: List[str]
    interview_questions: List[str]
    recruiter_comments: List[str]
    summary: str
    executive_summary: Optional[str] = None
    missing_skills: List[str] = []
    resume_score: Optional[int] = None
    interview_probability: Optional[str] = None
    improvements: List[str] = []
    career_summary: Optional[str] = None
    project_rewrites: List[str] = []
    overall_feedback: Optional[str] = None
