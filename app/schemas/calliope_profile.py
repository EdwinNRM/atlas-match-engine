from pydantic import BaseModel
from typing import List

class CalliopeProfile(BaseModel):
    role_focus: str
    core_stacks: List[str]
    experience_keywords: List[str]
    market_intent: str
