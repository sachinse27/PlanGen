
import uuid, datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, Float, Boolean, Text
from sqlalchemy.types import JSON
from .db import Base

def _uuid() -> str:
    return str(uuid.uuid4())

def _now():
    return datetime.datetime.utcnow()

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=_uuid)
    email = Column(String, unique=True, nullable=False)
    name = Column(String)
    created_at = Column(DateTime, default=_now)

class Workspace(Base):
    __tablename__ = "workspaces"
    id = Column(String, primary_key=True, default=_uuid)
    name = Column(String, nullable=False)
    created_at = Column(DateTime, default=_now)

class Membership(Base):
    __tablename__ = "memberships"
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    workspace_id = Column(String, ForeignKey("workspaces.id", ondelete="CASCADE"), primary_key=True)
    role = Column(String, nullable=False, default="owner")

class Upload(Base):
    __tablename__ = "uploads"
    id = Column(String, primary_key=True, default=_uuid)
    workspace_id = Column(String, ForeignKey("workspaces.id", ondelete="CASCADE"))
    filename = Column(String)
    content_type = Column(String)
    bytes = Column(Integer)
    status = Column(String, default="received")
    created_at = Column(DateTime, default=_now)

class Deck(Base):
    __tablename__ = "decks"
    id = Column(String, primary_key=True, default=_uuid)
    workspace_id = Column(String, ForeignKey("workspaces.id", ondelete="CASCADE"))
    title = Column(String)
    card_count = Column(Integer, default=0)
    apkg_key = Column(String)  # local path for dev
    created_at = Column(DateTime, default=_now)

class Card(Base):
    __tablename__ = "cards"
    id = Column(String, primary_key=True, default=_uuid)
    deck_id = Column(String, ForeignKey("decks.id", ondelete="CASCADE"))
    content = Column(JSON, nullable=False)  # {front, back, tags: [], type}
    created_at = Column(DateTime, default=_now)

class UsageEvent(Base):
    __tablename__ = "usage_events"
    id = Column(String, primary_key=True, default=_uuid)
    workspace_id = Column(String, ForeignKey("workspaces.id", ondelete="CASCADE"))
    event = Column(String, nullable=False)
    qty = Column(Integer, default=1)
    created_at = Column(DateTime, default=_now)

# 🏗️ NEW: Generation Run History Models
class GenerationRun(Base):
    """Track complete generation runs with metadata for history and analytics."""
    __tablename__ = "generation_runs"

    id = Column(String, primary_key=True, default=_uuid)
    workspace_id = Column(String, ForeignKey("workspaces.id", ondelete="CASCADE"))
    deck_id = Column(String, ForeignKey("decks.id", ondelete="CASCADE"))

    # Run metadata
    title = Column(String, nullable=False)
    generation_type = Column(String, default="single_file")  # "single_file", "multi_source"
    status = Column(String, default="pending")  # "pending", "processing", "completed", "failed"

    # Performance metrics
    total_cards = Column(Integer, default=0)
    processing_time_minutes = Column(Float, default=0.0)
    cards_per_minute = Column(Float, default=0.0)

    # Settings and configuration
    settings = Column(JSON)  # Original generation settings
    quality_mode = Column(String, default="fast")  # "fast", "high"

    # Results summary
    subjects_detected = Column(JSON)  # List of detected subjects with confidence
    performance_stats = Column(JSON)  # Detailed performance metrics

    # File storage
    apkg_file_path = Column(String)  # Path to generated .apkg file
    source_content_hash = Column(String)  # Hash for duplicate detection

    # Timestamps
    started_at = Column(DateTime, default=_now)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=_now)

class RunSubject(Base):
    """Track subject breakdown for each generation run."""
    __tablename__ = "run_subjects"

    id = Column(String, primary_key=True, default=_uuid)
    run_id = Column(String, ForeignKey("generation_runs.id", ondelete="CASCADE"))

    # Subject information
    subject_name = Column(String, nullable=False)  # "Biology", "Chemistry", etc.
    category = Column(String)  # "anatomy", "biochemistry", etc.
    confidence_score = Column(Float, default=0.0)  # 0.0 - 1.0

    # Card distribution
    card_count = Column(Integer, default=0)
    was_selected = Column(Boolean, default=True)  # Future: user subject selection

    created_at = Column(DateTime, default=_now)

class RunSourceFile(Base):
    """Track source files used in each generation run."""
    __tablename__ = "run_source_files"

    id = Column(String, primary_key=True, default=_uuid)
    run_id = Column(String, ForeignKey("generation_runs.id", ondelete="CASCADE"))

    # File information
    filename = Column(String, nullable=False)
    file_type = Column(String)  # "pdf", "docx", "txt", "url", "text_input"
    file_size_bytes = Column(Integer, default=0)
    content_hash = Column(String)  # For deduplication

    # Processing results
    extracted_text_length = Column(Integer, default=0)
    images_extracted = Column(Integer, default=0)
    processing_status = Column(String, default="success")  # "success", "failed", "partial"

    created_at = Column(DateTime, default=_now)
