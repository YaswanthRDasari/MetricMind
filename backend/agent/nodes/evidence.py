"""Evidence node – generates supporting evidence queries for insights."""
from __future__ import annotations
import json
import logging
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from config import settings
from agent.state import AgentState
from services.sql_validator import validate_sql, SQLValidationError
from services.mysql_executor import execute_sql, ExecutionError

logger = logging.getLogger(__name__)

EVIDENCE_SYSTEM = """You are a BI analyst generating evidence to support business insights.
Given the main analysis summary, generate 2-3 supporting evidence queries that verify the key claims.

Return a JSON array: [{"label": "...", "sql": "SELECT ...", "insight": "..."}]
Use only SELECT statements and return ONLY valid JSON."""


def evidence(state: AgentState) -> AgentState:
    logger.info("[evidence] Generating evidence queries...")
    summary = state.get("summary", "")
    question = state.get("question", "")
    schema_ctx = state.get("schema_context", "")
    metric_ctx = state.get("metric_context", "")
    conn = state.get("connection_params") or {}
    policy = state.get("policy") or {}
    timeout = policy.get("timeout_seconds", 30)

    if not conn or not summary:
        evidence_list = []
        # Include root cause data as evidence
        rc_rows = state.get("root_cause_rows") or []
        for item in rc_rows:
            evidence_list.append({
                "label": item.get("label", "Evidence"),
                "sql": None,
                "value": None,
                "rows": item.get("rows", []),
            })
        return {**state, "evidence": evidence_list}

    llm = ChatOpenAI(
        model=settings.llm_model,
        temperature=0.0,
        api_key=settings.openai_api_key,
    )

    prompt = f"""Question: {question}

## Summary
{summary}

## Metric
{metric_ctx}

## Schema
{schema_ctx}

Generate 2-3 evidence SQL queries to support the insights above."""

    try:
        response = llm.invoke([
            SystemMessage(content=EVIDENCE_SYSTEM),
            HumanMessage(content=prompt),
        ])
        evidence_queries: list[dict] = json.loads(response.content)
    except Exception as exc:
        logger.warning(f"[evidence] LLM failed: {exc}")
        evidence_queries = []

    evidence_list = []
    for eq in evidence_queries[:3]:
        raw_sql = eq.get("sql", "")
        label = eq.get("label", "Evidence")
        insight = eq.get("insight", "")
        try:
            validated = validate_sql(raw_sql, row_limit=50, enforce_limit=True)
            rows, _ = execute_sql(
                sql=validated,
                host=conn["host"],
                port=conn["port"],
                user=conn["user"],
                password=conn["database"],
                database=conn["database"],
                timeout=timeout,
            )
            evidence_list.append({"label": label, "sql": validated, "insight": insight, "rows": rows})
        except (SQLValidationError, ExecutionError) as exc:
            evidence_list.append({"label": label, "sql": raw_sql, "insight": insight, "rows": [], "error": str(exc)})

    return {**state, "evidence": evidence_list}
