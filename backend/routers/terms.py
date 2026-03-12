"""Terms / synonyms router."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.semantic import SemanticTerm
from schemas.semantic import TermCreate, TermUpdate, TermResponse

router = APIRouter(prefix="/terms", tags=["semantic-terms"])


@router.get("/", response_model=List[TermResponse])
def list_terms(db: Session = Depends(get_db), _user=Depends(get_current_user)):
    return db.query(SemanticTerm).all()


@router.post("/", response_model=TermResponse, status_code=201)
def create_term(payload: TermCreate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    existing = db.query(SemanticTerm).filter(SemanticTerm.term == payload.term).first()
    if existing:
        raise HTTPException(status_code=400, detail="Term already exists")
    term = SemanticTerm(**payload.model_dump())
    db.add(term)
    db.commit()
    db.refresh(term)
    return term


@router.put("/{term_id}", response_model=TermResponse)
def update_term(term_id: int, payload: TermUpdate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    term = db.query(SemanticTerm).filter(SemanticTerm.id == term_id).first()
    if not term:
        raise HTTPException(status_code=404, detail="Term not found")
    for k, v in payload.model_dump(exclude_none=True).items():
        setattr(term, k, v)
    db.commit()
    db.refresh(term)
    return term


@router.delete("/{term_id}", status_code=204)
def delete_term(term_id: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    term = db.query(SemanticTerm).filter(SemanticTerm.id == term_id).first()
    if not term:
        raise HTTPException(status_code=404, detail="Term not found")
    db.delete(term)
    db.commit()
