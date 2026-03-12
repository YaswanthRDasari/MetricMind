"""Select metric node – resolves metric name via fuzzy match against semantic layer."""
from __future__ import annotations
import logging
from typing import Optional
from sqlalchemy.orm import Session
from fuzzywuzzy import fuzz, process

from agent.state import AgentState
from models.semantic import SemanticMetric

logger = logging.getLogger(__name__)

CONFIDENCE_THRESHOLD = 55  # below this → ambiguous


def _metric_to_dict(m: SemanticMetric) -> dict:
    return {
        "id": m.id,
        "name": m.name,
        "description": m.description,
        "version": m.version,
        "numerator_sql": m.numerator_sql,
        "denominator_sql": m.denominator_sql,
        "formula_sql": m.formula_sql,
        "filters": m.filters or [],
        "time_column": m.time_column,
        "default_grain": m.default_grain,
        "allowed_dimensions": m.allowed_dimensions or {},
        "join_paths": m.join_paths or [],
        "synonyms": m.synonyms or [],
    }


def select_metric(state: AgentState, db: Session) -> AgentState:
    metric_name_hint = state.get("metric_name") or state.get("question", "")
    logger.info(f"[select_metric] Looking for metric matching: {metric_name_hint!r}")

    all_metrics: list[SemanticMetric] = db.query(SemanticMetric).all()

    if not all_metrics:
        return {
            **state,
            "metric": None,
            "confidence": 0.0,
            "ambiguous": True,
            "clarification_question": "I couldn't find any metrics in the semantic layer. Please add metrics via the Semantic Layer Manager.",
        }

    # Build candidate list: metric names + all synonyms
    candidates: dict[str, SemanticMetric] = {}
    for m in all_metrics:
        candidates[m.name.lower()] = m
        for syn in (m.synonyms or []):
            candidates[syn.lower()] = m

    query = metric_name_hint.lower()
    best_match, score = process.extractOne(query, list(candidates.keys()), scorer=fuzz.partial_ratio)
    matched_metric = candidates[best_match]

    logger.info(f"[select_metric] Best match: {matched_metric.name!r} (score={score})")

    if score < CONFIDENCE_THRESHOLD:
        metric_names = ", ".join(m.name for m in all_metrics)
        return {
            **state,
            "metric": None,
            "confidence": score / 100,
            "ambiguous": True,
            "clarification_question": (
                f"I'm not sure which metric you mean. "
                f"Did you mean one of these: {metric_names}?"
            ),
        }

    return {
        **state,
        "metric": _metric_to_dict(matched_metric),
        "confidence": score / 100,
        "ambiguous": False,
    }
