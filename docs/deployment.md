# Deployment Guide

## Local development

1. Install dependencies:
   - `pip install -r requirements.txt`
2. Run the backend:
   - `uvicorn backend.main:app --reload`
3. Run the frontend:
   - `streamlit run frontend/app.py`

## Docker

Build the image:

```bash
docker build -t ai-resume-reviewer .
```

Run the container:

```bash
docker run -p 8000:8000 -p 8501:8501 ai-resume-reviewer
```

## Cloud deployment

Deploy the FastAPI service and Streamlit app separately to Render or Railway. Configure environment variables such as `API_BASE_URL` and `OPENAI_API_KEY`.
