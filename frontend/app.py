import json
import os
import streamlit as st
import requests
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="AI Resume Reviewer", page_icon="📄", layout="wide")

st.title("AI Resume Reviewer")
st.markdown("LLM-powered recruiter feedback layered on top of ATS, grammar, and keyword analysis.")

with st.sidebar:
    st.header("Resume Input")
    uploaded_resume = st.file_uploader("Upload resume", type=["pdf", "docx"])
    job_description = st.text_area("Job description", height=220, placeholder="Paste the target role description here...")
    analyze = st.button("Analyze Resume", type="primary")

if analyze and uploaded_resume:
    with st.spinner("Reviewing your resume with rule-based analysis and LLM reasoning..."):
        files = {"file": (uploaded_resume.name, uploaded_resume.getvalue(), uploaded_resume.type)}
        data = {"job_description": job_description} if job_description else {}
        response = requests.post(f"{API_BASE_URL}/review", files=files, data=data, timeout=120)
        if response.ok:
            result = response.json()
            st.session_state["review_result"] = result
            st.success("Analysis complete")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("ATS Score", f"{result['ats_score']}/100")
            col2.metric("Grammar Score", f"{result['grammar_score']}/100")
            col3.metric("Keyword Score", f"{result['keyword_score']}/100")
            col4.metric("Similarity", f"{result['similarity_score']}/100")

            tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["AI Insights", "Recruiter Feedback", "Chat", "Rewrite", "Interview Prep", "Roadmap"])

            with tab1:
                st.subheader("Executive Summary")
                st.write(result.get("executive_summary") or result["summary"])
                st.subheader("Resume Score")
                st.progress(int(result.get("resume_score") or 0) / 100)
                st.write(f"Resume score: {result.get('resume_score') or 'N/A'}")
                st.write("**Interview Probability:** " + str(result.get("interview_probability") or "Medium"))
                with st.expander("Strengths"):
                    for item in result["strengths"]:
                        st.write(f"- {item}")
                with st.expander("Weaknesses"):
                    for item in result["weaknesses"]:
                        st.write(f"- {item}")
                with st.expander("Missing Skills"):
                    for item in result.get("missing_skills", []):
                        st.write(f"- {item}")

            with tab2:
                st.subheader("Recruiter Feedback")
                for item in result["recruiter_comments"]:
                    st.write(f"- {item}")
                with st.expander("Improvements"):
                    for item in result.get("improvements", result["suggestions"]):
                        st.write(f"- {item}")
                with st.expander("Overall Feedback"):
                    st.write(result.get("overall_feedback") or result["summary"])

            with tab3:
                st.subheader("Chat with AI")
                if "chat_history" not in st.session_state:
                    st.session_state["chat_history"] = []
                for message in st.session_state["chat_history"]:
                    st.markdown(f"**{message['role']}:** {message['content']}")
                user_question = st.text_input("Ask about your resume", placeholder="How can I improve my resume?")
                if st.button("Send") and user_question:
                    response = requests.post(f"{API_BASE_URL}/chat", json={"question": user_question, "session_id": "default", "job_description": job_description}, timeout=120)
                    reply = response.json().get("reply", "") if response.ok else response.text
                    st.session_state["chat_history"].append({"role": "You", "content": user_question})
                    st.session_state["chat_history"].append({"role": "AI", "content": reply})
                    st.rerun()

            with tab4:
                st.subheader("Resume Rewrite")
                if st.button("Generate Rewrite"):
                    payload = {"resume_text": result.get("summary", "") + "\n" + "\n".join(result.get("strengths", [])), "job_description": job_description, "session_id": "default"}
                    response = requests.post(f"{API_BASE_URL}/rewrite-summary", json=payload, timeout=120)
                    if response.ok:
                        rewrite = response.json()
                        st.write("**Career Summary**")
                        st.write(rewrite.get("career_summary", ""))
                        st.write("**Project Rewrites**")
                        for item in rewrite.get("project_rewrites", []):
                            st.write(f"- {item}")
                    else:
                        st.error(response.text)

            with tab5:
                st.subheader("Interview Prep")
                if st.button("Generate Interview Questions"):
                    payload = {"resume_text": result.get("summary", "") + "\n" + "\n".join(result.get("strengths", [])), "job_description": job_description}
                    response = requests.post(f"{API_BASE_URL}/interview-questions", json=payload, timeout=120)
                    if response.ok:
                        data = response.json()
                        for question in data.get("interview_questions", []):
                            st.write(f"- {question}")
                    else:
                        st.error(response.text)

            with tab6:
                st.subheader("Learning Roadmap")
                st.write("Suggested next steps: strengthen measurable impact statements, add missing domain-specific skills, and tailor the resume for the target role.")

            if st.button("Download JSON Report"):
                report_bytes = json.dumps(result, indent=2).encode("utf-8")
                st.download_button("Download", report_bytes, file_name="resume_review.json", mime="application/json")
        else:
            st.error(f"Review failed: {response.text}")
else:
    st.info("Upload a resume and optionally a job description, then click Analyze Resume.")
