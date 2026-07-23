# LLM Flow

1. The resume is parsed and rule-based scores are computed.
2. ATS, keyword, grammar, and matching signals are passed into a prompt builder.
3. The LLM generates structured JSON for recruiter-style analysis.
4. The response is parsed and merged into the existing FastAPI response model.
5. The frontend exposes the LLM output through AI insights, recruiter feedback, chat, rewrite, and interview sections.
