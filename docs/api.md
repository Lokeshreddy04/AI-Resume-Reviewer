# API Documentation

## Health

GET /health

Returns the application health status.

## Review Resume

POST /review

Multipart form-data:

- file: resume file (PDF or DOCX)
- job_description: optional text describing the target role

Response:

- ats_score: integer
- grammar_score: integer
- keyword_score: integer
- similarity_score: integer
- strengths: list of strings
- weaknesses: list of strings
- suggestions: list of strings
- interview_questions: list of strings
- recruiter_comments: list of strings
- summary: string
