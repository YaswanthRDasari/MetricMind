"""Policy settings router – single policy object (get/update)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user, require_admin
from models.semantic import Policy
from schemas.semantic import PolicyUpdate, PolicyResponse

router = APIRouter(prefix="/policies", tags=["policies"])


def _get_or_create_policy(db: Session) -> Policy:
    policy = db.query(Policy).first()
    if not policy:
        policy = Policy(
            allowlisted_tables=[],
            blocked_columns=[],
            max_joins=5,
            timeout_seconds=30,
            row_limit_default=1000,
        )
        db.add(policy)
        db.commit()
        db.refresh(policy)
    return policy


@router.get("/", response_model=PolicyResponse)
def get_policy(db: Session = Depends(get_db), _user=Depends(get_current_user)):
    return _get_or_create_policy(db)


@router.put("/", response_model=PolicyResponse)
def update_policy(
    payload: PolicyUpdate,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    policy = _get_or_create_policy(db)
    for k, v in payload.model_dump(exclude_none=True).items():
        setattr(policy, k, v)
    db.commit()
    db.refresh(policy)
    return policy
