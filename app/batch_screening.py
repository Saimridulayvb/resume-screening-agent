import os
import json
import csv
import numbers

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
# CONFIGURATION
# ============================================================

JOB_DESCRIPTION_PATH = "data/job_description.txt"
RESUMES_FOLDER = "data/resumes"

OUTPUT_FOLDER = "output"

JSON_OUTPUT_PATH = os.path.join(
    OUTPUT_FOLDER,
    "ranked_candidates.json"
)

CSV_OUTPUT_PATH = os.path.join(
    OUTPUT_FOLDER,
    "ranked_candidates.csv"
)


# ============================================================
# JSON SERIALIZATION HELPER
# ============================================================

def convert_for_json(value):
    """
    Convert NumPy/Python numeric values and other objects
    into JSON-compatible Python values.
    """

    # Normal Python numbers
    if isinstance(value, numbers.Number):
        return float(value)

    # Dictionaries
    if isinstance(value, dict):
        return {
            str(key): convert_for_json(val)
            for key, val in value.items()
        }

    # Lists / tuples / sets
    if isinstance(value, (list, tuple, set)):
        return [
            convert_for_json(item)
            for item in value
        ]

    # Strings, booleans, None
    if (
        value is None
        or isinstance(value, (str, bool))
    ):
        return value

    # NumPy objects such as float32/int64
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            pass

    # Final fallback
    return str(value)


# ============================================================
# PROCESS ONE RESUME
# ============================================================

def process_resume(
    resume_path,
    job_description,
    job_requirements
):

    # --------------------------------------------------------
    # READ RESUME
    # --------------------------------------------------------

    resume_text = extract_resume_text(
        resume_path
    )

    # --------------------------------------------------------
    # EXTRACT CANDIDATE INFORMATION
    # --------------------------------------------------------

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
    # SKILL MATCH
    # --------------------------------------------------------

    candidate_skills = extract_candidate_skills(
        candidate["skills_text"]
    )

    skill_result = calculate_skill_match(
        job_requirements["required_skills"],
        candidate_skills
    )

    # --------------------------------------------------------
    # EXPERIENCE MATCH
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
    # EDUCATION MATCH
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

    # --------------------------------------------------------
    # REASONING
    # --------------------------------------------------------

    reasoning = generate_reasoning(
        nlp_score,
        skill_result["score"],
        experience_score,
        education_score,
        skill_result["matched_skills"],
        skill_result["missing_skills"]
    )

    # --------------------------------------------------------
    # CREATE RESULT
    # --------------------------------------------------------

    result = {
        "candidate": candidate,

        "resume_file": os.path.basename(
            resume_path
        ),

        "nlp_score": nlp_score,

        "skill_score": skill_result["score"],

        "experience_score": experience_score,

        "education_score": education_score,

        "final_score": final_score,

        "matched_skills": skill_result[
            "matched_skills"
        ],

        "missing_skills": skill_result[
            "missing_skills"
        ],

        "reasoning": reasoning
    }

    # --------------------------------------------------------
    # CONVERT ALL VALUES TO JSON-SAFE VALUES
    # --------------------------------------------------------

    return convert_for_json(result)


# ============================================================
# SAVE JSON OUTPUT
# ============================================================

