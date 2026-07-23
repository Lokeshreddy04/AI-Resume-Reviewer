# Architecture Overview

The AI Resume Reviewer follows a modular architecture with separated concerns.

- Frontend: Streamlit interface for uploading resumes and displaying review results.
- Backend: FastAPI API that receives file uploads and runs resume analysis.
- Services: Resume parsing and scoring logic is centralized in the resume analysis service.
- Models: Pydantic models define request and response payloads.
- Prompts: Prompt templates can be introduced here when adding LLM-backed analysis.
- Utils: Logging and shared helpers.

```text
User -> Streamlit UI -> FastAPI API -> ResumeAnalyzer -> Scoring + Suggestions
```
