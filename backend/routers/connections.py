"""MySQL connection config router."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user, require_admin
from models.semantic import MySQLConnection
from schemas.semantic import (
    MySQLConnectionCreate, MySQLConnectionUpdate, MySQLConnectionResponse,
)

router = APIRouter(prefix="/connections", tags=["connections"])


@router.get("/", response_model=List[MySQLConnectionResponse])
def list_connections(db: Session = Depends(get_db), _user=Depends(get_current_user)):
    return db.query(MySQLConnection).all()


@router.post("/", response_model=MySQLConnectionResponse, status_code=201)
def create_connection(
    payload: MySQLConnectionCreate,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    if payload.is_default:
        # Clear existing defaults
        db.query(MySQLConnection).filter(MySQLConnection.is_default == True).update({"is_default": False})
    conn = MySQLConnection(**payload.model_dump())
    db.add(conn)
    db.commit()
    db.refresh(conn)
    return conn


@router.put("/{conn_id}", response_model=MySQLConnectionResponse)
def update_connection(
    conn_id: int,
    payload: MySQLConnectionUpdate,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    conn = db.query(MySQLConnection).filter(MySQLConnection.id == conn_id).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    data = payload.model_dump(exclude_none=True)
    if data.get("is_default"):
        db.query(MySQLConnection).filter(MySQLConnection.id != conn_id).update({"is_default": False})
    for k, v in data.items():
        setattr(conn, k, v)
    db.commit()
    db.refresh(conn)
    return conn


@router.delete("/{conn_id}", status_code=204)
def delete_connection(
    conn_id: int,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    conn = db.query(MySQLConnection).filter(MySQLConnection.id == conn_id).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    db.delete(conn)
    db.commit()
