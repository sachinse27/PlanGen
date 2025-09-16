
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .db import Base, engine
from .routes import health, workspaces, uploads, decks, websockets, streaming_test
from .settings import get_settings

settings = get_settings()

app = FastAPI(title="PlanGen API (SQLite)")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.allowed_origins.split(',') if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Auto-create tables for SQLite dev
Base.metadata.create_all(bind=engine)

app.include_router(health.router)
app.include_router(workspaces.router)
app.include_router(uploads.router)
app.include_router(decks.router)
app.include_router(websockets.router)
app.include_router(streaming_test.router)

@app.get("/")
def root():
    return {"service": "plangen-api", "env": settings.env, "db": settings.database_url}
