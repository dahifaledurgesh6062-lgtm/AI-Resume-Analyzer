
import json

import pandas as pd
import streamlit as st

from resume_parser import extract_text_from_pdf
from ai_analyzer import analyze_resume, match_job_description
from report import make_pdf_report


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Smart AI Resume Analyzer",
    page_icon="🧠",
    layout="wide"
)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 2rem;
        max-width: 1200px;
    }

    h1, h2, h3 {
        letter-spacing: -0.025em;
    }

    div[data-testid="stMetric"] {
        border: 1px solid #d7dce5;
        border-radius: 14px;
        padding: 14px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("🧠 Smart AI Resume Analyzer")
st.caption(
    "AI-powered resume analysis, job recommendations "
    "and career guidance"
)

# ==========================================
# SESSION STATE
# ==========================================

if "analysis" not in st.session_state:
    st.session_state.analysis = None

if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""

if "job_match" not in st.session_state:
    st.session_state.job_match = None


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.header("📄 Resume Upload")

    uploaded = st.file_uploader(
        "Upload Resume PDF",
        type=["pdf"]
    )

    analyze = st.button(
        "✨ Analyze Resume",
        type="primary",
        use_container_width=True
    )


# ==========================================
# RESUME ANALYSIS
# ==========================================

if analyze:

    if uploaded is None:

        st.warning("Please upload a resume PDF first.")

    else:

        try:

            with st.spinner(
                "Extracting resume and analyzing with Gemini..."
            ):

                resume_text = extract_text_from_pdf(uploaded)

                if not resume_text or not resume_text.strip():
                    raise ValueError(
                        "Could not extract text from PDF. "
                        "Please upload a text-based resume."
                    )

                # Target job role is no longer required
                result = analyze_resume(resume_text)

            st.session_state.resume_text = resume_text
            st.session_state.analysis = result

            # Clear old job matching results
            st.session_state.job_match = None

            st.success("Resume analysis completed successfully!")

        except Exception as exc:

            st.error(f"Resume Analysis Error: {exc}")


# ==========================================
# CHECK ANALYSIS
# ==========================================

result = st.session_state.analysis

if not result:

    st.info(
        "Upload your resume and click Analyze Resume to start."
    )

    st.stop()


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def items(value):

    if isinstance(value, list):
        return value

    return [str(value)] if value else []


def show_list(title, value):

    st.subheader(title)

    data = items(value)

    if data:

        for entry in data:
            st.markdown(f"- {entry}")

    else:

        st.caption("Not available")


# ==========================================
# DASHBOARD TABS
# ==========================================

tabs = st.tabs(
    [
        "📊 Dashboard",
        "🎯 Jobs & Skills",
        "🧩 Job Match",
        "📝 Improve & Export"
    ]
)


# ==========================================
# TAB 1 - DASHBOARD
# ==========================================

with tabs[0]:

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Resume Score (AI estimate)",
        f"{result.get('resume_score', 0)} / 100"
    )

    c2.metric(
        "ATS Score (AI estimate)",
        f"{result.get('ats_score', 0)} / 100"
    )

    c3.metric(
        "Recommended Roles",
        len(items(result.get("recommended_jobs", [])))
    )

    st.subheader("📋 Resume Summary")

    st.write(result.get("summary", "Not available"))

    a, b = st.columns(2)

    with a:

        show_list(
            "✅ Strengths",
            result.get("strengths")
        )

    with b:

        show_list(
            "⚠️ Weaknesses",
            result.get("weaknesses")
        )

    show_list(
        "🔧 Resume Improvements",
        result.get("improvements")
    )

    show_list(
        "📌 Missing Resume Sections",
        result.get("missing_sections")
    )


# ==========================================
# TAB 2 - JOBS AND SKILLS
# ==========================================

