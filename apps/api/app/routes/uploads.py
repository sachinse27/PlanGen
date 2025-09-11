from fastapi import APIRouter, File, UploadFile, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from ..db import get_db
from ..models import Deck
from ..enhanced_cardgen import EnhancedCardGenerator
from ..mildown_quality_cardgen import MildownQualityCardGenerator
from ..deck_export import build_apkg, load_cards_from_apkg
from ..parsers import extract_content_with_metadata
from ..usage_tracker import log_usage, uploads_this_month
from ..complexity_analyzer import complexity_analyzer
from ..multi_source_processor import MultiSourceProcessor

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