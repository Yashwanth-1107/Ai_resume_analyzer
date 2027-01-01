
import streamlit as st
from groq import Groq
import pdfplumber
import os

# ---------------------------
# PAGE CONFIGURATION
# ---------------------------
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

# ---------------------------
# API KEY CONFIGURATION
# ---------------------------
api_key = st.secrets.get("GROQ_API_KEY") or os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("GROQ_API_KEY not found. Please configure your API key.")
    st.stop()

client = Groq(api_key=api_key)

# ---------------------------
# PDF TEXT EXTRACTION
# ---------------------------
def extract_text_from_pdf(file):
    text = ""

    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text += (page.extract_text() or "") + "\n"

    return text.strip()


# ---------------------------
# USER INTERFACE
# ---------------------------
st.title("📄 AI Resume Analyzer")

st.write(
    "Upload your resume and compare it with a job description."
)

# Resume upload
uploaded_file = st.file_uploader(
    "Upload Resume (PDF)",
    type=["pdf"]
)

# Job description
job_desc = st.text_area(
    "Paste Job Description",
    height=200,
    placeholder="Paste the job description here..."
)

# ---------------------------
# ANALYZE RESUME
# ---------------------------
if st.button("Analyze Resume", type="primary"):

    if not uploaded_file:
        st.warning("Please upload your resume.")
        st.stop()

    if not job_desc.strip():
        st.warning("Please enter a job description.")
        st.stop()

    with st.spinner("Analyzing your resume..."):

        try:
            # Extract resume text
            resume_text = extract_text_from_pdf(uploaded_file)

            if not resume_text:
                st.error(
                    "No readable text found in the PDF. "
                    "Please upload a text-based PDF."
                )
                st.stop()

            # AI prompt
            prompt = f"""
You are an expert ATS resume analyzer.

Compare the resume with the job description and provide:

1. Skill Match Score (0-100%)
2. Missing Skills
3. Strengths
4. Weaknesses
5. Resume Improvement Suggestions
6. Improved Resume Bullet Points

Be specific and base your analysis on the provided content.
Do not invent candidate experience or qualifications.

Resume:
{resume_text}

Job Description:
{job_desc}
"""

            # Groq API request
            response = client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_completion_tokens=2000
            )

            # Get AI response
            result = response.choices[0].message.content

            # Display result
            st.subheader("📊 Analysis Result")
            st.markdown(result or "No analysis returned.")

        except Exception as e:
            st.error(f"Error during resume analysis: {e}")
