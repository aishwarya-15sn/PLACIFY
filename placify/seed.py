"""Demo data: python run.py --seed  ->  demo@placify.dev / demo1234"""
import random
from . import db, assessment, resume, readiness, interview, planner
from .server import hash_pw
from .questions_data import QUESTIONS, INTERVIEW_QUESTIONS

SAMPLE_RESUME = """Asha Rao
asha.rao@example.com | +91 98765 43210 | linkedin.com/in/asharao | github.com/asharao

Summary
Final-year CSE student interested in backend development and problem solving.

Education
B.Tech Computer Science, RVCE Bengaluru, 2026, CGPA 8.4

Projects
- Built a REST API in Python and Flask serving 500+ users with a MySQL backend
- Developed a React dashboard that reduced page load time by 35%
- Worked on a library management system using Java and SQL

Experience
- Software Engineering Intern, 2 months: automated report generation with Python, saving 6 hours per week
- Responsible for fixing bugs in the team's Git workflow

Skills
Python, Java, SQL, React, Git, HTML, CSS, DSA, OOP

Achievements
- Solved 250+ problems on LeetCode
- Won 2nd place in the college hackathon
"""

def run():
    db.init()
    if db.one("SELECT id FROM users WHERE email='demo@placify.dev'"):
        print("Demo user already exists."); return
    salt = "ab" * 16
    uid = db.run("INSERT INTO users(name,email,pw_hash,salt,college,branch,grad_year,cgpa,target_role,placement_date,hours_per_day,created) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                 ("Asha Rao", "demo@placify.dev", hash_pw("demo1234", salt), salt, "RVCE Bengaluru", "Computer Science", 2026, 8.4, "sde", "", 2.5, db.now()))
    db.run("INSERT INTO resumes(user_id,text,analysis,created) VALUES(?,?,?,?)", (uid, SAMPLE_RESUME, db.dumps(resume.analyze(SAMPLE_RESUME)), db.now()))
    rng = random.Random(7)
    for skill, acc in {"python": .8, "java": .6, "dsa": .5, "sql": .7, "aptitude_quant": .5}.items():
        ids = [i for i, q in enumerate(QUESTIONS) if q[0] == skill]
        assessment.submit(uid, skill, {i: (QUESTIONS[i][4] if rng.random() < acc else (QUESTIONS[i][4] + 1) % len(QUESTIONS[i][3])) for i in ids})
    interview.evaluate(uid, 0, "I am a final year computer science student. I built a REST API project in Python and completed an internship where I automated reports. My strength is problem solving and my goal is to grow as a backend engineer and contribute to the team.")
    planner.generate(uid); readiness.compute(uid)
    print("Seeded demo user: demo@placify.dev / demo1234")
