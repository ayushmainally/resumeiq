"""
ResumeIQ - Step 2b: the thinking part.
analyze(resume_text, desired_job) -> a dictionary with everything the website will show.
"""
import re

import joblib

from skills_data import ALIASES, JOB_SKILLS, NEW_JOBS, RESOURCES, TECH_JOBS, WEEKS, youtube_link

model = joblib.load("model.joblib")          # the brain made by train.py
TRAINED_JOBS = set(model.classes_)

ALL_SKILLS = sorted({s for skills in JOB_SKILLS.values() for s in skills})


def clean(t):  # same cleaning as train.py
    t = t.lower()
    t = re.sub(r"http\S+|\S+@\S+", " ", t)
    t = re.sub(r"[^a-z+#. ]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def _has(text, word):
    plural = r"(?:s|es)?" if word[-1].isalpha() else ""  # loan also matches loans
    pattern = r"(?<![a-z0-9+#.])" + re.escape(word) + plural + r"(?![a-z0-9+#])"
    return re.search(pattern, text) is not None


# Sections like "Skills to develop" list skills the person does NOT have yet
_WISH = re.compile(r"(skills?\s+to\s+(develop|learn|improve|acquire)|skill\s*gaps?|currently\s+learning|want\s+to\s+learn|learning\s+goals?)", re.I)
_NEXT = re.compile(r"\b(education|experience|projects?|internships?|certifications?|achievements?|soft skills|technical skills|career|summary|objective|hobbies|languages|contact|references)\b", re.I)


def drop_wishlist(text):
    while True:
        m = _WISH.search(text)
        if not m:
            return text
        rest = text[m.end():]
        n = _NEXT.search(rest)
        text = text[:m.start()] + (" " + rest[n.start():] if n else "")


def _compile(skill):
    words = [skill] + ALIASES.get(skill, [])
    alts = "|".join(re.escape(w) + (r"(?:s|es)?" if w[-1].isalpha() else "") for w in words)
    return re.compile(r"(?<![a-z0-9+#.])(?:" + alts + r")(?![a-z0-9+#])")


_PATTERNS = {s: _compile(s) for s in ALL_SKILLS}  # compiled once, so every analysis is fast


def find_skills(text):
    """Which known skills appear in this resume?"""
    low = drop_wishlist(text).lower()
    return [s for s, p in _PATTERNS.items() if p.search(low)]


def predict_top3(text):
    probs = model.predict_proba([clean(text)])[0]
    best = probs.argsort()[::-1][:3]
    return [{"job": model.classes_[i], "percent": round(float(probs[i]) * 100, 1)} for i in best]


def skill_gap(job, found):
    needed = JOB_SKILLS[job]
    have = [s for s in needed if s in found]
    missing = [s for s in needed if s not in found]
    return {"job": job, "match": round(100 * len(have) / len(needed)), "have": have, "missing": missing}


def skill_ranking(found):
    """Which jobs fit best by skills alone, across ALL jobs (including the newer ones)?"""
    rows = [{"job": j, "percent": round(100 * len([s for s in need if s in found]) / len(need))}
            for j, need in JOB_SKILLS.items()]
    return sorted(rows, key=lambda r: -r["percent"])[:3]


def learning_path(missing):
    """Missing skills in priority order, with time and free resources."""
    path, total = [], 0
    for step, skill in enumerate(missing, 1):
        weeks = WEEKS.get(skill, 2)
        total += weeks
        links = RESOURCES.get(skill, [])[:2] + [youtube_link(skill)]
        path.append({"step": step, "skill": skill, "weeks": weeks, "links": links})
    return {"steps": path, "total_weeks": total}


def resume_score(text, found):
    """Score out of 100 with tips on what to improve."""
    low, words = text.lower(), len(text.split())
    checks = [
        (5, bool(re.search(r"\S+@\S+\.\S+", text)), "Add your email address"),
        (5, bool(re.search(r"\+?\d[\d\s-]{8,}", text)), "Add a phone number"),
        (10, "education" in low, "Add an Education section"),
        (10, bool(re.search(r"experience|internship|work history", low)), "Add Experience or Internships"),
        (15, "project" in low, "Add a Projects section (very important for freshers)"),
        (10, "skills" in low, "Add a clear Skills section"),
        (5, bool(re.search(r"summary|objective|profile", low)), "Add a 2-line summary at the top"),
        (15, len(found) >= 8, f"Mention more skills (found {len(found)}, aim for 8+)"),
        (10, 250 <= words <= 1000, f"Length is {words} words; aim for 250 to 1000"),
        (10, len(re.findall(r"\d+\s?%|\d{2,}", text)) >= 3, "Add numbers to show results (e.g. 'improved speed by 30%')"),
        (5, bool(re.search(r"linkedin|github", low)), "Add your LinkedIn or GitHub link"),
    ]
    score = sum(p for p, ok, _ in checks if ok)
    return {"score": score, "tips": [tip for _, ok, tip in checks if not ok]}


def analyze(text, desired_job=None):
    found = find_skills(text)
    top3 = predict_top3(text)
    by_skills = skill_ranking(found)
    # If the trained AI is unsure (it may never have seen this kind of resume), trust the skills instead
    use_skills = top3[0]["percent"] < 40 and by_skills[0]["percent"] >= 50 and by_skills[0]["job"] in TECH_JOBS
    best_job = by_skills[0]["job"] if use_skills else top3[0]["job"]
    result = {
        "skills_found": found,
        "top3": top3,
        "by_skills": by_skills,
        "best_source": "skills" if use_skills else "model",
        "score": resume_score(text, found),
        "best_fit": skill_gap(best_job, found),
        "desired": None,
    }
    result["best_fit"]["learning"] = learning_path(result["best_fit"]["missing"])
    if desired_job:
        gap = skill_gap(desired_job, found)
        gap["learning"] = learning_path(gap["missing"])
        gap["ai_checked"] = desired_job in TRAINED_JOBS          # was the AI trained on this job?
        gap["ai_percent"] = next((t["percent"] for t in predict_top3(text) if t["job"] == desired_job), None)
        gap["is_new_job"] = desired_job in NEW_JOBS
        gap["ai_says_best"] = top3[0]["job"]
        result["desired"] = gap
    return result


def all_jobs():
    return sorted(JOB_SKILLS)
