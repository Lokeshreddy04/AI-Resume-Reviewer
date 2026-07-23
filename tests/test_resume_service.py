from services.resume_service import ResumeAnalyzer


def test_extract_text_plain_text_fallback() -> None:
    analyzer = ResumeAnalyzer()
    text = analyzer.extract_text(b"Resume text example", "resume.txt")
    assert "Resume text example" in text


def test_analyze_resume_returns_scores() -> None:
    analyzer = ResumeAnalyzer()
    resume_text = "Experience: Built Python APIs and deployed machine learning models. Education: B.Tech in Computer Science. Skills: Python, SQL, AWS."
    result = analyzer.analyze_resume(resume_text.encode("utf-8"), "resume.txt")
    assert result["ats_score"] >= 0
    assert result["grammar_score"] >= 0
    assert result["keyword_score"] >= 0
    assert result["similarity_score"] >= 0
    assert len(result["suggestions"]) >= 4
