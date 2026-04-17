from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, timedelta
from collections import defaultdict

from app.database import get_db
from app.models.models import StudySession, Plan, QuizScore
from app.schemas.schemas import DashboardData
from app.routers.plants import get_week_start, update_plant_for_week

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


def _get_date_range_hours(db: Session, start: date, end: date):
    result = (
        db.query(func.sum(StudySession.duration))
        .filter(StudySession.date >= start, StudySession.date <= end)
        .scalar()
    )
    return round(result or 0, 2)


def _get_subject_breakdown(db: Session, start: date, end: date):
    rows = (
        db.query(StudySession.subject, func.sum(StudySession.duration))
        .filter(StudySession.date >= start, StudySession.date <= end)
        .group_by(StudySession.subject)
        .all()
    )
    return {subj: round(hrs, 2) for subj, hrs in rows}


def _get_plan_completion(db: Session, start: date, end: date):
    planned = (
        db.query(func.sum(Plan.planned_hours))
        .filter(Plan.date >= start, Plan.date <= end)
        .scalar()
    )
    actual = (
        db.query(func.sum(StudySession.duration))
        .filter(StudySession.date >= start, StudySession.date <= end)
        .scalar()
    )
    if not planned or planned == 0:
        return 0
    return round(min(((actual or 0) / planned) * 100, 100), 1)


# --- Daily Summary ---
@router.get("/daily")
def daily_summary(target_date: date | None = None, db: Session = Depends(get_db)):
    d = target_date or date.today()
    hours = _get_date_range_hours(db, d, d)
    subjects = _get_subject_breakdown(db, d, d)
    sessions = db.query(StudySession).filter(StudySession.date == d).all()
    return {
        "date": d.isoformat(),
        "total_hours": hours,
        "sessions_count": len(sessions),
        "subjects": subjects,
        "sessions": [
            {
                "id": s.id,
                "start_time": s.start_time,
                "end_time": s.end_time,
                "duration": s.duration,
                "subject": s.subject,
                "topic": s.topic,
                "session_type": s.session_type,
                "focus_rating": s.focus_rating,
            }
            for s in sessions
        ],
    }


# --- Weekly Summary ---
@router.get("/weekly")
def weekly_summary(week_start: date | None = None, db: Session = Depends(get_db)):
    ws = week_start or get_week_start(date.today())
    we = ws + timedelta(days=6)

    daily_breakdown = []
    for i in range(7):
        d = ws + timedelta(days=i)
        daily_breakdown.append({
            "date": d.isoformat(),
            "hours": _get_date_range_hours(db, d, d),
        })

    return {
        "week_start": ws.isoformat(),
        "week_end": we.isoformat(),
        "total_hours": _get_date_range_hours(db, ws, we),
        "daily_breakdown": daily_breakdown,
        "subject_breakdown": _get_subject_breakdown(db, ws, we),
        "plan_completion_pct": _get_plan_completion(db, ws, we),
    }


# --- Monthly Summary ---
@router.get("/monthly")
def monthly_summary(year: int | None = None, month: int | None = None, db: Session = Depends(get_db)):
    today = date.today()
    y = year or today.year
    m = month or today.month

    first_day = date(y, m, 1)
    if m == 12:
        last_day = date(y + 1, 1, 1) - timedelta(days=1)
    else:
        last_day = date(y, m + 1, 1) - timedelta(days=1)

    # Weekly breakdown within the month
    weekly_breakdown = []
    ws = get_week_start(first_day)
    while ws <= last_day:
        we = ws + timedelta(days=6)
        actual_start = max(ws, first_day)
        actual_end = min(we, last_day)
        weekly_breakdown.append({
            "week_start": ws.isoformat(),
            "hours": _get_date_range_hours(db, actual_start, actual_end),
        })
        ws += timedelta(days=7)

    return {
        "month": f"{y}-{m:02d}",
        "total_hours": _get_date_range_hours(db, first_day, last_day),
        "weekly_breakdown": weekly_breakdown,
        "subject_breakdown": _get_subject_breakdown(db, first_day, last_day),
        "plan_completion_pct": _get_plan_completion(db, first_day, last_day),
    }


# --- Dashboard ---
@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):
    today = date.today()
    week_start = get_week_start(today)
    week_end = week_start + timedelta(days=6)
    month_start = date(today.year, today.month, 1)
    if today.month == 12:
        month_end = date(today.year + 1, 1, 1) - timedelta(days=1)
    else:
        month_end = date(today.year, today.month + 1, 1) - timedelta(days=1)

    # Quiz trend (last 14 days)
    quiz_trend = (
        db.query(QuizScore)
        .filter(QuizScore.date >= today - timedelta(days=14))
        .order_by(QuizScore.date.asc())
        .all()
    )
    recent_quiz = quiz_trend[-1].accuracy if quiz_trend else None

    # Plant
    plant = update_plant_for_week(db, week_start)

    # Burnout detection
    burnout_warning = None
    if len(quiz_trend) >= 3:
        recent_3 = [q.accuracy for q in quiz_trend[-3:]]
        if all(a < 50 for a in recent_3):
            burnout_warning = "Your quiz accuracy has been below 50% for the last 3 attempts. Consider taking a light day or revision session."

    prev_week_start = week_start - timedelta(days=7)
    prev_week_end = prev_week_start + timedelta(days=6)
    prev_week_hours = _get_date_range_hours(db, prev_week_start, prev_week_end)
    this_week_hours = _get_date_range_hours(db, week_start, week_end)
    if prev_week_hours > 0 and this_week_hours < prev_week_hours * 0.5:
        burnout_warning = burnout_warning or "Your study hours dropped significantly compared to last week. Take it easy or plan lighter sessions."

    return {
        "today_hours": _get_date_range_hours(db, today, today),
        "week_hours": this_week_hours,
        "month_hours": _get_date_range_hours(db, month_start, month_end),
        "week_completion_pct": _get_plan_completion(db, week_start, week_end),
        "month_completion_pct": _get_plan_completion(db, month_start, month_end),
        "recent_quiz_accuracy": recent_quiz,
        "quiz_trend": [
            {"date": q.date.isoformat(), "accuracy": q.accuracy} for q in quiz_trend
        ],
        "plant": {
            "id": plant.id,
            "week_start_date": plant.week_start_date.isoformat(),
            "plant_type": plant.plant_type,
            "growth_stage": plant.growth_stage,
            "mood": plant.mood,
        },
        "burnout_warning": burnout_warning,
    }
