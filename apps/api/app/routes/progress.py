#!/usr/bin/env python3
"""
Progress Tracking API Routes
Real-time progress monitoring for card generation processes.
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, List, Optional
from ..progress_tracker import progress_tracker

router = APIRouter(prefix="/progress", tags=["progress"])

@router.get("/session/{session_id}")
async def get_session_status(session_id: str) -> Dict:
    """Get current status and latest progress for a session."""
    status = progress_tracker.get_session_status(session_id)
    
    if not status:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "success": True,
        "session": status
    }

@router.get("/session/{session_id}/updates")
async def get_session_updates(session_id: str) -> Dict:
    """Get all progress updates for a session."""
    updates = progress_tracker.get_all_updates(session_id)
    
    if not updates:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "success": True,
        "session_id": session_id,
        "updates": updates,
        "total_updates": len(updates)
    }

@router.get("/sessions")
async def get_active_sessions() -> Dict:
    """Get all active processing sessions."""
    active_sessions = []
    
    for session_id, session in progress_tracker.sessions.items():
        if session['status'] == 'active':
            status = progress_tracker.get_session_status(session_id)
            if status:
                active_sessions.append(status)
    
    return {
        "success": True,
        "active_sessions": active_sessions,
        "total_active": len(active_sessions)
    }

@router.delete("/session/{session_id}")
async def cleanup_session(session_id: str) -> Dict:
    """Manually cleanup a completed or failed session."""
    if session_id not in progress_tracker.sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Only allow cleanup of completed or failed sessions
    session = progress_tracker.sessions[session_id]
    if session['status'] not in ['complete', 'failed']:
        raise HTTPException(status_code=400, detail="Cannot cleanup active session")
    
    # Remove session
    del progress_tracker.sessions[session_id]
    if session_id in progress_tracker.subscribers:
        del progress_tracker.subscribers[session_id]
    
    return {
        "success": True,
        "message": f"Session {session_id} cleaned up successfully"
    }

@router.post("/cleanup-old")
async def cleanup_old_sessions(max_age_hours: int = 24) -> Dict:
    """Cleanup old completed/failed sessions."""
    progress_tracker.cleanup_old_sessions(max_age_hours)
    
    return {
        "success": True,
        "message": f"Cleaned up sessions older than {max_age_hours} hours"
    }