
# Placify Architecture

## Overview

Placify is a browser-based single-page application with a Python HTTP backend.

```mermaid
flowchart LR
    Browser[Browser: HTML, CSS, JavaScript]
    Server[Python HTTP Server]
    Modules[Placify Application Modules]
    DB[(SQLite Database)]
    ESCO[ESCO CSV Datasets]
    Gemini[Google Gemini API]

    Browser <-->|HTTP and JSON| Server
    Server --> Modules
    Modules --> DB
    Modules --> ESCO
    Server -. AI requests .-> Gemini
```

## Frontend

The `static/` directory contains:

- `index.html`: Main application shell.
- `style.css`: Layout and visual styling.
- `app.js`: Navigation, page rendering, API calls and user interactions.

The frontend uses vanilla JavaScript. No frontend framework or build step is required.

## Backend

`run.py` initializes the database and starts the application server.

`placify/server.py` handles HTTP requests, authentication, API routing and communication with application modules.

Important modules:

- `resume.py`: Resume analysis and scoring.
- `pdf_parser.py`: PDF text extraction using PyMuPDF.
- `llm.py`: Google Gemini REST API integration.
- `esco.py`: ESCO occupation and skill dataset access.
- `assessment.py`: MCQ assessment and proficiency updates.
- `gap.py`: Skill-gap analysis.
- `planner.py`: Rule-based study-plan generation.
- `interview.py`: Mock interview and answer evaluation.
- `readiness.py`: Weighted readiness calculation.
- `db.py`: SQLite database management.
- `skills.py`: Internal role and skill definitions.
- `questions_data.py`: Assessment and interview question bank.
- `nlp.py`: Text processing and skill extraction.
- `matcher.py`: Local matching helper functions.

## Database

SQLite stores application data, including:

- Users and sessions.
- Student profiles.
- Resumes and matching history.
- Assessment results and skill scores.
- Study-plan tasks.
- Interview history.
- Readiness history.
- Profile photos.

The database is initialized when the application starts.

Do not commit a populated local database because it may contain personal information.

## External Services

Google Gemini Developer API is used for:

- AI-based Job Match.
- Optional AI interview feedback.

The API key is read from `GEMINI_API_KEY` or `GOOGLE_API_KEY` environment variables.

The application calls the Gemini REST API using Python's standard-library `urllib` module. A separate Google Python SDK is not required.

ESCO CSV datasets provide occupation and skill information.

## Important Implementation Details

- PDF processing extracts selectable text; scanned image-only PDFs are not OCR processed.
- Resume scoring uses project-defined heuristic rules.
- Study-plan generation uses local rules and learning resources.
- Interview scoring uses a local evaluation rubric, with optional Gemini feedback.
- Readiness is a project-defined progress indicator, not a validated placement probability.
- Several modules use internal role and skill definitions in `skills.py`; the entire application is not exclusively ESCO-driven.
- The current application is configured for local execution and does not include production cloud deployment configuration.
