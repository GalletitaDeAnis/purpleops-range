from __future__ import annotations

from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON, Text

class Case(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    description: str = Field(default="")
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)

class Evidence(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    case_id: int = Field(index=True, foreign_key="case.id")
    filename: str
    sha256: str = Field(index=True)
    s3_key: str = Field(index=True)
    status: str = Field(default="uploaded", index=True)  # uploaded|processing|processed|failed
    uploaded_at: datetime = Field(default_factory=datetime.utcnow, index=True)

class Event(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    case_id: int = Field(index=True, foreign_key="case.id")
    evidence_id: int = Field(index=True, foreign_key="evidence.id")
    timestamp: datetime = Field(index=True)
    host: str = Field(index=True)
    user: str = Field(index=True)
    source: str = Field(index=True)
    event_type: str = Field(index=True)
    details: dict = Field(sa_column=Column(JSON), default_factory=dict)

class Finding(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    case_id: int = Field(index=True, foreign_key="case.id")
    evidence_id: int = Field(index=True, foreign_key="evidence.id")
    rule_id: str = Field(index=True)
    title: str
    severity: str = Field(index=True)  # low|medium|high|critical
    confidence: float = Field(default=0.5)
    rationale: str = Field(sa_column=Column(Text), default="")
    matched_event_ids: list[int] = Field(sa_column=Column(JSON), default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)

class AuditLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    case_id: Optional[int] = Field(default=None, index=True, foreign_key="case.id")
    action: str = Field(index=True)
    actor: str = Field(default="demo-user", index=True)
    meta: dict = Field(sa_column=Column(JSON), default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
