"""FastAPI application entry point."""
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from database import Base, sqlite_engine
from routers import auth, users, chat, tables, metrics, terms, policies, connections, history, reports

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d – %(message)s",
)
logger = logging.getLogger(__name__)

# ── Create tables ─────────────────────────────────────────────────────────────
Base.metadata.create_all(bind=sqlite_engine)

# ── FastAPI app ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="MetricMind API",
    description="Governed BI Analyst agent with semantic layer and natural language querying",
    version="1.0.0",
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(chat.router)
app.include_router(tables.router)
app.include_router(metrics.router)
app.include_router(terms.router)
app.include_router(policies.router)
app.include_router(connections.router)
app.include_router(history.router)
app.include_router(reports.router)


@app.get("/", tags=["root"])
def root():
    return {"message": "MetricMind API is running", "docs": "/docs"}


@app.get("/health", tags=["root"])
def health():
    return {"status": "ok"}
