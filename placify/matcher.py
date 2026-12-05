"""Resume <-> Job Description matching."""
from .nlp import cosine, extract_skills, jd_requirements, top_keywords
from .skills import skill_name

def match(resume_text, jd_text, verified=None):
    """verified: {skill: proficiency 0-100} from assessments (optional) to temper claims on the resume."""
    verified = verified or {}
    have = extract_skills(resume_text)
    req = jd_requirements(jd_text)
    total = sum(req.values())
    matched, missing, weak = [], [], []
    got = 0.0
    for k, w in sorted(req.items(), key=lambda x: -x[1]):
        row = {"skill": k, "name": skill_name(k), "weight": w}
        if k in have:
            matched.append(row); got += w
            if k in verified and verified[k] < 50:
                weak.append({**row, "proficiency": round(verified[k])})
        else:
            missing.append(row)
    coverage = got / total if total else 0.0
    sim = cosine(resume_text, jd_text)
    sim_scaled = min(1.0, sim * 2.5)
    score = (0.7 * coverage + 0.3 * sim_scaled) if req else sim_scaled
    resume_kw = set(t for t in top_keywords(resume_text, 200))
    jd_kw = [w for w in top_keywords(jd_text, 25) if w not in resume_kw][:10]
    tips = []
    if missing:
        tips.append("Skills in the JD that your resume does not mention: " + ", ".join(m["name"] for m in missing[:6]) + ". Add them only if you have real experience; otherwise add them to your study plan.")
    if weak:
        tips.append("Your resume claims " + ", ".join(w["name"] for w in weak) + " but your assessment scores are low. Revise before interviews.")
    if jd_kw:
        tips.append("Consider mirroring these JD keywords where truthful: " + ", ".join(jd_kw[:8]) + ".")
    if score >= 0.75: verdict = "Strong match. Apply, and tailor your summary line."
    elif score >= 0.5: verdict = "Moderate match. Close the missing skills first, then apply."
    else: verdict = "Low match. Treat this as a stretch role and build the missing skills."
    return {"score": round(score * 100), "skill_coverage": round(coverage * 100), "text_similarity": round(sim * 100),
            "matched": matched, "missing": missing, "weak_claims": weak, "jd_keywords_missing": jd_kw, "tips": tips, "verdict": verdict}
