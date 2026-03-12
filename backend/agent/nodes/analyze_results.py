"""Analyze results node – uses LLM to generate a narrative summary and chart data."""
from __future__ import annotations
import json
import logging
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from config import settings
from agent.state import AgentState

logger = logging.getLogger(__name__)

ANALYZE_SYSTEM = """You are an expert business intelligence analyst.
You are given:
- The original question
- The SQL query that was executed
- The result rows (as JSON)

Your task is to:
1. Write a concise, insightful summary (2-5 sentences) of the findings.
2. Suggest chart_data as a JSON object with keys: type (bar/line/pie), title, labels (list of strings), datasets (list of {label, data}).

Return a JSON object with two keys: "summary" (string) and "chart_data" (object).
Return ONLY valid JSON, no markdown."""


def analyze_results(state: AgentState) -> AgentState:
    rows = state.get("result_rows", [])
    question = state.get("question", "")
    sql = state.get("validated_sql", "")

    logger.info("[analyze_results] Analyzing results...")

    if not rows:
        return {
            **state,
            "summary": "The query returned no data. Please check the filters or time range.",
            "chart_data": None,
            "status": "success",
        }

    llm = ChatOpenAI(
        model=settings.llm_model,
        temperature=0.2,
        api_key=settings.openai_api_key,
    )

    # Limit rows passed to LLM to avoid context overflow
    sample_rows = rows[:50]
    prompt = f"""Question: {question}

SQL executed:
{sql}

Results (first {len(sample_rows)} rows):
{json.dumps(sample_rows, default=str, indent=2)}

Analyze these results and return summary + chart_data JSON."""

    try:
        response = llm.invoke([
            SystemMessage(content=ANALYZE_SYSTEM),
            HumanMessage(content=prompt),
        ])
        data = json.loads(response.content)
        summary = data.get("summary", "Analysis complete.")
        chart_data = data.get("chart_data")
    except Exception as exc:
        logger.warning(f"[analyze_results] LLM analysis failed: {exc}")
        summary = f"Query returned {len(rows)} rows. Manual review recommended."
        chart_data = _build_default_chart(rows)

    return {
        **state,
        "summary": summary,
        "chart_data": chart_data,
        "status": "success",
    }


def _build_default_chart(rows: list) -> dict | None:
    if not rows:
        return None
    keys = list(rows[0].keys())
    if len(keys) < 2:
        return None
    label_col, value_col = keys[0], keys[1]
    return {
        "type": "bar",
        "title": "Query Results",
        "labels": [str(r.get(label_col, "")) for r in rows[:20]],
        "datasets": [{"label": value_col, "data": [r.get(value_col, 0) for r in rows[:20]]}],
    }
