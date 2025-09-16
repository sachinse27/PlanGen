from fastapi import APIRouter, File, UploadFile, Form, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import json
from ..db import get_db
from ..models import Deck
from ..enhanced_cardgen import EnhancedCardGenerator
from ..mildown_quality_cardgen import MildownQualityCardGenerator
from ..deck_export import build_apkg, load_cards_from_apkg
from ..parsers import extract_content_with_metadata
from ..usage_tracker import log_usage, uploads_this_month
from ..complexity_analyzer import complexity_analyzer
from ..multi_source_processor import MultiSourceProcessor
from ..streaming_processor import streaming_processor

router = APIRouter(prefix="/api/upload", tags=["uploads"])

FREE_UPLOADS_PER_MONTH = 100

@router.post("/analyze-file")
async def analyze_file_complexity(
    file: UploadFile = File(...),
    card_count: int = Form(15)
):
    """Analyze file complexity and provide time estimation before processing."""
    try:
        # Read file data
        file_data = await file.read()
        
        # Analyze complexity
        analysis = complexity_analyzer.analyze_file(file_data, file.filename, card_count)
        
        return {
            "filename": file.filename,
            "file_size_mb": round(analysis['file_size_mb'], 2),
            "estimated_minutes": analysis['estimated_minutes'],
            "complexity_factors": analysis['complexity_factors'],
            "processing_stages": analysis['processing_stages'],
            "recommendation": (
                "This file looks complex and may take longer than usual to process."
                if analysis['estimated_minutes'] > 8
                else "This file should process within the estimated time."
            )
        }
        
    except Exception as e:
        return {
            "filename": file.filename if file else "unknown",
            "file_size_mb": 0,
            "estimated_minutes": 5.0,
            "complexity_factors": [f"Analysis error: {str(e)[:100]}"],
            "processing_stages": [
                {"stage": "Processing file", "estimated_seconds": 300, "description": "Fallback processing"}
            ],
            "recommendation": "Unable to analyze file complexity. Using default estimate."
        }

@router.post("/text-to-deck")
async def text_to_deck(
    workspace_id: str = Form(...), 
    title: str = Form(...), 
    text: str = Form(...),
    settings: str = Form(None),
    db: Session = Depends(get_db)
):
    if uploads_this_month(db, workspace_id) >= FREE_UPLOADS_PER_MONTH:
        raise HTTPException(status_code=402, detail="Free plan limit reached. Please upgrade.")

    # Parse settings from JSON string or use defaults
    import json
    if settings:
        try:
            settings = json.loads(settings)
        except:
            settings = None
    
    if not settings:
        settings = {
            'includeImages': True,
            'includeVideoLinks': True,
            'useHierarchicalTags': True,
            'useFillInTheBlank': True,
            'subject': 'General',
            'difficultyLevel': 'intermediate',
            'cardCount': 15
        }

    # Initialize Mildown-quality card generator for superior cards
    generator = MildownQualityCardGenerator()
    
    # Generate cards with minimal extracted content (text-only mode)
    extracted_content = {'urls': [], 'images': []}
    cards = generator.generate_cards_from_notes(
        text, 
        settings, 
        quality="fast",
        extracted_content=extracted_content
    )

    # Debug card generation
    print(f"\n=== GENERATED CARDS DEBUG ===")
    print(f"Total cards generated: {len(cards)}")
    for i, card in enumerate(cards):
        print(f"Card {i} has fields: {card.keys()}")
        if 'imageUrl' in card:
            print(f"  - imageUrl present: {card['imageUrl'][:50]}...")
        # Debug actual content for first few cards
        if i < 3:
            print(f"  - FRONT: {card.get('front', 'N/A')[:100]}...")
            print(f"  - BACK:  {card.get('back', 'N/A')[:100]}...")
    
    apkg_path = build_apkg(title, cards)

    d = Deck(workspace_id=workspace_id, title=title, card_count=len(cards), apkg_key=apkg_path)
    db.add(d); db.commit(); db.refresh(d)
    log_usage(db, workspace_id, 'deck_created', 1)
    log_usage(db, workspace_id, 'cards_generated', len(cards))

    # Return cards preview (first 8 cards for better preview)
    cards_preview = cards[:8] if len(cards) > 8 else cards
    return {"deck_id": d.id, "card_count": d.card_count, "cards_preview": cards_preview}

