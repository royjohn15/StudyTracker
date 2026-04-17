from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional

from app.database import get_db
from app.models.models import Plan
from app.schemas.schemas import PlanCreate, PlanOut

router = APIRouter(prefix="/api/plans", tags=["Plans"])


@router.post("/", response_model=PlanOut)
def create_plan(plan: PlanCreate, db: Session = Depends(get_db)):
    db_plan = Plan(**plan.model_dump())
    db.add(db_plan)
    db.commit()
    db.refresh(db_plan)
    return db_plan


@router.get("/", response_model=list[PlanOut])
def get_plans(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Plan)
    if start_date:
        query = query.filter(Plan.date >= start_date)
    if end_date:
        query = query.filter(Plan.date <= end_date)
    return query.order_by(Plan.date.desc()).all()


@router.delete("/{plan_id}")
def delete_plan(plan_id: int, db: Session = Depends(get_db)):
    plan = db.query(Plan).filter(Plan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    db.delete(plan)
    db.commit()
    return {"message": "Plan deleted"}
