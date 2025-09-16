#!/usr/bin/env python3
"""
Usage tracker stub - simple implementation for tracking usage metrics
"""

from sqlalchemy.orm import Session

def log_usage(db: Session, workspace_id: str, action: str, count: int = 1) -> None:
    """Log usage activity for analytics"""
    # Simple stub - in production this would track to database
    print(f"USAGE: {workspace_id} - {action}: {count}")

def uploads_this_month(db: Session, workspace_id: str) -> int:
    """Get number of uploads this month for rate limiting"""
    # Simple stub - always return 0 to allow uploads for testing
    return 0