@router.post("/file-to-deck")
async def file_to_deck(
    workspace_id: str = Form(...), 
    title: str = Form(...), 
    file: UploadFile = File(...),
    settings: str = Form(None),
    db: Session = Depends(get_db)
):
    if uploads_this_month(db, workspace_id) >= FREE_UPLOADS_PER_MONTH:
        raise HTTPException(status_code=402, detail="Free plan limit reached. Please upgrade.")

    data = await file.read()
    
    # Extract all content including images and URLs from document
    extracted_content = extract_content_with_metadata(data, file.filename, file.content_type)
    notes = extracted_content['text']
    
    if not notes.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from file.")

    # Parse settings from JSON string or use defaults
    import json
    if settings:
        try:
            settings = json.loads(settings)
        except:
            settings = None
    
    if not settings:
        settings = {
            'includeImages': True,
            'includeVideoLinks': True,
            'useHierarchicalTags': True,
            'useFillInTheBlank': True,
            'subject': 'General',
            'difficultyLevel': 'intermediate',
            'cardCount': 15
        }

    # Initialize Mildown-quality card generator for superior cards
    generator = MildownQualityCardGenerator()
    
    # Generate enhanced cards with extracted content (images, URLs, etc.)
    cards = generator.generate_cards_from_notes(
        notes, 
        settings, 
        quality="fast",
        extracted_content=extracted_content
    )

    # Debug card generation
    print(f"\n=== GENERATED CARDS DEBUG ===")
    print(f"Total cards generated: {len(cards)}")
    for i, card in enumerate(cards):
        print(f"Card {i} has fields: {card.keys()}")
        if 'imageUrl' in card:
            print(f"  - imageUrl present: {card['imageUrl'][:50]}...")
        # Debug actual content for first few cards
        if i < 3:
            print(f"  - FRONT: {card.get('front', 'N/A')[:100]}...")
            print(f"  - BACK:  {card.get('back', 'N/A')[:100]}...")
    
    apkg_path = build_apkg(title, cards)

    d = Deck(workspace_id=workspace_id, title=title, card_count=len(cards), apkg_key=apkg_path)
    db.add(d); db.commit(); db.refresh(d)
    log_usage(db, workspace_id, 'deck_created', 1)
    log_usage(db, workspace_id, 'cards_generated', len(cards))

    # Return cards preview (first 8 cards for better preview)
    cards_preview = cards[:8] if len(cards) > 8 else cards
    return {"deck_id": d.id, "card_count": d.card_count, "cards_preview": cards_preview}

