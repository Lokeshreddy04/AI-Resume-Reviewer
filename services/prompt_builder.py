from __future__ import annotations

from typing import Any, Dict, List

from prompts.resume_review_prompt import RESUME_REVIEW_PROMPT_TEMPLATE
from prompts.interview_prompt import INTERVIEW_PROMPT_TEMPLATE
from prompts.rewrite_prompt import REWRITE_PROMPT_TEMPLATE


def build_resume_review_prompt(
    resume_text: str,
    job_description: str,
    ats_results: Dict[str, Any],
    keyword_score: int,
    grammar_report: Dict[str, Any],
    missing_skills: List[str],
    matched_skills: List[str],
) -> str:
    return RESUME_REVIEW_PROMPT_TEMPLATE.format(
        resume_text=resume_text[:8000],
        job_description=job_description or "General technical role",
        ats_score=ats_results.get("ats_score", 0),
        keyword_score=keyword_score,
        grammar_score=grammar_report.get("grammar_score", 0),
        missing_skills=", ".join(missing_skills) or "None",
        matched_skills=", ".join(matched_skills) or "None",
    )


def build_interview_prompt(resume_text: str, job_description: str) -> str:
    return INTERVIEW_PROMPT_TEMPLATE.format(resume_text=resume_text[:4000], job_description=job_description or "General technical role")


def build_rewrite_prompt(resume_text: str, job_description: str) -> str:
    return REWRITE_PROMPT_TEMPLATE.format(resume_text=resume_text[:4000], job_description=job_description or "General technical role")
