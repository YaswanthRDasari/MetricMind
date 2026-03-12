"""Chat router – invokes the LangGraph BI agent and stores Run + SQL logs."""
from __future__ import annotations
import logging
import time
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.auth import User
from models.runs import Run, SQLLog
from models.semantic import MySQLConnection, Policy
from schemas.runs import ChatRequest, ChatResponse, EvidenceItem, ChartData
from agent.graph import build_graph
from agent.state import AgentState
from services.semantic_layer import (
    build_schema_context,
    build_metric_context,
    get_default_connection,
    get_policy,
)
from models.semantic import SemanticMetric

router = APIRouter(prefix="/chat", tags=["chat"])
logger = logging.getLogger(__name__)


@router.post("/", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # ── Resolve connection
    connection_id = request.connection_id
    if connection_id:
        conn_obj = db.query(MySQLConnection).filter(MySQLConnection.id == connection_id).first()
    else:
        conn_obj = get_default_connection(db)

    conn_params = None
    if conn_obj:
        conn_params = {
            "host": conn_obj.host,
            "port": conn_obj.port,
            "user": conn_obj.user,
            "password": conn_obj.password,
            "database": conn_obj.database,
        }

    # ── Resolve policy
    policy_obj = get_policy(db)
    policy_dict = {}
    if policy_obj:
        policy_dict = {
            "allowlisted_tables": policy_obj.allowlisted_tables or [],
            "blocked_columns": policy_obj.blocked_columns or [],
            "max_joins": policy_obj.max_joins,
            "timeout_seconds": policy_obj.timeout_seconds,
            "row_limit_default": policy_obj.row_limit_default,
        }

    # ── Build schema + context
    schema_ctx = build_schema_context(db)

    # ── Create Run record
    run = Run(
        user_id=current_user.id,
        connection_id=connection_id,
        question=request.question,
        status="running",
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    # ── Build initial agent state
    initial_state: AgentState = {
        "question": request.question,
        "connection_id": connection_id,
        "run_id": run.id,
        "user_id": current_user.id,
        "schema_context": schema_ctx,
        "metric_context": "",
        "policy": policy_dict,
        "connection_params": conn_params,
        "status": "running",
        "dimensions": [],
        "is_why_question": False,
    }

    start = time.perf_counter()

    # ── Run agent graph
    try:
        graph = build_graph(db)
        final_state: AgentState = graph.invoke(initial_state)
    except Exception as exc:
        logger.exception(f"[chat] Agent error: {exc}")
        run.status = "error"
        run.error_message = str(exc)
        db.commit()
        raise HTTPException(status_code=500, detail=str(exc))

    duration = time.perf_counter() - start

    # ── Persist results
    run.status = final_state.get("status", "success")
    run.summary = final_state.get("summary")
    run.chart_data = final_state.get("chart_data")
    run.evidence = final_state.get("evidence")
    run.metric_name = (final_state.get("metric") or {}).get("name")
    run.error_message = final_state.get("error")
    run.duration_seconds = duration
    db.add(run)

    # Save the main SQL log
    validated_sql = final_state.get("validated_sql")
    if validated_sql:
        log = SQLLog(
            run_id=run.id,
            step="main",
            sql=validated_sql,
            row_count=len(final_state.get("result_rows") or []),
            execution_ms=final_state.get("execution_ms"),
        )
        db.add(log)

    # Save root-cause SQL logs
    for rc_item in (final_state.get("root_cause_sql") or []):
        rc_log = SQLLog(
            run_id=run.id,
            step=rc_item.get("label", "root_cause"),
            sql=rc_item.get("sql", ""),
            error=rc_item.get("error"),
        )
        db.add(rc_log)

    db.commit()
    db.refresh(run)

    # ── Build response
    clarification = final_state.get("clarification_question")
    evidence_raw = final_state.get("evidence") or []
    evidence_items = [EvidenceItem(**e) for e in evidence_raw if isinstance(e, dict)]

    chart_raw = final_state.get("chart_data")
    chart = ChartData(**chart_raw) if chart_raw else None

    return ChatResponse(
        run_id=run.id,
        status=run.status,
        summary=run.summary,
        sql=validated_sql,
        chart_data=chart,
        evidence=evidence_items,
        clarification_needed=bool(clarification),
        clarification_question=clarification,
        error=run.error_message,
    )
