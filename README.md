
# Placify – Career Guidance and Personalized Placement Preparation Platform

Placify is a web-based platform designed to help engineering students prepare for placements through resume analysis, job matching, career exploration, skill gap analysis, assessments, interview practice, and personalized study planning.

## Features

- **Student Authentication:** Secure registration and login.
- **Resume Analysis:** Upload PDF resumes or paste resume text to receive structured feedback.
- **Job Matching:** Compare resumes with job requirements using Google Gemini API.
- **Career Exploration:** Explore occupations and skills using ESCO data.
- **Assessments:** Practise topic-based multiple-choice questions.
- **Skill Gap Analysis:** Identify skills that need improvement for a selected career role.
- **Study Plan:** Generate personalized preparation plans based on skill gaps and available study time.
- **Interview Practice:** Practise interview questions and receive feedback.
- **Readiness Dashboard:** Monitor placement preparation progress.

The application has been tested with more than 100 resumes.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python |
| Database | SQLite |
| Career Data | ESCO |
| PDF Processing | PyMuPDF |
| AI Integration | Google Gemini API |

## Project Structure

```text
PLACIFY/
├── run.py
├── placify/
│   ├── server.py
│   ├── db.py
│   ├── esco.py
│   ├── resume.py
│   ├── pdf_parser.py
│   ├── matcher.py
│   ├── assessment.py
│   ├── gap.py
│   ├── planner.py
│   ├── interview.py
│   ├── readiness.py
│   ├── llm.py
│   └── skills.py
├── static/
│   ├── index.html
│   ├── app.js
│   └── style.css
├── data/
│   └── esco/
├── tests/
└── requirements.txt
```

## Requirements

- Python
- Required dependencies
- Gemini API key for AI-powered features

## Installation

Clone the repository:

```bash
git clone https://github.com/aishwarya-15sn/PLACIFY.git
cd PLACIFY
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Configuration

Set your Gemini API key:

```powershell
$env:GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

Keep your API key private and do not commit it to the repository.

## Run the Application

```bash
python run.py
```

Open the application at:

**http://127.0.0.1:8000**

To create a demo account with sample records:

```bash
python run.py --seed
```

Demo credentials:

```text
Email: demo@placify.dev
Password: demo1234
```

## Run Tests

```bash
python -m unittest discover -s tests -v
```

## Notes

- Placify is configured for local execution.
- PDF analysis extracts selectable text; scanned PDFs are not processed using OCR.
- Job matching and optional AI interview feedback require Gemini API configuration.
- Resume and readiness scores are project-defined estimates, not guaranteed placement outcomes.
- The current Phase-2 application does not load or train the Phase-1 SVM model.

## Acknowledgements

Placify uses ESCO occupation and skill data for career exploration and selected job-matching features. Google Gemini API supports selected AI-assisted functionalities.

---

**Placify – Prepare Smarter. Identify Skill Gaps. Get Placement Ready.**
