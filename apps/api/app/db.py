
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from .settings import get_settings

settings = get_settings()

# SQLite engine with check_same_thread=False for FastAPI dev
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {},
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()

def get_db():
    """Database dependency for FastAPI routes."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """Create all database tables. Safe to run multiple times."""
    from . import models  # Import models to register with Base
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created/verified successfully")

def init_database():
    """Initialize database with all tables."""
    print("🏗️ Initializing database schema...")
    create_tables()
    print("📊 Generation run history tables added:")
