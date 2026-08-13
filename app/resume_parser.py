from pathlib import Path
import re
import pymupdf
from docx import Document


def extract_text_from_txt(file_path):
    """Read text from a TXT resume."""

    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()


def extract_text_from_pdf(file_path):
    """Extract text from a PDF resume."""

    text = ""

    document = pymupdf.open(file_path)

    for page in document:
        text += page.get_text()

    document.close()

    return text


def extract_text_from_docx(file_path):
    """Extract text from a DOCX resume."""

    document = Document(file_path)

    paragraphs = []

    for paragraph in document.paragraphs:
        paragraphs.append(paragraph.text)

    return "\n".join(paragraphs)


def extract_resume_text(file_path):
    """
    Detect the resume file type and extract its text.

    Supported formats:
    TXT, PDF and DOCX
    """

    file_path = Path(file_path)

    extension = file_path.suffix.lower()

    if extension == ".txt":
        return extract_text_from_txt(file_path)

    elif extension == ".pdf":
        return extract_text_from_pdf(file_path)

    elif extension == ".docx":
        return extract_text_from_docx(file_path)

    else:
        raise ValueError(
            f"Unsupported file type: {extension}. "
            "Only TXT, PDF and DOCX files are supported."
        )


def extract_email(text):
    """Extract email address from resume text."""

    match = re.search(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        text
    )

    if match:
        return match.group(0)

    return ""


def extract_name(text):
    """
    Extract the candidate name.

    Assumption:
    The candidate name is usually near the beginning
    of the resume.
    """

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    if not lines:
        return ""

    first_line = lines[0]

    # Avoid treating an email address as the name.
    if "@" not in first_line:
        return first_line

    return ""


def extract_section(text, section_names):
    """
    Extract text belonging to a particular resume section.

    Example:
    EDUCATION
    ...
    SKILLS
    ...

    Calling extract_section(text, ["SKILLS", "TECHNICAL SKILLS"])
    returns the content between the heading and the next heading.
    """

    lines = text.splitlines()

    start_index = None

    for i, line in enumerate(lines):
        cleaned = line.strip().upper()

        if cleaned in section_names:
            start_index = i + 1
            break

    if start_index is None:
        return ""

    section_lines = []

    common_headings = {
        "EDUCATION",
        "EDUCATION DETAILS",
        "SKILLS",
        "TECHNICAL SKILLS",
        "EXPERIENCE",
        "WORK EXPERIENCE",
        "PROFESSIONAL EXPERIENCE",
        "PROJECTS",
        "CERTIFICATIONS",
        "SUMMARY",
        "PROFILE",
        "OBJECTIVE"
    }

    for line in lines[start_index:]:
        cleaned = line.strip().upper()

        if cleaned in common_headings:
            break

        if line.strip():
            section_lines.append(line.strip())

    return "\n".join(section_lines)


def extract_resume_information(text):
    """
    Convert raw resume text into structured information.
    """

    skills = extract_section(
        text,
        {
            "SKILLS",
            "TECHNICAL SKILLS"
        }
    )

    education = extract_section(
        text,
        {
            "EDUCATION",
            "EDUCATION DETAILS"
        }
    )

    experience = extract_section(
        text,
        {
            "EXPERIENCE",
            "WORK EXPERIENCE",
            "PROFESSIONAL EXPERIENCE"
        }
    )

    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "skills_text": skills,
        "education": education,
        "experience": experience
    }