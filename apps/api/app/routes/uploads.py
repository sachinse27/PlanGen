
import uuid, os, datetime
from fastapi import APIRouter, Depends, Body, File, UploadFile, HTTPException, Form
from sqlalchemy.orm import Session
from ..db import SessionLocal
from ..models import Deck, UsageEvent
from ..enhanced_cardgen import enhanced_generator
from ..deck_export import build_apkg
from ..parsers import sniff_and_extract, extract_content_with_metadata, extract_urls_from_text

router = APIRouter(prefix="/uploads", tags=["uploads"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Simple free-tier limits (MVP)
FREE_UPLOADS_PER_MONTH = 100  # Increased for testing
FREE_MAX_CARDS_PER_DECK = 120

def current_month_start_utc():
    now = datetime.datetime.utcnow()
    return now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

def uploads_this_month(db: Session, workspace_id: str) -> int:
    start = current_month_start_utc()
    return db.query(UsageEvent).filter(
        UsageEvent.workspace_id == workspace_id,
        UsageEvent.event == 'deck_created',
        UsageEvent.created_at >= start
    ).count()

def log_usage(db: Session, workspace_id: str, event: str, qty: int = 1):
    db.add(UsageEvent(workspace_id=workspace_id, event=event, qty=qty))
    db.commit()

@router.post("/text-to-deck")
def text_to_deck(
    workspace_id: str = Body(...), 
    title: str = Body(...), 
    notes: str = Body(...),
    settings: dict = Body(None),
    db: Session = Depends(get_db)
):
    if uploads_this_month(db, workspace_id) >= FREE_UPLOADS_PER_MONTH:
        raise HTTPException(status_code=402, detail="Free plan limit reached. Please upgrade.")

    # Use default settings if none provided
    if settings is None:
        settings = {
            'includeImages': True,
            'includeVideoLinks': True,
            'useHierarchicalTags': True,
            'useFillInTheBlank': True,
            'useDarkTheme': True,
            'subject': 'MCAT Biology',
            'difficultyLevel': 'intermediate',
            'cardCount': 20
        }
    
    # Extract URLs from text content for input-only approach
    extracted_content = {
        'text': notes,
        'urls': extract_urls_from_text(notes),
        'images': []  # No images from text input
    }
    
    cards = enhanced_generator.generate_cards_from_notes(
        notes, settings, quality="fast", extracted_content=extracted_content
    )[:FREE_MAX_CARDS_PER_DECK]
    apkg_path = build_apkg(title, cards)

    d = Deck(workspace_id=workspace_id, title=title, card_count=len(cards), apkg_key=apkg_path)
    db.add(d); db.commit(); db.refresh(d)
    log_usage(db, workspace_id, 'deck_created', 1)
    log_usage(db, workspace_id, 'cards_generated', len(cards))

    # Return cards preview (first 5 cards for better preview)
    cards_preview = cards[:5] if len(cards) > 5 else cards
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
    
    if settings is None:
        settings = {
            'includeImages': True,
            'includeVideoLinks': True,
            'useHierarchicalTags': True,
            'useFillInTheBlank': True,
            'useDarkTheme': True,
            'subject': 'MCAT Biology',
            'difficultyLevel': 'intermediate',
            'cardCount': 20
        }
    
    cards = enhanced_generator.generate_cards_from_notes(
        notes, settings, quality="fast", extracted_content=extracted_content
    )[:FREE_MAX_CARDS_PER_DECK]
    apkg_path = build_apkg(title, cards)

    d = Deck(workspace_id=workspace_id, title=title, card_count=len(cards), apkg_key=apkg_path)
    db.add(d); db.commit(); db.refresh(d)
    log_usage(db, workspace_id, 'deck_created', 1)
    log_usage(db, workspace_id, 'cards_generated', len(cards))

    # Return cards preview (first 5 cards for better preview)
    cards_preview = cards[:5] if len(cards) > 5 else cards
    return {"deck_id": d.id, "card_count": d.card_count, "cards_preview": cards_preview}
