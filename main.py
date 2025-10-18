from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import shutil
import uuid
import json
from .parse_utils import extract_text_from_file, parse_resume_text, score_resume_against_job

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
UPLOADS = DATA_DIR / "uploads"
RESUMES_JSON = DATA_DIR / "resumes.json"
UPLOADS.mkdir(parents=True, exist_ok=True)
if not RESUMES_JSON.exists():
    RESUMES_JSON.write_text("[]")

app = FastAPI(title="Smart Resume Screener - Minimal Demo")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def read_db():
    return json.loads(RESUMES_JSON.read_text())

def write_db(data):
    RESUMES_JSON.write_text(json.dumps(data, indent=2))

@app.post("/upload_resume")
async def upload_resume(file: UploadFile = File(...)):
    """Upload a resume file (PDF or TXT). Returns resume_id and parsed summary."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided.")
    ext = Path(file.filename).suffix.lower()
    if ext not in {".pdf", ".txt"}:
        raise HTTPException(status_code=400, detail="Only .pdf or .txt files allowed in this demo.")
    rid = str(uuid.uuid4())
    dest = UPLOADS / f"{rid}{ext}"
    with dest.open("wb") as out:
        shutil.copyfileobj(file.file, out)
    text = extract_text_from_file(str(dest))
    parsed = parse_resume_text(text)
    db = read_db()
    db.append({
        "id": rid,
        "filename": file.filename,
        "path": str(dest),
        "parsed": parsed
    })
    write_db(db)
    return JSONResponse({"resume_id": rid, "parsed": parsed})

@app.get("/resumes")
def list_resumes():
    db = read_db()
    return {"count": len(db), "resumes": [{"id": r["id"], "filename": r["filename"], "parsed": r["parsed"]} for r in db]}

@app.post("/score")
def score_resume(job_description: dict):
    jd = job_description.get("job_description")
    if not jd:
        raise HTTPException(status_code=400, detail="Provide job_description in JSON body.")
    resume_id = job_description.get("resume_id")
    resume_text = job_description.get("resume_text")
    if resume_id:
        db = read_db()
        match = next((r for r in db if r["id"] == resume_id), None)
        if not match:
            raise HTTPException(status_code=404, detail="resume_id not found")
        resume_text = Path(match["path"]).read_text(encoding="utf-8", errors="ignore")
    if not resume_text:
        raise HTTPException(status_code=400, detail="Provide resume_text or resume_id.")
    result = score_resume_against_job(resume_text, jd)
    return result
