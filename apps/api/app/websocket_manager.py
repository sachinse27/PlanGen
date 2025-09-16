#!/usr/bin/env python3
"""
WebSocket Manager for Real-time Progress Updates
Integrates with the progress_tracker to provide live updates via WebSocket connections.
"""

import asyncio
import json
import logging
from typing import Dict, Set, List
from fastapi import WebSocket, WebSocketDisconnect
from .progress_tracker import progress_tracker

logger = logging.getLogger(__name__)

class WebSocketManager:
    """Manages WebSocket connections for real-time progress updates."""

    def __init__(self):
        # session_id -> set of WebSocket connections
        self.connections: Dict[str, Set[WebSocket]] = {}

        # Subscribe to progress tracker updates
        self._setup_progress_subscription()

    def _setup_progress_subscription(self):
        """Set up subscription to progress tracker updates."""
        # Override the progress tracker's _notify_subscribers method
        original_notify = progress_tracker._notify_subscribers

        def enhanced_notify(session_id: str, update_dict: dict):
            # Call original notification method
            original_notify(session_id, update_dict)

            # Send WebSocket updates
            asyncio.create_task(self._broadcast_to_session(session_id, {
                'type': 'progress_update',
                'data': update_dict
            }))

        progress_tracker._notify_subscribers = enhanced_notify

    async def connect(self, websocket: WebSocket, session_id: str):
        """Accept a WebSocket connection and associate it with a session."""
        await websocket.accept()

        if session_id not in self.connections:
            self.connections[session_id] = set()

        self.connections[session_id].add(websocket)

        # Send current session status immediately
        session_status = progress_tracker.get_session_status(session_id)
        if session_status:
            await self._send_to_websocket(websocket, {
                'type': 'session_status',
                'data': session_status
            })

            # Send all historical updates
            all_updates = progress_tracker.get_all_updates(session_id)
            if all_updates:
                await self._send_to_websocket(websocket, {
                    'type': 'historical_updates',
                    'data': all_updates
                })

        logger.info(f"WebSocket connected for session {session_id}")

    async def disconnect(self, websocket: WebSocket, session_id: str):
        """Remove a WebSocket connection."""
        if session_id in self.connections:
            self.connections[session_id].discard(websocket)

            # Clean up empty session groups
            if not self.connections[session_id]:
                del self.connections[session_id]

        logger.info(f"WebSocket disconnected for session {session_id}")

    async def _send_to_websocket(self, websocket: WebSocket, message: dict):
        """Send a message to a specific WebSocket connection."""
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.warning(f"Failed to send WebSocket message: {e}")

    async def _broadcast_to_session(self, session_id: str, message: dict):
        """Broadcast a message to all WebSocket connections for a session."""
        if session_id not in self.connections:
            return

        # Create a copy of connections to avoid modification during iteration
        connections_copy = self.connections[session_id].copy()

        for websocket in connections_copy:
            try:
                await self._send_to_websocket(websocket, message)
            except Exception as e:
                logger.warning(f"Failed to send to WebSocket, removing connection: {e}")
                # Remove failed connection
                self.connections[session_id].discard(websocket)

    async def send_custom_message(self, session_id: str, message_type: str, data: any):
        """Send a custom message to all connections for a session."""
        message = {
            'type': message_type,
            'data': data,
            'timestamp': progress_tracker.sessions.get(session_id, {}).get('start_time', 0)
        }

        await self._broadcast_to_session(session_id, message)

    def get_connection_count(self, session_id: str = None) -> int:
        """Get the number of active WebSocket connections."""
        if session_id:
            return len(self.connections.get(session_id, set()))
        return sum(len(connections) for connections in self.connections.values())

    async def cleanup_session(self, session_id: str):
        """Clean up all WebSocket connections for a session."""
        if session_id in self.connections:
            # Send completion message before closing
            await self._broadcast_to_session(session_id, {
                'type': 'session_complete',
                'data': {'session_id': session_id}
            })

            # Close all connections for this session
            for websocket in self.connections[session_id].copy():
                try:
                    await websocket.close()
                except:
                    pass

            del self.connections[session_id]
            logger.info(f"Cleaned up WebSocket connections for session {session_id}")

# Global WebSocket manager instance
websocket_manager = WebSocketManager()