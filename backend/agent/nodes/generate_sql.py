"""Generate SQL node – uses LLM + metric + schema context to produce SQL."""
from __future__ import annotations
import logging
import re
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from config import settings
from agent.state import AgentState

logger = logging.getLogger(__name__)

GENERATE_SQL_SYSTEM = """You are an expert SQL generator for a governed BI system.
You will receive:
- The user's question
- The metric definition (formula SQL, filters, time column, join paths, allowed dimensions)
- The database schema context (tables, columns)
- Requested timeframe, grain, and dimensions

Rules:
1. Generate ONLY a single SELECT or WITH query. No DDL, DML, or multiple statements.
2. Use the metric formula exactly as defined.
3. Apply timeframe filters using the metric's time_column.
4. Apply grouping if grain or dimensions are specified.
5. Always include a LIMIT clause (use the default row limit).
6. Do not reference PII or BLOCKED columns.
7. Use proper aliases for readability.
8. Return ONLY the raw SQL query with no markdown fences or commentary.
"""


def _build_prompt(state: AgentState) -> str:
    metric = state.get("metric") or {}
    question = state.get("question", "")
    timeframe = state.get("timeframe") or "all time"
    grain = state.get("grain") or metric.get("default_grain", "month")
    dimensions = state.get("dimensions", [])
    schema_ctx = state.get("schema_context", "")
    metric_ctx = state.get("metric_context", "")
    policy = state.get("policy") or {}
    row_limit = policy.get("row_limit_default", 1000)

    return f"""Question: {question}

## Metric Definition
{metric_ctx}

## Schema
{schema_ctx}

## Request Details
- Timeframe: {timeframe}
- Grain: {grain}
- Dimensions: {dimensions if dimensions else 'none'}
- Row Limit: {row_limit}

Generate the SQL query now:"""


def _extract_sql(raw: str) -> str:
    """Strip markdown fences if the LLM wrapped the SQL."""
    raw = raw.strip()
    raw = re.sub(r"^```(?:sql)?\s*", "", raw, flags=re.IGNORECASE)
    raw = re.sub(r"\s*```$", "", raw)
    return raw.strip()


def generate_sql(state: AgentState) -> AgentState:
    logger.info("[generate_sql] Generating SQL...")
    policy = state.get("policy") or {}
    row_limit = policy.get("row_limit_default", 1000)

    llm = ChatOpenAI(
        model=settings.llm_model,
        temperature=0.0,
        api_key=settings.openai_api_key,
    )

    prompt = _build_prompt(state)
    try:
        response = llm.invoke([
            SystemMessage(content=GENERATE_SQL_SYSTEM),
            HumanMessage(content=prompt),
        ])
        sql = _extract_sql(response.content)
    except Exception as exc:
        logger.error(f"[generate_sql] LLM error: {exc}")
        return {**state, "status": "error", "error": f"SQL generation failed: {exc}"}

    logger.info(f"[generate_sql] Generated SQL:\n{sql}")
    return {**state, "generated_sql": sql}
