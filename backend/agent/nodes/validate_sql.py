"""Validate SQL node – calls sql_validator service to enforce governance rules."""
from __future__ import annotations
import logging
from agent.state import AgentState
from services.sql_validator import validate_sql, SQLValidationError

logger = logging.getLogger(__name__)


def validate_sql_node(state: AgentState) -> AgentState:
    sql = state.get("generated_sql", "")
    policy = state.get("policy") or {}

    allowlisted_tables = policy.get("allowlisted_tables") or []
    blocked_columns = policy.get("blocked_columns") or []
    max_joins = policy.get("max_joins", 10)
    row_limit = policy.get("row_limit_default", 1000)

    logger.info("[validate_sql] Validating SQL...")

    try:
        validated = validate_sql(
            sql=sql,
            allowlisted_tables=allowlisted_tables if allowlisted_tables else None,
            blocked_columns=blocked_columns if blocked_columns else None,
            max_joins=max_joins,
            row_limit=row_limit,
            enforce_limit=True,
        )
        logger.info("[validate_sql] SQL is valid.")
        return {**state, "validated_sql": validated, "validation_error": None}
    except SQLValidationError as exc:
        logger.warning(f"[validate_sql] Validation failed: {exc}")
        return {
            **state,
            "validated_sql": None,
            "validation_error": str(exc),
            "status": "error",
            "error": f"SQL validation failed: {exc}",
        }
