from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlmodel import Session, select
from app.db.session import get_session
from app.db.models import Case, Evidence, Event, Finding, AuditLog
from app.schemas.cases import CaseCreate, CaseOut
from app.schemas.evidence import EvidenceOut
from app.schemas.events import EventOut
from app.schemas.findings import FindingOut
from app.services.hashing import sha256_bytes
from app.services.storage import put_object
from app.services.celery_client import celery_app, PROCESS_EVIDENCE_TASK
from datetime import datetime
import uuid

router = APIRouter()

@router.get("/health")
def health():
    return {"ok": True, "service": "purpleops-api"}

@router.post("/cases", response_model=CaseOut)
def create_case(payload: CaseCreate, session: Session = Depends(get_session)):
    case = Case(name=payload.name, description=payload.description)
    session.add(case)
    session.commit()
    session.refresh(case)
    session.add(AuditLog(case_id=case.id, action="case.created", meta={"name": case.name}))
    session.commit()
    return case

@router.get("/cases", response_model=list[CaseOut])
def list_cases(session: Session = Depends(get_session)):
    return session.exec(select(Case).order_by(Case.created_at.desc())).all()

@router.get("/cases/{case_id}", response_model=CaseOut)
def get_case(case_id: int, session: Session = Depends(get_session)):
    case = session.get(Case, case_id)
    if not case:
        raise HTTPException(404, "Case not found")
    return case

@router.post("/cases/{case_id}/evidence", response_model=EvidenceOut)
async def upload_evidence(case_id: int, file: UploadFile = File(...), session: Session = Depends(get_session)):
    case = session.get(Case, case_id)
    if not case:
        raise HTTPException(404, "Case not found")

    data = await file.read()
    digest = sha256_bytes(data)
    key = f"{case_id}/{uuid.uuid4()}-{file.filename}"

    put_object(key=key, data=data, content_type=file.content_type or "application/zip")

    evidence = Evidence(case_id=case_id, filename=file.filename, sha256=digest, s3_key=key, status="uploaded")
    session.add(evidence)
    session.commit()
    session.refresh(evidence)
    session.add(AuditLog(case_id=case_id, action="evidence.uploaded", meta={"evidence_id": evidence.id, "sha256": digest}))
    session.commit()

    # Fire-and-forget processing
    celery_app.send_task(PROCESS_EVIDENCE_TASK, args=[evidence.id])

    return evidence

@router.get("/cases/{case_id}/events", response_model=list[EventOut])
def list_events(case_id: int, session: Session = Depends(get_session), limit: int = 500):
    q = select(Event).where(Event.case_id == case_id).order_by(Event.timestamp.asc()).limit(limit)
    return session.exec(q).all()

@router.get("/cases/{case_id}/findings", response_model=list[FindingOut])
def list_findings(case_id: int, session: Session = Depends(get_session)):
    q = select(Finding).where(Finding.case_id == case_id).order_by(Finding.created_at.desc())
    return session.exec(q).all()

@router.post("/cases/{case_id}/reprocess")
def reprocess_case(case_id: int, session: Session = Depends(get_session)):
    # Re-process latest evidence (demo helper)
    ev = session.exec(
        select(Evidence).where(Evidence.case_id == case_id).order_by(Evidence.uploaded_at.desc())
    ).first()
    if not ev:
        raise HTTPException(404, "No evidence found")
    celery_app.send_task(PROCESS_EVIDENCE_TASK, args=[ev.id])
    return {"queued": True, "evidence_id": ev.id, "queued_at": datetime.utcnow().isoformat()}
