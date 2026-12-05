"""Resume analysis: structure, ATS-readiness, impact language and skill extraction."""
import re
from .nlp import extract_skills
from .skills import skill_name

SECTION_PATTERNS = {
    "education": r"^\s*(education|academic|qualification)",
    "experience": r"^\s*(experience|work experience|internship|internships|employment)",
    "projects": r"^\s*(projects?|academic projects?|personal projects?)",
    "skills": r"^\s*(technical skills|skills|core competencies|technologies)",
    "certifications": r"^\s*(certifications?|courses|licenses)",
    "achievements": r"^\s*(achievements?|awards|honou?rs|accomplishments|extra.?curricular|positions? of responsibility)",
    "summary": r"^\s*(summary|objective|profile|about me|career objective)",
}
ACTION_VERBS = set("""built developed designed implemented created led managed optimized optimised improved reduced increased
automated analyzed analysed deployed engineered launched delivered architected integrated trained tested collaborated
organized organised presented achieved won secured mentored refactored migrated streamlined researched""".split())
WEAK = ["responsible for", "worked on", "helped", "involved in", "assisted with", "participated in", "duties included"]

def analyze(text):
    t = text or ""
    lines = [l.rstrip() for l in t.splitlines()]
    words = re.findall(r"\b\w+\b", t)
    wc = len(words)
    sections = {s: any(re.match(p, l, re.I) and len(l) < 40 for l in lines) for s, p in SECTION_PATTERNS.items()}
    contact = {
        "email": bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", t)),
        "phone": bool(re.search(r"(\+?\d[\d\s\-]{8,}\d)", t)),
        "linkedin": "linkedin.com" in t.lower(),
        "github": "github.com" in t.lower(),
    }
    bullets = [l.strip(" \t-*\u2022\u25aa") for l in lines if re.match(r"^\s*[-*\u2022\u25aa]", l)]
    if not bullets:
        bullets = [l.strip() for l in lines if len(l.split()) >= 8]
    quantified = [b for b in bullets if re.search(r"\d+\s*(%|x|\+|k|users|ms|hrs|hours|days|percent)?", b) and re.search(r"\d", b)]
    starts_action = [b for b in bullets if b.split() and b.split()[0].lower().rstrip(",") in ACTION_VERBS]
    weak_hits = sorted({w for w in WEAK if w in t.lower()})
    skills = extract_skills(t)

    suggestions, breakdown = [], {}

    # 1) Structure (25)
    core = ["education", "projects", "skills"]
    s = 25 * (sum(sections[c] for c in core) / 3) * 0.7 + 25 * 0.3 * min(1, (sections["experience"] + sections["certifications"] + sections["achievements"]) / 2)
    breakdown["Structure"] = round(s)
    for c in core:
        if not sections[c]:
            suggestions.append(f"Add a clear '{c.title()}' section heading so ATS parsers can find it.")
    # 2) Contact & links (15)
    c = 15 * ((contact["email"] * 4 + contact["phone"] * 3 + contact["linkedin"] * 4 + contact["github"] * 4) / 15)
    breakdown["Contact & links"] = round(c)
    if not contact["linkedin"]: suggestions.append("Add your LinkedIn URL.")
    if not contact["github"]: suggestions.append("Add your GitHub profile; recruiters check code for fresher roles.")
    if not (contact["email"] and contact["phone"]): suggestions.append("Include both a professional email and a phone number.")
    # 3) Impact language (25)
    if bullets:
        q_ratio = len(quantified) / len(bullets); a_ratio = len(starts_action) / len(bullets)
    else:
        q_ratio = a_ratio = 0
    imp = 25 * (min(1, q_ratio / 0.4) * 0.55 + min(1, a_ratio / 0.7) * 0.45) - 3 * len(weak_hits)
    breakdown["Impact language"] = max(0, round(imp))
    if q_ratio < 0.4: suggestions.append("Quantify more bullets (e.g. 'cut query time by 40%', 'served 500+ users'). Aim for 40% of bullets with numbers.")
    if a_ratio < 0.7: suggestions.append("Start bullets with strong action verbs such as Built, Optimised, Deployed.")
    if weak_hits: suggestions.append("Replace weak phrases (" + ", ".join(weak_hits) + ") with specific actions and outcomes.")
    # 4) Skills richness (20)
    n = len(skills)
    sk = 20 * min(1, n / 10)
    breakdown["Skills coverage"] = round(sk)
    if n < 8: suggestions.append("List more relevant technical skills (tools, languages, CS fundamentals) you can actually discuss.")
    # 5) Length (15)
    if 250 <= wc <= 700: ln = 15
    elif wc < 250: ln = 15 * wc / 250
    else: ln = max(5, 15 - (wc - 700) / 40)
    breakdown["Length & density"] = round(ln)
    if wc < 250: suggestions.append(f"Resume is short ({wc} words). Expand projects with tech stack, your role and results.")
    if wc > 700: suggestions.append(f"Resume is long ({wc} words). Keep it to one page for fresher roles.")

    score = max(0, min(100, sum(breakdown.values())))
    return {
        "ats_score": score, "breakdown": breakdown, "word_count": wc, "sections": sections, "contact": contact,
        "bullets": len(bullets), "quantified_bullets": len(quantified), "action_verb_bullets": len(starts_action),
        "weak_phrases": weak_hits, "skills": {k: {"name": skill_name(k), "mentions": v} for k, v in skills.items()},
        "suggestions": suggestions[:8],
    }
