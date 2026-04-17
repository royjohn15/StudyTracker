from sqlalchemy import Column, Integer, String, Float, Date, Time, Boolean
from app.database import Base


class StudySession(Base):
    __tablename__ = "study_sessions"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False)
    start_time = Column(String, nullable=False)
    end_time = Column(String, nullable=False)
    duration = Column(Float, nullable=False)
    subject = Column(String, nullable=False)
    topic = Column(String, nullable=False)
    session_type = Column(String, nullable=False)  # "active" or "passive"
    focus_rating = Column(Integer, nullable=True)


class Plan(Base):
    __tablename__ = "plans"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False)
    subject = Column(String, nullable=False)
    topic = Column(String, nullable=False)
    planned_hours = Column(Float, nullable=False)


class QuizScore(Base):
    __tablename__ = "quiz_scores"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False)
    subject = Column(String, nullable=True)
    total_questions = Column(Integer, nullable=False)
    correct_answers = Column(Integer, nullable=False)
    accuracy = Column(Float, nullable=False)


class Plant(Base):
    __tablename__ = "plants"

    id = Column(Integer, primary_key=True, index=True)
    week_start_date = Column(Date, nullable=False, unique=True)
    plant_type = Column(String, nullable=False, default="cactus")
    growth_stage = Column(Integer, nullable=False, default=1)  # 1-5
    mood = Column(String, nullable=False, default="neutral")  # happy, neutral, sad


class ErrorJournal(Base):
    __tablename__ = "error_journal"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False)
    subject = Column(String, nullable=False)
    topic = Column(String, nullable=False)
    note = Column(String, nullable=True)
    revised = Column(Boolean, nullable=False, default=False)


class RevisionSchedule(Base):
    __tablename__ = "revision_schedule"

    id = Column(Integer, primary_key=True, index=True)
    error_journal_id = Column(Integer, nullable=False)
    revision_date = Column(Date, nullable=False)
    day_label = Column(String, nullable=False)  # "Day 1", "Day 3", "Day 7", "Day 15"
    completed = Column(Boolean, nullable=False, default=False)
