"""Reports router – save, list, and retrieve saved reports."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.runs import Report, Run
from models.auth import User
from schemas.runs import ReportCreate, ReportResponse

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/", response_model=List[ReportResponse])
def list_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Report)
    if current_user.role != "admin":
        query = query.filter(Report.user_id == current_user.id)
    return query.order_by(Report.created_at.desc()).all()


@router.post("/", response_model=ReportResponse, status_code=201)
def save_report(
    payload: ReportCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    run = db.query(Run).filter(Run.id == payload.run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    # Restrict to own runs unless admin
    if current_user.role != "admin" and run.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    report = Report(
        run_id=run.id,
        user_id=current_user.id,
        title=payload.title,
        summary=run.summary,
        sql=run.sql_logs[0].sql if run.sql_logs else None,
        chart_data=run.chart_data,
        evidence=run.evidence,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@router.get("/{report_id}", response_model=ReportResponse)
def get_report(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    if current_user.role != "admin" and report.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    return report


@router.delete("/{report_id}", status_code=204)
def delete_report(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    if current_user.role != "admin" and report.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    db.delete(report)
    db.commit()
