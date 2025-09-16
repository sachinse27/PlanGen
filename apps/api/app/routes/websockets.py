#!/usr/bin/env python3
"""
WebSocket Routes for Real-time Progress Updates
Provides WebSocket endpoints for live progress tracking during card generation.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from fastapi.responses import HTMLResponse
from ..websocket_manager import websocket_manager
from ..progress_tracker import progress_tracker
import logging

logger = logging.getLogger(__name__)
router = APIRouter(tags=["websockets"])

@router.websocket("/ws/progress/{session_id}")
async def websocket_progress_endpoint(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for real-time progress updates.

    Usage:
    - Connect to: ws://localhost:8000/ws/progress/{session_id}
    - Receive real-time progress updates for the specified session
    """
    try:
        await websocket_manager.connect(websocket, session_id)

        # Keep connection alive and handle any incoming messages
        while True:
            try:
                # Wait for any messages from client (for keepalive or commands)
                data = await websocket.receive_text()

                # Handle client commands
                if data == "ping":
                    await websocket.send_text('{"type": "pong"}')
                elif data == "get_status":
                    status = progress_tracker.get_session_status(session_id)
                    if status:
                        await websocket.send_text(f'{{"type": "status_response", "data": {status}}}')

            except WebSocketDisconnect:
                break
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                break

    except Exception as e:
        logger.error(f"WebSocket connection error: {e}")
    finally:
        await websocket_manager.disconnect(websocket, session_id)

