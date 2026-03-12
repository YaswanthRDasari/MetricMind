"""SQLAlchemy ORM models for the semantic layer."""
from __future__ import annotations
import json
from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Boolean, Column, DateTime, ForeignKey, Integer, String, Text, JSON
)
from sqlalchemy.orm import relationship
from database import Base


class MySQLConnection(Base):
    __tablename__ = "mysql_connections"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(128), nullable=False, unique=True)
    host = Column(String(256), nullable=False)
    port = Column(Integer, default=3306)
    user = Column(String(128), nullable=False)
    password = Column(String(256), nullable=False)
    database = Column(String(128), nullable=False)
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class SemanticTable(Base):
    __tablename__ = "semantic_tables"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(256), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    is_allowlisted = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    columns = relationship("SemanticColumn", back_populates="table", cascade="all, delete-orphan")


class SemanticColumn(Base):
    __tablename__ = "semantic_columns"

    id = Column(Integer, primary_key=True, index=True)
    table_id = Column(Integer, ForeignKey("semantic_tables.id"), nullable=False)
    name = Column(String(256), nullable=False)
    data_type = Column(String(64), nullable=True)
    description = Column(Text, nullable=True)
    is_pii = Column(Boolean, default=False)
    is_blocked = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    table = relationship("SemanticTable", back_populates="columns")


class SemanticJoin(Base):
    __tablename__ = "semantic_joins"

    id = Column(Integer, primary_key=True, index=True)
    left_table = Column(String(256), nullable=False)
    right_table = Column(String(256), nullable=False)
    join_condition = Column(Text, nullable=False)
    join_type = Column(String(32), default="LEFT")
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class SemanticMetric(Base):
    __tablename__ = "semantic_metrics"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(256), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    version = Column(String(32), default="1.0")
    numerator_sql = Column(Text, nullable=True)
    denominator_sql = Column(Text, nullable=True)
    formula_sql = Column(Text, nullable=True)
    filters = Column(JSON, default=list)        # list of {column, operator, value}
    time_column = Column(String(256), nullable=True)
    default_grain = Column(String(32), default="month")
    allowed_dimensions = Column(JSON, default=dict)   # {name: sql_expression}
    join_paths = Column(JSON, default=list)            # list of JOIN strings
    synonyms = Column(JSON, default=list)              # list of strings
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SemanticTerm(Base):
    __tablename__ = "semantic_terms"

    id = Column(Integer, primary_key=True, index=True)
    term = Column(String(256), nullable=False, unique=True)
    definition = Column(Text, nullable=True)
    synonyms = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)


class Policy(Base):
    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    allowlisted_tables = Column(JSON, default=list)   # list of table names
    blocked_columns = Column(JSON, default=list)       # list of "table.column"
    max_joins = Column(Integer, default=5)
    timeout_seconds = Column(Integer, default=30)
    row_limit_default = Column(Integer, default=1000)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
