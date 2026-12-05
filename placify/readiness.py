"""Unified placement-readiness score, progress history and next-best-action engine."""
import datetime
from . import db
from .assessment import APTITUDE, proficiency_map
from .gap import analyze
from .skills import ROLES

WEIGHTS = {"skills": 0.40, "resume": 0.15, "interview": 0.20, "aptitude": 0.10, "consistency": 0.15}
LABELS = {"skills": "Role skills", "resume": "Resume strength", "interview": "Interview practice", "aptitude": "Aptitude", "consistency": "Study consistency"}

def components(uid):
    g = analyze(uid)
    r = db.one("SELECT analysis FROM resumes WHERE user_id=? ORDER BY id DESC LIMIT 1", (uid,))
    ats = db.loads(r["analysis"], {}).get("ats_score", 0) if r else 0
    m = db.one("SELECT score FROM matches WHERE user_id=? ORDER BY id DESC LIMIT 1", (uid,))
    resume = (ats * 0.6 + m["score"] * 0.4) if m else ats
    iv = db.q("SELECT score FROM interviews WHERE user_id=? ORDER BY id DESC LIMIT 5", (uid,))
    interview = sum(x["score"] for x in iv) / len(iv) if iv else 0
    prof = proficiency_map(uid)
    ap = [prof[s]["score"] for s in APTITUDE if s in prof]
    aptitude = sum(ap) / 3 if ap else 0  # untested aptitude areas count as zero
    since = db.now() - 14 * 86400
    days = set()
    for t, col in (("assessments", "created"), ("interviews", "created"), ("plan_tasks", "done_at")):
        for row in db.q(f"SELECT {col} AS ts FROM {t} WHERE user_id=? AND {col} > ?", (uid, since)):
            days.add(datetime.date.fromtimestamp(row["ts"]))
    tasks = db.q("SELECT done FROM plan_tasks WHERE user_id=?", (uid,))
    plan_ratio = sum(t["done"] for t in tasks) / len(tasks) if tasks else 0
    consistency = 100 * (0.6 * min(1, len(days) / 8) + 0.4 * plan_ratio)
    return {"skills": g["coverage"], "resume": round(resume), "interview": round(interview), "aptitude": round(aptitude), "consistency": round(consistency)}, g

def label(score):
    if score >= 80: return "Placement-ready"
    if score >= 60: return "Interview-ready soon"
    if score >= 40: return "Building momentum"
    return "Getting started"

def compute(uid, log=True):
    comp, g = components(uid)
    score = round(sum(comp[k] * w for k, w in WEIGHTS.items()))
    if log:
        last = db.one("SELECT score, created FROM readiness_log WHERE user_id=? ORDER BY id DESC LIMIT 1", (uid,))
        if not last or last["score"] != score or db.now() - last["created"] > 3600:
            db.run("INSERT INTO readiness_log(user_id,score,components,created) VALUES(?,?,?,?)", (uid, score, db.dumps(comp), db.now()))
    return score, comp, g

def next_actions(uid, comp, g):
    acts = []
    if not db.one("SELECT id FROM resumes WHERE user_id=?", (uid,)):
        acts.append({"title": "Analyse your resume", "why": "Your skills, ATS score and JD matching all start from your resume.", "link": "#/resume"})
    for s in g["skills"]:
        if s["status"] != "verified" and s["testable"] and s["weight"] >= 2:
            acts.append({"title": f"Test your {s['name']}", "why": f"{s['name']} is high-priority for {g['role_title']} and has not been measured yet.", "link": "#/assess/" + s["skill"]}); break
    weak = [s for s in g["skills"] if s["status"] == "verified" and s["gap"] > 0 and s["weight"] >= 2]
    if weak:
        w = max(weak, key=lambda s: s["priority"])
        acts.append({"title": f"Strengthen {w['name']}", "why": f"You scored {w['level']}%; the role needs {g['target_level']}%.", "link": "#/plan"})
    if comp["interview"] == 0:
        acts.append({"title": "Answer your first mock interview question", "why": "Interview practice is 20% of your readiness score.", "link": "#/interview"})
    if comp["aptitude"] < 40:
        acts.append({"title": "Take the aptitude mix", "why": "Most first rounds filter on aptitude.", "link": "#/assess/aptitude"})
    if not db.one("SELECT id FROM plan_tasks WHERE user_id=?", (uid,)):
        acts.append({"title": "Generate your study plan", "why": "A week-by-week plan built from your skill gaps.", "link": "#/plan"})
    return acts[:4]

def dashboard(uid):
    score, comp, g = compute(uid)
    hist = db.q("SELECT score, created FROM readiness_log WHERE user_id=? ORDER BY id DESC LIMIT 30", (uid,))[::-1]
    rec_as = db.q("SELECT topic, score, created FROM assessments WHERE user_id=? ORDER BY id DESC LIMIT 8", (uid,))[::-1]
    iv = db.q("SELECT score, created FROM interviews WHERE user_id=? ORDER BY id DESC LIMIT 8", (uid,))[::-1]
    return {"score": score, "label": label(score), "components": [{"key": k, "label": LABELS[k], "value": comp[k], "weight": WEIGHTS[k]} for k in WEIGHTS],
            "role_title": g["role_title"], "history": hist, "assessments": rec_as, "interviews": iv, "next_actions": next_actions(uid, comp, g),
            "top_gaps": [s for s in g["skills"] if s["gap"] > 0][:5], "skills": g["skills"]}
