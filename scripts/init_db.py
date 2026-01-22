"""
Script to populate database with test data
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Building, Organization, Activity, Phone
from app import models

db: Session = SessionLocal()


def init_db():
    """Initialize database with test data"""
    
    # Check if data already exists
    existing_orgs = db.query(models.Organization).count()
    if existing_orgs > 0:
        print("Database already contains data. Skipping initialization.")
        return
    
    # Clear existing data (in case of partial data)
    db.query(models.Organization).delete()
    db.query(models.Phone).delete()
    db.query(models.Activity).delete()
    db.query(models.Building).delete()
    db.commit()
    
    # Create Buildings
    buildings = [
        Building(address="г. Москва, ул. Блюхера, 32/1", latitude=55.7558, longitude=37.6173),
        Building(address="г. Москва, ул. Ленина, 1, офис 3", latitude=55.7512, longitude=37.6184),
        Building(address="г. Санкт-Петербург, Невский проспект, 28", latitude=59.9343, longitude=30.3351),
        Building(address="г. Москва, ул. Тверская, 10", latitude=55.7556, longitude=37.6092),
        Building(address="г. Москва, ул. Арбат, 15", latitude=55.7520, longitude=37.5925),
    ]
    
    for building in buildings:
        db.add(building)
    db.commit()
    
    # Create Activities (hierarchical structure)
    # Level 1
    food = Activity(name="Еда", parent_id=None, level=1)
    db.add(food)
    db.flush()
    
    cars = Activity(name="Автомобили", parent_id=None, level=1)
    db.add(cars)
    db.flush()
    
    # Level 2
    meat = Activity(name="Мясная продукция", parent_id=food.id, level=2)
    db.add(meat)
    db.flush()
    
    dairy = Activity(name="Молочная продукция", parent_id=food.id, level=2)
    db.add(dairy)
    db.flush()
    
    trucks = Activity(name="Грузовые", parent_id=cars.id, level=2)
    db.add(trucks)
    db.flush()
    
    passenger = Activity(name="Легковые", parent_id=cars.id, level=2)
    db.add(passenger)
    db.flush()
    
    # Level 3
    parts = Activity(name="Запчасти", parent_id=passenger.id, level=3)
    db.add(parts)
    db.flush()
    
    accessories = Activity(name="Аксессуары", parent_id=passenger.id, level=3)
    db.add(accessories)
    db.flush()
    
    db.commit()
    
    # Create Phones
    phones_data = [
        "2-222-222",
        "3-333-333",
        "8-923-666-13-13",
        "8-495-123-45-67",
        "8-812-234-56-78",
        "8-495-987-65-43",
        "8-495-111-22-33",
    ]
    
    phone_objects = []
    for phone_num in phones_data:
        phone = Phone(number=phone_num)
        db.add(phone)
        phone_objects.append(phone)
    db.commit()
    
    # Create Organizations
    org1 = Organization(
        name='ООО "Рога и Копыта"',
        building_id=buildings[0].id
    )
    org1.phones = [phone_objects[0], phone_objects[1], phone_objects[2]]
    org1.activities = [meat, dairy]
    db.add(org1)
    
    org2 = Organization(
        name='ООО "Молочные реки"',
        building_id=buildings[1].id
    )
    org2.phones = [phone_objects[3]]
    org2.activities = [dairy]
    db.add(org2)
    
    org3 = Organization(
        name='ООО "Мясной двор"',
        building_id=buildings[2].id
    )
    org3.phones = [phone_objects[4]]
    org3.activities = [meat]
    db.add(org3)
    
    org4 = Organization(
        name='ООО "АвтоСервис"',
        building_id=buildings[3].id
    )
    org4.phones = [phone_objects[5]]
    org4.activities = [passenger, parts]
    db.add(org4)
    
    org5 = Organization(
        name='ООО "Грузовики Плюс"',
        building_id=buildings[4].id
    )
    org5.phones = [phone_objects[6]]
    org5.activities = [trucks]
    db.add(org5)
    
    org6 = Organization(
        name='ООО "АвтоАксессуары"',
        building_id=buildings[0].id
    )
    org6.phones = [phone_objects[0]]
    org6.activities = [accessories]
    db.add(org6)
    
    org7 = Organization(
        name='ООО "Еда и Напитки"',
        building_id=buildings[1].id
    )
    org7.phones = [phone_objects[1], phone_objects[2]]
    org7.activities = [food]  # Top level activity
    db.add(org7)
    
    db.commit()
    
    print("Database initialized with test data!")
    print(f"Created {len(buildings)} buildings")
    print(f"Created {len(phone_objects)} phone numbers")
    print(f"Created 8 activities (with hierarchy)")
    print(f"Created 7 organizations")


if __name__ == "__main__":
    init_db()
    db.close()
