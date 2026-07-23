from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Any, Dict, List, Optional
from dotenv import load_dotenv

from services.resume_service import ResumeAnalyzer
from services.llm_service import LLMService
from services.prompt_builder import build_resume_review_prompt, build_interview_prompt, build_rewrite_prompt
from services.chat_service import ChatService
from services.resume_context import ResumeContextStore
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
llm_service = LLMService()
chat_service = ChatService()
context_store = ResumeContextStore()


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
    executive_summary: Optional[str] = None
    missing_skills: List[str] = []
    resume_score: Optional[int] = None
    interview_probability: Optional[str] = None
    improvements: List[str] = []
    career_summary: Optional[str] = None
    project_rewrites: List[str] = []
    overall_feedback: Optional[str] = None


class ChatRequest(BaseModel):
    question: str
    session_id: str = "default"
    job_description: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str


class RewriteRequest(BaseModel):
    resume_text: str
    job_description: Optional[str] = None
    session_id: str = "default"


class RewriteResponse(BaseModel):
    career_summary: str
    project_rewrites: List[str]


class InterviewRequest(BaseModel):
    resume_text: str
    job_description: Optional[str] = None


class InterviewResponse(BaseModel):
    interview_questions: List[str]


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
        resume_text = analyzer.extract_text(content, file.filename)
        context_store.save("default", {"resume_text": resume_text, "job_description": job_description or ""})

        try:
            prompt = build_resume_review_prompt(
                resume_text=resume_text,
                job_description=job_description or "",
                ats_results={"ats_score": result["ats_score"]},
                keyword_score=result["keyword_score"],
                grammar_report={"grammar_score": result["grammar_score"]},
                missing_skills=result.get("weaknesses", []),
                matched_skills=result.get("strengths", []),
            )
            llm_result = llm_service.generate_review(prompt)
            result.update(
                {
                    "executive_summary": llm_result.get("executive_summary"),
                    "missing_skills": llm_result.get("missing_skills", []),
                    "resume_score": llm_result.get("resume_score"),
                    "interview_probability": llm_result.get("interview_probability"),
                    "improvements": llm_result.get("improvements", []),
                    "career_summary": llm_result.get("career_summary"),
                    "project_rewrites": llm_result.get("project_rewrites", []),
                    "overall_feedback": llm_result.get("overall_feedback"),
                }
            )
        except Exception as exc:  # pragma: no cover
            logger.warning("LLM review failed: %s", exc)

        return ReviewResponse(**result)
    except Exception as exc:  # pragma: no cover
        logger.exception("Resume review failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    try:
        reply = chat_service.ask(request.session_id, request.question, resume_text=None, job_description=request.job_description)
        return ChatResponse(reply=reply)
    except Exception as exc:  # pragma: no cover
        logger.exception("Chat request failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/rewrite-summary", response_model=RewriteResponse)
async def rewrite_summary(request: RewriteRequest) -> RewriteResponse:
    try:
        prompt = build_rewrite_prompt(request.resume_text, request.job_description or "")
        llm_result = llm_service.generate_review(prompt)
        return RewriteResponse(
            career_summary=llm_result.get("career_summary", ""),
            project_rewrites=llm_result.get("project_rewrites", []),
        )
    except Exception as exc:  # pragma: no cover
        logger.exception("Rewrite summary failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/interview-questions", response_model=InterviewResponse)
async def interview_questions(request: InterviewRequest) -> InterviewResponse:
    try:
        prompt = build_interview_prompt(request.resume_text, request.job_description or "")
        llm_result = llm_service.generate_review(prompt)
        questions = llm_result.get("interview_questions", [])
        return InterviewResponse(interview_questions=questions)
    except Exception as exc:  # pragma: no cover
        logger.exception("Interview questions failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc
