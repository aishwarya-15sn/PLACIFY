"""Adaptive skill assessment and proficiency tracking."""
import random
from . import db
from .questions_data import QUESTIONS
from .skills import ROLES, SKILLS, skill_name
from . import esco

DIFF_W = {1: 1.0, 2: 1.5, 3: 2.0}
APTITUDE = ("aptitude_quant", "aptitude_logical", "aptitude_verbal")

def assessable():
    return sorted({q[0] for q in QUESTIONS})

def topics():
    out = []
    for s in assessable():
        n = sum(1 for q in QUESTIONS if q[0] == s)
        out.append({"skill": s, "name": skill_name(s), "category": SKILLS[s][1], "questions": n})
    return out

def proficiency_map(uid):
    return {r["skill"]: r for r in db.q("SELECT skill, score, attempts, updated FROM skill_scores WHERE user_id=?", (uid,))}

def _pick(skill, n, level, rng):
    pool = [(i, q) for i, q in enumerate(QUESTIONS) if q[0] == skill]
    # adaptive: weight questions by closeness of difficulty to the learner's current level
    def w(item):
        return {0: 3.0, 1: 1.5}.get(abs(item[1][1] - level), 0.6)
    chosen = []
    pool = pool[:]
    while pool and len(chosen) < n:
        weights = [w(p) for p in pool]
        pick = rng.choices(pool, weights=weights, k=1)[0]
        chosen.append(pick); pool.remove(pick)
    return chosen

def start(uid, topic, n=8, seed=None):
    rng = random.Random(seed)
    prof = proficiency_map(uid)
    if topic == "role":
        u = db.one("SELECT target_role FROM users WHERE id=?", (uid,))
        selected = esco.get_engineering_occupation(u["target_role"]) if u.get("target_role") else None
        role_key = selected["base_role"] if selected else (u.get("target_role") if u.get("target_role") in ROLES else "sde")
        wanted = [s for s in ROLES.get(role_key, ROLES["sde"])["skills"] if s in assessable()]
        picks = []
        per = max(1, min(3, 12 // max(1, len(wanted))))
        for s in wanted:
            lvl = _level(prof.get(s))
            picks += _pick(s, per, lvl, rng)
        label = "Role diagnostic"
    elif topic == "aptitude":
        picks = []
        for s in APTITUDE:
            picks += _pick(s, 3, _level(prof.get(s)), rng)
        label = "Aptitude mix"
    else:
        if topic not in assessable():
            raise ValueError("Unknown topic")
        picks = _pick(topic, n, _level(prof.get(topic)), rng)
        label = skill_name(topic)
    rng.shuffle(picks)
    return {"topic": topic, "label": label, "questions": [
        {"id": i, "skill": q[0], "difficulty": q[1], "question": q[2], "options": q[3]} for i, q in picks]}

def _level(row):
    if not row: return 2
    return 1 if row["score"] < 40 else 2 if row["score"] < 75 else 3

def submit(uid, topic, answers):
    """answers: {question_id(str|int): chosen_option_index or None}"""
    per_skill, detail = {}, []
    for qid, ans in answers.items():
        qid = int(qid)
        if not 0 <= qid < len(QUESTIONS):
            continue
        skill, diff, text, opts, correct, expl = QUESTIONS[qid]
        ok = ans is not None and int(ans) == correct
        agg = per_skill.setdefault(skill, [0.0, 0.0, 0, 0])
        agg[1] += DIFF_W[diff]; agg[3] += 1
        if ok:
            agg[0] += DIFF_W[diff]; agg[2] += 1
        detail.append({"id": qid, "skill": skill, "question": text, "options": opts, "chosen": ans, "correct": correct,
                       "is_correct": ok, "explanation": expl})
    if not detail:
        raise ValueError("No valid answers submitted")
    total_w = sum(a[1] for a in per_skill.values()); got_w = sum(a[0] for a in per_skill.values())
    overall = round(100 * got_w / total_w, 1)
    updates = []
    for skill, (g, t, c, n) in per_skill.items():
        s = 100 * g / t
        row = db.one("SELECT score, attempts FROM skill_scores WHERE user_id=? AND skill=?", (uid, skill))
        if row:
            alpha = 0.55 if n >= 3 else 0.35  # small quizzes move the estimate less
            new = row["score"] * (1 - alpha) + s * alpha; att = row["attempts"] + 1
        else:
            new, att = s, 1
        db.run("INSERT OR REPLACE INTO skill_scores(user_id,skill,score,attempts,updated) VALUES(?,?,?,?,?)", (uid, skill, new, att, db.now()))
        updates.append({"skill": skill, "name": skill_name(skill), "quiz_score": round(s), "proficiency": round(new), "correct": c, "total": n})
    db.run("INSERT INTO assessments(user_id,topic,score,correct,total,detail,created) VALUES(?,?,?,?,?,?,?)",
           (uid, topic, overall, sum(a[2] for a in per_skill.values()), len(detail), db.dumps(updates), db.now()))
    return {"score": overall, "correct": sum(a[2] for a in per_skill.values()), "total": len(detail), "skills": updates, "review": detail}
