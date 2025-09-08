
import os
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from ..db import SessionLocal
from ..models import Deck

router = APIRouter(prefix="/decks", tags=["decks"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/{deck_id}")
def get_deck(deck_id: str, db: Session = Depends(get_db)):
    d = db.query(Deck).filter(Deck.id == deck_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="not_found")
    return {"id": d.id, "title": d.title, "card_count": d.card_count}

@router.get("/{deck_id}/download-file")
def download_file(deck_id: str, db: Session = Depends(get_db)):
    d = db.query(Deck).filter(Deck.id == deck_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="not_found")
    if d.apkg_key and os.path.exists(d.apkg_key):
        filename = (d.title or 'deck').replace('/', '_') + '.apkg'
        return FileResponse(d.apkg_key, media_type="application/octet-stream", filename=filename)
    raise HTTPException(status_code=404, detail="file_not_found")
