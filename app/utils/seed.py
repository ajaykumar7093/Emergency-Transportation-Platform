from datetime import datetime, timezone, timedelta, date
from sqlalchemy.orm import Session
from app.core.database import SessionLocal, Base, engine
from app.core.security import get_password_hash
from app.models.user import User, Role, UserProfile
from app.models.provider import Provider, Driver
from app.models.vehicle import (
    VehicleType,
    VehicleCapability,
    Vehicle,
    VehicleLocation
)
from app.models.emergency import EmergencyPriority, EmergencyCategory
from app.models.settings import SystemSetting
from app.core.logging import logger


def seed_database(db: Session):
    logger.info("Initializing database tables and reference data...")
    Base.metadata.create_all(bind=engine)

    # 1. Roles
    roles_data = [
        {"name": "admin", "description": "System Administrator with full access"},
        {"name": "dispatcher", "description": "Emergency Operations Dispatcher"},
        {"name": "provider", "description": "Emergency Fleet & Vehicle Provider"},
        {"name": "driver", "description": "Emergency Vehicle Driver / Paramedic"},
        {"name": "user", "description": "General Citizen / Emergency Requester"}
    ]
    role_map = {}
    for r in roles_data:
        role = db.query(Role).filter_by(name=r["name"]).first()
        if not role:
            role = Role(**r)
            db.add(role)
            db.flush()
        role_map[r["name"]] = role

    # 2. Priorities
    priorities_data = [
        {"code": "CRITICAL", "name": "Priority 1 - Life Threatening", "level": 1, "max_response_time_minutes": 8, "color_hex": "#dc3545", "description": "Immediate threat to life (cardiac arrest, severe trauma, respiratory arrest)."},
        {"code": "HIGH", "name": "Priority 2 - Emergency", "level": 2, "max_response_time_minutes": 15, "color_hex": "#fd7e14", "description": "Severe medical condition requiring prompt intervention (stroke, severe fracture)."},
        {"code": "MEDIUM", "name": "Priority 3 - Urgent", "level": 3, "max_response_time_minutes": 30, "color_hex": "#ffc107", "description": "Urgent medical transportation without immediate life threat."},
        {"code": "LOW", "name": "Priority 4 - Non-Urgent", "level": 4, "max_response_time_minutes": 60, "color_hex": "#0dcaf0", "description": "Planned non-emergency transfer or minor illness."}
    ]
    priority_map = {}
    for p in priorities_data:
        priority = db.query(EmergencyPriority).filter_by(code=p["code"]).first()
        if not priority:
            priority = EmergencyPriority(**p)
            db.add(priority)
            db.flush()
        priority_map[p["code"]] = priority

    # 3. Vehicle Capabilities
    capabilities_data = [
        {"code": "VENTILATOR", "name": "Mechanical Transport Ventilator", "category": "EQUIPMENT"},
        {"code": "DEFIBRILLATOR", "name": "Cardiac Defibrillator & Monitor", "category": "EQUIPMENT"},
        {"code": "OXYGEN", "name": "High-Flow Oxygen Delivery System", "category": "EQUIPMENT"},
        {"code": "ECG_MONITOR", "name": "12-Lead Multi-Parameter Monitor", "category": "EQUIPMENT"},
        {"code": "STRETCHER", "name": "Advanced Hydraulic Stretcher", "category": "EQUIPMENT"},
        {"code": "SUCTION_UNIT", "name": "Electric Medical Suction Unit", "category": "EQUIPMENT"},
        {"code": "INFUSION_PUMP", "name": "Precision Syringe Infusion Pump", "category": "EQUIPMENT"},
        {"code": "PEDIATRIC_KIT", "name": "Pediatric & Neonatal Resuscitation Kit", "category": "SPECIALTY"},
        {"code": "SPINE_BOARD", "name": "Spinal Immobilization Board", "category": "EQUIPMENT"}
    ]
    cap_map = {}
    for c in capabilities_data:
        cap = db.query(VehicleCapability).filter_by(code=c["code"]).first()
        if not cap:
            cap = VehicleCapability(**c)
            db.add(cap)
            db.flush()
        cap_map[c["code"]] = cap

    # 4. Vehicle Types
    types_data = [
        {
            "code": "ALS",
            "name": "Advanced Life Support Ambulance",
            "description": "Equipped with advanced airway, cardiac monitoring, IV medications and defibrillator.",
            "minimum_staff": 2,
            "capabilities": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT"]
        },
        {
            "code": "BLS",
            "name": "Basic Life Support Ambulance",
            "description": "Equipped for non-invasive life support, AED, oxygen, and patient stabilization.",
            "minimum_staff": 2,
            "capabilities": ["DEFIBRILLATOR", "OXYGEN", "STRETCHER", "SUCTION_UNIT", "SPINE_BOARD"]
        },
        {
            "code": "MICU",
            "name": "Mobile Intensive Care Unit",
            "description": "Hospital ICU on wheels for critically ill patients requiring continuous life support.",
            "minimum_staff": 3,
            "capabilities": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT", "INFUSION_PUMP", "PEDIATRIC_KIT"]
        },
        {
            "code": "PATIENT_TRANSPORT",
            "name": "Patient Transport Vehicle",
            "description": "Standard medical transfer vehicle for stable patients.",
            "minimum_staff": 1,
            "capabilities": ["STRETCHER", "OXYGEN"]
        }
    ]
    type_map = {}
    for t in types_data:
        vtype = db.query(VehicleType).filter_by(code=t["code"]).first()
        if not vtype:
            vtype = VehicleType(
                code=t["code"],
                name=t["name"],
                description=t["description"],
                minimum_staff=t["minimum_staff"]
            )
            for cap_code in t["capabilities"]:
                if cap_code in cap_map:
                    vtype.capabilities.append(cap_map[cap_code])
            db.add(vtype)
            db.flush()
        type_map[t["code"]] = vtype

    # 5. Emergency Categories
    categories_data = [
        {"code": "CARDIAC", "name": "Cardiac Arrest / Heart Emergency", "default_priority": "CRITICAL", "required_type": "ALS", "description": "Chest pain, acute coronary syndrome, cardiac arrest"},
        {"code": "TRAUMA", "name": "Major Trauma / Hemorrhage", "default_priority": "CRITICAL", "required_type": "ALS", "description": "Severe bleeding, penetrating wounds, fall from height"},
        {"code": "RESPIRATORY", "name": "Severe Respiratory Distress", "default_priority": "HIGH", "required_type": "ALS", "description": "Choking, severe asthma, respiratory failure"},
        {"code": "STROKE", "name": "Acute Stroke / Neurological Deficit", "default_priority": "CRITICAL", "required_type": "ALS", "description": "Facial droop, arm weakness, slurred speech"},
        {"code": "ACCIDENT", "name": "Road Traffic Accident", "default_priority": "HIGH", "required_type": "ALS", "description": "Motor vehicle collision, pedestrian injury"},
        {"code": "PREGNANCY", "name": "Obstetric / Pregnancy Emergency", "default_priority": "HIGH", "required_type": "ALS", "description": "Precipitous labor, severe eclampsia, bleeding"},
        {"code": "GENERAL", "name": "General Acute Illness / Transfer", "default_priority": "MEDIUM", "required_type": "BLS", "description": "Severe fever, dehydration, non-trauma acute pain"}
    ]
    for cat in categories_data:
        category = db.query(EmergencyCategory).filter_by(code=cat["code"]).first()
        if not category:
            category = EmergencyCategory(
                code=cat["code"],
                name=cat["name"],
                default_priority_id=priority_map[cat["default_priority"]].id,
                required_vehicle_type_id=type_map[cat["required_type"]].id,
                description=cat["description"],
                is_active=True
            )
            db.add(category)

    # 6. Default System Settings
    settings_data = [
        {"key": "WEIGHT_TRAVEL_TIME", "value_type": "float", "value_string": "0.40", "description": "Allocation weight for travel time and distance"},
        {"key": "WEIGHT_CAPABILITY", "value_type": "float", "value_string": "0.25", "description": "Allocation weight for equipment/medical capability match"},
        {"key": "WEIGHT_AVAILABILITY", "value_type": "float", "value_string": "0.15", "description": "Allocation weight for driver readiness and availability"},
        {"key": "WEIGHT_CAPACITY", "value_type": "float", "value_string": "0.10", "description": "Allocation weight for passenger capacity suitability"},
        {"key": "WEIGHT_GEO_COVERAGE", "value_type": "float", "value_string": "0.10", "description": "Allocation weight for geographic coverage area"},
        {"key": "LOCATION_STALE_THRESHOLD_SECONDS", "value_type": "int", "value_string": "300", "description": "GPS coordinates older than this are flagged stale"},
        {"key": "AUTO_DISPATCH_ENABLED", "value_type": "boolean", "value_string": "false", "description": "Whether automated dispatch without dispatcher approval is allowed"}
    ]
    for s in settings_data:
        setting = db.query(SystemSetting).filter_by(key=s["key"]).first()
        if not setting:
            setting = SystemSetting(**s)
            db.add(setting)

    # 7. Seed Users & Operational Fleet
    # Admin User
    admin = db.query(User).filter_by(email="admin@emergency.org").first()
    if not admin:
        admin = User(
            email="admin@emergency.org",
            hashed_password=get_password_hash("Admin@123"),
            full_name="Operations Commander",
            phone_number="+91 9800000001",
            is_active=True,
            is_verified=True
        )
        admin.roles.append(role_map["admin"])
        admin.roles.append(role_map["dispatcher"])
        db.add(admin)

    # Dispatcher User
    dispatcher = db.query(User).filter_by(email="dispatcher@emergency.org").first()
    if not dispatcher:
        dispatcher = User(
            email="dispatcher@emergency.org",
            hashed_password=get_password_hash("Dispatcher@123"),
            full_name="Central Dispatcher Alex",
            phone_number="+91 9800000002",
            is_active=True,
            is_verified=True
        )
        dispatcher.roles.append(role_map["dispatcher"])
        db.add(dispatcher)

    # Provider User & Organization
    provider_user = db.query(User).filter_by(email="provider@emergency.org").first()
    if not provider_user:
        provider_user = User(
            email="provider@emergency.org",
            hashed_password=get_password_hash("Provider@123"),
            full_name="Metro EMS Directorate",
            phone_number="+91 9800000003",
            is_active=True,
            is_verified=True
        )
        provider_user.roles.append(role_map["provider"])
        db.add(provider_user)
        db.flush()

        provider = Provider(
            user_id=provider_user.id,
            organization_name="Metro Life Care EMS Fleet",
            license_number="EMS-LIC-2024-5541",
            contact_email="provider@emergency.org",
            contact_phone="+91 9800000003",
            address="45 Health City Boulevard, Emergency Response Zone 1",
            verification_status="APPROVED",
            is_active=True
        )
        db.add(provider)
        db.flush()

        # Driver 1
        driver_user1 = User(
            email="driver1@emergency.org",
            hashed_password=get_password_hash("Driver@123"),
            full_name="Paramedic Rajesh Kumar",
            phone_number="+91 9800000011",
            is_active=True,
            is_verified=True
        )
        driver_user1.roles.append(role_map["driver"])
        db.add(driver_user1)
        db.flush()

        driver1 = Driver(
            user_id=driver_user1.id,
            provider_id=provider.id,
            license_number="DL-KA-2021-009981",
            license_expiry=date(2030, 12, 31),
            is_on_duty=True,
            is_active=True
        )
        db.add(driver1)
        db.flush()

        # Driver 2
        driver_user2 = User(
            email="driver2@emergency.org",
            hashed_password=get_password_hash("Driver@123"),
            full_name="Paramedic Suresh Nair",
            phone_number="+91 9800000012",
            is_active=True,
            is_verified=True
        )
        driver_user2.roles.append(role_map["driver"])
        db.add(driver_user2)
        db.flush()

        driver2 = Driver(
            user_id=driver_user2.id,
            provider_id=provider.id,
            license_number="DL-KA-2022-004412",
            license_expiry=date(2031, 8, 15),
            is_on_duty=True,
            is_active=True
        )
        db.add(driver2)
        db.flush()

        # Seed Vehicles with real coordinates
        now = datetime.now(timezone.utc)
        
        # Vehicle 1: ALS Ambulance
        v1 = Vehicle(
            provider_id=provider.id,
            current_driver_id=driver1.id,
            registration_number="KA-01-EA-1001",
            vin="VIN98765432101",
            make="Force Motors",
            model="Traveller T2 ALS",
            year=2023,
            vehicle_type_id=type_map["ALS"].id,
            passenger_capacity=2,
            operational_status="ACTIVE",
            availability_status="AVAILABLE",
            approval_status="APPROVED",
            is_active=True
        )
        for c in ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT"]:
            v1.capabilities.append(cap_map[c])
        db.add(v1)
        db.flush()

        loc1 = VehicleLocation(
            vehicle_id=v1.id,
            driver_id=driver1.id,
            latitude=12.9716,  # MG Road Bangalore
            longitude=77.5946,
            speed=0.0,
            heading=90.0,
            accuracy=5.0,
            recorded_at=now,
            is_stale=False
        )
        db.add(loc1)

        # Vehicle 2: BLS Ambulance
        v2 = Vehicle(
            provider_id=provider.id,
            current_driver_id=driver2.id,
            registration_number="KA-01-EA-2002",
            vin="VIN98765432102",
            make="Tata Motors",
            model="Winger BLS",
            year=2024,
            vehicle_type_id=type_map["BLS"].id,
            passenger_capacity=1,
            operational_status="ACTIVE",
            availability_status="AVAILABLE",
            approval_status="APPROVED",
            is_active=True
        )
        for c in ["DEFIBRILLATOR", "OXYGEN", "STRETCHER", "SUCTION_UNIT", "SPINE_BOARD"]:
            v2.capabilities.append(cap_map[c])
        db.add(v2)
        db.flush()

        loc2 = VehicleLocation(
            vehicle_id=v2.id,
            driver_id=driver2.id,
            latitude=12.9352,  # Koramangala Bangalore
            longitude=77.6245,
            speed=0.0,
            heading=180.0,
            accuracy=8.0,
            recorded_at=now,
            is_stale=False
        )
        db.add(loc2)

        # Vehicle 3: MICU Critical Care
        v3 = Vehicle(
            provider_id=provider.id,
            current_driver_id=None,
            registration_number="KA-01-EA-3003",
            vin="VIN98765432103",
            make="Mercedes-Benz",
            model="Sprinter 416 MICU",
            year=2024,
            vehicle_type_id=type_map["MICU"].id,
            passenger_capacity=2,
            operational_status="ACTIVE",
            availability_status="AVAILABLE",
            approval_status="APPROVED",
            is_active=True
        )
        for c in ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT", "INFUSION_PUMP", "PEDIATRIC_KIT"]:
            v3.capabilities.append(cap_map[c])
        db.add(v3)
        db.flush()

        loc3 = VehicleLocation(
            vehicle_id=v3.id,
            driver_id=None,
            latitude=12.9900,  # Malleshwaram Bangalore
            longitude=77.5800,
            speed=0.0,
            heading=0.0,
            accuracy=4.0,
            recorded_at=now,
            is_stale=False
        )
        db.add(loc3)

    # Citizen / Emergency User
    citizen = db.query(User).filter_by(email="user@emergency.org").first()
    if not citizen:
        citizen = User(
            email="user@emergency.org",
            hashed_password=get_password_hash("User@123"),
            full_name="Sarah Connor",
            phone_number="+91 9876543210",
            is_active=True,
            is_verified=True
        )
        citizen.roles.append(role_map["user"])
        db.add(citizen)
        db.flush()

        profile = UserProfile(
            user_id=citizen.id,
            address="12 Palm Grove Avenue, Indiranagar, Bangalore",
            emergency_contact_name="John Connor",
            emergency_contact_phone="+91 9876543211",
            blood_group="O+",
            medical_notes="Asthma history, allergic to penicillin."
        )
        db.add(profile)

    db.commit()
    logger.info("Database seeding completed successfully.")


if __name__ == "__main__":
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
