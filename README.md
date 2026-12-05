# Placify

Placify is a student career-preparation web application. This README describes the implementation in this project folder. It does not describe planned features as though they were already implemented.

## Purpose

The application helps students assess and improve career readiness for an engineering target role. A student can create an account, complete a profile, analyse a resume, explore occupations, practise assessments and interviews, review skill gaps, and generate a study plan. A readiness dashboard brings several of these results together.

## Implemented features

- **Accounts and profile:** Registration and login use bearer-token sessions. The profile stores student and academic information, target engineering domain and ESCO occupation, placement date, and available study hours. Completing required profile fields is necessary to access the main dashboard features. A profile photo is optional.
- **Profile photo:** The profile supports one optional photo. The interface accepts JPEG/JPG and PNG files up to 1 MB and checks for a portrait ratio close to 35:45 (7:9). The server checks the image signature, type, file size, and one-photo-per-user limit. The photo is stored in SQLite. The portrait-ratio check runs in the browser; it is not independently enforced by the server.
- **Resume analysis:** A student can upload a PDF resume (up to 5 MB) or paste resume text. The application extracts selectable PDF text with PyMuPDF and calculates a heuristic resume score for structure, contact information, impact language, skills coverage, and length. This is an internal estimate, not a score from an external ATS vendor. Scanned PDFs without a text layer are not OCR-processed.
- **Job Match:** The application sends the student's resume and either a custom job description, supplied keywords, or the selected ESCO occupation requirements to Google Gemini. Gemini returns estimated match and skill-coverage results. A Gemini API key is required for this feature. These estimates are not employer ATS results.
- **Career exploration:** Students can search the bundled ESCO occupation catalogue and view skills linked to an occupation.
- **Assessments and skill gaps:** Topic-based multiple-choice questions update stored skill proficiency. Skill-gap analysis compares assessed proficiency and resume-claimed skills against the internal skill requirements for the selected role.
- **Study plan:** The application creates week-based learning and practice tasks using identified gaps, internal prerequisites/resources, the student's placement date, and available study hours. Students can mark tasks complete.
- **Interview practice:** The application serves questions from its bundled question bank and scores responses using a local rubric. Gemini feedback may be requested when configured and available.
- **Readiness dashboard:** The dashboard combines role skills (40%), resume (15%), interview practice (20%), aptitude (10%), and consistency (15%). The score is a project-defined progress indicator, not a validated probability of placement.

## How the role data is used

The project bundles ESCO occupation, skill, and occupation-skill CSV files. The selected ESCO occupation is saved in the user profile. In the default Job Match flow, the application uses that occupation's description and linked ESCO skills as requirements for Gemini.

Other role-based functions use an internal mapping from the selected ESCO occupation to a base role in `placify/skills.py`. Skill-gap analysis, assessments, study planning, interview topics, and readiness use the internal role/skill definitions. They do not directly use every skill relationship in the ESCO catalogue. The current application therefore combines ESCO career data with a project-defined skill framework; it is not fully ESCO-driven across all modules.

## Architecture

```mermaid
flowchart LR
    Browser[HTML, CSS, JavaScript app] <-->|Authenticated HTTP API| Server[Python HTTP server]
    Server --> Features[Resume, matching, ESCO, assessment, gaps, plans, interviews, readiness]
    Features --> DB[(SQLite database)]
    Features --> ESCO[Bundled ESCO CSV files]
    Server -. resume/JD matching and optional interview feedback .-> Gemini[Google Gemini API]
```

The frontend is a dependency-free single-page application in `static/`. The backend uses Python's standard-library HTTP server and feature modules under `placify/`. SQLite stores accounts, sessions, profiles, resumes, matches, assessments, skill scores, plans, interview history, readiness history, and profile-photo image data.

## Technology and dependencies

- Python standard library for the HTTP server, routing, JSON, authentication helpers, and SQLite access.
- PyMuPDF for extracting text from PDF resumes; declared in `requirements.txt`.
- HTML, CSS, and vanilla JavaScript for the browser interface. No frontend build step is required.
- Google Gemini Developer API for Job Match and optional interview feedback. The project calls the REST API directly and does not require a Google Python SDK.
- Bundled ESCO CSV data for occupation and skill lookup.

