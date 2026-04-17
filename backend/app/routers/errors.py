from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date, timedelta

from app.database import get_db
from app.models.models import ErrorJournal, RevisionSchedule
from app.schemas.schemas import (
    ErrorJournalCreate,
    ErrorJournalUpdate,
    ErrorJournalOut,
    RevisionScheduleOut,
)

router = APIRouter(prefix="/api/errors", tags=["Error Journal"])

REVISION_DAYS = [1, 3, 7, 15]


@router.post("/", response_model=ErrorJournalOut)
def create_error(entry: ErrorJournalCreate, db: Session = Depends(get_db)):
    db_entry = ErrorJournal(**entry.model_dump())
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)

    # Auto-generate spaced revision schedule
    for day in REVISION_DAYS:
        revision = RevisionSchedule(
            error_journal_id=db_entry.id,
            revision_date=entry.date + timedelta(days=day),
            day_label=f"Day {day}",
        )
        db.add(revision)
    db.commit()

    return db_entry


@router.get("/", response_model=list[ErrorJournalOut])
def get_errors(subject: str | None = None, revised: bool | None = None, db: Session = Depends(get_db)):
    query = db.query(ErrorJournal)
    if subject:
        query = query.filter(ErrorJournal.subject == subject)
    if revised is not None:
        query = query.filter(ErrorJournal.revised == revised)
    return query.order_by(ErrorJournal.date.desc()).all()


@router.put("/{error_id}", response_model=ErrorJournalOut)
def update_error(error_id: int, update: ErrorJournalUpdate, db: Session = Depends(get_db)):
    entry = db.query(ErrorJournal).filter(ErrorJournal.id == error_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Error entry not found")
    if update.note is not None:
        entry.note = update.note
    if update.revised is not None:
        entry.revised = update.revised
    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{error_id}")
def delete_error(error_id: int, db: Session = Depends(get_db)):
    entry = db.query(ErrorJournal).filter(ErrorJournal.id == error_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Error entry not found")
    db.query(RevisionSchedule).filter(RevisionSchedule.error_journal_id == error_id).delete()
    db.delete(entry)
    db.commit()
    return {"message": "Error entry deleted"}


# --- Revision Schedule ---
@router.get("/revisions", response_model=list[RevisionScheduleOut])
def get_revisions(
    start_date: date | None = None,
    end_date: date | None = None,
    completed: bool | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(RevisionSchedule)
    if start_date:
        query = query.filter(RevisionSchedule.revision_date >= start_date)
    if end_date:
        query = query.filter(RevisionSchedule.revision_date <= end_date)
    if completed is not None:
        query = query.filter(RevisionSchedule.completed == completed)
    return query.order_by(RevisionSchedule.revision_date.asc()).all()


@router.put("/revisions/{revision_id}")
def mark_revision_done(revision_id: int, db: Session = Depends(get_db)):
    rev = db.query(RevisionSchedule).filter(RevisionSchedule.id == revision_id).first()
    if not rev:
        raise HTTPException(status_code=404, detail="Revision not found")
    rev.completed = True
    db.commit()
    return {"message": "Revision marked as completed"}
