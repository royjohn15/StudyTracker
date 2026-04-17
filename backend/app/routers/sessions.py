from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional

from app.database import get_db
from app.models.models import StudySession
from app.schemas.schemas import StudySessionCreate, StudySessionOut

router = APIRouter(prefix="/api/sessions", tags=["Study Sessions"])


@router.post("/", response_model=StudySessionOut)
def create_session(session: StudySessionCreate, db: Session = Depends(get_db)):
    db_session = StudySession(**session.model_dump())
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session


@router.get("/", response_model=list[StudySessionOut])
def get_sessions(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    subject: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(StudySession)
    if start_date:
        query = query.filter(StudySession.date >= start_date)
    if end_date:
        query = query.filter(StudySession.date <= end_date)
    if subject:
        query = query.filter(StudySession.subject == subject)
    return query.order_by(StudySession.date.desc()).all()


@router.get("/{session_id}", response_model=StudySessionOut)
def get_session(session_id: int, db: Session = Depends(get_db)):
    session = db.query(StudySession).filter(StudySession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.delete("/{session_id}")
def delete_session(session_id: int, db: Session = Depends(get_db)):
    session = db.query(StudySession).filter(StudySession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    db.delete(session)
    db.commit()
    return {"message": "Session deleted"}
