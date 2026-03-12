"""SQL safety validator service."""
from __future__ import annotations
import re
from typing import List, Optional
import sqlglot
from sqlglot import exp


BLOCKED_STATEMENTS = {
    "INSERT", "UPDATE", "DELETE", "DROP", "CREATE", "ALTER",
    "TRUNCATE", "REPLACE", "MERGE", "CALL", "EXEC", "EXECUTE",
    "GRANT", "REVOKE", "LOCK", "UNLOCK", "LOAD",
}


class SQLValidationError(Exception):
    pass


def _get_statement_type(sql: str) -> str:
    stripped = sql.strip().upper()
    first_word = stripped.split()[0] if stripped else ""
    return first_word


def _count_joins(sql: str) -> int:
    return len(re.findall(r"\bJOIN\b", sql, re.IGNORECASE))


def _extract_tables(sql: str) -> List[str]:
    """Extract table names referenced in the SQL using sqlglot."""
    try:
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        tables = [
            table.name.lower()
            for table in parsed.find_all(exp.Table)
            if table.name
        ]
        return tables
    except Exception:
        # fallback: simple regex
        return re.findall(r"(?:FROM|JOIN)\s+`?(\w+)`?", sql, re.IGNORECASE)


def _extract_columns(sql: str) -> List[str]:
    """Extract column references in format table.column."""
    try:
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        cols = []
        for col in parsed.find_all(exp.Column):
            if col.table:
                cols.append(f"{col.table}.{col.name}".lower())
        return cols
    except Exception:
        return []


def validate_sql(
    sql: str,
    allowlisted_tables: Optional[List[str]] = None,
    blocked_columns: Optional[List[str]] = None,
    max_joins: int = 10,
    row_limit: int = 1000,
    enforce_limit: bool = True,
) -> str:
    """
    Validate and optionally rewrite SQL.

    Returns the (potentially rewritten) SQL string if valid.
    Raises SQLValidationError with a descriptive message if not.
    """
    if not sql or not sql.strip():
        raise SQLValidationError("Empty SQL statement.")

    # 1) Check statement type
    stmt_type = _get_statement_type(sql)
    if stmt_type in BLOCKED_STATEMENTS:
        raise SQLValidationError(
            f"Statement type '{stmt_type}' is not allowed. Only SELECT/WITH queries are permitted."
        )
    if stmt_type not in ("SELECT", "WITH", "("):
        raise SQLValidationError(
            f"Only SELECT/WITH queries are allowed. Got '{stmt_type}'."
        )

    # 2) DDL / DML keyword check (belt-and-suspenders)
    for kw in BLOCKED_STATEMENTS:
        pattern = rf"\b{kw}\b"
        if re.search(pattern, sql, re.IGNORECASE):
            raise SQLValidationError(
                f"DDL/DML keyword '{kw}' detected in query."
            )

    # 3) Semicolon stacking
    statements = [s.strip() for s in sql.split(";") if s.strip()]
    if len(statements) > 1:
        raise SQLValidationError("Multiple statements separated by ';' are not allowed.")

    # 4) Allowlisted tables
    if allowlisted_tables:
        tables_in_sql = _extract_tables(sql)
        bad_tables = [t for t in tables_in_sql if t not in [a.lower() for a in allowlisted_tables]]
        if bad_tables:
            raise SQLValidationError(
                f"Tables not in allowlist: {bad_tables}. Allowed: {allowlisted_tables}"
            )

    # 5) Blocked columns / PII check
    if blocked_columns:
        cols_in_sql = _extract_columns(sql)
        bad_cols = [c for c in cols_in_sql if c in [b.lower() for b in blocked_columns]]
        if bad_cols:
            raise SQLValidationError(
                f"Query references blocked/PII columns: {bad_cols}"
            )

    # 6) Max joins
    join_count = _count_joins(sql)
    if join_count > max_joins:
        raise SQLValidationError(
            f"Query has {join_count} JOINs which exceeds the allowed maximum of {max_joins}."
        )

    # 7) Enforce LIMIT
    if enforce_limit and "LIMIT" not in sql.upper():
        sql = f"{sql.rstrip(';')} LIMIT {row_limit}"

    return sql
