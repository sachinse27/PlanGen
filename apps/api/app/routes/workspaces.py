
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db import SessionLocal
from ..models import Workspace

router = APIRouter(prefix="/workspaces", tags=["workspaces"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("")
def create_workspace(name: str, db: Session = Depends(get_db)):
    w = Workspace(name=name)
    db.add(w); db.commit(); db.refresh(w)
    return {"id": w.id, "name": w.name}