with tabs[1]:

    st.header("🎯 AI Job Recommendations")

    jobs = [
        job
        for job in items(result.get("recommended_jobs"))
        if isinstance(job, dict)
    ]

    if jobs:

        chart_data = pd.DataFrame(
            [
                {
                    "Role": str(job.get("role", "Role")),
                    "Estimated Match %": job.get("match", 0)
                }
                for job in jobs
            ]
        )

        chart_data["Estimated Match %"] = (
            pd.to_numeric(
                chart_data["Estimated Match %"],
                errors="coerce"
            )
            .fillna(0)
            .clip(0, 100)
        )

        st.bar_chart(
            chart_data.set_index("Role")
        )

        for job in jobs:

            st.markdown(
                f"**{job.get('role', 'Role')}** — "
                f"{job.get('match', '?')}% estimated fit"
            )

            st.caption(
                job.get("reason", "")
            )

    else:

        st.info("No job recommendations available.")

    a, b = st.columns(2)

    with a:

        show_list(
            "💻 Technical Skills",
            result.get("technical_skills")
        )

    with b:

        show_list(
            "🤝 Soft Skills",
            result.get("soft_skills")
        )

    st.caption(
        "Job recommendations and matching scores "
        "are AI estimates, not live job vacancies."
    )


# ==========================================
# TAB 3 - JOB DESCRIPTION MATCHING
# ==========================================

with tabs[2]:

    st.header("🧩 Resume and Job Description Matching")

    jd = st.text_area(
        "Paste Job Description",
        height=220,
        key="job_description",
        placeholder=(
            "Enter job description "
        )
    )


    if st.button(
        "Compare Resume with Job",
        type="primary"
    ):

        if len(jd.strip()) < 10:

            st.warning(
                "Please enter at least 10 characters "
                "in the Job Description."
            )

        else:

            # Clear previous match before new comparison
            st.session_state.job_match = None

            try:

                with st.spinner(
                    "Comparing resume with job description..."
                ):

                    match_result = match_job_description(
                        st.session_state.resume_text,
                        jd
                    )

                st.session_state.job_match = match_result

                st.success(
                    "Job matching completed successfully!"
                )

            except Exception as exc:

                st.error(
                    f"Job Matching Error: {exc}"
                )

    match = st.session_state.job_match

    if match:

        st.metric(
            "Estimated Job Match",
            f"{match.get('match_score', 0)} / 100"
        )

        a, b = st.columns(2)

        with a:

            show_list(
                "✅ Matching Skills",
                match.get("matching_skills")
            )

        with b:

            show_list(
                "❌ Missing Skills",
                match.get("missing_skills")
            )

        st.subheader("Experience Fit")

        st.write(
            match.get("experience_fit", "Not available")
        )

        show_list(
            "ATS Improvement Tips",
            match.get("ats_tips")
        )

        st.subheader("Final Recommendation")

        st.write(
            match.get("recommendation", "Not available")
        )


# ==========================================
# TAB 4 - IMPROVE AND EXPORT
# ==========================================

with tabs[3]:

    st.header("📝 AI Resume Improvement")

    st.subheader(
        "Improved Professional Summary"
    )

    st.write(
        result.get(
            "improved_summary",
            "Not available"
        )
    )

    show_list(
        "Suggested Resume Bullet Points",
        result.get("improved_bullets")
    )

    st.caption(
        "Review AI-generated improvements carefully. "
        "Do not include experience or achievements "
        "that you cannot verify."
    )

    st.download_button(
        "⬇️ Download JSON Analysis",
        data=json.dumps(
            result,
            indent=2,
            ensure_ascii=False
        ),
        file_name="resume_analysis.json",
        mime="application/json"
    )

    try:

        pdf_data = make_pdf_report(result)

        st.download_button(
            "⬇️ Download PDF Report",
            data=pdf_data,
            file_name="resume_analysis.pdf",
            mime="application/pdf"
        )

    except Exception as exc:

        st.warning(
            f"PDF export unavailable: {exc}"
        )
