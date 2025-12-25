from pydantic import BaseModel
from datetime import datetime

class CaseCreate(BaseModel):
    name: str
    description: str = ""

class CaseOut(BaseModel):
    id: int
    name: str
    description: str
    created_at: datetime
