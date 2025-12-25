from pydantic import BaseModel
from datetime import datetime
from typing import List

class FindingOut(BaseModel):
    id: int
    rule_id: str
    title: str
    severity: str
    confidence: float
    rationale: str
    matched_event_ids: List[int]
    created_at: datetime
