"""Metrics semantic layer router with test-SQL endpoint."""
from typing import Any, Dict, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.semantic import SemanticMetric, MySQLConnection
from schemas.semantic import (
    MetricCreate, MetricUpdate, MetricResponse,
    TestSQLRequest, TestSQLResponse,
)
from services.sql_validator import validate_sql, SQLValidationError
from services.mysql_executor import execute_sql, ExecutionError
from services.semantic_layer import build_metric_context

router = APIRouter(prefix="/metrics", tags=["semantic-metrics"])


def _metric_to_sql(metric: SemanticMetric, limit: int = 10) -> str:
    """Build a simple test SQL from a metric definition."""
    if metric.formula_sql:
        select_expr = metric.formula_sql
    elif metric.numerator_sql and metric.denominator_sql:
        select_expr = f"({metric.numerator_sql}) / NULLIF(({metric.denominator_sql}), 0)"
    elif metric.numerator_sql:
        select_expr = metric.numerator_sql
    else:
        select_expr = "1"

    # Find primary table from join_paths or default placeholder
    primary_table = "orders"
    if metric.join_paths:
        import re
        m = re.search(r"^\s*(\w+)", metric.join_paths[0])
        if m:
            primary_table = m.group(1)

    filters_sql = ""
    if metric.filters:
        clauses = []
        for f in metric.filters:
            val = f.get("value", "") if isinstance(f, dict) else f.value
            col = f.get("column", "") if isinstance(f, dict) else f.column
            op = f.get("operator", "=") if isinstance(f, dict) else f.operator
            clauses.append(f"{col} {op} '{val}'")
        if clauses:
            filters_sql = "WHERE " + " AND ".join(clauses)

    return f"SELECT {select_expr} AS metric_value FROM {primary_table} {filters_sql} LIMIT {limit}"


@router.get("/", response_model=List[MetricResponse])
def list_metrics(db: Session = Depends(get_db), _user=Depends(get_current_user)):
    return db.query(SemanticMetric).all()


@router.post("/", response_model=MetricResponse, status_code=201)
def create_metric(payload: MetricCreate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    existing = db.query(SemanticMetric).filter(SemanticMetric.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Metric name already exists")
    metric = SemanticMetric(
        **{k: v for k, v in payload.model_dump().items() if k != "filters"},
        filters=[f.model_dump() for f in payload.filters],
    )
    db.add(metric)
    db.commit()
    db.refresh(metric)
    return metric


@router.get("/{metric_id}", response_model=MetricResponse)
def get_metric(metric_id: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    metric = db.query(SemanticMetric).filter(SemanticMetric.id == metric_id).first()
    if not metric:
        raise HTTPException(status_code=404, detail="Metric not found")
    return metric


@router.put("/{metric_id}", response_model=MetricResponse)
def update_metric(metric_id: int, payload: MetricUpdate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    metric = db.query(SemanticMetric).filter(SemanticMetric.id == metric_id).first()
    if not metric:
        raise HTTPException(status_code=404, detail="Metric not found")
    data = payload.model_dump(exclude_none=True)
    if "filters" in data and data["filters"] is not None:
        data["filters"] = [f.model_dump() if hasattr(f, "model_dump") else f for f in payload.filters]
    for k, v in data.items():
        setattr(metric, k, v)
    db.commit()
    db.refresh(metric)
    return metric


@router.delete("/{metric_id}", status_code=204)
def delete_metric(metric_id: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    metric = db.query(SemanticMetric).filter(SemanticMetric.id == metric_id).first()
    if not metric:
        raise HTTPException(status_code=404, detail="Metric not found")
    db.delete(metric)
    db.commit()


@router.post("/{metric_id}/test-sql", response_model=TestSQLResponse)
def test_metric_sql(
    metric_id: int,
    request: TestSQLRequest,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    metric = db.query(SemanticMetric).filter(SemanticMetric.id == metric_id).first()
    if not metric:
        raise HTTPException(status_code=404, detail="Metric not found")

    conn = db.query(MySQLConnection).filter(MySQLConnection.id == request.connection_id).first()
    if not conn:
        raise HTTPException(status_code=404, detail="MySQL connection not found")

    sql = _metric_to_sql(metric, limit=request.limit)

    try:
        validated_sql = validate_sql(sql, enforce_limit=True, row_limit=request.limit)
    except SQLValidationError as exc:
        return TestSQLResponse(sql=sql, rows=[], row_count=0, execution_ms=0, error=str(exc))

    try:
        rows, ms = execute_sql(
            sql=validated_sql,
            host=conn.host,
            port=conn.port,
            user=conn.user,
            password=conn.password,
            database=conn.database,
        )
        return TestSQLResponse(sql=validated_sql, rows=rows, row_count=len(rows), execution_ms=ms)
    except ExecutionError as exc:
        return TestSQLResponse(sql=validated_sql, rows=[], row_count=0, execution_ms=0, error=str(exc))
