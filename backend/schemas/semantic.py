"""Pydantic schemas for semantic layer objects."""
from __future__ import annotations
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# ─── MySQL Connection ─────────────────────────────────────────────────────────

class MySQLConnectionCreate(BaseModel):
    name: str
    host: str
    port: int = 3306
    user: str
    password: str
    database: str
    is_default: bool = False


class MySQLConnectionUpdate(BaseModel):
    name: Optional[str] = None
    host: Optional[str] = None
    port: Optional[int] = None
    user: Optional[str] = None
    password: Optional[str] = None
    database: Optional[str] = None
    is_default: Optional[bool] = None


class MySQLConnectionResponse(BaseModel):
    id: int
    name: str
    host: str
    port: int
    user: str
    database: str
    is_default: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Semantic Table ───────────────────────────────────────────────────────────

class ColumnCreate(BaseModel):
    name: str
    data_type: Optional[str] = None
    description: Optional[str] = None
    is_pii: bool = False
    is_blocked: bool = False


class ColumnResponse(BaseModel):
    id: int
    table_id: int
    name: str
    data_type: Optional[str] = None
    description: Optional[str] = None
    is_pii: bool
    is_blocked: bool

    model_config = {"from_attributes": True}


class TableCreate(BaseModel):
    name: str
    description: Optional[str] = None
    is_allowlisted: bool = True
    columns: List[ColumnCreate] = []


class TableUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_allowlisted: Optional[bool] = None


class TableResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    is_allowlisted: bool
    columns: List[ColumnResponse] = []
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Semantic Join ────────────────────────────────────────────────────────────

class JoinCreate(BaseModel):
    left_table: str
    right_table: str
    join_condition: str
    join_type: str = "LEFT"
    description: Optional[str] = None


class JoinResponse(BaseModel):
    id: int
    left_table: str
    right_table: str
    join_condition: str
    join_type: str
    description: Optional[str] = None

    model_config = {"from_attributes": True}


# ─── Semantic Metric ──────────────────────────────────────────────────────────

class MetricFilter(BaseModel):
    column: str
    operator: str
    value: Any


class MetricCreate(BaseModel):
    name: str
    description: Optional[str] = None
    version: str = "1.0"
    numerator_sql: Optional[str] = None
    denominator_sql: Optional[str] = None
    formula_sql: Optional[str] = None
    filters: List[MetricFilter] = []
    time_column: Optional[str] = None
    default_grain: str = "month"
    allowed_dimensions: Dict[str, str] = {}
    join_paths: List[str] = []
    synonyms: List[str] = []


class MetricUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    version: Optional[str] = None
    numerator_sql: Optional[str] = None
    denominator_sql: Optional[str] = None
    formula_sql: Optional[str] = None
    filters: Optional[List[MetricFilter]] = None
    time_column: Optional[str] = None
    default_grain: Optional[str] = None
    allowed_dimensions: Optional[Dict[str, str]] = None
    join_paths: Optional[List[str]] = None
    synonyms: Optional[List[str]] = None


class MetricResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    version: str
    numerator_sql: Optional[str] = None
    denominator_sql: Optional[str] = None
    formula_sql: Optional[str] = None
    filters: List[Any] = []
    time_column: Optional[str] = None
    default_grain: str
    allowed_dimensions: Dict[str, str] = {}
    join_paths: List[str] = []
    synonyms: List[str] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TestSQLRequest(BaseModel):
    connection_id: int
    limit: int = 10


class TestSQLResponse(BaseModel):
    sql: str
    rows: List[Dict[str, Any]]
    row_count: int
    execution_ms: float
    error: Optional[str] = None


# ─── Semantic Term ────────────────────────────────────────────────────────────

class TermCreate(BaseModel):
    term: str
    definition: Optional[str] = None
    synonyms: List[str] = []


class TermUpdate(BaseModel):
    term: Optional[str] = None
    definition: Optional[str] = None
    synonyms: Optional[List[str]] = None


class TermResponse(BaseModel):
    id: int
    term: str
    definition: Optional[str] = None
    synonyms: List[str] = []
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Policy ───────────────────────────────────────────────────────────────────

class PolicyUpdate(BaseModel):
    allowlisted_tables: Optional[List[str]] = None
    blocked_columns: Optional[List[str]] = None
    max_joins: Optional[int] = None
    timeout_seconds: Optional[int] = None
    row_limit_default: Optional[int] = None


class PolicyResponse(BaseModel):
    id: int
    allowlisted_tables: List[str] = []
    blocked_columns: List[str] = []
    max_joins: int
    timeout_seconds: int
    row_limit_default: int
    updated_at: datetime

    model_config = {"from_attributes": True}
