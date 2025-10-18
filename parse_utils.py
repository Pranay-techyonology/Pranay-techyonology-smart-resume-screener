from pdfminer.high_level import extract_text
import re
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILLS_FILE = Path(__file__).resolve().parent.parent / "sample_data" / "skills.txt"
if not SKILLS_FILE.exists():
    SKILLS = []
else:
    SKILLS = [line.strip().lower() for line in SKILLS_FILE.read_text().splitlines() if line.strip()]


def extract_text_from_file(path: str) -> str:
    path = Path(path)
    if path.suffix.lower() == ".pdf":
        try:
            text = extract_text(str(path))
        except Exception:
            text = path.read_text(encoding="utf-8", errors="ignore")
    else:
        text = path.read_text(encoding="utf-8", errors="ignore")
    return text


def extract_contact_info(text: str) -> dict:
    email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}")
    phone_re = re.compile(r"(\\+?\\d{1,3})?[\\s\\-\\.]?\\(?\\d{2,4}\\)?[\\s\\-\\.]?\\d{3,4}[\\s\\-\\.]?\\d{3,4}")
    emails = email_re.findall(text)
    phones = phone_re.findall(text)
    return {"emails": list(dict.fromkeys(emails)), "phones": list(dict.fromkeys(phones))}


def extract_skills(text: str) -> list:
    lower = text.lower()
    found = set()
    for s in SKILLS:
        if s in lower:
            found.add(s)
    return sorted(found)


def parse_resume_text(text: str) -> dict:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    name_guess = lines[0] if lines else ""
    contact = extract_contact_info(text)
    skills = extract_skills(text)
    summary = " ".join(lines[:5]) if lines else ""
    return {"name_guess": name_guess, "summary_snippet": summary[:500], "contact": contact, "skills": skills}


def score_resume_against_job(resume_text: str, job_description: str) -> dict:
    corpus = [resume_text, job_description]
    vec = TfidfVectorizer(stop_words="english", max_features=5000)
    X = vec.fit_transform(corpus)
    sim = 0.0
    try:
        sim = float(cosine_similarity(X[0:1], X[1:2])[0,0])
    except Exception:
        sim = 0.0
    skills_resume = extract_skills(resume_text)
    skills_job = extract_skills(job_description)
    matched_skills = sorted(set(skills_resume).intersection(skills_job))
    return {
        "similarity": round(sim, 4),
        "matched_skills": matched_skills,
        "resume_skills": skills_resume,
        "job_skills": skills_job
    }
