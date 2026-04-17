from pydantic import BaseModel, Field
from datetime import date
from typing import Optional


# --- Study Session Schemas ---
class StudySessionCreate(BaseModel):
    date: date
    start_time: str
    end_time: str
    duration: float
    subject: str
    topic: str
    session_type: str = Field(pattern=r"^(active|passive)$")
    focus_rating: Optional[int] = Field(None, ge=1, le=5)


class StudySessionOut(StudySessionCreate):
    id: int

    class Config:
        from_attributes = True


# --- Plan Schemas ---
class PlanCreate(BaseModel):
    date: date
    subject: str
    topic: str
    planned_hours: float = Field(gt=0)


class PlanOut(PlanCreate):
    id: int

    class Config:
        from_attributes = True


# --- Quiz Score Schemas ---
class QuizScoreCreate(BaseModel):
    date: date
    subject: Optional[str] = None
    total_questions: int = Field(gt=0)
    correct_answers: int = Field(ge=0)


class QuizScoreOut(BaseModel):
    id: int
    date: date
    subject: Optional[str] = None
    total_questions: int
    correct_answers: int
    accuracy: float

    class Config:
        from_attributes = True


# --- Plant Schemas ---
class PlantOut(BaseModel):
    id: int
    week_start_date: date
    plant_type: str
    growth_stage: int
    mood: str

    class Config:
        from_attributes = True


# --- Error Journal Schemas ---
class ErrorJournalCreate(BaseModel):
    date: date
    subject: str
    topic: str
    note: Optional[str] = None


class ErrorJournalUpdate(BaseModel):
    note: Optional[str] = None
    revised: Optional[bool] = None


class ErrorJournalOut(BaseModel):
    id: int
    date: date
    subject: str
    topic: str
    note: Optional[str]
    revised: bool

    class Config:
        from_attributes = True


# --- Revision Schedule Schemas ---
class RevisionScheduleOut(BaseModel):
    id: int
    error_journal_id: int
    revision_date: date
    day_label: str
    completed: bool

    class Config:
        from_attributes = True


# --- Analytics Schemas ---
class DailySummary(BaseModel):
    date: date
    total_hours: float
    sessions_count: int
    subjects: dict


class WeeklySummary(BaseModel):
    week_start: date
    week_end: date
    total_hours: float
    daily_breakdown: list
    subject_breakdown: dict
    plan_completion_pct: float


class MonthlySummary(BaseModel):
    month: str
    total_hours: float
    weekly_breakdown: list
    subject_breakdown: dict
    plan_completion_pct: float


class DashboardData(BaseModel):
    today_hours: float
    week_hours: float
    month_hours: float
    week_completion_pct: float
    month_completion_pct: float
    recent_quiz_accuracy: Optional[float]
    quiz_trend: list
    plant: Optional[PlantOut]
    burnout_warning: Optional[str]
