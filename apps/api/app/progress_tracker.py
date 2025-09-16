#!/usr/bin/env python3
"""
Real-time Progress Tracking System for Card Generation
Provides WebSocket and polling-based progress updates for long-running processes.
"""

import asyncio
import json
import time
import uuid
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta

@dataclass
class ProgressUpdate:
    """Single progress update event."""
    session_id: str
    stage: str  # "parsing", "chunking", "processing", "building", "complete"
    progress_percent: float
    current_step: int
    total_steps: int
    cards_generated: int
    estimated_total_cards: int
    elapsed_time_seconds: float
    eta_seconds: Optional[float]
    message: str
    timestamp: str
    details: Optional[Dict[str, Any]] = None

class ProgressTracker:
    """Global progress tracking for all processing sessions."""
    
    def __init__(self):
        self.sessions: Dict[str, Dict] = {}
        self.subscribers: Dict[str, List] = {}  # session_id -> list of callbacks
        
    def create_session(self, session_id: Optional[str] = None) -> str:
        """Create a new progress tracking session."""
        if session_id is None:
            session_id = str(uuid.uuid4())
            
        self.sessions[session_id] = {
            'start_time': time.time(),
            'updates': [],
            'current_stage': 'initializing',
            'total_cards': 0,
            'estimated_cards': 0,
            'status': 'active'
        }
        self.subscribers[session_id] = []
        
        print(f"📊 Created progress session: {session_id}")
        return session_id
    
    def update_progress(self, session_id: str, stage: str, progress_percent: float, 
                       current_step: int, total_steps: int, cards_generated: int = 0,
                       estimated_total_cards: int = 0, message: str = "", 
                       details: Optional[Dict] = None):
        """Update progress for a session."""
        if session_id not in self.sessions:
            return
            
        session = self.sessions[session_id]
        elapsed = time.time() - session['start_time']
        
        # Calculate ETA based on progress
        eta = None
        if progress_percent > 0:
            total_estimated_time = elapsed / (progress_percent / 100)
            eta = max(0, total_estimated_time - elapsed)
        
        update = ProgressUpdate(
            session_id=session_id,
            stage=stage,
            progress_percent=min(100, max(0, progress_percent)),
            current_step=current_step,
            total_steps=total_steps,
            cards_generated=cards_generated,
            estimated_total_cards=estimated_total_cards,
            elapsed_time_seconds=elapsed,
            eta_seconds=eta,
            message=message,
            timestamp=datetime.now().isoformat(),
            details=details or {}
        )
        
        session['updates'].append(update)
        session['current_stage'] = stage
        session['total_cards'] = cards_generated
        session['estimated_cards'] = estimated_total_cards
        
        # Notify subscribers
        self._notify_subscribers(session_id, update)
        
        # Enhanced console logging
        eta_str = f"{eta/60:.1f}m" if eta else "calculating..."
        print(f"📊 {stage.upper()}: {progress_percent:.1f}% | "
              f"Step {current_step}/{total_steps} | "
              f"Cards: {cards_generated}/{estimated_total_cards} | "
              f"Elapsed: {elapsed/60:.1f}m | ETA: {eta_str}")
        if message:
            print(f"   📝 {message}")
    
    def complete_session(self, session_id: str, total_cards: int, message: str = "Processing complete!"):
        """Mark session as complete."""
        if session_id not in self.sessions:
            return
            
        self.update_progress(
            session_id=session_id,
            stage="complete",
            progress_percent=100.0,
            current_step=1,
            total_steps=1,
            cards_generated=total_cards,
            estimated_total_cards=total_cards,
            message=message
        )
        
        self.sessions[session_id]['status'] = 'complete'
        print(f"✅ Session {session_id} completed with {total_cards} cards")
    
    def fail_session(self, session_id: str, error_message: str):
        """Mark session as failed."""
        if session_id not in self.sessions:
            return
            
        self.update_progress(
            session_id=session_id,
            stage="error",
            progress_percent=0.0,
            current_step=0,
            total_steps=1,
            cards_generated=0,
            message=f"❌ Error: {error_message}"
        )
        
        self.sessions[session_id]['status'] = 'failed'
        print(f"❌ Session {session_id} failed: {error_message}")
    
    def get_session_status(self, session_id: str) -> Optional[Dict]:
        """Get current status of a session."""
        if session_id not in self.sessions:
            return None
            
        session = self.sessions[session_id]
        latest_update = session['updates'][-1] if session['updates'] else None
        
        return {
            'session_id': session_id,
            'status': session['status'],
            'start_time': session['start_time'],
            'current_stage': session['current_stage'],
            'total_cards': session['total_cards'],
            'estimated_cards': session['estimated_cards'],
            'latest_update': asdict(latest_update) if latest_update else None,
            'total_updates': len(session['updates'])
        }
    
    def get_all_updates(self, session_id: str) -> List[Dict]:
        """Get all updates for a session."""
        if session_id not in self.sessions:
            return []
            
        return [asdict(update) for update in self.sessions[session_id]['updates']]
    
    def subscribe_to_session(self, session_id: str, callback):
        """Subscribe to real-time updates for a session."""
        if session_id not in self.subscribers:
            self.subscribers[session_id] = []
        self.subscribers[session_id].append(callback)
    
    def _notify_subscribers(self, session_id: str, update: ProgressUpdate):
        """Notify all subscribers of an update."""
        if session_id in self.subscribers:
            update_dict = asdict(update)
            for callback in self.subscribers[session_id]:
                try:
                    callback(update_dict)
                except Exception as e:
                    print(f"⚠️ Error notifying subscriber: {e}")
    
    def cleanup_old_sessions(self, max_age_hours: int = 24):
        """Clean up old completed sessions."""
        cutoff_time = time.time() - (max_age_hours * 3600)
        to_remove = []
        
        for session_id, session in self.sessions.items():
            if session['start_time'] < cutoff_time and session['status'] in ['complete', 'failed']:
                to_remove.append(session_id)
        
        for session_id in to_remove:
            del self.sessions[session_id]
            if session_id in self.subscribers:
                del self.subscribers[session_id]
            print(f"🧹 Cleaned up old session: {session_id}")

# Global instance
progress_tracker = ProgressTracker()

def create_progress_session() -> str:
    """Convenience function to create a new progress session."""
    return progress_tracker.create_session()

def update_progress(session_id: str, stage: str, progress_percent: float, 
                   current_step: int, total_steps: int, cards_generated: int = 0,
                   estimated_total_cards: int = 0, message: str = "", 
                   details: Optional[Dict] = None):
    """Convenience function to update progress."""
    progress_tracker.update_progress(
        session_id, stage, progress_percent, current_step, total_steps,
        cards_generated, estimated_total_cards, message, details
    )

def complete_session(session_id: str, total_cards: int, message: str = "Processing complete!"):
    """Convenience function to complete a session."""
    progress_tracker.complete_session(session_id, total_cards, message)

def fail_session(session_id: str, error_message: str):
    """Convenience function to fail a session."""
    progress_tracker.fail_session(session_id, error_message)