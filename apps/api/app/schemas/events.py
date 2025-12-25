from pydantic import BaseModel
from datetime import datetime
from typing import Any, Dict

class EventOut(BaseModel):
    id: int
    timestamp: datetime
    host: str
    user: str
    source: str
    event_type: str
    details: Dict[str, Any]
