from services.prompt_builder import build_resume_review_prompt
from services.response_parser import parse_structured_response


def test_build_resume_review_prompt_contains_expected_sections() -> None:
    prompt = build_resume_review_prompt(
        resume_text="Sample resume",
        job_description="Data Scientist",
        ats_results={"ats_score": 80},
        keyword_score=70,
        grammar_report={"grammar_score": 90},
        missing_skills=["PyTorch"],
        matched_skills=["Python"],
    )
    assert "Executive Summary" in prompt
    assert "Missing Technical Skills" in prompt
    assert "Top 10 Interview Questions" in prompt


def test_parse_structured_response_handles_json_block() -> None:
    payload = """
    ```json
    {"executive_summary": "Strong profile", "strengths": ["Python"], "weaknesses": ["Quantification"], "missing_skills": ["Spark"], "resume_score": 86, "ats_score": 82, "interview_probability": "High", "improvements": ["Add metrics"], "interview_questions": ["Tell me about a project"], "career_summary": "", "project_rewrites": [], "overall_feedback": "Good"}
    ```
    """
    result = parse_structured_response(payload)
    assert result["executive_summary"] == "Strong profile"
    assert result["resume_score"] == 86
    assert result["interview_probability"] == "High"