def save_json(results):

    os.makedirs(
        OUTPUT_FOLDER,
        exist_ok=True
    )

    with open(
        JSON_OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print()
    print(
        "JSON output saved to:",
        JSON_OUTPUT_PATH
    )


# ============================================================
# SAVE CSV OUTPUT
# ============================================================

def save_csv(results):

    os.makedirs(
        OUTPUT_FOLDER,
        exist_ok=True
    )

    with open(
        CSV_OUTPUT_PATH,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        # ----------------------------------------------------
        # CSV HEADER
        # ----------------------------------------------------

        writer.writerow([
            "Rank",
            "Candidate Name",
            "Email",
            "Resume File",
            "NLP Score",
            "Skill Score",
            "Experience Score",
            "Education Score",
            "Final Score",
            "Matched Skills",
            "Missing Skills",
            "Reasoning"
        ])

        # ----------------------------------------------------
        # CSV DATA
        # ----------------------------------------------------

        for rank, result in enumerate(
            results,
            start=1
        ):

            candidate = result.get(
                "candidate",
                {}
            )

            writer.writerow([
                rank,

                candidate.get(
                    "name",
                    "Unknown"
                ),

                candidate.get(
                    "email",
                    ""
                ),

                result.get(
                    "resume_file",
                    ""
                ),

                result.get(
                    "nlp_score",
                    0
                ),

                result.get(
                    "skill_score",
                    0
                ),

                result.get(
                    "experience_score",
                    0
                ),

                result.get(
                    "education_score",
                    0
                ),

                result.get(
                    "final_score",
                    0
                ),

                ", ".join(
                    map(
                        str,
                        result.get(
                            "matched_skills",
                            []
                        )
                    )
                ),

                ", ".join(
                    map(
                        str,
                        result.get(
                            "missing_skills",
                            []
                        )
                    )
                ),

                " | ".join(
                    map(
                        str,
                        result.get(
                            "reasoning",
                            []
                        )
                    )
                )
            ])

    print(
        "CSV output saved to:",
        CSV_OUTPUT_PATH
    )


# ============================================================
# DISPLAY FINAL RANKING
# ============================================================

def display_ranking(results):

    print()
    print("=" * 70)
    print("FINAL RANKING")
    print("=" * 70)

    if not results:

        print()
        print(
            "No resumes were successfully processed."
        )

        return

    for rank, result in enumerate(
        results,
        start=1
    ):

        candidate = result.get(
            "candidate",
            {}
        )

        name = candidate.get(
            "name",
            "Unknown Candidate"
        )

        print()
        print(
            f"#{rank} {name}"
        )

        print(
            "Resume:",
            result.get(
                "resume_file",
                ""
            )
        )

        print(
            "Final Score:",
            round(
                float(
                    result.get(
                        "final_score",
                        0
                    )
                ),
                2
            ),
            "%"
        )

        print(
            "NLP Score:",
            round(
                float(
                    result.get(
                        "nlp_score",
                        0
                    )
                ),
                2
            ),
            "%"
        )

        print(
            "Skill Score:",
            round(
                float(
                    result.get(
                        "skill_score",
                        0
                    )
                ),
                2
            ),
            "%"
        )

        print(
            "Experience Score:",
            round(
                float(
                    result.get(
                        "experience_score",
                        0
                    )
                ),
                2
            ),
            "%"
        )

        print(
            "Education Score:",
            round(
                float(
                    result.get(
                        "education_score",
                        0
                    )
                ),
                2
            ),
            "%"
        )

        matched = result.get(
            "matched_skills",
            []
        )

        missing = result.get(
            "missing_skills",
            []
        )

        print(
            "Matched Skills:",
            ", ".join(
                map(str, matched)
            )
        )

        print(
            "Missing Skills:",
            ", ".join(
                map(str, missing)
            )
        )

        print("Reasoning:")

        for reason in result.get(
            "reasoning",
            []
        ):

            print(
                " -",
                reason
            )

        print("-" * 70)


# ============================================================
# MAIN BATCH SCREENING
# ============================================================

def main():

    print()
    print("=" * 70)
    print("RESUME SCREENING AGENT")
    print("=" * 70)

    # --------------------------------------------------------
    # CREATE OUTPUT FOLDER
    # --------------------------------------------------------

    os.makedirs(
        OUTPUT_FOLDER,
        exist_ok=True
    )

    # --------------------------------------------------------
    # CHECK JOB DESCRIPTION
    # --------------------------------------------------------

    if not os.path.exists(
        JOB_DESCRIPTION_PATH
    ):

        print()
        print(
            "ERROR: Job description file not found:"
        )

        print(
            JOB_DESCRIPTION_PATH
        )

        return

    # --------------------------------------------------------
    # CHECK RESUME FOLDER
    # --------------------------------------------------------

    if not os.path.exists(
        RESUMES_FOLDER
    ):

        print()
        print(
            "ERROR: Resumes folder not found:"
        )

        print(
            RESUMES_FOLDER
        )

        return

    # --------------------------------------------------------
    # LOAD JOB DESCRIPTION
    # --------------------------------------------------------

    print()
    print(
        "Loading job description..."
    )

    with open(
        JOB_DESCRIPTION_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        job_description = file.read()

    # --------------------------------------------------------
    # PARSE JOB DESCRIPTION
    # --------------------------------------------------------

    print(
        "Parsing job description..."
    )

    job_requirements = parse_job_description(
        job_description
    )

    # --------------------------------------------------------
    # FIND ALL RESUMES
    # --------------------------------------------------------

    resume_files = []

    for filename in os.listdir(
        RESUMES_FOLDER
    ):

        if filename.lower().endswith(
            (
                ".txt",
                ".pdf",
                ".docx"
            )
        ):

            resume_files.append(
                os.path.join(
                    RESUMES_FOLDER,
                    filename
                )
            )

    # --------------------------------------------------------
    # SORT RESUMES
    # --------------------------------------------------------

    resume_files.sort()

    print()
    print(
        "Resumes found:",
        len(resume_files)
    )

    # --------------------------------------------------------
    # CHECK NUMBER OF RESUMES
    # --------------------------------------------------------

    if len(resume_files) == 0:

        print()
        print(
            "ERROR: No resumes found."
        )

        return

    if len(resume_files) < 10:

        print()
        print(
            "WARNING: Less than 10 resumes found."
        )

    # --------------------------------------------------------
    # PROCESS ALL RESUMES
    # --------------------------------------------------------

    print()
    print(
        "Processing resumes..."
    )

    print()

    results = []

    failed_resumes = []

    for index, resume_path in enumerate(
        resume_files,
        start=1
    ):

        filename = os.path.basename(
            resume_path
        )

        print(
            f"[{index}/{len(resume_files)}] "
            f"Processing {filename}..."
        )

        try:

            result = process_resume(
                resume_path,
                job_description,
                job_requirements
            )

            results.append(
                result
            )

            print(
                "    Score:",
                round(
                    float(
                        result["final_score"]
                    ),
                    2
                ),
                "%"
            )

        except Exception as error:

            print(
                "    ERROR:",
                error
            )

            failed_resumes.append(
                filename
            )

    # --------------------------------------------------------
    # SORT BY FINAL SCORE
    # --------------------------------------------------------

    results.sort(
        key=lambda result: float(
            result["final_score"]
        ),
        reverse=True
    )

    # --------------------------------------------------------
    # DISPLAY FINAL RANKING
    # --------------------------------------------------------

    display_ranking(
        results
    )

    # --------------------------------------------------------
    # SAVE JSON
    # --------------------------------------------------------

    save_json(
        results
    )

    # --------------------------------------------------------
    # SAVE CSV
    # --------------------------------------------------------

    save_csv(
        results
    )

    # --------------------------------------------------------
    # FINAL SUMMARY
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print("SCREENING COMPLETED")
    print("=" * 70)

    print()
    print(
        "Total resumes found:",
        len(resume_files)
    )

    print(
        "Successfully processed:",
        len(results)
    )

    print(
        "Failed:",
        len(failed_resumes)
    )

    if failed_resumes:

        print()
        print(
            "Failed resumes:"
        )

        for filename in failed_resumes:

            print(
                " -",
                filename
            )

    print()
    print(
        "Output files:"
    )

    print(
        " -",
        JSON_OUTPUT_PATH
    )

    print(
        " -",
        CSV_OUTPUT_PATH
    )

    print()
    print(
        "Resume screening completed successfully!"
    )


# ============================================================
# RUN PROGRAM
# ============================================================

if __name__ == "__main__":
    main()