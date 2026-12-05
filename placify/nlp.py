"""Lightweight NLP: tokenisation, skill extraction, TF-IDF-style cosine similarity."""
import math, re
from collections import Counter
from .skills import SKILLS

STOP = set("""a an the and or of to in on for with as at by from is are was were be been being this that these those it its
we you your our their they he she i me my will can may should must have has had do does did not no but if then than so such
using use used within across into over under per etc also more most other any all each both new work working team""".split())

_WORD = re.compile(r"[a-z][a-z0-9+#.\-]*[a-z0-9+#]|[a-z]", re.I)

def tokens(text):
    out = []
    for w in _WORD.findall(text.lower()):
        w = w.strip(".-")
        if len(w) > 1 and w not in STOP:
            out.append(w)
    return out

def _features(text):
    t = tokens(text)
    feats = Counter(t)
    feats.update(a + " " + b for a, b in zip(t, t[1:]))
    return {k: 1 + math.log(v) for k, v in feats.items()}

def cosine(a_text, b_text):
    a, b = _features(a_text), _features(b_text)
    if not a or not b:
        return 0.0
    # idf-like damping: terms present in both docs of a small corpus carry the signal, rare bigrams add precision
    dot = sum(v * b[k] for k, v in a.items() if k in b)
    na = math.sqrt(sum(v * v for v in a.values())); nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0

_PATTERNS = {}
def _pattern(alias):
    if alias not in _PATTERNS:
        _PATTERNS[alias] = re.compile(r"(?<![\w+#.])" + re.escape(alias) + r"(?![\w+#])", re.I)
    return _PATTERNS[alias]

def extract_skills(text):
    """Return {skill_key: mention_count} found in free text."""
    found = {}
    for key, (_, _, aliases) in SKILLS.items():
        n = 0
        for al in aliases:
            n += len(_pattern(al).findall(text))
        if n:
            found[key] = n
    return found

PREFERRED_CUES = re.compile(r"preferred|nice to have|good to have|a plus|bonus|desirable|added advantage|optional|familiarity", re.I)

def jd_requirements(jd):
    """Split JD sentences into required (weight 2) / preferred (weight 1) skills; repeats add weight."""
    weights = {}
    for line in re.split(r"[\n.;\u2022]+", jd):
        line = line.strip()
        if not line:
            continue
        found = extract_skills(line)
        if not found:
            continue
        base = 1.0 if PREFERRED_CUES.search(line) else 2.0
        for k, n in found.items():
            weights[k] = max(weights.get(k, 0), base) + (0.25 if k in weights else 0)
    return weights

def top_keywords(text, n=12, exclude=()):
    c = Counter(t for t in tokens(text) if len(t) > 3 and not t.isdigit())
    return [w for w, _ in c.most_common(n + len(exclude)) if w not in exclude][:n]
