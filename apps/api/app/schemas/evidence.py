from pydantic import BaseModel
from datetime import datetime

class EvidenceOut(BaseModel):
    id: int
    case_id: int
    filename: str
    sha256: str
    status: str
    uploaded_at: datetime