@router.get("/deck/{deck_id}/cards")
async def get_all_deck_cards(deck_id: str, db: Session = Depends(get_db)):
    """Get all cards for a specific deck for full preview."""
    d = db.query(Deck).filter(Deck.id == deck_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Deck not found")
    
    # Load all cards from the APKG file
    cards = load_cards_from_apkg(d.apkg_key)
    
    return {
        "deck_id": d.id, 
        "title": d.title,
        "card_count": d.card_count, 
        "cards": cards
    }

@router.post("/multi-source-deck")
async def multi_source_deck(
    workspace_id: str = Form(...),
    title: str = Form(...),
    files: List[UploadFile] = File(None),
    urls: str = Form(None),  # Comma-separated URLs
    text_inputs: str = Form(None),  # JSON array of text inputs
    settings: str = Form(None),
    db: Session = Depends(get_db)
):
    """
    Create flashcards from multiple sources:
    - Multiple files (PDFs, text files)
    - Multiple URLs
    - Multiple text inputs
    All sources are verified for MCAT relevance before processing.
    """
    if uploads_this_month(db, workspace_id) >= FREE_UPLOADS_PER_MONTH:
        raise HTTPException(status_code=402, detail="Free plan limit reached. Please upgrade.")
    
    # Parse settings
    import json
    if settings:
        try:
            settings = json.loads(settings)
        except:
            settings = None
    
    if not settings:
        settings = {
            'includeImages': True,
            'includeVideoLinks': True,
            'useHierarchicalTags': True,
            'useFillInTheBlank': True,
            'subject': 'MCAT',
            'difficultyLevel': 'intermediate',
            'cardCount': 30
        }
    
    # Initialize multi-source processor
    processor = MultiSourceProcessor()
    
    # Process files
    file_data = []
    if files:
        for file in files:
            content = await file.read()
            file_data.append({
                'filename': file.filename,
                'content': content
            })
    
    # Parse URLs
    url_list = []
    if urls:
        url_list = [url.strip() for url in urls.split(',') if url.strip()]
    
    # Parse text inputs
    text_input_list = []
    if text_inputs:
        try:
            text_input_list = json.loads(text_inputs)
        except:
            # If it's not JSON, treat as single text input
            text_input_list = [{'title': 'Direct Input', 'content': text_inputs}]
    
    # Process all sources
    combined_content = processor.process_multiple_sources(
        files=file_data,
        urls=url_list,
        text_inputs=text_input_list
    )
    
    # Check if we have any MCAT-relevant content
    if not combined_content['source_map']:
        raise HTTPException(
            status_code=400, 
            detail="No MCAT-relevant content found in the provided sources. Please provide materials related to Biology, Chemistry, Physics, Psychology, Sociology, or Biochemistry."
        )
    
    # Get study order suggestion
    study_order = processor.suggest_study_order(combined_content)
    
    # Initialize card generator
    generator = MildownQualityCardGenerator()
    
    # Generate cards from combined content
    all_cards = []
    cards_per_subject = settings['cardCount'] // len(combined_content['subjects']) if combined_content['subjects'] else settings['cardCount']
    
    for subject, subject_data in combined_content['subjects'].items():
        # Combine content for this subject
        subject_content = '\n\n'.join(subject_data['content'])
        
        # Update settings for this subject
        subject_settings = settings.copy()
        subject_settings['subject'] = subject.capitalize()
        subject_settings['cardCount'] = min(cards_per_subject, settings['cardCount'] - len(all_cards))
        
        # Generate cards for this subject
        cards = generator.generate_cards_from_notes(
            subject_content,
            subject_settings,
            quality="high",
            extracted_content={'urls': [], 'images': combined_content['images']}
        )
        
        # Add subject tag to each card
        for card in cards:
            if 'tags' not in card:
                card['tags'] = []
            card['tags'].append(f"MCAT::{subject.capitalize()}")
            card['source'] = f"Multi-source ({len(subject_data['sources'])} sources)"
        
        all_cards.extend(cards)
    
    # Build APKG file
    apkg_data = build_apkg(all_cards, title)
    
    # Save deck to database
    deck = Deck(
        workspace_id=workspace_id,
        title=title,
        card_count=len(all_cards),
        apkg_key=apkg_data,
        source_type="multi-source",
        metadata=json.dumps({
            'sources': len(combined_content['source_map']),
            'subjects': list(combined_content['subjects'].keys()),
            'total_images': len(combined_content['images']),
            'study_order': study_order
        })
    )
    db.add(deck)
    db.commit()
    
    # Log usage
    log_usage(db, workspace_id, "multi-source-upload")
    
    return {
        "deck_id": deck.id,
        "title": deck.title,
        "card_count": len(all_cards),
        "summary": combined_content['summary'],
        "study_order": study_order,
        "sources_processed": combined_content['source_map'],
        "cards": all_cards
    }

@router.post("/verify-mcat-relevance")
async def verify_mcat_relevance(
    content: str = Form(...),
    source_name: str = Form("Unknown")
):
    """
    Verify if content is MCAT-relevant before processing.
    Returns relevance score and detected subject.
    """
    processor = MultiSourceProcessor()
    is_relevant, confidence, subject = processor.verify_mcat_relevance(content, source_name)
    
    return {
        "is_relevant": is_relevant,
        "confidence": round(confidence * 100, 2),
        "detected_subject": subject,
        "recommendation": (
            f"This content appears to be {subject}-related and is suitable for MCAT flashcard generation."
            if is_relevant
            else "This content does not appear to be MCAT-relevant. Please provide materials related to MCAT subjects."
        )
    }

@router.post("/stream-file-to-deck")
async def stream_file_to_deck(
    workspace_id: str = Form(...),
    title: str = Form(...),
    file: UploadFile = File(...),
    settings: str = Form(None),
    db: Session = Depends(get_db)
):
    """
    Start streaming file processing and return session_id for real-time tracking.
    Use WebSocket endpoint /ws/progress/{session_id} for live updates.
    """
    if uploads_this_month(db, workspace_id) >= FREE_UPLOADS_PER_MONTH:
        raise HTTPException(status_code=402, detail="Free plan limit reached. Please upgrade.")

    # Parse settings from JSON string or use defaults
    if settings:
        try:
            settings = json.loads(settings)
        except:
            settings = None

    if not settings:
        settings = {
            'includeImages': True,
            'includeVideoLinks': True,
            'useHierarchicalTags': True,
            'useFillInTheBlank': True,
            'subject': 'General',
            'difficultyLevel': 'intermediate',
            'cardCount': 15
        }

    # Read file data
    file_data = await file.read()
    file_size = len(file_data)

    # Create streaming session
    session_id = streaming_processor.create_session(
        filename=file.filename,
        file_size=file_size,
        settings=settings,
        workspace_id=workspace_id,
        title=title
    )

    # Start background processing (fire and forget)
    import asyncio
    asyncio.create_task(_process_file_background(session_id, file_data, db))

    return {
        "session_id": session_id,
        "message": "Processing started. Connect to /ws/progress/{session_id} for live updates.",
        "websocket_url": f"/ws/progress/{session_id}",
        "rest_api_url": f"/api/progress/{session_id}",
        "estimated_completion_minutes": _estimate_processing_time(file_size, settings.get('cardCount', 15))
    }

@router.get("/stream-progress/{session_id}")
async def get_streaming_progress(session_id: str):
    """Get current progress of a streaming session (REST API fallback)."""
    session = streaming_processor.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return {
        "session_id": session_id,
        "status": session.status,
        "current_stage": session.current_stage,
        "cards_generated": session.cards_generated,
        "total_cards_estimate": session.total_cards_estimate,
        "progress_percent": _calculate_progress_percent(session),
        "error_message": session.error_message,
        "started_at": session.started_at.isoformat(),
        "filename": session.filename
    }

@router.get("/stream-result/{session_id}")
async def get_streaming_result(session_id: str, db: Session = Depends(get_db)):
    """Get final result of a completed streaming session."""
    session = streaming_processor.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if session.status != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Session not completed. Current status: {session.status}"
        )

    # Find the deck in database
    deck = db.query(Deck).filter(
        Deck.workspace_id == session.workspace_id,
        Deck.title == session.title
    ).order_by(Deck.created_at.desc()).first()

    if not deck:
        raise HTTPException(status_code=404, detail="Completed deck not found in database")

    # Load cards from APKG
    cards = load_cards_from_apkg(deck.apkg_key)

    # Clean up session
    streaming_processor.cleanup_session(session_id)

    return {
        "deck_id": deck.id,
        "title": deck.title,
        "card_count": deck.card_count,
        "cards_preview": cards[:8] if len(cards) > 8 else cards,
        "processing_completed_at": session.started_at.isoformat(),
        "total_processing_time_seconds": (
            session.started_at - session.started_at
        ).total_seconds() if session.status == "completed" else None
    }

