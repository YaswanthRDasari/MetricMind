"""LangGraph workflow assembly for the MetricMind BI agent."""
from __future__ import annotations
import logging
from functools import partial
from typing import Literal

from langgraph.graph import StateGraph, END
from sqlalchemy.orm import Session

from agent.state import AgentState
from agent.nodes.parse_question import parse_question
from agent.nodes.select_metric import select_metric
from agent.nodes.clarify import clarify
from agent.nodes.generate_sql import generate_sql
from agent.nodes.validate_sql import validate_sql_node
from agent.nodes.execute_sql import execute_sql_node
from agent.nodes.analyze_results import analyze_results
from agent.nodes.root_cause import root_cause
from agent.nodes.evidence import evidence

logger = logging.getLogger(__name__)


# ─── Conditional edge functions ───────────────────────────────────────────────

def route_after_select(state: AgentState) -> Literal["clarify", "generate_sql"]:
    if state.get("ambiguous"):
        return "clarify"
    return "generate_sql"


def route_after_validate(state: AgentState) -> Literal["execute_sql", "error"]:
    if state.get("validation_error"):
        return "error"
    return "execute_sql"


def route_after_execute(state: AgentState) -> Literal["analyze_results", "error"]:
    if state.get("execution_error") or state.get("status") == "error":
        return "error"
    return "analyze_results"


def route_after_analyze(state: AgentState) -> Literal["root_cause", "evidence"]:
    if state.get("is_why_question"):
        return "root_cause"
    return "evidence"


def error_node(state: AgentState) -> AgentState:
    return {**state, "status": "error"}


# ─── Graph builder ─────────────────────────────────────────────────────────────

def build_graph(db: Session) -> StateGraph:
    """Build and compile the LangGraph agent graph."""

    # Bind db-dependent nodes
    _select_metric = partial(select_metric, db=db)

    graph = StateGraph(AgentState)

    graph.add_node("parse_question", parse_question)
    graph.add_node("select_metric", _select_metric)
    graph.add_node("clarify", clarify)
    graph.add_node("generate_sql", generate_sql)
    graph.add_node("validate_sql", validate_sql_node)
    graph.add_node("execute_sql", execute_sql_node)
    graph.add_node("analyze_results", analyze_results)
    graph.add_node("root_cause", root_cause)
    graph.add_node("evidence", evidence)
    graph.add_node("error", error_node)

    # Entry point
    graph.set_entry_point("parse_question")

    # Edges
    graph.add_edge("parse_question", "select_metric")
    graph.add_conditional_edges("select_metric", route_after_select)
    graph.add_edge("clarify", END)
    graph.add_edge("generate_sql", "validate_sql")
    graph.add_conditional_edges("validate_sql", route_after_validate)
    graph.add_conditional_edges("execute_sql", route_after_execute)
    graph.add_conditional_edges("analyze_results", route_after_analyze)
    graph.add_edge("root_cause", "evidence")
    graph.add_edge("evidence", END)
    graph.add_edge("error", END)

    return graph.compile()
