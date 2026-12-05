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
            organization_name="AP & Telangana 108 Emergency Medical Network",
            license_number="EMS-APTS-2024-5541",
            contact_email="provider@emergency.org",
            contact_phone="+91 9800000003",
            address="AP & Telangana EMS Command Center, Begumpet, Hyderabad",
            verification_status="APPROVED",
            is_active=True
        )
        db.add(provider)
        db.flush()
    else:
        provider = db.query(Provider).filter_by(user_id=provider_user.id).first()
        if not provider:
            provider = Provider(
                user_id=provider_user.id,
                organization_name="AP & Telangana 108 Emergency Medical Network",
                license_number="EMS-APTS-2024-5541",
                contact_email="provider@emergency.org",
                contact_phone="+91 9800000003",
                address="AP & Telangana EMS Command Center, Begumpet, Hyderabad",
                verification_status="APPROVED",
                is_active=True
            )
            db.add(provider)
            db.flush()

    # 8. Seed Fleet across Andhra Pradesh and Telangana
    now = datetime.now(timezone.utc)
    
    fleet_definitions = [
        # --- Baseline Fleet (preserves unit test assertions for Bangalore) ---
        {
            "reg": "KA-01-EA-1001", "vin": "VIN98765432101", "make": "Force Motors", "model": "Traveller T2 ALS",
            "year": 2023, "type": "ALS", "capacity": 2, "lat": 12.9716, "lon": 77.5946,
            "driver_name": "Paramedic Rajesh Kumar", "driver_phone": "+91 9800000011", "driver_email": "driver1@emergency.org",
            "driver_dl": "DL-KA-2021-009981", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT"]
        },
        {
            "reg": "KA-01-EA-2002", "vin": "VIN98765432102", "make": "Tata Motors", "model": "Winger BLS",
            "year": 2024, "type": "BLS", "capacity": 1, "lat": 12.9352, "lon": 77.6245,
            "driver_name": "Paramedic Suresh Nair", "driver_phone": "+91 9800000012", "driver_email": "driver2@emergency.org",
            "driver_dl": "DL-KA-2022-004412", "caps": ["DEFIBRILLATOR", "OXYGEN", "STRETCHER", "SUCTION_UNIT", "SPINE_BOARD"]
        },
        {
            "reg": "KA-01-EA-3003", "vin": "VIN98765432103", "make": "Mercedes-Benz", "model": "Sprinter 416 MICU",
            "year": 2024, "type": "MICU", "capacity": 2, "lat": 12.9900, "lon": 77.5800,
            "driver_name": None, "driver_phone": None, "driver_email": None,
            "driver_dl": None, "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT", "INFUSION_PUMP", "PEDIATRIC_KIT"]
        },

        # --- Telangana State Fleet ---
        {
            "reg": "TS-09-EA-1001", "vin": "VIN-TS-HYD-1001", "make": "Force Motors", "model": "Gurkha LifeCare ALS",
            "year": 2024, "type": "ALS", "capacity": 2, "lat": 17.4239, "lon": 78.4519,  # Banjara Hills / Punjagutta (NIMS Hub)
            "driver_name": "Paramedic K. Venkat Reddy", "driver_phone": "+91 9440001001", "driver_email": "driver_ts_hyd1@emergency.org",
            "driver_dl": "DL-TS-09-2020-001001", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT"]
        },
        {
            "reg": "TS-09-EA-2002", "vin": "VIN-TS-HYD-2002", "make": "Tata Motors", "model": "Winger BLS High-Roof",
            "year": 2024, "type": "BLS", "capacity": 1, "lat": 17.4401, "lon": 78.5034,  # Secunderabad (Gandhi Hospital Hub)
            "driver_name": "Paramedic M. Srinivas Rao", "driver_phone": "+91 9440001002", "driver_email": "driver_ts_hyd2@emergency.org",
            "driver_dl": "DL-TS-09-2021-002002", "caps": ["DEFIBRILLATOR", "OXYGEN", "STRETCHER", "SUCTION_UNIT", "SPINE_BOARD"]
        },
        {
            "reg": "TS-09-EA-3003", "vin": "VIN-TS-HYD-3003", "make": "Force Motors", "model": "Traveller MICU Critical Care",
            "year": 2025, "type": "MICU", "capacity": 2, "lat": 17.4435, "lon": 78.3772,  # Gachibowli / HITEC City (AIG & Continental Hub)
            "driver_name": "Paramedic P. Naveen Kumar", "driver_phone": "+91 9440001003", "driver_email": "driver_ts_hyd3@emergency.org",
            "driver_dl": "DL-TS-09-2022-003003", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT", "INFUSION_PUMP", "PEDIATRIC_KIT"]
        },
        {
            "reg": "TS-09-EA-4004", "vin": "VIN-TS-HYD-4004", "make": "Tata Motors", "model": "Winger ALS",
            "year": 2024, "type": "ALS", "capacity": 2, "lat": 17.3705, "lon": 78.4789,  # Charminar / Afzal Gunj (Osmania Hospital Hub)
            "driver_name": "Paramedic Mohammed Imran", "driver_phone": "+91 9440001004", "driver_email": "driver_ts_hyd4@emergency.org",
            "driver_dl": "DL-TS-09-2022-004004", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT"]
        },
        {
            "reg": "TS-03-EA-1101", "vin": "VIN-TS-WGL-1101", "make": "Force Motors", "model": "Traveller ALS",
            "year": 2023, "type": "ALS", "capacity": 2, "lat": 17.9784, "lon": 79.5910,  # Warangal (MGM Hospital Hub)
            "driver_name": "Paramedic G. Ramesh Goud", "driver_phone": "+91 9440001101", "driver_email": "driver_ts_wgl@emergency.org",
            "driver_dl": "DL-TS-03-2021-001101", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT"]
        },
        {
            "reg": "TS-16-EA-1201", "vin": "VIN-TS-NZB-1201", "make": "Tata Motors", "model": "Winger BLS",
            "year": 2024, "type": "BLS", "capacity": 1, "lat": 18.6725, "lon": 78.0941,  # Nizamabad (GGH Nizamabad Hub)
            "driver_name": "Paramedic Syed Asif", "driver_phone": "+91 9440001201", "driver_email": "driver_ts_nzb@emergency.org",
            "driver_dl": "DL-TS-16-2022-001201", "caps": ["DEFIBRILLATOR", "OXYGEN", "STRETCHER", "SUCTION_UNIT", "SPINE_BOARD"]
        },
        {
            "reg": "TS-02-EA-1301", "vin": "VIN-TS-KRN-1301", "make": "Force Motors", "model": "Traveller ALS",
            "year": 2024, "type": "ALS", "capacity": 2, "lat": 18.4386, "lon": 79.1288,  # Karimnagar (Collectorate / Civil Hospital)
            "driver_name": "Paramedic B. Chandra Shekar", "driver_phone": "+91 9440001301", "driver_email": "driver_ts_krn@emergency.org",
            "driver_dl": "DL-TS-02-2021-001301", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT"]
        },
        {
            "reg": "TS-04-EA-1401", "vin": "VIN-TS-KHM-1401", "make": "Tata Motors", "model": "Winger BLS",
            "year": 2023, "type": "BLS", "capacity": 1, "lat": 17.2473, "lon": 80.1514,  # Khammam (GGH Khammam Hub)
            "driver_name": "Paramedic D. Venkatesh", "driver_phone": "+91 9440001401", "driver_email": "driver_ts_khm@emergency.org",
            "driver_dl": "DL-TS-04-2022-001401", "caps": ["DEFIBRILLATOR", "OXYGEN", "STRETCHER", "SUCTION_UNIT", "SPINE_BOARD"]
        },
        {
            "reg": "TS-06-EA-1501", "vin": "VIN-TS-MBN-1501", "make": "Force Motors", "model": "Traveller ALS",
            "year": 2024, "type": "ALS", "capacity": 2, "lat": 16.7488, "lon": 77.9865,  # Mahbubnagar (District Hospital)
            "driver_name": "Paramedic V. Krishnaiah", "driver_phone": "+91 9440001501", "driver_email": "driver_ts_mbn@emergency.org",
            "driver_dl": "DL-TS-06-2023-001501", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT"]
        },
        {
            "reg": "TS-05-EA-1601", "vin": "VIN-TS-NLG-1601", "make": "Tata Motors", "model": "Winger BLS",
            "year": 2023, "type": "BLS", "capacity": 1, "lat": 17.0575, "lon": 79.2684,  # Nalgonda (Collectorate / Govt Hospital)
            "driver_name": "Paramedic T. Mallesh", "driver_phone": "+91 9440001601", "driver_email": "driver_ts_nlg@emergency.org",
            "driver_dl": "DL-TS-05-2021-001601", "caps": ["DEFIBRILLATOR", "OXYGEN", "STRETCHER", "SUCTION_UNIT", "SPINE_BOARD"]
        },

        # --- Andhra Pradesh State Fleet ---
        {
            "reg": "AP-16-EA-1001", "vin": "VIN-AP-BZA-1001", "make": "Force Motors", "model": "Traveller T2 ALS",
            "year": 2024, "type": "ALS", "capacity": 2, "lat": 16.5062, "lon": 80.6480,  # Vijayawada (Benz Circle / Old GGH)
            "driver_name": "Paramedic Ch. Venkata Rao", "driver_phone": "+91 9848001001", "driver_email": "driver_ap_bza1@emergency.org",
            "driver_dl": "DL-AP-16-2020-001001", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT"]
        },
        {
            "reg": "AP-16-EA-2002", "vin": "VIN-AP-BZA-2002", "make": "Tata Motors", "model": "Winger BLS",
            "year": 2024, "type": "BLS", "capacity": 1, "lat": 16.5186, "lon": 80.6650,  # Vijayawada (Gunadala / New GGH)
            "driver_name": "Paramedic K. Sambasiva Rao", "driver_phone": "+91 9848001002", "driver_email": "driver_ap_bza2@emergency.org",
            "driver_dl": "DL-AP-16-2021-002002", "caps": ["DEFIBRILLATOR", "OXYGEN", "STRETCHER", "SUCTION_UNIT", "SPINE_BOARD"]
        },
        {
            "reg": "AP-16-EA-3003", "vin": "VIN-AP-AMR-3003", "make": "Mercedes-Benz", "model": "Sprinter 416 MICU",
            "year": 2025, "type": "MICU", "capacity": 2, "lat": 16.4380, "lon": 80.5630,  # Amaravati / Mangalagiri (AIIMS Hub)
            "driver_name": "Paramedic Y. Jagadeesh", "driver_phone": "+91 9848001003", "driver_email": "driver_ap_amr@emergency.org",
            "driver_dl": "DL-AP-16-2023-003003", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT", "INFUSION_PUMP", "PEDIATRIC_KIT"]
        },
        {
            "reg": "AP-31-EA-1001", "vin": "VIN-AP-VZG-1001", "make": "Force Motors", "model": "Traveller T2 ALS",
            "year": 2024, "type": "ALS", "capacity": 2, "lat": 17.7058, "lon": 83.3045,  # Visakhapatnam (King George Hospital - KGH)
            "driver_name": "Paramedic P. Rama Krishna", "driver_phone": "+91 9848002001", "driver_email": "driver_ap_vzg1@emergency.org",
            "driver_dl": "DL-AP-31-2021-001001", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT"]
        },
        {
            "reg": "AP-31-EA-2002", "vin": "VIN-AP-VZG-2002", "make": "Tata Motors", "model": "Winger BLS",
            "year": 2024, "type": "BLS", "capacity": 1, "lat": 17.7423, "lon": 83.3371,  # Visakhapatnam (MVP Colony / Apollo Health City)
            "driver_name": "Paramedic S. Appala Naidu", "driver_phone": "+91 9848002002", "driver_email": "driver_ap_vzg2@emergency.org",
            "driver_dl": "DL-AP-31-2022-002002", "caps": ["DEFIBRILLATOR", "OXYGEN", "STRETCHER", "SUCTION_UNIT", "SPINE_BOARD"]
        },
        {
            "reg": "AP-31-EA-3003", "vin": "VIN-AP-VZG-3003", "make": "Force Motors", "model": "Traveller MICU",
            "year": 2024, "type": "MICU", "capacity": 2, "lat": 17.6905, "lon": 83.2089,  # Visakhapatnam (Gajuwaka Steel Plant Trauma Hub)
            "driver_name": "Paramedic G. Satish Kumar", "driver_phone": "+91 9848002003", "driver_email": "driver_ap_vzg3@emergency.org",
            "driver_dl": "DL-AP-31-2023-003003", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT", "INFUSION_PUMP", "PEDIATRIC_KIT"]
        },
        {
            "reg": "AP-39-EA-1001", "vin": "VIN-AP-TPT-1001", "make": "Force Motors", "model": "Traveller ALS",
            "year": 2024, "type": "ALS", "capacity": 2, "lat": 13.6375, "lon": 79.4068,  # Tirupati (SVIMS / Alipiri)
            "driver_name": "Paramedic K. Subrahmanyam Balaji", "driver_phone": "+91 9848003001", "driver_email": "driver_ap_tpt1@emergency.org",
            "driver_dl": "DL-AP-39-2021-001001", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT"]
        },
        {
            "reg": "AP-39-EA-2002", "vin": "VIN-AP-TPT-2002", "make": "Tata Motors", "model": "Winger BLS",
            "year": 2023, "type": "BLS", "capacity": 1, "lat": 13.6335, "lon": 79.4400,  # Tirupati (Renigunta Road / Ruia Hospital)
            "driver_name": "Paramedic M. Dhananjaya", "driver_phone": "+91 9848003002", "driver_email": "driver_ap_tpt2@emergency.org",
            "driver_dl": "DL-AP-39-2022-002002", "caps": ["DEFIBRILLATOR", "OXYGEN", "STRETCHER", "SUCTION_UNIT", "SPINE_BOARD"]
        },
        {
            "reg": "AP-07-EA-1001", "vin": "VIN-AP-GNT-1001", "make": "Force Motors", "model": "Traveller ALS",
            "year": 2024, "type": "ALS", "capacity": 2, "lat": 16.3007, "lon": 80.4428,  # Guntur (Brodipet / Guntur General Hospital)
            "driver_name": "Paramedic N. Siva Kumar", "driver_phone": "+91 9848004001", "driver_email": "driver_ap_gnt@emergency.org",
            "driver_dl": "DL-AP-07-2021-001001", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT"]
        },
        {
            "reg": "AP-21-EA-1001", "vin": "VIN-AP-KNL-1001", "make": "Force Motors", "model": "Traveller ALS",
            "year": 2024, "type": "ALS", "capacity": 2, "lat": 15.8281, "lon": 78.0373,  # Kurnool (Medical College / C-Camp)
            "driver_name": "Paramedic B. Balaraju Naidu", "driver_phone": "+91 9848005001", "driver_email": "driver_ap_knl@emergency.org",
            "driver_dl": "DL-AP-21-2022-001001", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT"]
        },
        {
            "reg": "AP-26-EA-1001", "vin": "VIN-AP-NLR-1001", "make": "Tata Motors", "model": "Winger BLS",
            "year": 2023, "type": "BLS", "capacity": 1, "lat": 14.4426, "lon": 79.9865,  # Nellore (ACSR Govt Hospital / Pogathota)
            "driver_name": "Paramedic K. Prasad Reddy", "driver_phone": "+91 9848006001", "driver_email": "driver_ap_nlr@emergency.org",
            "driver_dl": "DL-AP-26-2021-001001", "caps": ["DEFIBRILLATOR", "OXYGEN", "STRETCHER", "SUCTION_UNIT", "SPINE_BOARD"]
        },
        {
            "reg": "AP-05-EA-1001", "vin": "VIN-AP-RJY-1001", "make": "Force Motors", "model": "Traveller ALS",
            "year": 2024, "type": "ALS", "capacity": 2, "lat": 17.0005, "lon": 81.8040,  # Rajahmundry (District Hospital / Kotipalli)
            "driver_name": "Paramedic V. Satyanarayana", "driver_phone": "+91 9848007001", "driver_email": "driver_ap_rjy@emergency.org",
            "driver_dl": "DL-AP-05-2022-001001", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT"]
        },
        {
            "reg": "AP-04-EA-1001", "vin": "VIN-AP-KKD-1001", "make": "Tata Motors", "model": "Winger BLS",
            "year": 2024, "type": "BLS", "capacity": 1, "lat": 16.9891, "lon": 82.2475,  # Kakinada (Rangaraya Medical College GGH)
            "driver_name": "Paramedic M. Srinivasa Rao", "driver_phone": "+91 9848008001", "driver_email": "driver_ap_kkd@emergency.org",
            "driver_dl": "DL-AP-04-2023-001001", "caps": ["DEFIBRILLATOR", "OXYGEN", "STRETCHER", "SUCTION_UNIT", "SPINE_BOARD"]
        },
        {
            "reg": "AP-04-EA-2002", "vin": "VIN-AP-KDP-2002", "make": "Tata Motors", "model": "Winger BLS",
            "year": 2023, "type": "BLS", "capacity": 1, "lat": 14.4673, "lon": 78.8242,  # Kadapa (RIMS Hospital / Seven Roads)
            "driver_name": "Paramedic R. Ramanjaneyulu", "driver_phone": "+91 9848009001", "driver_email": "driver_ap_kdp@emergency.org",
            "driver_dl": "DL-AP-04-2022-002002", "caps": ["DEFIBRILLATOR", "OXYGEN", "STRETCHER", "SUCTION_UNIT", "SPINE_BOARD"]
        },
        {
            "reg": "AP-02-EA-1001", "vin": "VIN-AP-ATP-1001", "make": "Force Motors", "model": "Traveller ALS",
            "year": 2024, "type": "ALS", "capacity": 2, "lat": 14.6819, "lon": 77.6006,  # Anantapur (GGH Hub / Clock Tower)
            "driver_name": "Paramedic P. Gangadhar", "driver_phone": "+91 9848010001", "driver_email": "driver_ap_atp@emergency.org",
            "driver_dl": "DL-AP-02-2021-001001", "caps": ["VENTILATOR", "DEFIBRILLATOR", "OXYGEN", "ECG_MONITOR", "STRETCHER", "SUCTION_UNIT"]
        }
    ]

    for item in fleet_definitions:
        driver = None
        if item["driver_email"]:
            driver_user = db.query(User).filter_by(email=item["driver_email"]).first()
            if not driver_user:
                driver_user = User(
                    email=item["driver_email"],
                    hashed_password=get_password_hash("Driver@123"),
                    full_name=item["driver_name"],
                    phone_number=item["driver_phone"],
                    is_active=True,
                    is_verified=True
                )
                driver_user.roles.append(role_map["driver"])
                db.add(driver_user)
                db.flush()

            driver = db.query(Driver).filter_by(user_id=driver_user.id).first()
            if not driver:
                driver = Driver(
                    user_id=driver_user.id,
                    provider_id=provider.id,
                    license_number=item["driver_dl"],
                    license_expiry=date(2032, 12, 31),
                    is_on_duty=True,
                    is_active=True
                )
                db.add(driver)
                db.flush()

        veh = db.query(Vehicle).filter_by(registration_number=item["reg"]).first()
        if not veh:
            veh = Vehicle(
                provider_id=provider.id,
                current_driver_id=driver.id if driver else None,
                registration_number=item["reg"],
                vin=item["vin"],
                make=item["make"],
                model=item["model"],
                year=item["year"],
                vehicle_type_id=type_map[item["type"]].id,
                passenger_capacity=item["capacity"],
                operational_status="ACTIVE",
                availability_status="AVAILABLE",
                approval_status="APPROVED",
                is_active=True
            )
            for c in item["caps"]:
                if c in cap_map:
                    veh.capabilities.append(cap_map[c])
            db.add(veh)
            db.flush()

            loc = VehicleLocation(
                vehicle_id=veh.id,
                driver_id=driver.id if driver else None,
                latitude=item["lat"],
                longitude=item["lon"],
                speed=0.0,
                heading=90.0,
                accuracy=5.0,
                recorded_at=now,
                is_stale=False
            )
            db.add(loc)
        else:
            if driver and veh.availability_status == "AVAILABLE":
                veh.current_driver_id = driver.id
            # Refresh location timestamp to ensure no stale telemetry
            loc = veh.latest_location
            if loc:
                loc.recorded_at = now
                loc.is_stale = False
                loc.latitude = item["lat"]
                loc.longitude = item["lon"]
            else:
                loc = VehicleLocation(
                    vehicle_id=veh.id,
                    driver_id=driver.id if driver else None,
                    latitude=item["lat"],
                    longitude=item["lon"],
                    speed=0.0,
                    heading=90.0,
                    accuracy=5.0,
                    recorded_at=now,
                    is_stale=False
                )
                db.add(loc)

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
            address="Flat 402, Banjara Hills Road No. 12, Hyderabad, Telangana",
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