async def _process_file_background(session_id: str, file_data: bytes, db: Session):
    """Background task to process file with streaming updates."""
    try:
        session = streaming_processor.get_session(session_id)
        if not session:
            return

        all_cards = []

        # Stream process the file
        async for update in streaming_processor.process_file_streaming(session_id, file_data):
            if update.get("stage") == "completed":
                # Save final deck to database
                deck = Deck(
                    workspace_id=session.workspace_id,
                    title=session.title,
                    card_count=update["total_cards"],
                    apkg_key=update["apkg_path"]
                )
                db.add(deck)
                db.commit()
                db.refresh(deck)

                # Log usage
                log_usage(db, session.workspace_id, 'deck_created', 1)
                log_usage(db, session.workspace_id, 'cards_generated', update["total_cards"])

                break
            elif update.get("error"):
                print(f"Streaming processing error for session {session_id}: {update['error']}")
                break

    except Exception as e:
        print(f"Background processing error for session {session_id}: {str(e)}")
        session = streaming_processor.get_session(session_id)
        if session:
            session.status = "error"
            session.error_message = f"Processing error: {str(e)}"

def _estimate_processing_time(file_size_bytes: int, card_count: int) -> float:
    """Estimate processing time in minutes based on file size and card count."""
    file_size_mb = file_size_bytes / (1024 * 1024)

    # Base time estimation
    base_minutes = 2.0  # Minimum processing time

    # Time based on file size
    size_minutes = file_size_mb * 0.5  # ~30 seconds per MB

    # Time based on card count
    card_minutes = card_count * 0.2  # ~12 seconds per card

    total_minutes = base_minutes + size_minutes + card_minutes

    # Cap at reasonable maximum
    return min(total_minutes, 15.0)

def _calculate_progress_percent(session) -> float:
    """Calculate progress percentage based on session status."""
    status_progress = {
        "queued": 0,
        "processing": 25,
        "streaming_cards": 75,
        "completed": 100,
        "error": 0
    }

    base_progress = status_progress.get(session.status, 0)

    # Add progress based on cards generated
    if session.total_cards_estimate > 0:
        card_progress = (session.cards_generated / session.total_cards_estimate) * 50
        return min(base_progress + card_progress, 100)

    return base_progress