def normalize_skill(skill):
    """
    Normalize skill names so different forms
    can be compared consistently.
    """

    skill = skill.lower().strip()

    aliases = {
        "nlp": "natural language processing",
        "natural language processing": "natural language processing",
        "ml": "machine learning",
        "machine learning": "machine learning",
        "deep learning": "deep learning",
        "python": "python",
        "sql": "sql",
        "tensorflow": "tensorflow",
        "pytorch": "pytorch",
        "aws": "aws",
        "cloud computing": "cloud computing",
        "computer vision": "computer vision",
        "git": "git",
        "data analysis": "data analysis"
    }

    return aliases.get(skill, skill)


def extract_candidate_skills(skills_text):
    """
    Convert the candidate's skills section
    into a normalized list.
    """

    known_skills = [
        "Python",
        "Machine Learning",
        "Deep Learning",
        "SQL",
        "TensorFlow",
        "PyTorch",
        "Natural Language Processing",
        "NLP",
        "Computer Vision",
        "AWS",
        "Cloud Computing",
        "Git",
        "Data Analysis"
    ]

    text = skills_text.lower()

    candidate_skills = []

    for skill in known_skills:
        if skill.lower() in text:
            normalized = normalize_skill(skill)

            if normalized not in candidate_skills:
                candidate_skills.append(normalized)

    return candidate_skills


def calculate_skill_match(required_skills, candidate_skills):
    """
    Calculate how many required skills
    are present in the candidate's resume.
    """

    required = set(
        normalize_skill(skill)
        for skill in required_skills
    )

    candidate = set(
        normalize_skill(skill)
        for skill in candidate_skills
    )

    matched = sorted(required.intersection(candidate))

    missing = sorted(required - candidate)

    if len(required) == 0:
        score = 0

    else:
        score = (len(matched) / len(required)) * 100

    return {
        "score": round(score, 2),
        "matched_skills": matched,
        "missing_skills": missing
    }
def extract_experience_years(experience_text):
    """
    Estimate years of professional experience
    from the experience section.
    """

    import re

    if not experience_text:
        return 0

    # Look for patterns such as:
    # 2022 - Present
    # 2020 - 2024
    # 2019 - 2021

    matches = re.findall(
        r"(20\d{2})\s*[-–]\s*(20\d{2}|present)",
        experience_text.lower()
    )

    total_years = 0

    for start, end in matches:

        start_year = int(start)

        if end == "present":
            from datetime import datetime
            end_year = datetime.now().year
        else:
            end_year = int(end)

        if end_year >= start_year:
            total_years += end_year - start_year

    return total_years


def extract_experience_years(experience_text):
    """
    Estimate years of professional experience
    from the experience section.
    """

    import re

    if not experience_text:
        return 0

    matches = re.findall(
        r"(20\d{2})\s*[-–]\s*(20\d{2}|present)",
        experience_text.lower()
    )

    total_years = 0

    for start, end in matches:

        start_year = int(start)

        if end == "present":
            from datetime import datetime
            end_year = datetime.now().year
        else:
            end_year = int(end)

        if end_year >= start_year:
            total_years += end_year - start_year

    return total_years


def calculate_experience_match(
    required_years,
    candidate_years
):
    """
    Compare candidate experience against
    the job requirement.
    """

    if required_years <= 0:
        return 100.0

    score = (
        candidate_years / required_years
    ) * 100

    score = min(score, 100)

    return round(score, 2)
def calculate_education_match(
    required_education,
    candidate_education
):
    """
    Compare the required education with
    the candidate's education.
    """

    if not required_education:
        return 100.0

    required = required_education.lower()
    candidate = candidate_education.lower()

    bachelor_keywords = [
        "bachelor",
        "b.tech",
        "btech",
        "b.e",
        "be ",
        "b.sc",
        "bca"
    ]

    if "bachelor" in required:

        for keyword in bachelor_keywords:

            if keyword in candidate:
                return 100.0

        return 0.0

    return 100.0
def calculate_final_score(
    nlp_score,
    skill_score,
    experience_score,
    education_score
):
    """
    Calculate the final candidate score.

    Weights:
    NLP similarity    = 40%
    Skill match       = 35%
    Experience match  = 15%
    Education match   = 10%
    """

    final_score = (
        nlp_score * 0.40
        + skill_score * 0.35
        + experience_score * 0.15
        + education_score * 0.10
    )

    return round(final_score, 2)
def generate_reasoning(
    nlp_score,
    skill_score,
    experience_score,
    education_score,
    matched_skills,
    missing_skills
):
    """
    Generate a simple explanation for the candidate score.
    """

    reasons = []

    # NLP
    if nlp_score >= 75:
        reasons.append(
            "Strong semantic similarity with the job description."
        )
    elif nlp_score >= 50:
        reasons.append(
            "Moderate semantic similarity with the job description."
        )
    else:
        reasons.append(
            "Low semantic similarity with the job description."
        )

    # Skills
    if skill_score >= 80:
        reasons.append(
            "Matches most of the required technical skills."
        )
    elif skill_score >= 50:
        reasons.append(
            "Matches several of the required technical skills."
        )
    else:
        reasons.append(
            "Matches only a limited number of required skills."
        )

    # Experience
    if experience_score >= 100:
        reasons.append(
            "Meets or exceeds the required experience."
        )
    else:
        reasons.append(
            "Does not fully meet the required experience."
        )

    # Education
    if education_score >= 100:
        reasons.append(
            "Meets the education requirement."
        )
    else:
        reasons.append(
            "Does not meet the education requirement."
        )

    # Missing skills
    if missing_skills:
        reasons.append(
            "Missing skills: "
            + ", ".join(missing_skills)
            + "."
        )

    return reasons