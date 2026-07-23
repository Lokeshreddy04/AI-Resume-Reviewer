from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

from services.resume_service import ResumeAnalyzer
from utils.logging_config import get_logger

load_dotenv()

app = FastAPI(title="AI Resume Reviewer API", version="1.0.0")
logger = get_logger(__name__)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

analyzer = ResumeAnalyzer()


class ReviewRequest(BaseModel):
    job_description: Optional[str] = None


class ReviewResponse(BaseModel):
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


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/review", response_model=ReviewResponse)
async def review_resume(file: UploadFile = File(...), job_description: Optional[str] = None) -> ReviewResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Resume file is required")

    if not file.filename.lower().endswith((".pdf", ".docx")):
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")

    try:
        content = await file.read()
        result = analyzer.analyze_resume(content, file.filename, job_description=job_description)
        return ReviewResponse(**result)
    except Exception as exc:  # pragma: no cover
        logger.exception("Resume review failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc
