"""Seed the database with sample data for demonstration."""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from datetime import date, timedelta
from app.database import engine, SessionLocal, Base
from app.models.models import StudySession, Plan, QuizScore, ErrorJournal, RevisionSchedule

Base.metadata.create_all(bind=engine)
db = SessionLocal()

today = date.today()
subjects = ["Anatomy", "Physiology", "Biochemistry", "Pharmacology", "Pathology", "Microbiology"]

# Seed study sessions for the past 14 days
for i in range(14):
    d = today - timedelta(days=i)
    for j in range(2):
        subj = subjects[(i + j) % len(subjects)]
        db.add(StudySession(
            date=d,
            start_time=f"{8 + j * 4}:00",
            end_time=f"{10 + j * 4}:00",
            duration=2.0,
            subject=subj,
            topic=f"{subj} - Chapter {(i % 5) + 1}",
            session_type="active" if j == 0 else "passive",
            focus_rating=3 + (i % 3),
        ))

# Seed plans for current and next week
for i in range(14):
    d = today - timedelta(days=7) + timedelta(days=i)
    subj = subjects[i % len(subjects)]
    db.add(Plan(
        date=d,
        subject=subj,
        topic=f"{subj} - Chapter {(i % 5) + 1}",
        planned_hours=3.0,
    ))

# Seed quiz scores for past 14 days
for i in range(14):
    d = today - timedelta(days=i)
    total = 50
    correct = 30 + (i * 2 % 15)
    db.add(QuizScore(
        date=d,
        subject=subjects[i % len(subjects)],
        total_questions=total,
        correct_answers=correct,
        accuracy=round((correct / total) * 100, 2),
    ))

# Seed error journal
for i in range(5):
    entry = ErrorJournal(
        date=today - timedelta(days=i * 2),
        subject=subjects[i],
        topic=f"{subjects[i]} - Difficult concept {i + 1}",
        note=f"Need to revise {subjects[i]} concept {i + 1}",
        revised=i > 2,
    )
    db.add(entry)
    db.flush()
    for day in [1, 3, 7, 15]:
        db.add(RevisionSchedule(
            error_journal_id=entry.id,
            revision_date=entry.date + timedelta(days=day),
            day_label=f"Day {day}",
            completed=day <= 3 and i > 2,
        ))

db.commit()
db.close()
print("Database seeded successfully!")
