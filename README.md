# Resume Screening Agent

## 1. Project Overview

The Resume Screening Agent is an NLP-based system that automatically evaluates and ranks multiple resumes against a given Job Description (JD).

The system reads the Job Description, processes multiple resumes, extracts candidate information, compares candidates with the job requirements, calculates a relevance score, and produces an ordered ranking.

The system can process 10+ resumes in a single run.

---

## 2. Objective

The main objective of this project is to automate the initial resume screening process.

Instead of manually checking every resume, the system:

- Reads the Job Description
- Extracts required skills and qualifications
- Reads candidate resumes
- Extracts candidate information
- Calculates NLP similarity
- Matches required skills
- Compares experience
- Compares education
- Calculates a final score
- Ranks candidates
- Provides reasoning for the ranking

---

## 3. Key Features

### Resume Parsing

The system supports:

- TXT resumes
- PDF resumes
- DOCX resumes

It extracts information such as:

- Candidate name
- Email
- Skills
- Education
- Experience

### Job Description Parsing

The system extracts:

- Required skills
- Minimum experience
- Education requirements

### NLP Similarity

The resume is compared with the Job Description using NLP-based semantic similarity.

### Skill Matching

The system identifies:

- Matched skills
- Missing skills
- Skill match percentage

### Experience Matching

The candidate's experience is compared with the minimum experience required by the Job Description.

### Education Matching

The candidate's education is compared with the required education qualification.

### Candidate Ranking

Candidates are sorted according to their final screening score.

### Explainable Results

The system provides reasoning explaining why a candidate received the particular score.

### Batch Processing

The system can process 10 or more resumes in a single execution.

---

## 4. Technologies Used

### Programming Language

- Python 3.11

### NLP / Machine Learning

- Sentence Transformers
- Scikit-learn
- NumPy
- Pandas

### Document Processing

- PyMuPDF
- python-docx

### Data Formats

- JSON
- CSV
- TXT

---

## 5. Project Structure

```text
resume_screening_agent/
│
├── app/
│   ├── batch_screening.py
│   ├── jd_parser.py
│   ├── main.py
│   ├── ranking.py
│   ├── resume_parser.py
│   ├── scoring.py
│   ├── similarity.py
│   └── utils.py
│
├── data/
│   ├── job_description.txt
│   └── resumes/
│       ├── resume_01.txt
│       ├── resume_02.txt
│       ├── resume_03.txt
│       ├── resume_04.txt
│       ├── resume_05.txt
│       ├── resume_06.txt
│       ├── resume_07.txt
│       ├── resume_08.txt
│       ├── resume_09.txt
│       └── resume_10.txt
│
├── output/
│   ├── ranked_candidates.csv
│   └── ranked_candidates.json
│
├── tests/
│
├── requirements.txt
├── README.md
└── venv/