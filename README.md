# AI Resume Reviewer

A production-style AI-powered resume reviewer designed as a portfolio project for AI/ML internships. It combines resume parsing, ATS scoring, keyword analysis, job description matching, and LLM-generated feedback in a polished web experience.

## Features

- Upload PDF and DOCX resumes
- Extract and normalize resume text
- Score ATS compatibility
- Analyze grammar and keyword coverage
- Detect missing skills against a job description
- Generate recruiter-style improvement suggestions
- Produce interview readiness insights
- Export a downloadable review report

## Tech stack

- Frontend: Streamlit
- Backend: FastAPI
- Parsing: pypdf, python-docx
- ML: scikit-learn
- Testing: pytest

## Project structure

- backend/
- frontend/
- api/
- services/
- models/
- prompts/
- utils/
- config/
- tests/
- docs/

## Quick start

1. Create a virtual environment and install dependencies.
2. Start the backend:
   - `uvicorn backend.main:app --reload`
3. Start the frontend:
   - `streamlit run frontend/app.py`
4. Open the browser and use the UI.

## Notes

The app is designed to work without an external LLM API by default; when an API key is configured, AI-generated feedback is enabled.
