"""Semantic layer helper – builds context strings and lookups for the agent."""
from __future__ import annotations
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from models.semantic import (
    SemanticMetric,
    SemanticTable,
    SemanticColumn,
    SemanticJoin,
    SemanticTerm,
    Policy,
    MySQLConnection,
)


def get_all_metrics(db: Session) -> List[SemanticMetric]:
    return db.query(SemanticMetric).all()


def get_metric_by_name(db: Session, name: str) -> Optional[SemanticMetric]:
    return db.query(SemanticMetric).filter(SemanticMetric.name == name).first()


def get_policy(db: Session) -> Optional[Policy]:
    return db.query(Policy).first()


def get_connection(db: Session, connection_id: int) -> Optional[MySQLConnection]:
    return db.query(MySQLConnection).filter(MySQLConnection.id == connection_id).first()


def get_default_connection(db: Session) -> Optional[MySQLConnection]:
    conn = db.query(MySQLConnection).filter(MySQLConnection.is_default == True).first()
    if not conn:
        conn = db.query(MySQLConnection).first()
    return conn


def build_schema_context(db: Session) -> str:
    """Build a human-readable schema description for the LLM prompt."""
    tables = db.query(SemanticTable).filter(SemanticTable.is_allowlisted == True).all()
    joins = db.query(SemanticJoin).all()
    lines: List[str] = ["## Available Tables\n"]

    for tbl in tables:
        lines.append(f"### {tbl.name}")
        if tbl.description:
            lines.append(f"  Description: {tbl.description}")
        cols = tbl.columns
        if cols:
            lines.append("  Columns:")
            for col in cols:
                pii_flag = " [PII]" if col.is_pii else ""
                blocked_flag = " [BLOCKED]" if col.is_blocked else ""
                lines.append(
                    f"    - {col.name} ({col.data_type or 'unknown'}){pii_flag}{blocked_flag}"
                    + (f" – {col.description}" if col.description else "")
                )
        lines.append("")

    if joins:
        lines.append("## Available Joins\n")
        for j in joins:
            lines.append(
                f"  {j.join_type} JOIN {j.left_table} → {j.right_table}: {j.join_condition}"
            )

    return "\n".join(lines)


def build_metric_context(metric: SemanticMetric) -> str:
    """Build a structured prompt block for a single metric."""
    lines = [
        f"## Metric: {metric.name} (v{metric.version})",
    ]
    if metric.description:
        lines.append(f"Description: {metric.description}")
    if metric.formula_sql:
        lines.append(f"Formula SQL: {metric.formula_sql}")
    else:
        if metric.numerator_sql:
            lines.append(f"Numerator SQL: {metric.numerator_sql}")
        if metric.denominator_sql:
            lines.append(f"Denominator SQL: {metric.denominator_sql}")
    if metric.filters:
        lines.append(f"Default Filters: {metric.filters}")
    if metric.time_column:
        lines.append(f"Time Column: {metric.time_column}")
    if metric.default_grain:
        lines.append(f"Default Grain: {metric.default_grain}")
    if metric.allowed_dimensions:
        lines.append(f"Allowed Dimensions: {metric.allowed_dimensions}")
    if metric.join_paths:
        lines.append(f"Required Joins: {metric.join_paths}")
    return "\n".join(lines)


def fuzzy_match_metric(
    db: Session, question: str
) -> Optional[SemanticMetric]:
    """Fuzzy-match a question to the best matching metric using synonyms."""
    from fuzzywuzzy import fuzz

    metrics = get_all_metrics(db)
    best_score = 0
    best_metric: Optional[SemanticMetric] = None

    question_lower = question.lower()
    for metric in metrics:
        candidates = [metric.name.lower()] + [s.lower() for s in (metric.synonyms or [])]
        for candidate in candidates:
            score = fuzz.partial_ratio(question_lower, candidate)
            if score > best_score:
                best_score = score
                best_metric = metric

    # Only return if confidence is reasonable
    return best_metric if best_score >= 50 else None


def get_terms_context(db: Session) -> str:
    """Return all defined business terms as context."""
    terms = db.query(SemanticTerm).all()
    if not terms:
        return ""
    lines = ["## Business Terms\n"]
    for t in terms:
        syns = ", ".join(t.synonyms or [])
        lines.append(
            f"- **{t.term}**: {t.definition or ''}"
            + (f" (synonyms: {syns})" if syns else "")
        )
    return "\n".join(lines)
