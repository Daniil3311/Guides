from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import schemas, crud
from app.api.dependencies import verify_api_key

router = APIRouter()


@router.get("/organizations/{organization_id}", response_model=schemas.Organization)
def get_organization(
    organization_id: int,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить информацию об организации по её идентификатору"""
    organization = crud.get_organization(db, organization_id=organization_id)
    if organization is None:
        raise HTTPException(status_code=404, detail="Organization not found")
    return organization


@router.get("/organizations", response_model=List[schemas.OrganizationList])
def get_organizations_by_building(
    building_id: int = Query(..., description="ID здания"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Список всех организаций, находящихся в конкретном здании"""
    organizations = crud.get_organizations_by_building(
        db, building_id=building_id, skip=skip, limit=limit
    )
    result = []
    for org in organizations:
        result.append(schemas.OrganizationList(
            id=org.id,
            name=org.name,
            building=org.building,
            phone_numbers=[phone.number for phone in org.phones],
            activity_names=[activity.name for activity in org.activities]
        ))
    return result


@router.get("/organizations/by-activity", response_model=List[schemas.OrganizationList])
def get_organizations_by_activity(
    activity_id: int = Query(..., description="ID вида деятельности"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Список всех организаций, которые относятся к указанному виду деятельности (включая вложенные)"""
    organizations = crud.get_organizations_by_activity(
        db, activity_id=activity_id, skip=skip, limit=limit
    )
    result = []
    for org in organizations:
        result.append(schemas.OrganizationList(
            id=org.id,
            name=org.name,
            building=org.building,
            phone_numbers=[phone.number for phone in org.phones],
            activity_names=[activity.name for activity in org.activities]
        ))
    return result


@router.post("/organizations/search/radius", response_model=List[schemas.OrganizationList])
def search_organizations_by_radius(
    request: schemas.RadiusSearchRequest,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Список организаций, которые находятся в заданном радиусе относительно указанной точки на карте"""
    organizations = crud.get_organizations_by_radius(
        db,
        latitude=request.latitude,
        longitude=request.longitude,
        radius_km=request.radius_km,
        skip=skip,
        limit=limit
    )
    result = []
    for org in organizations:
        result.append(schemas.OrganizationList(
            id=org.id,
            name=org.name,
            building=org.building,
            phone_numbers=[phone.number for phone in org.phones],
            activity_names=[activity.name for activity in org.activities]
        ))
    return result


@router.post("/organizations/search/rectangle", response_model=List[schemas.OrganizationList])
def search_organizations_by_rectangle(
    request: schemas.RectangleSearchRequest,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Список организаций, которые находятся в прямоугольной области относительно указанной точки на карте"""
    organizations = crud.get_organizations_by_rectangle(
        db,
        min_latitude=request.min_latitude,
        max_latitude=request.max_latitude,
        min_longitude=request.min_longitude,
        max_longitude=request.max_longitude,
        skip=skip,
        limit=limit
    )
    result = []
    for org in organizations:
        result.append(schemas.OrganizationList(
            id=org.id,
            name=org.name,
            building=org.building,
            phone_numbers=[phone.number for phone in org.phones],
            activity_names=[activity.name for activity in org.activities]
        ))
    return result


@router.get("/organizations/search/name", response_model=List[schemas.OrganizationList])
def search_organizations_by_name(
    name: str = Query(..., description="Название организации для поиска"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Поиск организации по названию"""
    organizations = crud.search_organizations_by_name(
        db, name=name, skip=skip, limit=limit
    )
    result = []
    for org in organizations:
        result.append(schemas.OrganizationList(
            id=org.id,
            name=org.name,
            building=org.building,
            phone_numbers=[phone.number for phone in org.phones],
            activity_names=[activity.name for activity in org.activities]
        ))
    return result
