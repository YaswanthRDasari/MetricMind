"""Agent state TypedDict – the shared state flowing through all nodes."""
from __future__ import annotations
from typing import Any, Dict, List, Optional
from typing_extensions import TypedDict


class AgentState(TypedDict, total=False):
    # Input
    question: str
    connection_id: Optional[int]
    run_id: Optional[int]
    user_id: Optional[int]

    # Parsed question
    metric_name: Optional[str]
    timeframe: Optional[str]
    grain: Optional[str]
    dimensions: List[str]
    comparison_intent: Optional[str]
    is_why_question: bool

    # Metric resolution
    metric: Optional[Dict[str, Any]]      # serialized SemanticMetric
    confidence: float                      # 0-1
    ambiguous: bool
    clarification_question: Optional[str]

    # SQL
    generated_sql: Optional[str]
    validated_sql: Optional[str]
    validation_error: Optional[str]

    # Execution
    result_rows: Optional[List[Dict[str, Any]]]
    execution_ms: Optional[float]
    execution_error: Optional[str]

    # Analysis
    summary: Optional[str]
    chart_data: Optional[Dict[str, Any]]

    # Root cause / evidence
    evidence: Optional[List[Dict[str, Any]]]
    root_cause_sql: Optional[List[str]]
    root_cause_rows: Optional[List[List[Dict[str, Any]]]]

    # Status
    status: str     # pending | running | clarifying | success | error
    error: Optional[str]

    # Context (built once, shared across nodes)
    schema_context: Optional[str]
    metric_context: Optional[str]
    policy: Optional[Dict[str, Any]]
    connection_params: Optional[Dict[str, Any]]
