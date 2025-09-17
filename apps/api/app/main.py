
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .db import Base, engine, init_database
from .routes import health, workspaces, uploads, decks, websockets, streaming_test, content_analysis, generation_history, progress, hybrid_analytics
from .settings import get_settings

settings = get_settings()

app = FastAPI(title="PlanGen API (SQLite)")
# CORS configuration - allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://localhost:8000",
        "http://127.0.0.1:8000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🏗️ Initialize database with new generation run history tables
init_database()

app.include_router(health.router)
app.include_router(workspaces.router)
app.include_router(uploads.router)
app.include_router(decks.router)
app.include_router(websockets.router)
app.include_router(streaming_test.router)
app.include_router(content_analysis.router, prefix="/api/analysis", tags=["content_analysis"])
app.include_router(generation_history.router)
app.include_router(progress.router, prefix="/api", tags=["progress"])
app.include_router(hybrid_analytics.router, prefix="/api/analytics", tags=["hybrid_analytics"])

@app.get("/")
def root():
    return {"service": "plangen-api", "env": settings.env, "db": settings.database_url}
