from typing import List, Optional, Dict
from datetime import datetime
from pydantic import BaseModel, Field
from app.config import FitLevel

class Job(BaseModel):
    id: str
    title: str
    company: str
    url: str
    description: str
    source: str
    logo: Optional[str] = None
    matched_query: str = ""
    matched_keywords: List[str] = Field(default_factory=list)
    match_reason: Optional[str] = None
    score: int = 0
    fit_level: FitLevel = FitLevel.LOW
    published_date: Optional[datetime] = None
    tags: List[str] = Field(default_factory=list)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class UserProfile(BaseModel):
    stacks: str
    keywords: str
    resume_text: str
    active_weights: Optional[Dict[str, int]] = None
