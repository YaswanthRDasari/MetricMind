"""Tables/Columns/Joins semantic layer router."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.semantic import SemanticTable, SemanticColumn, SemanticJoin
from schemas.semantic import (
    TableCreate, TableUpdate, TableResponse,
    ColumnCreate, ColumnResponse,
    JoinCreate, JoinResponse,
)

router = APIRouter(prefix="/tables", tags=["semantic-tables"])


# ─── Tables ──────────────────────────────────────────────────────────────────

@router.get("/", response_model=List[TableResponse])
def list_tables(db: Session = Depends(get_db), _user=Depends(get_current_user)):
    return db.query(SemanticTable).all()


@router.post("/", response_model=TableResponse, status_code=201)
def create_table(payload: TableCreate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    existing = db.query(SemanticTable).filter(SemanticTable.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Table name already exists")
    tbl = SemanticTable(
        name=payload.name,
        description=payload.description,
        is_allowlisted=payload.is_allowlisted,
    )
    db.add(tbl)
    db.flush()
    for col_data in payload.columns:
        col = SemanticColumn(table_id=tbl.id, **col_data.model_dump())
        db.add(col)
    db.commit()
    db.refresh(tbl)
    return tbl


@router.get("/{table_id}", response_model=TableResponse)
def get_table(table_id: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    tbl = db.query(SemanticTable).filter(SemanticTable.id == table_id).first()
    if not tbl:
        raise HTTPException(status_code=404, detail="Table not found")
    return tbl


@router.put("/{table_id}", response_model=TableResponse)
def update_table(table_id: int, payload: TableUpdate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    tbl = db.query(SemanticTable).filter(SemanticTable.id == table_id).first()
    if not tbl:
        raise HTTPException(status_code=404, detail="Table not found")
    for k, v in payload.model_dump(exclude_none=True).items():
        setattr(tbl, k, v)
    db.commit()
    db.refresh(tbl)
    return tbl


@router.delete("/{table_id}", status_code=204)
def delete_table(table_id: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    tbl = db.query(SemanticTable).filter(SemanticTable.id == table_id).first()
    if not tbl:
        raise HTTPException(status_code=404, detail="Table not found")
    db.delete(tbl)
    db.commit()


# ─── Columns (nested) ────────────────────────────────────────────────────────

@router.post("/{table_id}/columns", response_model=ColumnResponse, status_code=201)
def add_column(table_id: int, payload: ColumnCreate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    tbl = db.query(SemanticTable).filter(SemanticTable.id == table_id).first()
    if not tbl:
        raise HTTPException(status_code=404, detail="Table not found")
    col = SemanticColumn(table_id=table_id, **payload.model_dump())
    db.add(col)
    db.commit()
    db.refresh(col)
    return col


@router.put("/{table_id}/columns/{col_id}", response_model=ColumnResponse)
def update_column(table_id: int, col_id: int, payload: ColumnCreate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    col = db.query(SemanticColumn).filter(SemanticColumn.id == col_id, SemanticColumn.table_id == table_id).first()
    if not col:
        raise HTTPException(status_code=404, detail="Column not found")
    for k, v in payload.model_dump().items():
        setattr(col, k, v)
    db.commit()
    db.refresh(col)
    return col


@router.delete("/{table_id}/columns/{col_id}", status_code=204)
def delete_column(table_id: int, col_id: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    col = db.query(SemanticColumn).filter(SemanticColumn.id == col_id, SemanticColumn.table_id == table_id).first()
    if not col:
        raise HTTPException(status_code=404, detail="Column not found")
    db.delete(col)
    db.commit()


# ─── Joins ────────────────────────────────────────────────────────────────────

@router.get("/joins/all", response_model=List[JoinResponse])
def list_joins(db: Session = Depends(get_db), _user=Depends(get_current_user)):
    return db.query(SemanticJoin).all()


@router.post("/joins/", response_model=JoinResponse, status_code=201)
def create_join(payload: JoinCreate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    j = SemanticJoin(**payload.model_dump())
    db.add(j)
    db.commit()
    db.refresh(j)
    return j


@router.put("/joins/{join_id}", response_model=JoinResponse)
def update_join(join_id: int, payload: JoinCreate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    j = db.query(SemanticJoin).filter(SemanticJoin.id == join_id).first()
    if not j:
        raise HTTPException(status_code=404, detail="Join not found")
    for k, v in payload.model_dump().items():
        setattr(j, k, v)
    db.commit()
    db.refresh(j)
    return j


@router.delete("/joins/{join_id}", status_code=204)
def delete_join(join_id: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    j = db.query(SemanticJoin).filter(SemanticJoin.id == join_id).first()
    if not j:
        raise HTTPException(status_code=404, detail="Join not found")
    db.delete(j)
    db.commit()
