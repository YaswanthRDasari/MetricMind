"""Parse question node – extracts metric, timeframe, grain, dimensions using LLM."""
from __future__ import annotations
import json
import logging
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from config import settings
from agent.state import AgentState

logger = logging.getLogger(__name__)

PARSE_SYSTEM = """You are a BI query parser. Given a natural language question, extract the following fields as JSON:
- metric_name: string (the main metric being asked about, e.g. "revenue", "productivity")
- timeframe: string (e.g. "last month", "Q1 2024", "last 7 days", or null)
- grain: string (one of: day, week, month, quarter, year, or null)
- dimensions: list of strings (e.g. ["region", "product_category"])
- comparison_intent: string (e.g. "YoY", "MoM", "vs budget", or null)
- is_why_question: boolean (true if the question asks "why" something happened)

Return ONLY valid JSON. Do not include commentary."""


def parse_question(state: AgentState) -> AgentState:
    question = state.get("question", "")
    logger.info(f"[parse_question] Parsing: {question!r}")

    llm = ChatOpenAI(
        model=settings.llm_model,
        temperature=0.0,
        api_key=settings.openai_api_key,
    )

    try:
        response = llm.invoke([
            SystemMessage(content=PARSE_SYSTEM),
            HumanMessage(content=question),
        ])
        parsed = json.loads(response.content)
    except (json.JSONDecodeError, Exception) as exc:
        logger.warning(f"[parse_question] Parse failed: {exc}. Using defaults.")
        parsed = {
            "metric_name": None,
            "timeframe": None,
            "grain": None,
            "dimensions": [],
            "comparison_intent": None,
            "is_why_question": False,
        }

    return {
        **state,
        "metric_name": parsed.get("metric_name"),
        "timeframe": parsed.get("timeframe"),
        "grain": parsed.get("grain"),
        "dimensions": parsed.get("dimensions", []),
        "comparison_intent": parsed.get("comparison_intent"),
        "is_why_question": bool(parsed.get("is_why_question", False)),
        "status": "running",
    }
