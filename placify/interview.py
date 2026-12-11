"""Mock-interview practice with transparent, rubric-based evaluation (+ optional LLM coaching)."""
import random, re
from . import db, llm
from .questions_data import INTERVIEW_QUESTIONS
from .skills import ROLES, skill_name
from . import esco

FILLERS = ["um", "uh", "like", "you know", "basically", "actually", "kind of", "sort of"]
STAR = {"situation": r"situation|context|when i was|at that time|during", "task": r"task|goal|responsib|objective|needed to",
        "action": r"i (decided|built|created|led|implemented|started|organi[sz]ed|proposed|analy[sz]ed|wrote|talked|spoke)|action|steps? i took",
        "result": r"result|outcome|as a result|achieved|improved|reduced|increased|finally|learned|learnt"}

def next_question(uid, kind=None, skill=None):
    u = db.one("SELECT target_role FROM users WHERE id=?", (uid,))
    selected = esco.get_engineering_occupation(u["target_role"]) if u.get("target_role") else None
    base_role = selected["base_role"] if selected else (u.get("target_role") if u.get("target_role") in ROLES else "sde")
    role_skills = set(ROLES.get(base_role, ROLES["sde"])["skills"])
    pool = [(i, q) for i, q in enumerate(INTERVIEW_QUESTIONS) if (not kind or q[0] == kind) and (not skill or q[1] == skill)]
    if not kind and not skill:
        tech = [p for p in pool if p[1][0] != "technical" or p[1][1] in role_skills]
        pool = tech or pool
    if not pool:
        raise ValueError("No questions for that selection")
    asked = {r["question"] for r in db.q("SELECT question FROM interviews WHERE user_id=?", (uid,))}
    fresh = [p for p in pool if p[1][2] not in asked] or pool
    i, q = random.choice(fresh)
    return {"id": i, "kind": q[0], "skill": q[1], "skill_name": skill_name(q[1]) if q[1] else None, "question": q[2]}

def kinds_for(uid):
    return {"technical_skills": sorted({q[1] for q in INTERVIEW_QUESTIONS if q[1]})}

def _score(kind, answer, keywords):
    a = answer.lower(); words = re.findall(r"\b[\w'+#.-]+\b", a); n = len(words)
    hits = [k for k in keywords if k in a]
    cov = len(hits) / max(1, min(len(keywords), 6))  # covering ~6 key ideas = full marks
    cov = min(1.0, cov)
    length = min(1.0, n / 90) if n < 90 else (1.0 if n <= 220 else max(0.6, 1 - (n - 220) / 400))
    fillers = sum(a.count(f) for f in FILLERS)
    clarity = max(0.0, 1 - fillers / max(8, n / 12))
    notes, star_hits = [], []
    if kind == "behavioral":
        star_hits = [k for k, p in STAR.items() if re.search(p, a)]
        structure = len(star_hits) / 4
        if len(star_hits) < 4:
            notes.append("Use the STAR structure; missing: " + ", ".join(k for k in STAR if k not in star_hits) + ".")
    else:
        structure = 1.0 if re.search(r"\b(for example|for instance|e\.g\.|such as|because|therefore|in practice)\b", a) else 0.55
        if structure < 1: notes.append("Support your answer with a concrete example or reasoning (for example / because).")
    score = 100 * (0.45 * cov + 0.2 * structure + 0.2 * length + 0.15 * clarity)
    if n < 40: notes.append(f"Answer is brief ({n} words). Aim for 90-200 words (about a minute).")
    if n > 260: notes.append("Answer is long; tighten it to the key points.")
    if fillers > 3: notes.append(f"Reduce filler words ({fillers} found).")
    if len(hits) < len(keywords) / 2:
        missing = [k for k in keywords if k not in a][:5]
        notes.append("Consider covering: " + ", ".join(missing) + ".")
    strengths = []
    if hits: strengths.append("Covered key ideas: " + ", ".join(hits[:6]) + ".")
    if length >= 0.9: strengths.append("Good answer length.")
    if kind == "behavioral" and len(star_hits) == 4: strengths.append("Complete STAR structure.")
    return round(score), strengths, notes, hits

def evaluate(uid, qid, answer):
    if not 0 <= qid < len(INTERVIEW_QUESTIONS):
        raise ValueError("Unknown question")
    answer = (answer or "").strip()
    if len(answer.split()) < 5:
        raise ValueError("Please write at least a few sentences before submitting.")
    kind, skill, question, kws = INTERVIEW_QUESTIONS[qid]
    score, strengths, notes, hits = _score(kind, answer, kws)
    ai = llm.ask("You are a concise, encouraging campus-placement interview coach. Give 3 bullet points: what worked, what is missing, and one improved opening sentence.",
                 f"Question: {question}\nCandidate answer: {answer}")
    fb = {"strengths": strengths, "improvements": notes, "keywords_hit": hits, "keywords_expected": kws, "ai_feedback": ai}
    db.run("INSERT INTO interviews(user_id,kind,skill,question,answer,score,feedback,created) VALUES(?,?,?,?,?,?,?,?)",
           (uid, kind, skill, question, answer, score, db.dumps(fb), db.now()))
    if skill:
        # technical interview performance nudges proficiency slightly (answers are evidence of knowledge)
        row = db.one("SELECT score, attempts FROM skill_scores WHERE user_id=? AND skill=?", (uid, skill))
        if row:
            new = row["score"] * 0.9 + score * 0.1
            db.run("UPDATE skill_scores SET score=?, updated=? WHERE user_id=? AND skill=?", (new, db.now(), uid, skill))
    return {"score": score, **fb, "kind": kind, "question": question}

def history(uid, limit=20):
    rows = db.q("SELECT id, kind, skill, question, score, created FROM interviews WHERE user_id=? ORDER BY id DESC LIMIT ?", (uid, limit))
    return rows
