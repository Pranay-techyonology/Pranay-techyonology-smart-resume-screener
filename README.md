# Smart Resume Screener — Minimal Demo

This is a minimal, self-contained Python project that demonstrates:
- Uploading resumes (PDF or TXT) via a FastAPI endpoint
- Extracting text from PDFs using `pdfminer.six`
- Simple parsing (contact info, name guess, skills match) using a skills keyword list
- Scoring similarity between a resume and a job description using TF-IDF + cosine similarity

## Files
- `app/` — FastAPI app code
  - `main.py` — API endpoints (`/upload_resume`, `/resumes`, `/score`)
  - `parse_utils.py` — parsing, skills extraction, TF-IDF scoring
  - `schemas.py` — request/response schemas
- `sample_data/skills.txt` — keyword list of skills used for extraction
- `sample_data/sample_resume.txt` — small example resume text
- `requirements.txt`

## Quick start
1. Create virtual env:
```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
# optional: python -m spacy download en_core_web_sm
```

2. Run the API:
```
uvicorn app.main:app --reload --port 8000
```

3. Visit the interactive docs:
Open http://127.0.0.1:8000/docs

4. Upload a resume:
```
curl -F "file=@sample_data/sample_resume.txt" http://127.0.0.1:8000/upload_resume
```

5. Score against a job description:
```
curl -X POST -H "Content-Type: application/json" -d '{"job_description":"Looking for Python developer with Django and REST experience","resume_id":"<id-from-upload>"}' http://127.0.0.1:8000/score
```

## How to explain in interviews
Built a FastAPI service that parses PDF resumes, extracts skills, and scores candidate-job fit using TF-IDF similarity.
