from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import schemas
from app.models import Activity
from app.api.dependencies import verify_api_key

router = APIRouter()


@router.get("/activities", response_model=List[schemas.Activity])
def get_activities(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Список всех видов деятельности"""
    activities = db.query(Activity).offset(skip).limit(limit).all()
    return activities
