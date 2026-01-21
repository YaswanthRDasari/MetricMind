from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.sql import func
from app.database import Base

class Metric(Base):
    __tablename__ = "metrics"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(Text)
    numerator_sql = Column(Text, nullable=False)
    denominator_sql = Column(Text, nullable=True) # If null, simple metric
    filters_json = Column(Text, default="[]") # JSON list of filters
    time_column = Column(String, nullable=True)
    default_grain = Column(String, default="month") # day, week, month, year
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class Term(Base):
    __tablename__ = "terms"

    id = Column(Integer, primary_key=True, index=True)
    term = Column(String, unique=True, index=True, nullable=False)
    synonyms_json = Column(Text, default="[]") # JSON list of synonyms
    definition = Column(Text)

class TableMetadata(Base):
    __tablename__ = "table_metadata"
    
    id = Column(Integer, primary_key=True, index=True)
    table_name = Column(String, unique=True, nullable=False)
    description = Column(Text)
    columns_json = Column(Text, default="[]") # List of column info
    joins_json = Column(Text, default="[]") # List of join paths
