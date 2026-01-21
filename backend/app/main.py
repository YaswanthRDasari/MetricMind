from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api import endpoints
from app.database import engine, Base, SessionLocal
from app.services.semantic_layer import SemanticLayerService

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create tables query
    Base.metadata.create_all(bind=engine)
    
    # Seed Data
    db = SessionLocal()
    try:
        sl = SemanticLayerService(db)
        sl.seed_defaults()
    finally:
        db.close()
        
    yield
    # Shutdown

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, set to specific frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(endpoints.router, prefix=settings.API_V1_STR)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
