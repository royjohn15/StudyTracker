from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional

from app.database import get_db
from app.models.models import QuizScore
from app.schemas.schemas import QuizScoreCreate, QuizScoreOut

router = APIRouter(prefix="/api/quizzes", tags=["Quizzes"])


@router.post("/", response_model=QuizScoreOut)
def create_quiz(quiz: QuizScoreCreate, db: Session = Depends(get_db)):
    if quiz.correct_answers > quiz.total_questions:
        raise HTTPException(status_code=400, detail="Correct answers cannot exceed total questions")
    accuracy = round((quiz.correct_answers / quiz.total_questions) * 100, 2)
    db_quiz = QuizScore(**quiz.model_dump(), accuracy=accuracy)
    db.add(db_quiz)
    db.commit()
    db.refresh(db_quiz)
    return db_quiz


@router.get("/", response_model=list[QuizScoreOut])
def get_quizzes(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
):
    query = db.query(QuizScore)
    if start_date:
        query = query.filter(QuizScore.date >= start_date)
    if end_date:
        query = query.filter(QuizScore.date <= end_date)
    return query.order_by(QuizScore.date.desc()).all()


@router.delete("/{quiz_id}")
def delete_quiz(quiz_id: int, db: Session = Depends(get_db)):
    quiz = db.query(QuizScore).filter(QuizScore.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    db.delete(quiz)
    db.commit()
    return {"message": "Quiz deleted"}
