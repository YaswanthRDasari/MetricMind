"""MySQL executor service – runs read-only SQL with timeout."""
from __future__ import annotations
import time
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy import text
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from database import get_mysql_engine


class ExecutionError(Exception):
    pass


def execute_sql(
    sql: str,
    host: str,
    port: int,
    user: str,
    password: str,
    database: str,
    timeout: int = 30,
) -> Tuple[List[Dict[str, Any]], float]:
    """
    Execute a read-only SQL query against MySQL.

    Returns:
        (rows, execution_ms)
    """
    engine = get_mysql_engine(
        host=host,
        port=port,
        user=user,
        password=password,
        database=database,
        timeout=timeout,
    )

    start = time.perf_counter()
    try:
        with engine.connect() as conn:
            # Set session to read-only for extra safety
            conn.execute(text("SET SESSION TRANSACTION READ ONLY"))
            # Set a statement timeout (MySQL max_execution_time in ms)
            conn.execute(text(f"SET SESSION MAX_EXECUTION_TIME={timeout * 1000}"))
            result = conn.execute(text(sql))
            rows = [dict(row._mapping) for row in result]
    except OperationalError as exc:
        raise ExecutionError(f"MySQL connection/operation error: {exc}") from exc
    except SQLAlchemyError as exc:
        raise ExecutionError(f"SQL execution error: {exc}") from exc
    finally:
        engine.dispose()

    elapsed_ms = (time.perf_counter() - start) * 1000
    return rows, elapsed_ms
