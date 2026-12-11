"""Run:  python -m unittest discover -s tests -v"""
import json, os, tempfile, threading, unittest, urllib.request, urllib.error
from unittest.mock import patch

os.environ["PLACIFY_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["PLACIFY_QUIET"] = "1"
from http.server import ThreadingHTTPServer
from placify import db, server, nlp, resume, matcher, assessment
from placify.questions_data import QUESTIONS

RESUME = """Ravi Kumar
ravi@x.com | +91 90000 11111 | github.com/ravi | linkedin.com/in/ravi
Education
B.Tech IT 2026, CGPA 8.1
Projects
- Built a Python Flask REST API with SQL storage serving 300+ users
- Developed a React front-end and reduced load time by 30%
- Implemented DSA solutions in Java, solved 200+ LeetCode problems
Skills
Python, Java, SQL, React, Git, DSA, OOP, Linux
Achievements
- Won the college hackathon"""

class UnitTests(unittest.TestCase):
    def test_skill_extraction_handles_symbols(self):
        f = nlp.extract_skills("Experienced in C++, Node.js and CI/CD; no javascripting")
        self.assertIn("cpp", f); self.assertIn("nodejs", f); self.assertIn("docker", f); self.assertNotIn("javascript", f)
    def test_resume_scores_in_range(self):
        a = resume.analyze(RESUME); self.assertTrue(0 <= a["ats_score"] <= 100); self.assertIn("python", a["skills"])
    def test_matcher_flags_missing(self):
        m = matcher.match(RESUME, "Looking for Python, SQL, Docker and AWS experience. Kubernetes is a plus.")
        self.assertIn("docker", {x["skill"] for x in m["missing"]}); self.assertIn("python", {x["skill"] for x in m["matched"]})
    def test_question_bank_valid(self):
        for q in QUESTIONS: self.assertTrue(0 <= q[4] < len(q[3]) and q[1] in (1, 2, 3))

class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db.init()
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
    @classmethod
    def tearDownClass(cls): cls.srv.shutdown()
    def call(self, path, method="GET", body=None, token=None):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", method=method, data=json.dumps(body).encode() if body is not None else None,
                                     headers={"Content-Type": "application/json", **({"Authorization": "Bearer " + token} if token else {})})
        try:
            with urllib.request.urlopen(req) as r: return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e: return e.code, json.loads(e.read())

    def test_full_journey(self):
        st, d = self.call("/api/register", "POST", {"name": "Ravi", "email": "ravi@example.com", "password": "secret1"}); self.assertEqual(st, 200)
        tok = d["token"]
        self.assertEqual(self.call("/api/register", "POST", {"name": "R", "email": "ravi@example.com", "password": "secret1"})[0], 409)
        self.assertEqual(self.call("/api/me")[0], 401)
        self.assertEqual(self.call("/api/login", "POST", {"email": "ravi@example.com", "password": "wrong"})[0], 401)
        domains = self.call("/api/domains", token=tok)[1]
        self.assertEqual(len(domains), 8)
        roles = self.call("/api/roles?domain=software_it", token=tok)[1]
        self.assertTrue(roles)
        chosen = roles[0]
        st, p = self.call("/api/profile", "PUT", {"branch": "IT", "grad_year": 2027, "cgpa": 8.1, "target_domain": "software_it", "target_role": chosen["key"], "hours_per_day": 3, "placement_date": "2030-01-01"}, tok)
        self.assertEqual(p["target_role"], chosen["key"])
        self.assertEqual(p["target_domain"], "software_it")
        self.assertTrue(p["profile_completed"])
        st, a = self.call("/api/resume", "POST", {"text": RESUME}, tok); self.assertEqual(st, 200); self.assertGreater(a["ats_score"], 40)
        ai_response = json.dumps({"score": 72, "skill_coverage": 70, "text_similarity": 65,
                                  "verdict": "Moderate match", "matched": [{"name": "React", "evidence": "React project"}],
                                  "missing": [{"name": "Docker", "reason": "Not mentioned"}], "tips": ["Learn Docker"]})
        with patch("placify.llm.enabled", return_value=True), patch("placify.llm.ask", return_value=ai_response) as ai:
            st, m = self.call("/api/match", "POST", {"jd": "We need a full stack developer with JavaScript, React, Node.js, SQL and Docker. Git is required. AWS is a plus for this position.", "title": "Acme"}, tok)
            self.assertEqual(st, 200); self.assertEqual(m["source"], "job_description")
            self.assertTrue(ai.called)
            st, m = self.call("/api/match", "POST", {"keywords": "React, SQL"}, tok)
            self.assertEqual(st, 200); self.assertEqual(m["source"], "keywords")
            st, m = self.call("/api/match", "POST", {}, tok)
            self.assertEqual(st, 200); self.assertEqual(m["source"], "esco")
            self.assertIn('"occupation"', ai.call_args.args[1])
        st, q = self.call("/api/assessment/start", "POST", {"topic": "sql"}, tok); self.assertEqual(st, 200); self.assertTrue(q["questions"])
        self.assertNotIn("correct", json.dumps(q))  # answers must never leak to the client
        answers = {x["id"]: QUESTIONS[x["id"]][4] for x in q["questions"]}
        st, r = self.call("/api/assessment/submit", "POST", {"topic": "sql", "answers": answers}, tok); self.assertEqual(r["score"], 100)
        st, g = self.call("/api/gap", token=tok); sql = [s for s in g["skills"] if s["skill"] == "sql"][0]; self.assertEqual(sql["status"], "verified")
        st, plan = self.call("/api/plan", "POST", {}, tok); self.assertGreater(plan["total"], 3)
        tid = plan["weeks"][0]["tasks"][0]["id"]
        st, plan2 = self.call(f"/api/plan/task/{tid}/toggle", "POST", {}, tok); self.assertEqual(plan2["done"], 1)
        st, iq = self.call("/api/interview/next?kind=hr", token=tok); self.assertEqual(iq["kind"], "hr")
        self.assertEqual(self.call("/api/interview/evaluate", "POST", {"id": iq["id"], "answer": "too short"}, tok)[0], 400)
        st, fb = self.call("/api/interview/evaluate", "POST", {"id": iq["id"], "answer": "I am a student with strong project experience. I built applications, learned new skills quickly, and I want to contribute to the team and grow in this role because I enjoy solving problems."}, tok)
        self.assertEqual(st, 200); self.assertTrue(0 <= fb["score"] <= 100)
        st, dash = self.call("/api/dashboard", token=tok); self.assertTrue(0 < dash["score"] <= 100); self.assertEqual(len(dash["components"]), 5)

    def test_users_are_isolated(self):
        _, a = self.call("/api/register", "POST", {"name": "A", "email": "a@x.io", "password": "secret1"})
        _, b = self.call("/api/register", "POST", {"name": "B", "email": "b@x.io", "password": "secret1"})
        self.assertEqual(self.call("/api/dashboard", token=a["token"])[0], 403)
        self.assertEqual(self.call("/api/dashboard", token=b["token"])[0], 403)
        self.assertEqual(self.call("/api/resume", token=b["token"])[0], 403)
        self.assertEqual(self.call("/api/me", token=b["token"])[1]["profile_completed"], False)

    def test_engineering_careers_are_domain_filtered(self):
        token = self.call("/api/register", "POST", {"name": "Domain", "email": "domain@x.io", "password": "secret1"})[1]["token"]
        domains = self.call("/api/domains", token=token)[1]
        self.assertEqual(len(domains), 8)
        roles = self.call("/api/roles?domain=electronics_semiconductor", token=token)[1]
        self.assertTrue(roles)
        self.assertTrue(all(r["domain"] == "electronics_semiconductor" for r in roles))
        unrelated = self.call("/api/occupations?q=chef", token=token)[1]
        self.assertEqual(unrelated, [])
        unrelated = self.call("/api/occupations?q=teacher", token=token)[1]
        self.assertEqual(unrelated, [])

    def test_all_eight_domains_have_specific_esco_roles(self):
        token = self.call("/api/register", "POST", {"name": "Roles", "email": "roles@x.io", "password": "secret1"})[1]["token"]
        domains = self.call("/api/domains", token=token)[1]
        self.assertEqual(len(domains), 8)
        for domain in domains:
            roles = self.call("/api/roles?domain=" + domain["key"], token=token)[1]
            self.assertTrue(roles, domain["key"])
            self.assertTrue(all(r["domain"] == domain["key"] for r in roles))
            titles = " ".join(r["title"].lower() for r in roles)
            self.assertNotIn("chef", titles)
            self.assertNotIn("teacher", titles)

    def test_new_user_must_complete_profile_before_dashboard(self):
        _, account = self.call("/api/register", "POST", {"name": "New User", "email": "newuser@x.io", "password": "secret1"})
        token = account["token"]
        self.assertFalse(account["user"]["profile_completed"])
        self.assertEqual(self.call("/api/dashboard", token=token)[0], 403)
        _, login_data = self.call("/api/login", "POST", {"email": "newuser@x.io", "password": "secret1"})
        self.assertFalse(login_data["user"]["profile_completed"])

    def test_cgpa_is_out_of_ten(self):
        token = self.call("/api/register", "POST", {"name": "CGPA", "email": "cgpa@x.io", "password": "secret1"})[1]["token"]
        role = self.call("/api/roles?domain=software_it", token=token)[1][0]
        status, result = self.call("/api/profile", "PUT", {
            "name": "CGPA", "branch": "ECE", "grad_year": 2027, "cgpa": 10.1,
            "target_domain": "software_it", "target_role": role["key"],
            "placement_date": "2027-08-01", "hours_per_day": 2
        }, token)
        self.assertEqual(status, 400)
        self.assertIn("0 and 10", result["error"])

    def test_static_and_traversal(self):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/") as r: self.assertIn(b"Placify", r.read())
        with self.assertRaises(urllib.error.HTTPError): urllib.request.urlopen(f"http://127.0.0.1:{self.port}/..%2fplacify/db.py")

if __name__ == "__main__": unittest.main()
