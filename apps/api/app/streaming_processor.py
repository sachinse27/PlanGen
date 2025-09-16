"""
Streaming File Processor for Real-time Card Generation
Handles large files with progressive processing and live updates via WebSocket.
"""

import asyncio
import uuid
from typing import List, Dict, Any, Optional, AsyncGenerator
from dataclasses import dataclass
from datetime import datetime
import json
import tempfile
import os

from .parsers import extract_content_with_metadata
from .mildown_quality_cardgen import MildownQualityCardGenerator
from .memory_mapped_pdf import MemoryMappedPDFProcessor
from .progress_tracker import progress_tracker
from .websocket_manager import websocket_manager
from .deck_export import build_apkg
from .document_chunker import DocumentChunker


@dataclass
class StreamingSession:
    """Represents an active streaming processing session."""
    session_id: str
    filename: str
    file_size: int
    settings: Dict[str, Any]
    workspace_id: str
    title: str
    started_at: datetime
    status: str = "queued"  # queued, processing, streaming_cards, completed, error
    total_cards_estimate: int = 0
    cards_generated: int = 0
    current_stage: str = "initializing"
    error_message: Optional[str] = None


class StreamingFileProcessor:
    """
    Processes large files with streaming capabilities and real-time progress updates.

    Features:
    - Chunked file processing for memory efficiency
    - Real-time progress tracking via WebSocket
    - Progressive card generation with streaming delivery
    - Adaptive processing based on file complexity
    - Resilient error handling with partial results
    """

    def __init__(self):
        self.active_sessions: Dict[str, StreamingSession] = {}
        self.progress_tracker = progress_tracker
        self.chunker = DocumentChunker()
        self.pdf_processor = MemoryMappedPDFProcessor()

    def create_session(
        self,
        filename: str,
        file_size: int,
        settings: Dict[str, Any],
        workspace_id: str,
        title: str
    ) -> str:
        """Create a new streaming session and return session ID."""
        session_id = str(uuid.uuid4())

        # Estimate total cards based on file size and settings
        cards_requested = settings.get('cardCount', 15)
        file_size_mb = file_size / (1024 * 1024)

        # Adaptive estimation based on file complexity
        if file_size_mb > 50:
            # Large files may need more processing time per card
            estimated_cards = min(cards_requested * 2, 100)
        elif file_size_mb > 10:
            estimated_cards = min(cards_requested * 1.5, 50)
        else:
            estimated_cards = cards_requested

        session = StreamingSession(
            session_id=session_id,
            filename=filename,
            file_size=file_size,
            settings=settings,
            workspace_id=workspace_id,
            title=title,
            started_at=datetime.now(),
            total_cards_estimate=int(estimated_cards)
        )

        self.active_sessions[session_id] = session
        return session_id

    async def process_file_streaming(
        self,
        session_id: str,
        file_data: bytes
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Process file with streaming card generation.
        Yields progress updates and generated cards in real-time.
        """
        session = self.active_sessions.get(session_id)
        if not session:
            yield {"error": "Session not found", "session_id": session_id}
            return

        try:
            session.status = "processing"
            session.current_stage = "analyzing_file"

            # Stage 1: File Analysis and Content Extraction
            await self._update_progress(session, "analyzing_file", 5, "Analyzing file structure...")
            yield {"stage": "analyzing_file", "message": "Analyzing file structure and complexity"}

            # Determine processing method based on file size
            file_size_mb = len(file_data) / (1024 * 1024)

            if file_size_mb > 10:
                # Use memory-mapped processing for large files
                extracted_content = await self._extract_content_streaming(
                    session, file_data, use_memory_mapped=True
                )
            else:
                # Standard processing for smaller files
                extracted_content = extract_content_with_metadata(
                    file_data, session.filename, "application/pdf"
                )

            if not extracted_content.get('text', '').strip():
                session.error_message = "Could not extract readable text from file"
                session.status = "error"
                yield {"error": session.error_message, "session_id": session_id}
                return

            await self._update_progress(session, "content_extracted", 15, "Content extracted successfully")
            yield {"stage": "content_extracted", "text_length": len(extracted_content['text'])}

            # Stage 2: Content Chunking and Analysis
            await self._update_progress(session, "chunking_content", 25, "Breaking content into optimal chunks...")

            chunks = self.chunker.chunk_document(
                extracted_content['text'],
                chunk_size=2000,  # Optimal size for card generation
                overlap=200
            )

            await self._update_progress(session, "content_chunked", 35, f"Created {len(chunks)} content chunks")
            yield {"stage": "content_chunked", "chunk_count": len(chunks)}

            # Stage 3: Initialize Card Generation
            generator = MildownQualityCardGenerator()
            session.status = "streaming_cards"
            session.current_stage = "generating_cards"

            all_cards = []
            cards_per_chunk = max(1, session.settings.get('cardCount', 15) // len(chunks))

            # Stage 4: Progressive Card Generation
            for chunk_idx, chunk in enumerate(chunks):
                chunk_progress = 35 + (chunk_idx / len(chunks)) * 55  # 35% to 90%

                await self._update_progress(
                    session,
                    "generating_cards",
                    chunk_progress,
                    f"Generating cards from chunk {chunk_idx + 1} of {len(chunks)}..."
                )

                # Generate cards for this chunk
                try:
                    chunk_settings = session.settings.copy()
                    chunk_settings['cardCount'] = cards_per_chunk

                    chunk_cards = await self._generate_cards_async(
                        generator,
                        chunk,
                        chunk_settings,
                        extracted_content
                    )

                    # Add cards to collection
                    all_cards.extend(chunk_cards)
                    session.cards_generated = len(all_cards)

                    # Stream the newly generated cards
                    yield {
                        "stage": "cards_generated",
                        "chunk_index": chunk_idx,
                        "cards_in_chunk": len(chunk_cards),
                        "total_cards": len(all_cards),
                        "cards": chunk_cards,
                        "progress_percent": chunk_progress
                    }

                    # Brief pause to prevent overwhelming the client
                    await asyncio.sleep(0.1)

                except Exception as e:
                    # Log error but continue with other chunks
                    yield {
                        "stage": "chunk_error",
                        "chunk_index": chunk_idx,
                        "error": f"Error processing chunk {chunk_idx + 1}: {str(e)[:100]}",
                        "continuing": True
                    }
                    continue

            # Stage 5: Finalizing and Building APKG
            await self._update_progress(session, "building_deck", 95, "Building final deck...")

            if not all_cards:
                session.error_message = "No cards were successfully generated"
                session.status = "error"
                yield {"error": session.error_message, "session_id": session_id}
                return

            # Build the APKG file
            try:
                apkg_path = build_apkg(session.title, all_cards)

                session.status = "completed"
                session.current_stage = "completed"
                await self._update_progress(session, "completed", 100, f"Successfully generated {len(all_cards)} cards")

                # Final result
                yield {
                    "stage": "completed",
                    "session_id": session_id,
                    "total_cards": len(all_cards),
                    "apkg_path": apkg_path,
                    "processing_time_seconds": (datetime.now() - session.started_at).total_seconds(),
                    "cards": all_cards[:8]  # Preview of first 8 cards
                }

            except Exception as e:
                session.error_message = f"Error building final deck: {str(e)}"
                session.status = "error"
                yield {"error": session.error_message, "session_id": session_id}

        except Exception as e:
            session.error_message = f"Processing error: {str(e)}"
            session.status = "error"
            await self._update_progress(session, "error", 0, session.error_message)
            yield {"error": session.error_message, "session_id": session_id}

    async def _extract_content_streaming(
        self,
        session: StreamingSession,
        file_data: bytes,
        use_memory_mapped: bool = False
    ) -> Dict[str, Any]:
        """Extract content with streaming progress updates."""
        if use_memory_mapped:
            await self._update_progress(session, "extracting_text", 10, "Using memory-mapped extraction for large file...")
            text = self.pdf_processor.extract_text_streaming(file_data, method="auto")

            await self._update_progress(session, "extracting_images", 12, "Extracting images...")
            # Note: Image extraction could be added here if needed
            images = []
        else:
            # Standard extraction
            content = extract_content_with_metadata(file_data, session.filename, "application/pdf")
            text = content.get('text', '')
            images = content.get('images', [])

        return {
            'text': text,
            'images': images,
            'urls': []
        }

    async def _generate_cards_async(
        self,
        generator: MildownQualityCardGenerator,
        text: str,
        settings: Dict[str, Any],
        extracted_content: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate cards asynchronously to prevent blocking."""
        # Run card generation in a separate thread to avoid blocking
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            generator.generate_cards_from_notes,
            text,
            settings,
            "fast",  # Use fast quality for streaming
            extracted_content
        )

    async def _update_progress(
        self,
        session: StreamingSession,
        stage: str,
        progress_percent: float,
        message: str
    ):
        """Update progress and notify WebSocket clients."""
        session.current_stage = stage

        # Calculate ETA based on progress and elapsed time
        elapsed = (datetime.now() - session.started_at).total_seconds()
        if progress_percent > 5:
            eta_seconds = (elapsed / progress_percent) * (100 - progress_percent)
        else:
            eta_seconds = None

        # Update progress tracker
        self.progress_tracker.update_progress(
            session_id=session.session_id,
            stage=stage,
            progress_percent=progress_percent,
            current_step=int(progress_percent),
            total_steps=100,
            cards_generated=session.cards_generated,
            estimated_total_cards=session.total_cards_estimate,
            message=message
        )

    def get_session(self, session_id: str) -> Optional[StreamingSession]:
        """Get session details."""
        return self.active_sessions.get(session_id)

    def cleanup_session(self, session_id: str):
        """Clean up completed or failed session."""
        if session_id in self.active_sessions:
            del self.active_sessions[session_id]


# Global instance
streaming_processor = StreamingFileProcessor()