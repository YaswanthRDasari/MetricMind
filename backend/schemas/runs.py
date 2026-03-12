"""Pydantic schemas for runs, SQL logs, reports, and chat."""
from __future__ import annotations
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel


# ─── Chat ─────────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    question: str
    connection_id: Optional[int] = None
    run_id: Optional[int] = None  # if continuing a clarification flow


class EvidenceItem(BaseModel):
    label: str
    sql: Optional[str] = None
    value: Any = None
    rows: Optional[List[Dict[str, Any]]] = None


class ChartData(BaseModel):
    type: str = "bar"
    title: Optional[str] = None
    labels: List[str] = []
    datasets: List[Dict[str, Any]] = []


class ChatResponse(BaseModel):
    run_id: int
    status: str
    summary: Optional[str] = None
    sql: Optional[str] = None
    chart_data: Optional[ChartData] = None
    evidence: Optional[List[EvidenceItem]] = None
    clarification_needed: bool = False
    clarification_question: Optional[str] = None
    error: Optional[str] = None


# ─── Run ──────────────────────────────────────────────────────────────────────

class SQLLogResponse(BaseModel):
    id: int
    run_id: int
    step: Optional[str] = None
    sql: str
    row_count: Optional[int] = None
    execution_ms: Optional[float] = None
    error: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class RunResponse(BaseModel):
    id: int
    question: str
    metric_name: Optional[str] = None
    status: str
    summary: Optional[str] = None
    chart_data: Optional[Dict[str, Any]] = None
    evidence: Optional[List[Dict[str, Any]]] = None
    error_message: Optional[str] = None
    duration_seconds: Optional[float] = None
    created_at: datetime
    sql_logs: List[SQLLogResponse] = []

    model_config = {"from_attributes": True}


# ─── Report ───────────────────────────────────────────────────────────────────

class ReportCreate(BaseModel):
    run_id: int
    title: str


class ReportResponse(BaseModel):
    id: int
    run_id: Optional[int] = None
    title: str
    summary: Optional[str] = None
    sql: Optional[str] = None
    chart_data: Optional[Dict[str, Any]] = None
    evidence: Optional[List[Dict[str, Any]]] = None
    created_at: datetime

    model_config = {"from_attributes": True}