@router.get("/ws-test/{session_id}")
async def websocket_test_page(session_id: str):
    """
    Test page for WebSocket connections.
    Access at: http://localhost:8000/ws-test/{session_id}
    """
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>WebSocket Progress Test - {session_id}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
            .container {{ max-width: 800px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            .status {{ padding: 10px; margin: 10px 0; border-radius: 4px; }}
            .connected {{ background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }}
            .disconnected {{ background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }}
            .progress {{ background: #e1ecf4; color: #0c5460; border: 1px solid #bee5eb; }}
            .update-log {{ max-height: 400px; overflow-y: auto; background: #f8f9fa; border: 1px solid #dee2e6; padding: 10px; font-family: monospace; font-size: 12px; }}
            .progress-bar {{ width: 100%; height: 20px; background: #e9ecef; border-radius: 10px; overflow: hidden; margin: 10px 0; }}
            .progress-fill {{ height: 100%; background: linear-gradient(90deg, #007bff, #28a745); transition: width 0.5s ease; }}
            button {{ background: #007bff; color: white; border: none; padding: 8px 16px; margin: 5px; border-radius: 4px; cursor: pointer; }}
            button:hover {{ background: #0056b3; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔌 WebSocket Progress Monitor</h1>
            <p><strong>Session ID:</strong> {session_id}</p>

            <div id="connectionStatus" class="status disconnected">❌ Disconnected</div>

            <div id="progressInfo" style="display: none;">
                <h3>📊 Current Progress</h3>
                <div id="currentStage">Stage: Initializing...</div>
                <div class="progress-bar">
                    <div id="progressFill" class="progress-fill" style="width: 0%;"></div>
                </div>
                <div id="progressText">0% complete</div>
                <div id="cardInfo">Cards: 0 / 0</div>
                <div id="timeInfo">Elapsed: 0s | ETA: calculating...</div>
                <div id="messageInfo"></div>
            </div>

            <div>
                <button onclick="connect()">🔌 Connect</button>
                <button onclick="disconnect()">🔌 Disconnect</button>
                <button onclick="sendPing()">🏓 Ping</button>
                <button onclick="getStatus()">📊 Get Status</button>
                <button onclick="clearLog()">🧹 Clear Log</button>
            </div>

            <h3>📝 Update Log</h3>
            <div id="updateLog" class="update-log"></div>
        </div>

        <script>
            let socket = null;
            let reconnectAttempts = 0;
            const maxReconnectAttempts = 5;

            function log(message, type = 'info') {{
                const logDiv = document.getElementById('updateLog');
                const timestamp = new Date().toLocaleTimeString();
                const className = type === 'error' ? 'color: red;' : type === 'success' ? 'color: green;' : 'color: black;';
                logDiv.innerHTML += `<div style="${{className}}"><strong>${{timestamp}}</strong> ${{message}}</div>`;
                logDiv.scrollTop = logDiv.scrollHeight;
            }}

            function updateConnectionStatus(connected) {{
                const statusDiv = document.getElementById('connectionStatus');
                if (connected) {{
                    statusDiv.textContent = '✅ Connected';
                    statusDiv.className = 'status connected';
                    reconnectAttempts = 0;
                }} else {{
                    statusDiv.textContent = '❌ Disconnected';
                    statusDiv.className = 'status disconnected';
                }}
            }}

            function updateProgress(data) {{
                document.getElementById('progressInfo').style.display = 'block';
                document.getElementById('currentStage').textContent = `Stage: ${{data.stage.toUpperCase()}}`;
                document.getElementById('progressFill').style.width = `${{data.progress_percent}}%`;
                document.getElementById('progressText').textContent = `${{data.progress_percent.toFixed(1)}}% complete`;
                document.getElementById('cardInfo').textContent = `Cards: ${{data.cards_generated}} / ${{data.estimated_total_cards}}`;

                const elapsed = Math.round(data.elapsed_time_seconds);
                const eta = data.eta_seconds ? Math.round(data.eta_seconds) : null;
                const etaText = eta ? `${{Math.round(eta/60)}}m ${{eta%60}}s` : 'calculating...';
                document.getElementById('timeInfo').textContent = `Elapsed: ${{Math.round(elapsed/60)}}m ${{elapsed%60}}s | ETA: ${{etaText}}`;
                document.getElementById('messageInfo').textContent = data.message || '';
            }}

            function connect() {{
                if (socket && socket.readyState === WebSocket.OPEN) {{
                    log('Already connected', 'info');
                    return;
                }}

                const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
                const socketUrl = `${{protocol}}//${{window.location.host}}/ws/progress/{session_id}`;

                log(`Connecting to ${{socketUrl}}...`, 'info');
                socket = new WebSocket(socketUrl);

                socket.onopen = function(event) {{
                    log('✅ WebSocket connected successfully', 'success');
                    updateConnectionStatus(true);
                }};

                socket.onmessage = function(event) {{
                    try {{
                        const message = JSON.parse(event.data);
                        log(`📨 Received: ${{message.type}}`, 'info');

                        switch(message.type) {{
                            case 'progress_update':
                                updateProgress(message.data);
                                log(`📊 Progress: ${{message.data.stage}} - ${{message.data.progress_percent.toFixed(1)}}%`, 'success');
                                break;
                            case 'session_status':
                                log(`📋 Session Status: ${{message.data.status}}`, 'info');
                                break;
                            case 'historical_updates':
                                log(`📚 Received ${{message.data.length}} historical updates`, 'info');
                                break;
                            case 'pong':
                                log('🏓 Pong received', 'success');
                                break;
                            default:
                                log(`📨 Message: ${{JSON.stringify(message)}}`, 'info');
                        }}
                    }} catch (e) {{
                        log(`❌ Error parsing message: ${{e.message}}`, 'error');
                    }}
                }};

                socket.onerror = function(error) {{
                    log(`❌ WebSocket error: ${{error}}`, 'error');
                }};

                socket.onclose = function(event) {{
                    log(`🔌 WebSocket closed (Code: ${{event.code}}, Reason: ${{event.reason}})`, 'info');
                    updateConnectionStatus(false);

                    // Auto-reconnect logic
                    if (reconnectAttempts < maxReconnectAttempts) {{
                        reconnectAttempts++;
                        log(`🔄 Reconnecting in 3 seconds (Attempt ${{reconnectAttempts}}/${{maxReconnectAttempts}})...`, 'info');
                        setTimeout(connect, 3000);
                    }} else {{
                        log('❌ Max reconnection attempts reached', 'error');
                    }}
                }};
            }}

            function disconnect() {{
                if (socket) {{
                    socket.close();
                    socket = null;
                    log('🔌 Manually disconnected', 'info');
                    updateConnectionStatus(false);
                }}
            }}

            function sendPing() {{
                if (socket && socket.readyState === WebSocket.OPEN) {{
                    socket.send('ping');
                    log('🏓 Ping sent', 'info');
                }} else {{
                    log('❌ Not connected', 'error');
                }}
            }}

            function getStatus() {{
                if (socket && socket.readyState === WebSocket.OPEN) {{
                    socket.send('get_status');
                    log('📊 Status request sent', 'info');
                }} else {{
                    log('❌ Not connected', 'error');
                }}
            }}

            function clearLog() {{
                document.getElementById('updateLog').innerHTML = '';
            }}

            // Auto-connect on page load
            window.onload = function() {{
                log('🚀 Page loaded, auto-connecting...', 'info');
                connect();
            }};

            // Handle page unload
            window.onbeforeunload = function() {{
                if (socket) {{
                    socket.close();
                }}
            }};
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@router.get("/api/progress/{session_id}")
async def get_progress_status(session_id: str):
    """
    REST endpoint to get current progress status.
    Fallback for clients that don't support WebSocket.
    """
    status = progress_tracker.get_session_status(session_id)
    if not status:
        return {"error": "Session not found", "session_id": session_id}

    return status

@router.get("/api/progress/{session_id}/updates")
async def get_progress_updates(session_id: str):
    """
    REST endpoint to get all progress updates for a session.
    """
    updates = progress_tracker.get_all_updates(session_id)
    return {
        "session_id": session_id,
        "updates": updates,
        "total_updates": len(updates)
    }