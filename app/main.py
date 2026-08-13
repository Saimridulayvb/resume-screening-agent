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
    calculate_final_score
)
# --------------------------------------------------
# LOAD JOB DESCRIPTION
# --------------------------------------------------

with open(
    "data/job_description.txt",
    "r",
    encoding="utf-8"
) as file:
    job_description = file.read()


# --------------------------------------------------
# PARSE JOB DESCRIPTION
# --------------------------------------------------

job_requirements = parse_job_description(job_description)


# --------------------------------------------------
# LOAD RESUME
# --------------------------------------------------

resume_path = "data/resumes/resume_01.txt"

resume_text = extract_resume_text(resume_path)

candidate = extract_resume_information(resume_text)

# --------------------------------------------------
# CALCULATE NLP SIMILARITY
# --------------------------------------------------

nlp_score = calculate_similarity(
    job_description,
    resume_text
)
# --------------------------------------------------
# CALCULATE SKILL MATCH
# --------------------------------------------------

candidate_skills = extract_candidate_skills(
    candidate["skills_text"]
)

skill_result = calculate_skill_match(
    job_requirements["required_skills"],
    candidate_skills
)
# --------------------------------------------------
# CALCULATE EXPERIENCE MATCH
# --------------------------------------------------

candidate_experience_years = extract_experience_years(
    candidate["experience"]
)

candidate_experience_years = extract_experience_years(
    candidate["experience"]
)

experience_score = calculate_experience_match(
    job_requirements["minimum_experience_years"],
    candidate_experience_years
)


# --------------------------------------------------
# CALCULATE EDUCATION MATCH
# --------------------------------------------------

education_score = calculate_education_match(
    job_requirements["education_requirement"],
    candidate["education"]
)
# --------------------------------------------------
# CALCULATE FINAL SCORE
# --------------------------------------------------

final_score = calculate_final_score(
    nlp_score,
    skill_result["score"],
    experience_score,
    education_score
)


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

print("=" * 60)
print("RESUME SCREENING AGENT")
print("=" * 60)


print("\nJOB REQUIREMENTS")
print("-" * 60)

print("Required Skills:")

for skill in job_requirements["required_skills"]:
    print(" -", skill)

print(
    "\nMinimum Experience:",
    job_requirements["minimum_experience_years"],
    "years"
)

print(
    "Education:",
    job_requirements["education_requirement"]
)


print("\nCANDIDATE")
print("-" * 60)

print("Name:", candidate["name"])

print("Email:", candidate["email"])

print("\nSkills:")
print(candidate["skills_text"])

print("\nEducation:")
print(candidate["education"])

print("\nExperience:")
print(candidate["experience"])

print("\nNLP RELEVANCE SCORE")
print("-" * 60)

print("Job Description ↔ Resume:", nlp_score, "%")  
print("\nSKILL MATCH")
print("-" * 60)

print("Skill Match Score:", skill_result["score"], "%")

print("\nMatched Skills:")

for skill in skill_result["matched_skills"]:
    print(" ✓", skill)

print("\nMissing Skills:")

for skill in skill_result["missing_skills"]:
    print(" ✗", skill)

print("\nEXPERIENCE MATCH")
print("-" * 60)

print(
    "Candidate Experience:",
    candidate_experience_years,
    "years"
)

print(
    "Required Experience:",
    job_requirements["minimum_experience_years"],
    "years"
)

print(
    "Experience Score:",
    experience_score,
    "%"
)
print("\nEDUCATION MATCH")
print("-" * 60)

print(
    "Required Education:",
    job_requirements["education_requirement"]
)

print(
    "Candidate Education:",
    candidate["education"]
)

print(
    "Education Score:",
    education_score,
    "%"
)

print("\nFINAL CANDIDATE SCORE")
print("=" * 60)

print("NLP Similarity:     ", nlp_score, "%")
print("Skill Match:        ", skill_result["score"], "%")
print("Experience Match:   ", experience_score, "%")
print("Education Match:    ", education_score, "%")

print("-" * 60)

print("FINAL SCORE:        ", final_score, "%")