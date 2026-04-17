from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, timedelta

from app.database import get_db
from app.models.models import Plant, StudySession, Plan
from app.schemas.schemas import PlantOut

router = APIRouter(prefix="/api/plants", tags=["Plants"])

PLANT_TYPES = ["cactus", "sunflower", "bonsai", "rose", "oak"]


def get_week_start(d: date) -> date:
    return d - timedelta(days=d.weekday())


def calculate_weekly_completion(db: Session, week_start: date) -> float:
    week_end = week_start + timedelta(days=6)

    planned = (
        db.query(func.sum(Plan.planned_hours))
        .filter(Plan.date >= week_start, Plan.date <= week_end)
        .scalar()
    )
    actual = (
        db.query(func.sum(StudySession.duration))
        .filter(StudySession.date >= week_start, StudySession.date <= week_end)
        .scalar()
    )

    if not planned or planned == 0:
        # No plan set: use study hours alone (4h/day target)
        target = 28.0  # 4h * 7 days
        return min(((actual or 0) / target) * 100, 100)

    return min(((actual or 0) / planned) * 100, 100)


def update_plant_for_week(db: Session, week_start: date) -> Plant:
    completion = calculate_weekly_completion(db, week_start)

    plant = db.query(Plant).filter(Plant.week_start_date == week_start).first()

    if not plant:
        # Determine plant type based on week number of the year
        week_num = week_start.isocalendar()[1]
        plant_type = PLANT_TYPES[week_num % len(PLANT_TYPES)]
        plant = Plant(
            week_start_date=week_start,
            plant_type=plant_type,
            growth_stage=1,
            mood="neutral",
        )
        db.add(plant)

    # Determine mood and growth
    if completion >= 70:
        plant.mood = "happy"
        plant.growth_stage = min(plant.growth_stage + 1, 5)
    elif completion >= 40:
        plant.mood = "neutral"
        # growth stays same
    else:
        plant.mood = "sad"
        plant.growth_stage = max(plant.growth_stage - 1, 1)

    db.commit()
    db.refresh(plant)
    return plant


@router.get("/current", response_model=PlantOut)
def get_current_plant(db: Session = Depends(get_db)):
    week_start = get_week_start(date.today())
    plant = update_plant_for_week(db, week_start)
    return plant


@router.get("/history", response_model=list[PlantOut])
def get_plant_history(db: Session = Depends(get_db)):
    return db.query(Plant).order_by(Plant.week_start_date.desc()).limit(12).all()
