"""Personalised study-plan generation from the skill-gap analysis."""
import math, datetime
from . import db
from .gap import analyze
from .skills import PREREQS, resources_for, skill_name
from .assessment import assessable

def _weeks_left(placement_date):
    try:
        d = datetime.date.fromisoformat(placement_date)
        days = (d - datetime.date.today()).days
    except Exception:
        days = 56
    return max(2, min(12, math.ceil(max(days, 1) / 7)))

def _order(skills):
    """Topologically order so prerequisites come first (only among skills that need work)."""
    names = [s["skill"] for s in skills]; pri = {s["skill"]: s["priority"] for s in skills}
    done, out = set(), []
    def visit(k):
        if k in done: return
        done.add(k)
        for p in PREREQS.get(k, []):
            if p in pri and pri[p] > 0 and (k not in PREREQS.get(p, [])):
                # only require ONE prerequisite from an either-or list, whichever is present & lagging
                visit(p); break
        out.append(k)
    for k in sorted(names, key=lambda x: -pri[x]):
        visit(k)
    return out

def generate(uid):
    u = db.one("SELECT * FROM users WHERE id=?", (uid,))
    g = analyze(uid)
    todo = [s for s in g["skills"] if s["gap"] > 0]
    weeks = _weeks_left(u.get("placement_date") or "")
    capacity = max(120, int((u.get("hours_per_day") or 2) * 60 * 6))  # minutes per week (6 study days)
    db.run("DELETE FROM plan_tasks WHERE user_id=? AND done=0", (uid,))
    by = {s["skill"]: s for s in todo}
    week, used, created = 1, 0, 0
    for k in _order(todo):
        s = by[k]
        learn = int(min(480, max(60, s["gap"] * s["weight"] * 3)))
        tasks = []
        for title, url in resources_for(k)[:2]:
            tasks.append(("learn", "Study: " + title, url, learn // min(2, len(resources_for(k)))))
        if k in assessable():
            tasks.append(("practice", f"Take the {skill_name(k)} quiz in Placify", "#/assess/" + k, 30))
            tasks.append(("revise", f"Retake the {skill_name(k)} quiz and aim for {70}%+", "#/assess/" + k, 30))
        else:
            tasks.append(("practice", f"Build a small project or solve 10 problems using {skill_name(k)}", "", 90))
        for kind, title, url, mins in tasks:
            if used + mins > capacity and used > 0 and week < weeks:
                week += 1; used = 0
            used += mins
            db.run("INSERT INTO plan_tasks(user_id,week,skill,kind,title,url,minutes,created) VALUES(?,?,?,?,?,?,?,?)",
                   (uid, week, k, kind, title, url, mins, db.now()))
            created += 1
    # Always schedule a mock interview in the final week
    db.run("INSERT INTO plan_tasks(user_id,week,skill,kind,title,url,minutes,created) VALUES(?,?,?,?,?,?,?,?)",
           (uid, min(week + 1, max(weeks, week)), "interview", "interview", "Complete 3 mock interview answers (HR, technical, behavioural)", "#/interview", 45, db.now()))
    return get(uid)

def get(uid):
    rows = db.q("SELECT * FROM plan_tasks WHERE user_id=? ORDER BY week, id", (uid,))
    weeks = {}
    for r in rows:
        weeks.setdefault(r["week"], []).append(r)
    total = len(rows); done = sum(1 for r in rows if r["done"])
    return {"weeks": [{"week": w, "tasks": t, "minutes": sum(x["minutes"] for x in t)} for w, t in sorted(weeks.items())],
            "total": total, "done": done, "progress": round(100 * done / total) if total else 0}
