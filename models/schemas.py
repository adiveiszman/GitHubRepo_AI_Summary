from pydantic import BaseModel
from typing import List, Any

class RepoRequest(BaseModel):
    github_url: str

class SummaryResponse(BaseModel):
    summary: str
    technologies: List[str]
    structure: str

class ErrorResponse(BaseModel):
    error: str
