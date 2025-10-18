from pydantic import BaseModel
from typing import List, Optional

class UploadResponse(BaseModel):
    resume_id: str
    parsed: dict

class ScoreRequest(BaseModel):
    job_description: str
    resume_id: Optional[str] = None
    resume_text: Optional[str] = None

class ScoreResponse(BaseModel):
    similarity: float
    matched_skills: List[str]
    resume_skills: List[str]
    job_skills: List[str]
