"""Root cause investigation node – runs trend + breakdown queries for 'why' questions."""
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

ROOT_CAUSE_SYSTEM = """You are a BI analyst investigating the root cause of a metric change.
Given the metric definition and question, generate 2-3 SQL queries for:
1. A trend query (metric over time, last 12 periods)
2. A breakdown by top dimensions (to identify top drivers)
3. An anomaly check (if applicable)

Return a JSON array of objects: [{"label": "Trend", "sql": "SELECT ..."}, ...]
Use only SELECT statements. Return ONLY valid JSON."""


def root_cause(state: AgentState) -> AgentState:
    logger.info("[root_cause] Running root cause investigation...")
    metric = state.get("metric") or {}
    question = state.get("question", "")
    schema_ctx = state.get("schema_context", "")
    metric_ctx = state.get("metric_context", "")
    conn = state.get("connection_params") or {}
    policy = state.get("policy") or {}
    timeout = policy.get("timeout_seconds", 30)

    if not conn:
        return {**state, "root_cause_sql": [], "root_cause_rows": []}

    llm = ChatOpenAI(
        model=settings.llm_model,
        temperature=0.0,
        api_key=settings.openai_api_key,
    )

    prompt = f"""Question: {question}

## Metric
{metric_ctx}

## Schema
{schema_ctx}

Generate root cause investigation SQL queries as a JSON array."""

    try:
        response = llm.invoke([
            SystemMessage(content=ROOT_CAUSE_SYSTEM),
            HumanMessage(content=prompt),
        ])
        queries: list[dict] = json.loads(response.content)
    except Exception as exc:
        logger.warning(f"[root_cause] LLM failed: {exc}")
        return {**state, "root_cause_sql": [], "root_cause_rows": []}

    sqls = []
    all_rows = []
    for q in queries[:3]:  # max 3 queries
        raw_sql = q.get("sql", "")
        label = q.get("label", "Query")
        try:
            validated = validate_sql(raw_sql, row_limit=100, enforce_limit=True)
            rows, _ = execute_sql(
                sql=validated,
                host=conn["host"],
                port=conn["port"],
                user=conn["user"],
                password=conn["password"],
                database=conn["database"],
                timeout=timeout,
            )
            sqls.append({"label": label, "sql": validated})
            all_rows.append({"label": label, "rows": rows})
        except (SQLValidationError, ExecutionError) as exc:
            logger.warning(f"[root_cause] Query '{label}' failed: {exc}")
            sqls.append({"label": label, "sql": raw_sql, "error": str(exc)})
            all_rows.append({"label": label, "rows": [], "error": str(exc)})

    return {**state, "root_cause_sql": sqls, "root_cause_rows": all_rows}
