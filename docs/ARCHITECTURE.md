# Architecture

```
Browser SPA (static/) --JSON/HTTPS--> server.py (router, auth) --> feature modules --> SQLite (db.py)

feature modules:  resume - matcher - assessment - gap - planner - interview - readiness
shared knowledge: skills.py (taxonomy, roles, resources, prerequisites) + nlp.py (extraction, similarity)
optional:         llm.py (Claude API for richer interview coaching)
```

## The unified student model
Tables `users`, `resumes`, `matches`, `skill_scores`, `assessments`, `plan_tasks`, `interviews`, `readiness_log`.
`skill_scores` is the hub: assessments write it, interviews nudge it, gap analysis and the planner read it, readiness summarises it.

## Data flow
1. Resume text -> `resume.analyze` -> ATS score + detected skills (stored as JSON).
2. JD text -> `nlp.jd_requirements` (required=2, preferred=1) -> `matcher.match` -> score, missing skills; the same requirements are merged into `gap.analyze`.
3. Quiz -> `assessment.submit` -> per-skill proficiency.
4. `gap.analyze(role)` -> priority = importance x (70 - level).
5. `planner.generate` orders gaps by prerequisites, packs tasks into weeks by capacity (hours/day x 6 days).
6. `readiness.compute` -> five components -> score + next actions.

## Design decisions
- Standard library only: runs anywhere with Python, easy to demo and grade.
- Explainable scoring: every number has a visible rubric, no black box.
- Answers never leave the server before submission (tested).
- LLM is optional; core features never depend on network access.
- Passwords: PBKDF2-HMAC-SHA256 (120k iterations, per-user salt); bearer-token sessions; parameterised SQL; static path traversal guarded; UI escapes all user text.

## Engineering domain filtering

The profile domain and role selectors use the bundled ESCO occupation catalogue. Eight supported engineering domains are classified using ISCO group codes plus occupation-title/alternative-title rules. Both the profile role list and the Engineering careers explorer share this classifier; unrelated ESCO occupations are excluded. The selected ESCO URI is stored as the user's target_role and target_domain is stored separately.
