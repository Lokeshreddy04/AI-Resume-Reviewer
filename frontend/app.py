import io
import json
import os
import streamlit as st
import requests
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="AI Resume Reviewer", page_icon="📄", layout="wide")

st.title("AI Resume Reviewer")
st.markdown("Upload a resume and a job description to receive ATS, keyword, and recruiter-style feedback.")

with st.sidebar:
    st.header("Controls")
    uploaded_resume = st.file_uploader("Upload resume", type=["pdf", "docx"])
    job_description = st.text_area("Job description", height=220, placeholder="Paste the target role description here...")
    analyze = st.button("Analyze Resume", type="primary")

if analyze and uploaded_resume:
    with st.spinner("Reviewing your resume..."):
        files = {"file": (uploaded_resume.name, uploaded_resume.getvalue(), uploaded_resume.type)}
        data = {"job_description": job_description} if job_description else {}
        response = requests.post(f"{API_BASE_URL}/review", files=files, data=data, timeout=120)
        if response.ok:
            result = response.json()
            st.success("Analysis complete")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("ATS Score", f"{result['ats_score']}/100")
            col2.metric("Grammar Score", f"{result['grammar_score']}/100")
            col3.metric("Keyword Score", f"{result['keyword_score']}/100")
            col4.metric("Similarity", f"{result['similarity_score']}/100")

            st.subheader("Summary")
            st.write(result["summary"])

            with st.expander("Strengths"):
                for item in result["strengths"]:
                    st.write(f"- {item}")

            with st.expander("Weaknesses"):
                for item in result["weaknesses"]:
                    st.write(f"- {item}")

            with st.expander("Suggestions"):
                for item in result["suggestions"]:
                    st.write(f"- {item}")

            with st.expander("Interview Questions"):
                for item in result["interview_questions"]:
                    st.write(f"- {item}")

            with st.expander("Recruiter Comments"):
                for item in result["recruiter_comments"]:
                    st.write(f"- {item}")

            if st.button("Download JSON Report"):
                report_bytes = json.dumps(result, indent=2).encode("utf-8")
                st.download_button("Download", report_bytes, file_name="resume_review.json", mime="application/json")
        else:
            st.error(f"Review failed: {response.text}")
else:
    st.info("Select a resume and optionally a job description, then click Analyze Resume.")
