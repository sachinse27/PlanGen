"""
Streaming Test Page
Test interface for streaming file processing functionality.
"""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/test", tags=["streaming-test"])

@router.get("/streaming", response_class=HTMLResponse)
async def streaming_test_page():
    """Test page for streaming file processing."""
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PlanGen - Streaming File Processing Test</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f8fafc;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        h1 {
            color: #1e293b;
            margin-bottom: 30px;
            text-align: center;
        }
        .form-section {
            margin-bottom: 30px;
            padding: 20px;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
        }
        .form-group {
            margin-bottom: 15px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            font-weight: 600;
            color: #374151;
        }
        input, select {
            width: 100%;
            padding: 12px;
            border: 2px solid #e2e8f0;
            border-radius: 6px;
            font-size: 14px;
            transition: border-color 0.2s;
        }
        input:focus, select:focus {
            outline: none;
            border-color: #3b82f6;
        }
        button {
            background: #3b82f6;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 6px;
            cursor: pointer;
            font-weight: 600;
            transition: background-color 0.2s;
        }
        button:hover {
            background: #2563eb;
        }
        button:disabled {
            background: #9ca3af;
            cursor: not-allowed;
        }
        .progress-section {
            margin-top: 30px;
        }
        .progress-bar {
            width: 100%;
            height: 20px;
            background: #e5e7eb;
            border-radius: 10px;
            overflow: hidden;
        }
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #3b82f6, #10b981);
            width: 0%;
            transition: width 0.5s ease-in-out;
        }
        .status {
            margin: 15px 0;
            padding: 12px;
            border-radius: 6px;
            font-weight: 500;
        }
        .status.processing {
            background: #dbeafe;
            color: #1e40af;
            border-left: 4px solid #3b82f6;
        }
        .status.completed {
            background: #dcfce7;
            color: #166534;
            border-left: 4px solid #10b981;
        }
        .status.error {
            background: #fee2e2;
            color: #dc2626;
            border-left: 4px solid #ef4444;
        }
        .log {
            background: #f1f5f9;
            border: 1px solid #cbd5e1;
            border-radius: 6px;
            padding: 15px;
            height: 300px;
            overflow-y: auto;
            font-family: 'Monaco', 'Menlo', monospace;
            font-size: 12px;
            margin-top: 15px;
        }
        .cards-preview {
            margin-top: 20px;
            padding: 20px;
            background: #f8fafc;
            border-radius: 8px;
        }
        .card-item {
            background: white;
            padding: 15px;
            margin-bottom: 10px;
            border-radius: 6px;
            border-left: 4px solid #3b82f6;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            border: 1px solid #e2e8f0;
        }
        .stat-value {
            font-size: 24px;
            font-weight: bold;
            color: #3b82f6;
        }
        .stat-label {
            color: #6b7280;
            margin-top: 5px;
        }
        .hidden {
            display: none;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 PlanGen Streaming File Processing Test</h1>

        <div class="form-section">
            <h3>Upload File for Streaming Processing</h3>
            <form id="uploadForm">
                <div class="form-group">
                    <label for="workspaceId">Workspace ID:</label>
                    <input type="text" id="workspaceId" value="test-workspace" required>
                </div>

                <div class="form-group">
                    <label for="title">Deck Title:</label>
                    <input type="text" id="title" placeholder="My MCAT Study Deck" required>
                </div>

                <div class="form-group">
                    <label for="file">PDF File:</label>
                    <input type="file" id="file" accept=".pdf" required>
                </div>

                <div class="form-group">
                    <label for="cardCount">Number of Cards:</label>
                    <select id="cardCount">
                        <option value="10">10 cards</option>
                        <option value="15" selected>15 cards</option>
                        <option value="25">25 cards</option>
                        <option value="50">50 cards</option>
                    </select>
                </div>

                <button type="submit" id="startButton">🎯 Start Streaming Processing</button>
            </form>
        </div>

        <div class="progress-section hidden" id="progressSection">
            <h3>Processing Progress</h3>
            <div class="progress-bar">
                <div class="progress-fill" id="progressFill"></div>
            </div>
            <div class="status processing" id="statusDiv">Initializing...</div>

            <div class="stats">
                <div class="stat-card">
                    <div class="stat-value" id="cardsGenerated">0</div>
                    <div class="stat-label">Cards Generated</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" id="estimatedTotal">0</div>
                    <div class="stat-label">Estimated Total</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" id="elapsedTime">0s</div>
                    <div class="stat-label">Elapsed Time</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" id="etaTime">-</div>
                    <div class="stat-label">ETA</div>
                </div>
            </div>

            <div class="log" id="log"></div>
        </div>

        <div class="cards-preview hidden" id="cardsPreview">
            <h3>Generated Cards Preview</h3>
            <div id="cardsList"></div>
        </div>
    </div>

    <script>
        let websocket = null;
        let sessionId = null;
        let startTime = null;
        let cardsReceived = [];

        document.getElementById('uploadForm').addEventListener('submit', async (e) => {
            e.preventDefault();

            const formData = new FormData();
            formData.append('workspace_id', document.getElementById('workspaceId').value);
            formData.append('title', document.getElementById('title').value);
            formData.append('file', document.getElementById('file').files[0]);
            formData.append('settings', JSON.stringify({
                cardCount: parseInt(document.getElementById('cardCount').value),
                subject: 'MCAT',
                difficultyLevel: 'intermediate',
                includeImages: true,
                includeVideoLinks: false,
                useHierarchicalTags: true,
                useFillInTheBlank: true
            }));

            // Disable form
            document.getElementById('startButton').disabled = true;
            document.getElementById('startButton').textContent = '⏳ Starting...';

            try {
                // Start streaming processing
                const response = await fetch('/api/upload/stream-file-to-deck', {
                    method: 'POST',
                    body: formData
                });

                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }

                const result = await response.json();
                sessionId = result.session_id;
                startTime = new Date();

                // Show progress section
                document.getElementById('progressSection').classList.remove('hidden');
                addLog(`🚀 Started processing session: ${sessionId}`);
                addLog(`📊 Estimated completion: ${result.estimated_completion_minutes} minutes`);

                // Connect to WebSocket for real-time updates
                connectWebSocket(sessionId);

            } catch (error) {
                addLog(`❌ Error: ${error.message}`, 'error');
                resetForm();
            }
        });

        function connectWebSocket(sessionId) {
            const wsUrl = `ws://127.0.0.1:8000/ws/progress/${sessionId}`;
            addLog(`🔌 Connecting to WebSocket: ${wsUrl}`);

            websocket = new WebSocket(wsUrl);

            websocket.onopen = () => {
                addLog('✅ WebSocket connected - receiving real-time updates');
            };

            websocket.onmessage = (event) => {
                const data = JSON.parse(event.data);
                handleProgressUpdate(data);
            };

            websocket.onclose = (event) => {
                addLog(`🔌 WebSocket closed (${event.code})`);
                if (event.code !== 1000) { // Not a normal closure
                    // Try to reconnect after a delay
                    setTimeout(() => {
                        addLog('🔄 Attempting to reconnect...');
                        connectWebSocket(sessionId);
                    }, 2000);
                }
            };

            websocket.onerror = (error) => {
                addLog(`❌ WebSocket error: ${error}`, 'error');
            };
        }

        function handleProgressUpdate(data) {
            addLog(`📊 ${data.stage}: ${data.message}`);

            // Update progress bar
            if (data.progress_percent !== undefined) {
                document.getElementById('progressFill').style.width = data.progress_percent + '%';
            }

            // Update status
            const statusDiv = document.getElementById('statusDiv');
            statusDiv.textContent = `${data.stage}: ${data.message}`;

            // Update stats
            if (data.cards_generated !== undefined) {
                document.getElementById('cardsGenerated').textContent = data.cards_generated;
            }
            if (data.estimated_total_cards !== undefined) {
                document.getElementById('estimatedTotal').textContent = data.estimated_total_cards;
            }

            // Update elapsed time
            if (startTime) {
                const elapsed = Math.floor((new Date() - startTime) / 1000);
                document.getElementById('elapsedTime').textContent = elapsed + 's';
            }

            // Update ETA
            if (data.eta_seconds !== undefined && data.eta_seconds !== null) {
                document.getElementById('etaTime').textContent = Math.floor(data.eta_seconds) + 's';
            }

            // Handle cards being streamed
            if (data.stage === 'cards_generated' && data.cards) {
                cardsReceived = cardsReceived.concat(data.cards);
                updateCardsPreview();
                addLog(`🃏 Received ${data.cards.length} new cards (total: ${cardsReceived.length})`);
            }

            // Handle completion
            if (data.stage === 'completed') {
                statusDiv.className = 'status completed';
                statusDiv.textContent = `✅ Complete! Generated ${data.total_cards} cards`;
                addLog(`🎉 Processing completed successfully!`);
                addLog(`📈 Total processing time: ${data.processing_time_seconds}s`);
                resetForm();
            }

            // Handle errors
            if (data.error) {
                statusDiv.className = 'status error';
                statusDiv.textContent = `❌ Error: ${data.error}`;
                addLog(`💥 Error: ${data.error}`, 'error');
                resetForm();
            }
        }

        function updateCardsPreview() {
            if (cardsReceived.length === 0) return;

            const previewDiv = document.getElementById('cardsPreview');
            const cardsList = document.getElementById('cardsList');

            previewDiv.classList.remove('hidden');

            // Show last 5 cards to avoid overwhelming the UI
            const recentCards = cardsReceived.slice(-5);
            cardsList.innerHTML = recentCards.map((card, index) => `
                <div class="card-item">
                    <strong>Card ${cardsReceived.length - recentCards.length + index + 1}:</strong><br>
                    <strong>Front:</strong> ${card.front || 'N/A'}<br>
                    <strong>Back:</strong> ${card.back || 'N/A'}
                    ${card.tags ? '<br><strong>Tags:</strong> ' + card.tags.join(', ') : ''}
                </div>
            `).join('');
        }

        function addLog(message, type = 'info') {
            const log = document.getElementById('log');
            const timestamp = new Date().toLocaleTimeString();
            const logEntry = `[${timestamp}] ${message}\\n`;
            log.textContent += logEntry;
            log.scrollTop = log.scrollHeight;
        }

        function resetForm() {
            document.getElementById('startButton').disabled = false;
            document.getElementById('startButton').textContent = '🎯 Start Streaming Processing';
            if (websocket) {
                websocket.close();
                websocket = null;
            }
        }
    </script>
</body>
</html>
    """