"""Skill-gap analysis against a target role (and optionally a JD)."""
from . import db
from .assessment import assessable, proficiency_map
from .skills import ROLES, TARGET_LEVEL, skill_name, SKILLS
from . import esco

CLAIMED_PRIOR = 35  # a skill on the resume but never tested is assumed beginner/intermediate until verified

def latest_resume_skills(uid):
    r = db.one("SELECT analysis FROM resumes WHERE user_id=? ORDER BY id DESC LIMIT 1", (uid,))
    return set(db.loads(r["analysis"], {}).get("skills", {}).keys()) if r else set()

def analyze(uid, role=None, extra_requirements=None):
    u = db.one("SELECT target_role, target_domain FROM users WHERE id=?", (uid,))
    role = role or u["target_role"]
    selected = esco.get_engineering_occupation(role) if role else None
    base_role = selected["base_role"] if selected else (role if role in ROLES else "sde")
    reqs = dict(ROLES[base_role]["skills"])
    if extra_requirements:
        for k, w in extra_requirements.items():
            reqs[k] = max(reqs.get(k, 0), min(3, w))
    prof = proficiency_map(uid); claimed = latest_resume_skills(uid)
    rows = []
    for skill, weight in reqs.items():
        p = prof.get(skill)
        if p:
            level, status = p["score"], "verified"
        elif skill in claimed:
            level, status = CLAIMED_PRIOR, "claimed"
        else:
            level, status = 0, "missing"
        gap = max(0, TARGET_LEVEL - level)
        rows.append({"skill": skill, "name": skill_name(skill), "category": SKILLS.get(skill, ("", "Other"))[1],
                     "weight": weight, "level": round(level), "status": status, "gap": round(gap),
                     "priority": round(weight * gap, 1), "testable": skill in assessable()})
    rows.sort(key=lambda r: -r["priority"])
    tw = sum(r["weight"] for r in rows) or 1
    coverage = sum(r["weight"] * min(r["level"], TARGET_LEVEL) / TARGET_LEVEL for r in rows) / tw * 100
    return {"role": role, "role_title": selected["title"] if selected else ROLES[base_role]["title"], "coverage": round(coverage), "target_level": TARGET_LEVEL,
            "skills": rows, "ready": [r for r in rows if r["gap"] == 0], "critical": [r for r in rows if r["gap"] > 0 and r["weight"] >= 2][:5]}
