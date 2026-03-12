"""SQLAlchemy engine and session factory for SQLite (metadata) + MySQL (analytics)."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.pool import StaticPool

from config import settings


# ─── SQLite – app metadata ────────────────────────────────────────────────────
sqlite_engine = create_engine(
    settings.sqlite_url,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

SqliteSession = sessionmaker(autocommit=False, autoflush=False, bind=sqlite_engine)


class Base(DeclarativeBase):
    pass


# ─── MySQL – analytics (dynamic per-connection config) ───────────────────────

def get_mysql_engine(
    host: str,
    port: int,
    user: str,
    password: str,
    database: str,
    timeout: int = 30,
):
    """Create a MySQL engine for the given connection parameters."""
    url = (
        f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
        f"?charset=utf8mb4"
    )
    return create_engine(
        url,
        pool_pre_ping=True,
        pool_recycle=300,
        connect_args={"connect_timeout": timeout},
    )


# ─── FastAPI dependency ───────────────────────────────────────────────────────

def get_db():
    db = SqliteSession()
    try:
        yield db
    finally:
        db.close()
