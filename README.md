# AI Resume Reviewer

An LLM-powered resume reviewer designed as a portfolio project for AI/ML internship applications. The system keeps a rule-based ATS and keyword engine as the source of truth, then layers an LLM recruiter reasoning layer on top to produce structured, portfolio-worthy feedback.

## What is new

- Gemini/OpenAI-backed review reasoning
- Structured JSON outputs for recruiter-style analysis
- Prompt engineering with separate prompt modules
- Conversational AI chat that remembers the uploaded resume context
- Rewrite and interview-prep endpoints for richer AI workflows
- Clean FastAPI architecture with separate services for prompts, parsing, context, LLM calls, and chat

## Architecture

Frontend (Streamlit)
↓
FastAPI
↓
Resume Parser
↓
ATS Engine
↓
Keyword Extractor
↓
Grammar Checker
↓
Job Description Matcher
↓
LLM Review Engine
↓
Combined JSON Response
↓
Frontend

## Prompt engineering

Prompts are stored separately under the prompts folder instead of being hardcoded in route handlers.

- prompts/system_prompt.py
- prompts/resume_review_prompt.py
- prompts/interview_prompt.py
- prompts/rewrite_prompt.py

## API endpoints

- POST /review
- POST /chat
- POST /rewrite-summary
- POST /interview-questions

## Environment variables

- GEMINI_API_KEY
- OPENAI_API_KEY
- LLM_PROVIDER
- MODEL_NAME
- TEMPERATURE
- MAX_TOKENS

## Quick start

1. Install dependencies: `pip install -r requirements.txt`
2. Start the backend: `uvicorn backend.main:app --reload`
3. Start the frontend: `streamlit run frontend/app.py`

## Notes

The app still supports the original rule-based analysis, while the LLM layer augments it with recruiter-style conclusions, rewrite suggestions, and interview preparation.
