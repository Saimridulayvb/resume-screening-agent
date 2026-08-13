import re


def extract_required_skills(job_description):
    """
    Extract important technical skills from the job description.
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

    jd_lower = job_description.lower()

    found_skills = []

    for skill in known_skills:
        if skill.lower() in jd_lower:
            found_skills.append(skill)

    return found_skills


def extract_experience_requirement(job_description):
    """
    Extract the minimum years of experience.
    """

    pattern = r"(\d+)\+?\s*years?"

    matches = re.findall(pattern, job_description.lower())

    if matches:
        return max(int(value) for value in matches)

    return 0


def extract_education_requirement(job_description):
    """
    Identify whether a bachelor's degree is required.
    """

    jd_lower = job_description.lower()

    if "bachelor" in jd_lower or "b.tech" in jd_lower:
        return "Bachelor's degree"

    return ""


def parse_job_description(job_description):
    """
    Convert a job description into structured requirements.
    """

    return {
        "required_skills": extract_required_skills(job_description),
        "minimum_experience_years": extract_experience_requirement(
            job_description
        ),
        "education_requirement": extract_education_requirement(
            job_description
        )
    }