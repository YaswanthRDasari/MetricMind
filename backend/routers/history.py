"""History router – list runs and SQL logs."""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload

from database import get_db
from dependencies import get_current_user
from models.runs import Run
from models.auth import User
from schemas.runs import RunResponse

router = APIRouter(prefix="/history", tags=["history"])


@router.get("/", response_model=List[RunResponse])
def list_runs(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Run).options(joinedload(Run.sql_logs))
    if current_user.role != "admin":
        query = query.filter(Run.user_id == current_user.id)
    runs = query.order_by(Run.created_at.desc()).offset(skip).limit(limit).all()
    return runs


@router.get("/{run_id}", response_model=RunResponse)
def get_run(
    run_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    run = db.query(Run).options(joinedload(Run.sql_logs)).filter(Run.id == run_id).first()
    if not run:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Run not found")
    if current_user.role != "admin" and run.user_id != current_user.id:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Access denied")
    return run
