from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import schemas, crud
from app.api.dependencies import verify_api_key

router = APIRouter()


@router.get("/buildings", response_model=List[schemas.Building])
def get_buildings(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Список всех зданий"""
    buildings = crud.get_all_buildings(db, skip=skip, limit=limit)
    return buildings
