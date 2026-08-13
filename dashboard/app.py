import os
import sys
import json
import csv
from pathlib import Path

import streamlit as st
import pandas as pd


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

APP_DIR = BASE_DIR / "app"
DATA_DIR = BASE_DIR / "data"
RESUMES_DIR = DATA_DIR / "resumes"
OUTPUT_DIR = BASE_DIR / "output"

JOB_DESCRIPTION_PATH = DATA_DIR / "job_description.txt"
JSON_OUTPUT_PATH = OUTPUT_DIR / "ranked_candidates.json"
CSV_OUTPUT_PATH = OUTPUT_DIR / "ranked_candidates.csv"


# Make the app folder available for imports
sys.path.insert(0, str(APP_DIR))


# ============================================================
# IMPORT PROJECT MODULES
# ============================================================

from resume_parser import (
    extract_resume_text,
    extract_resume_information
)

from jd_parser import parse_job_description

from similarity import calculate_similarity

from scoring import (
    extract_candidate_skills,
    calculate_skill_match,
    extract_experience_years,
    calculate_experience_match,
    calculate_education_match,
    calculate_final_score,
    generate_reasoning
)


# ============================================================
# CREATE REQUIRED DIRECTORIES
# ============================================================

DATA_DIR.mkdir(exist_ok=True)
RESUMES_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Resume Screening Agent",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 48px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .subtitle {
        font-size: 20px;
        color: #9aa4b2;
        margin-bottom: 35px;
    }

    .section-title {
        font-size: 30px;
        font-weight: 700;
        margin-top: 25px;
        margin-bottom: 20px;
    }

    .top-candidate {
        padding: 35px;
        border-radius: 18px;
        border: 1px solid #355cdb;
        background: linear-gradient(
            135deg,
            #172554,
            #111827
        );
        text-align: center;
        margin-top: 25px;
        margin-bottom: 35px;
    }

    .top-label {
        font-size: 18px;
        color: #7db7ff;
        font-weight: 600;
    }

    .top-name {
        font-size: 38px;
        font-weight: 700;
        margin-top: 15px;
    }

    .top-email {
        font-size: 17px;
        color: #aeb8c8;
        margin-top: 8px;
    }

    .top-score {
        font-size: 50px;
        font-weight: 700;
        color: #65a9ff;
        margin-top: 20px;
    }

    .status-box {
        padding: 18px;
        border-radius: 12px;
        background: #173f2c;
        color: #5ee79a;
        font-weight: 600;
        margin-bottom: 15px;
    }

    .upload-box {
        padding: 20px;
        border-radius: 15px;
        border: 1px solid #334155;
        background: #111827;
        margin-bottom: 20px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# SESSION STATE
# ============================================================

if "candidates" not in st.session_state:
    st.session_state.candidates = []

if "job_description" not in st.session_state:
    st.session_state.job_description = ""

if "screening_done" not in st.session_state:
    st.session_state.screening_done = False

if "uploaded_resume_names" not in st.session_state:
    st.session_state.uploaded_resume_names = []


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def read_uploaded_file(uploaded_file):
    """
    Convert TXT/PDF/DOCX uploaded file into text.
    """

    file_extension = Path(uploaded_file.name).suffix.lower()

    if file_extension == ".txt":

        return uploaded_file.getvalue().decode(
            "utf-8",
            errors="ignore"
        )

    # Save temporarily so existing resume parser can read it
    temp_dir = BASE_DIR / "temp_uploads"
    temp_dir.mkdir(exist_ok=True)

    temp_path = temp_dir / uploaded_file.name

    with open(temp_path, "wb") as file:
        file.write(uploaded_file.getvalue())

    try:

        text = extract_resume_text(
            str(temp_path)
        )

        return text

    finally:

        try:
            temp_path.unlink()
        except Exception:
            pass


def save_uploaded_resume(uploaded_file):
    """
    Save uploaded resume into data/resumes.
    """

    safe_name = Path(uploaded_file.name).name

    destination = RESUMES_DIR / safe_name

    # Prevent accidental overwrite
    if destination.exists():

        stem = destination.stem
        suffix = destination.suffix

        counter = 1

        while destination.exists():

            destination = (
                RESUMES_DIR /
                f"{stem}_{counter}{suffix}"
            )

            counter += 1

    with open(destination, "wb") as file:
        file.write(uploaded_file.getvalue())

    return destination


def process_uploaded_resume(
    resume_path,
    job_description,
    job_requirements
):
    """
    Process one resume using the existing
    resume screening engine.
    """

    resume_text = extract_resume_text(
        str(resume_path)
    )

    candidate = extract_resume_information(
        resume_text
    )

    # --------------------------------------------------------
    # NLP SIMILARITY
    # --------------------------------------------------------

    nlp_score = calculate_similarity(
        job_description,
        resume_text
    )

    # --------------------------------------------------------
    # SKILLS
    # --------------------------------------------------------

    candidate_skills = extract_candidate_skills(
        candidate["skills_text"]
    )

    skill_result = calculate_skill_match(
        job_requirements["required_skills"],
        candidate_skills
    )

    # --------------------------------------------------------
    # EXPERIENCE
    # --------------------------------------------------------

    candidate_experience_years = (
        extract_experience_years(
            candidate["experience"]
        )
    )

    experience_score = calculate_experience_match(
        job_requirements[
            "minimum_experience_years"
        ],
        candidate_experience_years
    )

    # --------------------------------------------------------
    # EDUCATION
    # --------------------------------------------------------

    education_score = calculate_education_match(
        job_requirements[
            "education_requirement"
        ],
        candidate["education"]
    )

    # --------------------------------------------------------
    # FINAL SCORE
    # --------------------------------------------------------

    final_score = calculate_final_score(
        nlp_score,
        skill_result["score"],
        experience_score,
        education_score
    )

    reasoning = generate_reasoning(
        nlp_score,
        skill_result["score"],
        experience_score,
        education_score,
        skill_result["matched_skills"],
        skill_result["missing_skills"]
    )

    return {
        "candidate": candidate,
        "resume_file": os.path.basename(
            resume_path
        ),
        "nlp_score": round(
            float(nlp_score),
            2
        ),
        "skill_score": round(
            float(skill_result["score"]),
            2
        ),
        "experience_score": round(
            float(experience_score),
            2
        ),
        "education_score": round(
            float(education_score),
            2
        ),
        "final_score": round(
            float(final_score),
            2
        ),
        "matched_skills": skill_result[
            "matched_skills"
        ],
        "missing_skills": skill_result[
            "missing_skills"
        ],
        "reasoning": reasoning
    }


def get_recommendation(score):

    if score >= 70:
        return "🟢 Strong Match"

    elif score >= 55:
        return "🟡 Good Match"

    else:
        return "🔴 Weak Match"


def save_results(candidates):

    # --------------------------------------------------------
    # JSON
    # --------------------------------------------------------

    with open(
        JSON_OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            candidates,
            file,
            indent=4,
            ensure_ascii=False
        )

    # --------------------------------------------------------
    # CSV
    # --------------------------------------------------------

    rows = []

    for rank, result in enumerate(
        candidates,
        start=1
    ):

        candidate = result["candidate"]

        rows.append({
            "Rank": rank,
            "Candidate Name": candidate.get(
                "name",
                "Unknown"
            ),
            "Email": candidate.get(
                "email",
                ""
            ),
            "Resume File": result[
                "resume_file"
            ],
            "NLP Score": result[
                "nlp_score"
            ],
            "Skill Score": result[
                "skill_score"
            ],
            "Experience Score": result[
                "experience_score"
            ],
            "Education Score": result[
                "education_score"
            ],
            "Final Score": result[
                "final_score"
            ],
            "Recommendation": get_recommendation(
                result["final_score"]
            ),
            "Matched Skills": ", ".join(
                result["matched_skills"]
            ),
            "Missing Skills": ", ".join(
                result["missing_skills"]
            )
        })

    dataframe = pd.DataFrame(rows)

    dataframe.to_csv(
        CSV_OUTPUT_PATH,
        index=False
    )


def load_existing_results():

    if not JSON_OUTPUT_PATH.exists():
        return []

    try:

        with open(
            JSON_OUTPUT_PATH,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        return data

    except Exception:

        return []


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        "# 📄 Resume Agent"
    )

    st.markdown(
        "### Navigation"
    )

    page = st.radio(
        "Go to",
        [
            "🏠 Dashboard",
            "👥 Candidates",
            "📊 Analytics"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown(
        "### System Status"
    )

    st.success(
        "🟢 Screening Engine: Active"
    )

    candidate_count = len(
        st.session_state.candidates
    )

    if candidate_count == 0:

        candidate_count = len(
            load_existing_results()
        )

    st.success(
        f"👥 {candidate_count} Candidates Loaded"
    )

    st.divider()

    st.markdown(
        """
        **AI Resume Screening & Candidate Ranking System**

        Automatically analyzes resumes,
        matches job requirements,
        calculates candidate scores,
        and ranks applicants.
        """
    )

    st.divider()

    st.markdown(
        "### 📥 Export Results"
    )

    if CSV_OUTPUT_PATH.exists():

        with open(
            CSV_OUTPUT_PATH,
            "rb"
        ) as file:

            st.download_button(
                label="Download CSV",
                data=file,
                file_name="ranked_candidates.csv",
                mime="text/csv"
            )

    if JSON_OUTPUT_PATH.exists():

        with open(
            JSON_OUTPUT_PATH,
            "rb"
        ) as file:

            st.download_button(
                label="Download JSON",
                data=file,
                file_name="ranked_candidates.json",
                mime="application/json"
            )


# ============================================================
# LOAD EXISTING RESULTS
# ============================================================

if (
    not st.session_state.candidates
    and JSON_OUTPUT_PATH.exists()
):

    st.session_state.candidates = (
        load_existing_results()
    )


# ============================================================
# DASHBOARD PAGE
# ============================================================

if page == "🏠 Dashboard":

    st.markdown(
        '<div class="main-title">📄 Resume Screening Agent</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'AI-powered resume screening, scoring and candidate ranking'
        '</div>',
        unsafe_allow_html=True
    )

    # ========================================================
    # JOB DESCRIPTION UPLOAD
    # ========================================================

    st.markdown(
        "## 📄 Upload Job Description"
    )

    st.info(
        "Upload the job description that will be "
        "used to screen and rank candidates."
    )

    job_file = st.file_uploader(
        "Choose a Job Description file",
        type=[
            "txt",
            "pdf",
            "docx"
        ],
        key="job_uploader"
    )

    if job_file is not None:

        st.success(
            f"Job Description selected: "
            f"{job_file.name}"
        )

    # ========================================================
    # RESUME UPLOAD
    # ========================================================

    st.markdown(
        "## 👥 Upload Resumes"
    )

    st.info(
        "Upload one or multiple candidate resumes "
        "for screening."
    )

    resume_files = st.file_uploader(
        "Choose Resume Files",
        type=[
            "txt",
            "pdf",
            "docx"
        ],
        accept_multiple_files=True,
        key="resume_uploader"
    )

    if resume_files:

        st.success(
            f"{len(resume_files)} resume(s) selected."
        )

        for resume in resume_files:

            st.write(
                f"📄 {resume.name}"
            )

    # ========================================================
    # START SCREENING
    # ========================================================

    st.markdown("")

    start_screening = st.button(
        "🚀 Start Resume Screening",
        type="primary",
        use_container_width=True
    )

    if start_screening:

        if job_file is None:

            st.error(
                "Please upload a Job Description first."
            )

        elif not resume_files:

            st.error(
                "Please upload at least one resume."
            )

        else:

            progress = st.progress(0)

            status = st.empty()

            try:

                # ------------------------------------------------
                # READ JOB DESCRIPTION
                # ------------------------------------------------

                status.info(
                    "Reading job description..."
                )

                job_description = (
                    read_uploaded_file(
                        job_file
                    )
                )

                if not job_description.strip():

                    raise ValueError(
                        "The job description is empty."
                    )

                # Save job description
                with open(
                    JOB_DESCRIPTION_PATH,
                    "w",
                    encoding="utf-8"
                ) as file:

                    file.write(
                        job_description
                    )

                # ------------------------------------------------
                # PARSE JOB REQUIREMENTS
                # ------------------------------------------------

                status.info(
                    "Analyzing job requirements..."
                )

                job_requirements = (
                    parse_job_description(
                        job_description
                    )
                )

                progress.progress(15)

                # ------------------------------------------------
                # SAVE RESUMES
                # ------------------------------------------------

                saved_resumes = []

                for index, uploaded_resume in enumerate(
                    resume_files
                ):

                    status.info(
                        f"Saving resume "
                        f"{index + 1}/{len(resume_files)}..."
                    )

                    path = save_uploaded_resume(
                        uploaded_resume
                    )

                    saved_resumes.append(path)

                progress.progress(25)

                # ------------------------------------------------
                # PROCESS RESUMES
                # ------------------------------------------------

                results = []

                for index, resume_path in enumerate(
                    saved_resumes
                ):

                    status.info(
                        f"Screening "
                        f"{index + 1}/{len(saved_resumes)}: "
                        f"{resume_path.name}"
                    )

                    try:

                        result = process_uploaded_resume(
                            resume_path,
                            job_description,
                            job_requirements
                        )

                        results.append(result)

                    except Exception as error:

                        st.warning(
                            f"Could not process "
                            f"{resume_path.name}: "
                            f"{error}"
                        )

                    progress_value = (
                        25
                        +
                        int(
                            70 *
                            (
                                (index + 1)
                                /
                                len(saved_resumes)
                            )
                        )
                    )

                    progress.progress(
                        min(progress_value, 95)
                    )

                # ------------------------------------------------
                # SORT
                # ------------------------------------------------

                results.sort(
                    key=lambda item:
                    item["final_score"],
                    reverse=True
                )

                # ------------------------------------------------
                # SAVE
                # ------------------------------------------------

                save_results(results)

                # ------------------------------------------------
                # SESSION STATE
                # ------------------------------------------------

                st.session_state.candidates = (
                    results
                )

                st.session_state.job_description = (
                    job_description
                )

                st.session_state.screening_done = True

                progress.progress(100)

                status.success(
                    "✅ Screening completed successfully!"
                )

                st.rerun()

            except Exception as error:

                progress.empty()

                status.empty()

                st.error(
                    f"Screening failed: {error}"
                )

    # ========================================================
    # RESULTS
    # ========================================================

    candidates = st.session_state.candidates

    if candidates:

        # ----------------------------------------------------
        # METRICS
        # ----------------------------------------------------

        total_candidates = len(
            candidates
        )

        scores = [
            float(
                candidate["final_score"]
            )
            for candidate in candidates
        ]

        average_score = sum(scores) / len(
            scores
        )

        top_score = max(scores)

        strong_matches = sum(
            1
            for score in scores
            if score >= 70
        )

        st.markdown(
            "## 📊 Screening Overview"
        )

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "👥 Total Candidates",
                total_candidates
            )

        with col2:

            st.metric(
                "📊 Average Score",
                f"{average_score:.2f}%"
            )

        with col3:

            st.metric(
                "🏆 Top Score",
                f"{top_score:.2f}%"
            )

        with col4:

            st.metric(
                "⭐ Strong Matches",
                strong_matches
            )

        # ----------------------------------------------------
        # TOP CANDIDATE
        # ----------------------------------------------------

        top_candidate = candidates[0]

        top_info = top_candidate[
            "candidate"
        ]

        top_name = top_info.get(
            "name",
            "Unknown Candidate"
        )

        top_email = top_info.get(
            "email",
            "No email available"
        )

        st.markdown(
            "## 🏆 Top Ranked Candidate"
        )

        st.success(
            f"🏆 **{top_name}**\n\n"
            f"📧 {top_email}\n\n"
            f"### {top_candidate['final_score']:.2f}%\n\n"
            f"Final Candidate Score"
        )

        # ----------------------------------------------------
        # RANKING TABLE
        # ----------------------------------------------------

        st.markdown(
            "## 🏆 Candidate Ranking"
        )

        ranking_rows = []

        for rank, result in enumerate(
            candidates,
            start=1
        ):

            candidate = result[
                "candidate"
            ]

            ranking_rows.append({
                "Rank": rank,
                "Candidate": candidate.get(
                    "name",
                    "Unknown"
                ),
                "Email": candidate.get(
                    "email",
                    ""
                ),
                "Final Score": result[
                    "final_score"
                ],
                "NLP Score": result[
                    "nlp_score"
                ],
                "Skill Score": result[
                    "skill_score"
                ],
                "Experience": result[
                    "experience_score"
                ],
                "Education": result[
                    "education_score"
                ],
                "Recommendation":
                    get_recommendation(
                        result[
                            "final_score"
                        ]
                    )
            })

        ranking_df = pd.DataFrame(
            ranking_rows
        )

        st.dataframe(
            ranking_df,
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# CANDIDATES PAGE
# ============================================================

elif page == "👥 Candidates":

    st.markdown(
        '<div class="main-title">👥 Candidates</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Detailed candidate screening results'
        '</div>',
        unsafe_allow_html=True
    )

    candidates = st.session_state.candidates

    if not candidates:

        st.warning(
            "No candidates available. "
            "Go to Dashboard and run screening first."
        )

    else:

        candidate_names = []

        for candidate in candidates:

            candidate_names.append(
                candidate[
                    "candidate"
                ].get(
                    "name",
                    "Unknown"
                )
            )

        selected_name = st.selectbox(
            "Select a candidate",
            candidate_names
        )

        selected = None

        for candidate in candidates:

            if (
                candidate[
                    "candidate"
                ].get(
                    "name",
                    "Unknown"
                )
                ==
                selected_name
            ):

                selected = candidate
                break

        if selected:

            candidate_info = selected[
                "candidate"
            ]

            st.markdown(
                "## " +
                candidate_info.get(
                    "name",
                    "Unknown"
                )
            )

            st.write(
                "📧 " +
                candidate_info.get(
                    "email",
                    "No email available"
                )
            )

            st.markdown(
                "## 📊 Score Breakdown"
            )

            c1, c2, c3, c4, c5 = st.columns(5)

            with c1:

                st.metric(
                    "Final Score",
                    f"{selected['final_score']:.2f}%"
                )

            with c2:

                st.metric(
                    "NLP",
                    f"{selected['nlp_score']:.2f}%"
                )

            with c3:

                st.metric(
                    "Skills",
                    f"{selected['skill_score']:.2f}%"
                )

            with c4:

                st.metric(
                    "Experience",
                    f"{selected['experience_score']:.2f}%"
                )

            with c5:

                st.metric(
                    "Education",
                    f"{selected['education_score']:.2f}%"
                )

            st.markdown(
                "## 🛠️ Skills"
            )

            skill_col1, skill_col2 = st.columns(2)

            with skill_col1:

                st.subheader(
                    "✅ Matched Skills"
                )

                matched = selected[
                    "matched_skills"
                ]

                if matched:

                    for skill in matched:

                        st.success(
                            skill
                        )

                else:

                    st.write(
                        "No matched skills."
                    )

            with skill_col2:

                st.subheader(
                    "❌ Missing Skills"
                )

                missing = selected[
                    "missing_skills"
                ]

                if missing:

                    for skill in missing:

                        st.error(
                            skill
                        )

                else:

                    st.write(
                        "No missing skills."
                    )

            st.markdown(
                "## 🎓 Education"
            )

            st.info(
                candidate_info.get(
                    "education",
                    "Not available"
                )
            )

            st.markdown(
                "## 💼 Experience"
            )

            st.info(
                candidate_info.get(
                    "experience",
                    "Not available"
                )
            )

            st.markdown(
                "## 🧠 Screening Reasoning"
            )

            reasoning = selected.get(
                "reasoning",
                []
            )

            if reasoning:

                for reason in reasoning:

                    st.write(
                        "• " + str(reason)
                    )

            else:

                st.write(
                    "No reasoning available."
                )

            st.markdown(
                "## 📄 Resume"
            )

            st.write(
                selected.get(
                    "resume_file",
                    "Unknown"
                )
            )


# ============================================================
# ANALYTICS PAGE
# ============================================================

elif page == "📊 Analytics":

    st.markdown(
        '<div class="main-title">📊 Analytics</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Candidate score analysis and screening statistics'
        '</div>',
        unsafe_allow_html=True
    )

    candidates = st.session_state.candidates

    if not candidates:

        st.warning(
            "No candidate data available."
        )

    else:

        analytics_rows = []

        for candidate in candidates:

            info = candidate[
                "candidate"
            ]

            analytics_rows.append({
                "Candidate": info.get(
                    "name",
                    "Unknown"
                ),
                "Final Score": candidate[
                    "final_score"
                ],
                "NLP Score": candidate[
                    "nlp_score"
                ],
                "Skill Score": candidate[
                    "skill_score"
                ],
                "Experience Score": candidate[
                    "experience_score"
                ],
                "Education Score": candidate[
                    "education_score"
                ]
            })

        analytics_df = pd.DataFrame(
            analytics_rows
        )

        # ----------------------------------------------------
        # SCORE DISTRIBUTION
        # ----------------------------------------------------

        st.markdown(
            "## 📈 Candidate Score Distribution"
        )

        score_chart = analytics_df.set_index(
            "Candidate"
        )[
            "Final Score"
        ]

        st.bar_chart(
            score_chart,
            use_container_width=True
        )

        # ----------------------------------------------------
        # SCORE COMPARISON
        # ----------------------------------------------------

        st.markdown(
            "## 📊 Score Component Comparison"
        )

        comparison_df = analytics_df.set_index(
            "Candidate"
        )[
            [
                "NLP Score",
                "Skill Score",
                "Experience Score",
                "Education Score"
            ]
        ]

        st.bar_chart(
            comparison_df,
            use_container_width=True
        )

        # ----------------------------------------------------
        # STATISTICS
        # ----------------------------------------------------

        st.markdown(
            "## 📋 Screening Statistics"
        )

        s1, s2, s3 = st.columns(3)

        with s1:

            st.metric(
                "Highest Score",
                f"{analytics_df['Final Score'].max():.2f}%"
            )

        with s2:

            st.metric(
                "Lowest Score",
                f"{analytics_df['Final Score'].min():.2f}%"
            )

        with s3:

            st.metric(
                "Average Score",
                f"{analytics_df['Final Score'].mean():.2f}%"
            )

        # ----------------------------------------------------
        # FULL ANALYTICS TABLE
        # ----------------------------------------------------

        st.markdown(
            "## 📑 Detailed Analytics"
        )

        st.dataframe(
            analytics_df,
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "AI Resume Screening & Candidate Ranking System | "
    "Built with Python, NLP and Streamlit"
)