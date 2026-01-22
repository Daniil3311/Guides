from pydantic import BaseModel, Field
from typing import List, Optional
from decimal import Decimal


class PhoneBase(BaseModel):
    number: str


class PhoneCreate(PhoneBase):
    pass


class Phone(PhoneBase):
    id: int

    class Config:
        from_attributes = True


class BuildingBase(BaseModel):
    address: str
    latitude: float = Field(..., ge=-90, le=90, description="Latitude between -90 and 90")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude between -180 and 180")


class BuildingCreate(BuildingBase):
    pass


class Building(BuildingBase):
    id: int

    class Config:
        from_attributes = True


class ActivityBase(BaseModel):
    name: str
    parent_id: Optional[int] = None


class ActivityCreate(ActivityBase):
    pass


class Activity(ActivityBase):
    id: int
    level: int
    parent_id: Optional[int] = None

    class Config:
        from_attributes = True


class ActivityTree(Activity):
    children: List['ActivityTree'] = []

    class Config:
        from_attributes = True


ActivityTree.model_rebuild()


class OrganizationBase(BaseModel):
    name: str
    building_id: int
    phone_numbers: List[str] = []
    activity_ids: List[int] = []


class OrganizationCreate(OrganizationBase):
    pass


class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    building_id: Optional[int] = None
    phone_numbers: Optional[List[str]] = None
    activity_ids: Optional[List[int]] = None


class Organization(OrganizationBase):
    id: int
    building: Building
    phones: List[Phone] = []
    activities: List[Activity] = []

    class Config:
        from_attributes = True


class OrganizationList(BaseModel):
    id: int
    name: str
    building: Building
    phone_numbers: List[str] = []
    activity_names: List[str] = []

    class Config:
        from_attributes = True


# Request/Response schemas for API endpoints
class RadiusSearchRequest(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    radius_km: float = Field(..., gt=0, description="Radius in kilometers")


class RectangleSearchRequest(BaseModel):
    min_latitude: float = Field(..., ge=-90, le=90)
    max_latitude: float = Field(..., ge=-90, le=90)
    min_longitude: float = Field(..., ge=-180, le=180)
    max_longitude: float = Field(..., ge=-180, le=180)