The Phase-1 SVM prototype is not loaded or trained by the current Placify application. The current readiness score is assembled from the application’s skill, resume, interview, aptitude, and consistency components. The current code also does not implement fake-feedback detection.

## Setup and run

Use Python and install the listed dependency:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Set a Gemini API key in the same terminal if you want Job Match and optional AI interview feedback:

```powershell
$env:GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

Start the local application:

```powershell
python run.py
```

Open `http://127.0.0.1:8000`. The default server binds to localhost. Without a Gemini API key, account, profile, resume, assessment, skill-gap, study-plan, interview-rubric, and dashboard features can still be used; Job Match reports that Gemini configuration is required, and AI interview feedback is unavailable.

To create the seeded demo account and sample records, run:

```powershell
python run.py --seed
```

The demo credentials are `demo@placify.dev` / `demo1234`.

## Data and privacy

Application records are stored in the local `placify.db` SQLite database. Uploaded resume text and extracted resume content, profile details, assessment results, interview answers, match results, and profile-photo bytes are persisted there. The database is created and initialized when the application starts.

When Job Match or optional AI interview feedback is used, relevant resume and prompt content is sent to Google Gemini using the API key supplied through the server environment. Do not place API keys in source files or commit them to version control.

## API overview

Authenticated routes are defined in `placify/server.py`. Main route groups include:

| Area | Routes |
|---|---|
| Accounts and profile | `POST /api/register`, `POST /api/login`, `GET /api/me`, `PUT /api/profile` |
| ESCO data | `GET /api/domains`, `GET /api/roles`, `GET /api/occupations`, `GET /api/occupation-skills` |
| Resume and matching | `POST /api/resume`, `POST /api/resume/pdf`, `GET /api/resume`, `POST /api/match`, `GET /api/matches` |
| Assessments and readiness | `/api/assessment/*`, `GET /api/gap`, `GET /api/dashboard` |
| Study plan | `GET /api/plan`, `POST /api/plan`, `POST /api/plan/task/{id}/toggle` |
| Interview practice | `/api/interview/*` |
| Profile photo | `GET /api/photos`, `POST /api/photos`, `GET /api/photos/{id}`, `DELETE /api/photos/{id}` |

Protected routes require the bearer token returned at registration or login. The photo endpoints scope reads and deletes to the authenticated user's account.

## Tests

A test suite is included under `tests/`. Run it from the project root with:

```powershell
python -m unittest discover -s tests -v
```

This README does not claim a passing test result; run the suite against the exact copy you intend to use.

## Known limitations

- The app uses Python's built-in HTTP server and defaults to local use. This repository does not include a production deployment configuration, HTTPS termination, or cloud database setup.
- PDF extraction reads selectable text only; there is no OCR for image-only resumes.
- Resume and readiness scores are project-defined estimates and have not been established as validated hiring or placement probabilities.
- The role skill framework used by several features is maintained in project code. ESCO occupation-skill links are used for default Job Match requirements but are not the sole source for all modules.
- Job Match depends on external Gemini access, an available model, and the user's API quota. If the external call fails, matching cannot complete.
- The application has no fake-feedback detection feature in this version.

## Project structure

```text
run.py                         Application launcher
placify/server.py              HTTP server, authentication, API routing
placify/db.py                  SQLite schema and database helpers
placify/esco.py                ESCO occupation and skill data access
placify/resume.py              Resume analysis
placify/pdf_parser.py          PDF text extraction
placify/matcher.py             Matching-related local helpers
placify/assessment.py          Assessment logic
placify/gap.py                 Skill-gap analysis
placify/planner.py             Study-plan generation
placify/interview.py           Interview question and scoring logic
placify/readiness.py           Readiness score and dashboard data
placify/llm.py                 Gemini REST client
placify/skills.py              Internal skill and role definitions
static/index.html              Browser app shell
static/app.js                  Frontend views and interactions
static/style.css               Frontend styling
data/esco/                     Bundled ESCO CSV files
tests/                         Automated test suite
```
