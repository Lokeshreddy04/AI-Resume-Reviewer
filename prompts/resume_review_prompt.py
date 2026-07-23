RESUME_REVIEW_PROMPT_TEMPLATE = """
You are reviewing a resume for an AI/ML or software engineering role.

Resume Text:
{resume_text}

Job Description:
{job_description}

ATS Results:
- ATS Score: {ats_score}
- Keyword Score: {keyword_score}
- Grammar Score: {grammar_score}

Missing Skills:
{missing_skills}

Matched Skills:
{matched_skills}

Produce a structured JSON object with the following keys:
- executive_summary: string
- strengths: array of strings
- weaknesses: array of strings
- missing_skills: array of strings
- resume_score: integer
- ats_score: integer
- interview_probability: string
- improvements: array of strings
- interview_questions: array of strings
- career_summary: string
- project_rewrites: array of strings
- overall_feedback: string

Add the following sections conceptually in the output:
- Executive Summary
- Missing Technical Skills
- Missing Soft Skills
- Top 10 Interview Questions

Requirements:
- Executive Summary should sound like a senior recruiter.
- Missing skills should be practical and role-specific.
- Resume score should be between 0 and 100.
- Interview probability should be one of: High, Medium, Low.
- Return valid JSON only.
"""
