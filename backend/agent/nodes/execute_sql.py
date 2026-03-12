"""Execute SQL node – runs validated SQL against MySQL."""
from __future__ import annotations
import logging
from agent.state import AgentState
from services.mysql_executor import execute_sql, ExecutionError

logger = logging.getLogger(__name__)


def execute_sql_node(state: AgentState) -> AgentState:
    sql = state.get("validated_sql", "")
    conn = state.get("connection_params") or {}
    policy = state.get("policy") or {}
    timeout = policy.get("timeout_seconds", 30)

    if not conn:
        return {
            **state,
            "status": "error",
            "error": "No MySQL connection configured.",
        }

    logger.info("[execute_sql] Executing SQL against MySQL...")

    try:
        rows, ms = execute_sql(
            sql=sql,
            host=conn["host"],
            port=conn["port"],
            user=conn["user"],
            password=conn["password"],
            database=conn["database"],
            timeout=timeout,
        )
        logger.info(f"[execute_sql] Got {len(rows)} rows in {ms:.1f}ms")
        return {**state, "result_rows": rows, "execution_ms": ms, "execution_error": None}
    except ExecutionError as exc:
        logger.error(f"[execute_sql] Execution error: {exc}")
        return {
            **state,
            "result_rows": [],
            "execution_ms": 0,
            "execution_error": str(exc),
            "status": "error",
            "error": str(exc),
        }
