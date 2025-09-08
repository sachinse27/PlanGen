
import uuid, datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Integer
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
