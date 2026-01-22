from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import List, Optional
from math import radians, cos, sin, asin, sqrt
from app import models, schemas


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance between two points
    on the earth (specified in decimal degrees) in kilometers
    """
    # Convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371  # Radius of earth in kilometers
    
    return c * r


def get_organization(db: Session, organization_id: int):
    return db.query(models.Organization).filter(models.Organization.id == organization_id).first()


def get_organizations_by_building(db: Session, building_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Organization).filter(
        models.Organization.building_id == building_id
    ).offset(skip).limit(limit).all()


def get_organizations_by_activity(db: Session, activity_id: int, skip: int = 0, limit: int = 100):
    # Get activity and all its descendants
    activity = db.query(models.Activity).filter(models.Activity.id == activity_id).first()
    if not activity:
        return []
    
    # Get all descendant activity IDs (including the activity itself)
    activity_ids = get_all_descendant_ids(db, activity_id)
    
    # Get organizations with any of these activities
    return db.query(models.Organization).join(
        models.organization_activity
    ).filter(
        models.organization_activity.c.activity_id.in_(activity_ids)
    ).distinct().offset(skip).limit(limit).all()


def get_all_descendant_ids(db: Session, activity_id: int) -> List[int]:
    """Recursively get all descendant activity IDs including the activity itself"""
    activity_ids = [activity_id]
    children = db.query(models.Activity).filter(models.Activity.parent_id == activity_id).all()
    for child in children:
        activity_ids.extend(get_all_descendant_ids(db, child.id))
    return activity_ids


def get_organizations_by_radius(
    db: Session,
    latitude: float,
    longitude: float,
    radius_km: float,
    skip: int = 0,
    limit: int = 100
):
    """Get organizations within a radius from a point"""
    buildings = db.query(models.Building).all()
    result = []
    
    for building in buildings:
        distance = haversine_distance(latitude, longitude, building.latitude, building.longitude)
        if distance <= radius_km:
            result.extend(building.organizations)
    
    # Remove duplicates and apply pagination
    seen = set()
    unique_orgs = []
    for org in result:
        if org.id not in seen:
            seen.add(org.id)
            unique_orgs.append(org)
    
    return unique_orgs[skip:skip+limit]


def get_organizations_by_rectangle(
    db: Session,
    min_latitude: float,
    max_latitude: float,
    min_longitude: float,
    max_longitude: float,
    skip: int = 0,
    limit: int = 100
):
    """Get organizations within a rectangular area"""
    buildings = db.query(models.Building).filter(
        and_(
            models.Building.latitude >= min_latitude,
            models.Building.latitude <= max_latitude,
            models.Building.longitude >= min_longitude,
            models.Building.longitude <= max_longitude
        )
    ).all()
    
    result = []
    for building in buildings:
        result.extend(building.organizations)
    
    # Remove duplicates and apply pagination
    seen = set()
    unique_orgs = []
    for org in result:
        if org.id not in seen:
            seen.add(org.id)
            unique_orgs.append(org)
    
    return unique_orgs[skip:skip+limit]


def search_organizations_by_name(db: Session, name: str, skip: int = 0, limit: int = 100):
    return db.query(models.Organization).filter(
        models.Organization.name.ilike(f"%{name}%")
    ).offset(skip).limit(limit).all()


def get_all_buildings(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Building).offset(skip).limit(limit).all()


def create_organization(db: Session, organization: schemas.OrganizationCreate):
    # Get or create phones
    phone_objects = []
    for phone_number in organization.phone_numbers:
        phone = db.query(models.Phone).filter(models.Phone.number == phone_number).first()
        if not phone:
            phone = models.Phone(number=phone_number)
            db.add(phone)
            db.flush()
        phone_objects.append(phone)
    
    # Create organization
    db_organization = models.Organization(
        name=organization.name,
        building_id=organization.building_id
    )
    db.add(db_organization)
    db.flush()
    
    # Associate phones
    db_organization.phones = phone_objects
    
    # Associate activities
    activities = db.query(models.Activity).filter(
        models.Activity.id.in_(organization.activity_ids)
    ).all()
    db_organization.activities = activities
    
    db.commit()
    db.refresh(db_organization)
    return db_organization


def create_building(db: Session, building: schemas.BuildingCreate):
    db_building = models.Building(**building.dict())
    db.add(db_building)
    db.commit()
    db.refresh(db_building)
    return db_building


def create_activity(db: Session, activity: schemas.ActivityCreate):
    # Calculate level
    level = 1
    if activity.parent_id:
        parent = db.query(models.Activity).filter(models.Activity.id == activity.parent_id).first()
        if parent:
            level = parent.level + 1
            if level > 3:
                raise ValueError("Activity nesting level cannot exceed 3")
        else:
            raise ValueError(f"Parent activity with id {activity.parent_id} not found")
    
    db_activity = models.Activity(
        name=activity.name,
        parent_id=activity.parent_id,
        level=level
    )
    db.add(db_activity)
    db.commit()
    db.refresh(db_activity)
    return db_activity
