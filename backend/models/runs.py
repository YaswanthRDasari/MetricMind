"""SQLAlchemy ORM models for agent runs, SQL logs, and saved reports."""
from datetime import datetime
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship
from database import Base


class Run(Base):
    __tablename__ = "runs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    connection_id = Column(Integer, ForeignKey("mysql_connections.id"), nullable=True)
    question = Column(Text, nullable=False)
    metric_name = Column(String(256), nullable=True)
    status = Column(String(32), default="pending")   # pending|running|success|error|clarifying
    summary = Column(Text, nullable=True)
    chart_data = Column(JSON, nullable=True)
    evidence = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    duration_seconds = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    sql_logs = relationship("SQLLog", back_populates="run", cascade="all, delete-orphan")


class SQLLog(Base):
    __tablename__ = "sql_logs"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("runs.id"), nullable=False)
    step = Column(String(64), nullable=True)    # e.g. "main", "trend", "breakdown"
    sql = Column(Text, nullable=False)
    row_count = Column(Integer, nullable=True)
    execution_ms = Column(Float, nullable=True)
    error = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    run = relationship("Run", back_populates="sql_logs")


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("runs.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    title = Column(String(512), nullable=False)
    summary = Column(Text, nullable=True)
    sql = Column(Text, nullable=True)
    chart_data = Column(JSON, nullable=True)
    evidence = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
